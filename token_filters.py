"""
Token Filtering System for DexScreener Analytics
Implements composable filters for token enrichment and validation
"""

import json
import time
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass
from enum import Enum
import requests
from loguru import logger
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import threading
from functools import wraps

class TokenStatus(Enum):
    """Token validation status"""
    VALID = "valid"
    INVALID = "invalid"
    PENDING = "pending"
    ERROR = "error"

@dataclass
class TokenFilterResult:
    """Result of token filtering operation"""
    token: Dict[str, Any]
    status: TokenStatus
    passed_filters: List[str]
    failed_filters: List[str]
    metadata: Dict[str, Any]
    processing_time: float

class TokenFilter:
    """Base class for token filters"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes default TTL
        self._lock = threading.Lock()
    
    def get_cache_key(self, token: Dict[str, Any]) -> str:
        """Generate cache key for token"""
        return f"{self.name}_{token.get('tokenAddress', 'unknown')}"
    
    def is_cached(self, token: Dict[str, Any]) -> bool:
        """Check if token data is cached and valid"""
        key = self.get_cache_key(token)
        with self._lock:
            if key in self.cache:
                timestamp, _ = self.cache[key]
                return time.time() - timestamp < self.cache_ttl
        return False
    
    def get_cached_result(self, token: Dict[str, Any]) -> Optional[Any]:
        """Get cached result for token"""
        key = self.get_cache_key(token)
        with self._lock:
            if key in self.cache:
                timestamp, result = self.cache[key]
                if time.time() - timestamp < self.cache_ttl:
                    return result
        return None
    
    def cache_result(self, token: Dict[str, Any], result: Any):
        """Cache result for token"""
        key = self.get_cache_key(token)
        with self._lock:
            self.cache[key] = (time.time(), result)
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Base filter method - override in subclasses"""
        raise NotImplementedError
    
    def __call__(self, token: Dict[str, Any]) -> bool:
        """Make filter callable"""
        return self.filter(token)

class DexScreenerIndexedFilter(TokenFilter):
    """Filter for tokens indexed on DexScreener"""
    
    def __init__(self):
        super().__init__("dex_screener_indexed", "Token is indexed on DexScreener")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if token has DexScreener profile"""
        # Basic check - if we have the token data from DexScreener API, it's indexed
        required_fields = ['url', 'chainId', 'tokenAddress']
        return all(field in token and token[field] for field in required_fields)

class BoostedStatusFilter(TokenFilter):
    """Filter for tokens with boosted status"""
    
    def __init__(self):
        super().__init__("boosted_status", "Token has boosted status (paid visibility)")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if token has boosted status"""
        # Check for boosted indicators in token data
        boosted_indicators = [
            token.get('boosted', False),
            token.get('premium', False),
            token.get('featured', False),
            token.get('promoted', False)
        ]
        
        # Also check description for boost-related keywords
        description = token.get('description', '').lower()
        boost_keywords = ['boosted', 'premium', 'featured', 'promoted', 'sponsored']
        has_boost_keywords = any(keyword in description for keyword in boost_keywords)
        
        return any(boosted_indicators) or has_boost_keywords

class ActiveAdsFilter(TokenFilter):
    """Filter for tokens with active advertisements"""
    
    def __init__(self):
        super().__init__("active_ads", "Token has active advertisements running")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if token has active ads"""
        # Check for ad-related indicators
        ad_indicators = [
            token.get('hasAds', False),
            token.get('advertising', False),
            token.get('campaign_active', False)
        ]
        
        # Check links for ad platforms
        links = token.get('links', [])
        ad_platforms = ['twitter', 'telegram', 'discord', 'website']
        has_ad_platforms = any(
            isinstance(link, dict) and link.get('type') in ad_platforms 
            for link in links
        )
        
        return any(ad_indicators) or has_ad_platforms

class PumpFunCoinFilter(TokenFilter):
    """Filter for Pump.fun coins with Pumpswap liquidity"""
    
    def __init__(self):
        super().__init__("pump_fun_coin", "Token is confirmed Pump.fun coin with Pumpswap liquidity")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if token is Pump.fun coin with Pumpswap liquidity"""
        # Check if token is on Solana (Pump.fun requirement)
        if token.get('chainId') != 'solana':
            return False
        
        # Check for Pump.fun indicators
        description = token.get('description', '').lower()
        pump_fun_indicators = [
            'pump.fun' in description,
            'pumpswap' in description,
            token.get('isPumpFun', False),
            token.get('pumpFunVerified', False)
        ]
        
        # Check for liquidity indicators
        liquidity_indicators = [
            token.get('hasLiquidity', False),
            token.get('liquidityUSD', 0) > 0,
            token.get('pumpswapLiquidity', False)
        ]
        
        return any(pump_fun_indicators) and any(liquidity_indicators)

class MarketCapFilter(TokenFilter):
    """Filter for tokens with market cap > $50,000"""
    
    def __init__(self, min_market_cap: float = 50000):
        super().__init__("market_cap", f"Token market cap > ${min_market_cap:,}")
        self.min_market_cap = min_market_cap
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if token market cap exceeds minimum"""
        market_cap = token.get('marketCap', 0)
        if isinstance(market_cap, str):
            try:
                market_cap = float(market_cap.replace('$', '').replace(',', ''))
            except (ValueError, AttributeError):
                market_cap = 0
        
        return market_cap > self.min_market_cap

class TokenFilterEngine:
    """Main token filtering engine with composable filters"""
    
    def __init__(self):
        self.filters = {}
        self.cache = {}
        self.cache_ttl = 300
        self._lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize default filters
        self.register_filter(DexScreenerIndexedFilter())
        self.register_filter(BoostedStatusFilter())
        self.register_filter(ActiveAdsFilter())
        self.register_filter(PumpFunCoinFilter())
        self.register_filter(MarketCapFilter())
    
    def register_filter(self, filter_obj: TokenFilter):
        """Register a filter with the engine"""
        self.filters[filter_obj.name] = filter_obj
    
    def get_filter(self, name: str) -> Optional[TokenFilter]:
        """Get filter by name"""
        return self.filters.get(name)
    
    def list_filters(self) -> List[str]:
        """List all registered filters"""
        return list(self.filters.keys())
    
    def filter_tokens(self, tokens: List[Dict[str, Any]], 
                     filter_names: Optional[List[str]] = None,
                     require_all: bool = True) -> List[TokenFilterResult]:
        """
        Filter tokens using specified filters
        
        Args:
            tokens: List of token dictionaries
            filter_names: List of filter names to apply (None = all filters)
            require_all: If True, token must pass all filters; if False, any filter
        
        Returns:
            List of TokenFilterResult objects
        """
        if filter_names is None:
            filter_names = list(self.filters.keys())
        
        results = []
        
        for token in tokens:
            start_time = time.time()
            passed_filters = []
            failed_filters = []
            metadata = {}
            
            # Apply filters
            for filter_name in filter_names:
                if filter_name not in self.filters:
                    logger.warning(f"Filter '{filter_name}' not found")
                    continue
                
                filter_obj = self.filters[filter_name]
                try:
                    if filter_obj.filter(token):
                        passed_filters.append(filter_name)
                    else:
                        failed_filters.append(filter_name)
                except Exception as e:
                    logger.error(f"Error applying filter '{filter_name}': {e}")
                    failed_filters.append(filter_name)
                    metadata[f"{filter_name}_error"] = str(e)
            
            # Determine overall status
            if require_all:
                status = TokenStatus.VALID if not failed_filters else TokenStatus.INVALID
            else:
                status = TokenStatus.VALID if passed_filters else TokenStatus.INVALID
            
            processing_time = time.time() - start_time
            
            result = TokenFilterResult(
                token=token,
                status=status,
                passed_filters=passed_filters,
                failed_filters=failed_filters,
                metadata=metadata,
                processing_time=processing_time
            )
            
            results.append(result)
        
        return results
    
    def get_filtered_tokens(self, tokens: List[Dict[str, Any]], 
                           filter_names: Optional[List[str]] = None,
                           require_all: bool = True) -> List[Dict[str, Any]]:
        """
        Get only tokens that pass the filters
        
        Returns:
            List of token dictionaries that passed the filters
        """
        results = self.filter_tokens(tokens, filter_names, require_all)
        return [result.token for result in results if result.status == TokenStatus.VALID]
    
    def get_filter_stats(self, tokens: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about filter performance"""
        results = self.filter_tokens(tokens)
        
        stats = {
            'total_tokens': len(tokens),
            'passed_tokens': len([r for r in results if r.status == TokenStatus.VALID]),
            'failed_tokens': len([r for r in results if r.status == TokenStatus.INVALID]),
            'filter_performance': {},
            'average_processing_time': sum(r.processing_time for r in results) / len(results) if results else 0
        }
        
        # Per-filter statistics
        for filter_name in self.filters:
            passed_count = len([r for r in results if filter_name in r.passed_filters])
            failed_count = len([r for r in results if filter_name in r.failed_filters])
            
            stats['filter_performance'][filter_name] = {
                'passed': passed_count,
                'failed': failed_count,
                'pass_rate': passed_count / (passed_count + failed_count) if (passed_count + failed_count) > 0 else 0
            }
        
        return stats

# Enhanced token enrichment with external data fetching
class TokenEnrichmentService:
    """Service for enriching token data with external sources"""
    
    def __init__(self):
        self.session = requests.Session()
        self.cache = {}
        self.cache_ttl = 600  # 10 minutes
    
    async def enrich_token_data(self, token: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich token data with additional information"""
        enriched = token.copy()
        
        # Add market cap if not present
        if 'marketCap' not in enriched:
            enriched['marketCap'] = await self._fetch_market_cap(token)
        
        # Add liquidity information
        if 'liquidityUSD' not in enriched:
            enriched['liquidityUSD'] = await self._fetch_liquidity(token)
        
        # Add boost status
        if 'boosted' not in enriched:
            enriched['boosted'] = await self._check_boost_status(token)
        
        return enriched
    
    async def _fetch_market_cap(self, token: Dict[str, Any]) -> float:
        """Fetch market cap from external source"""
        # This would integrate with actual market data APIs
        # For now, return a placeholder
        return 75000.0  # Placeholder
    
    async def _fetch_liquidity(self, token: Dict[str, Any]) -> float:
        """Fetch liquidity information"""
        # This would integrate with DEX APIs
        return 25000.0  # Placeholder
    
    async def _check_boost_status(self, token: Dict[str, Any]) -> bool:
        """Check if token has boost status"""
        # This would check with DexScreener's boost system
        return True  # Placeholder

# Test suite for the filtering system
class TokenFilterTests:
    """Comprehensive test suite for token filters"""
    
    @staticmethod
    def create_test_token(**kwargs) -> Dict[str, Any]:
        """Create a test token with default values"""
        default_token = {
            'url': 'https://dexscreener.com/solana/test123',
            'chainId': 'solana',
            'tokenAddress': 'TestToken123456789',
            'description': 'Test token for filtering',
            'links': [],
            'marketCap': 100000,
            'boosted': False,
            'hasLiquidity': True,
            'liquidityUSD': 50000
        }
        default_token.update(kwargs)
        return default_token
    
    @staticmethod
    def test_dex_screener_filter():
        """Test DexScreener indexed filter"""
        filter_obj = DexScreenerIndexedFilter()
        
        # Valid token
        valid_token = TokenFilterTests.create_test_token()
        assert filter_obj.filter(valid_token) == True
        
        # Invalid token (missing required fields)
        invalid_token = {'name': 'test'}
        assert filter_obj.filter(invalid_token) == False
        
        print("✅ DexScreener filter tests passed")
    
    @staticmethod
    def test_market_cap_filter():
        """Test market cap filter with edge cases"""
        filter_obj = MarketCapFilter(min_market_cap=50000)
        
        # Above threshold
        high_cap_token = TokenFilterTests.create_test_token(marketCap=75000)
        assert filter_obj.filter(high_cap_token) == True
        
        # At threshold (should fail)
        threshold_token = TokenFilterTests.create_test_token(marketCap=50000)
        assert filter_obj.filter(threshold_token) == False
        
        # Below threshold
        low_cap_token = TokenFilterTests.create_test_token(marketCap=25000)
        assert filter_obj.filter(low_cap_token) == False
        
        # String market cap
        string_cap_token = TokenFilterTests.create_test_token(marketCap='$75,000')
        assert filter_obj.filter(string_cap_token) == True
        
        print("✅ Market cap filter tests passed")
    
    @staticmethod
    def test_pump_fun_filter():
        """Test Pump.fun coin filter"""
        filter_obj = PumpFunCoinFilter()
        
        # Valid Pump.fun token
        valid_token = TokenFilterTests.create_test_token(
            chainId='solana',
            description='Amazing token on pump.fun with great liquidity',
            hasLiquidity=True
        )
        assert filter_obj.filter(valid_token) == True
        
        # Wrong chain
        wrong_chain_token = TokenFilterTests.create_test_token(
            chainId='ethereum',
            description='pump.fun token'
        )
        assert filter_obj.filter(wrong_chain_token) == False
        
        # No liquidity
        no_liquidity_token = TokenFilterTests.create_test_token(
            chainId='solana',
            description='pump.fun token',
            hasLiquidity=False,
            liquidityUSD=0
        )
        assert filter_obj.filter(no_liquidity_token) == False
        
        print("✅ Pump.fun filter tests passed")
    
    @staticmethod
    def test_filter_engine():
        """Test the complete filter engine"""
        engine = TokenFilterEngine()
        
        # Create test tokens
        tokens = [
            TokenFilterTests.create_test_token(
                marketCap=75000,
                boosted=True,
                description='Boosted pump.fun token with ads',
                hasLiquidity=True,
                liquidityUSD=50000,
                hasAds=True,
                links=[{"type": "twitter", "url": "https://x.com/token"}]
            ),
            TokenFilterTests.create_test_token(
                marketCap=25000,
                boosted=False,
                description='Regular token',
                hasLiquidity=False,
                liquidityUSD=0,
                hasAds=False,
                links=[]
            )
        ]
        
        # Test filtering
        results = engine.filter_tokens(tokens)
        assert len(results) == 2
        
        # First token should pass all filters
        assert results[0].status == TokenStatus.VALID
        assert len(results[0].passed_filters) > 0
        
        # Second token should fail some filters
        assert results[1].status == TokenStatus.INVALID
        assert len(results[1].failed_filters) > 0
        
        # Test getting only valid tokens
        valid_tokens = engine.get_filtered_tokens(tokens)
        assert len(valid_tokens) == 1
        
        print("✅ Filter engine tests passed")
    
    @staticmethod
    def run_all_tests():
        """Run all filter tests"""
        print("🧪 Running Token Filter Tests...")
        print("=" * 50)
        
        TokenFilterTests.test_dex_screener_filter()
        TokenFilterTests.test_market_cap_filter()
        TokenFilterTests.test_pump_fun_filter()
        TokenFilterTests.test_filter_engine()
        
        print("=" * 50)
        print("🎉 All tests passed!")

if __name__ == "__main__":
    # Run tests
    TokenFilterTests.run_all_tests()
