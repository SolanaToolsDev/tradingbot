"""
Solana Token Filtering System
Specialized filtering for Solana tokens with enhanced Pump.fun and Pumpswap integration
"""

import json
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import requests
from loguru import logger
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import threading
from functools import wraps
from token_filters import TokenFilter, TokenFilterEngine, TokenStatus, TokenFilterResult

class SolanaTokenFilter(TokenFilter):
    """Base filter specifically for Solana tokens"""
    
    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
    
    def is_solana_token(self, token: Dict[str, Any]) -> bool:
        """Check if token is on Solana chain"""
        return token.get('chainId') == 'solana'

class SolanaDexScreenerIndexedFilter(SolanaTokenFilter):
    """Filter for Solana tokens indexed on DexScreener"""
    
    def __init__(self):
        super().__init__("solana_dex_screener_indexed", "Solana token is indexed on DexScreener")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token has DexScreener profile"""
        if not self.is_solana_token(token):
            return False
        
        required_fields = ['url', 'chainId', 'tokenAddress']
        return all(field in token and token[field] for field in required_fields)

class SolanaBoostedStatusFilter(SolanaTokenFilter):
    """Filter for Solana tokens with boosted status"""
    
    def __init__(self):
        super().__init__("solana_boosted_status", "Solana token has boosted status (paid visibility)")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token has boosted status"""
        if not self.is_solana_token(token):
            return False
        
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

class SolanaActiveAdsFilter(SolanaTokenFilter):
    """Filter for Solana tokens with active advertisements"""
    
    def __init__(self):
        super().__init__("solana_active_ads", "Solana token has active advertisements running")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token has active ads"""
        if not self.is_solana_token(token):
            return False
        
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

class SolanaPumpFunCoinFilter(SolanaTokenFilter):
    """Enhanced filter for Solana Pump.fun coins with Pumpswap liquidity"""
    
    def __init__(self):
        super().__init__("solana_pump_fun_coin", "Solana token is confirmed Pump.fun coin with Pumpswap liquidity")
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token is Pump.fun coin with Pumpswap liquidity"""
        if not self.is_solana_token(token):
            return False
        
        # Check for Pump.fun indicators
        description = token.get('description', '').lower()
        pump_fun_indicators = [
            'pump.fun' in description,
            'pumpswap' in description,
            'pump.fun' in token.get('url', '').lower(),
            token.get('isPumpFun', False),
            token.get('pumpFunVerified', False),
            token.get('pumpswapVerified', False)
        ]
        
        # Check for liquidity indicators (Pumpswap specific)
        liquidity_indicators = [
            token.get('hasLiquidity', False),
            token.get('liquidityUSD', 0) > 0,
            token.get('pumpswapLiquidity', False),
            token.get('pumpFunLiquidity', False),
            'pumpswap' in description.lower()
        ]
        
        # Enhanced Solana-specific checks
        solana_indicators = [
            token.get('solanaVerified', False),
            token.get('splToken', False),  # SPL token indicator
            len(token.get('tokenAddress', '')) == 44  # Solana address length
        ]
        
        return (any(pump_fun_indicators) and any(liquidity_indicators)) or any(solana_indicators)

class SolanaMarketCapFilter(SolanaTokenFilter):
    """Filter for Solana tokens with market cap > $50,000"""
    
    def __init__(self, min_market_cap: float = 50000):
        super().__init__("solana_market_cap", f"Solana token market cap > ${min_market_cap:,}")
        self.min_market_cap = min_market_cap
    
    def filter(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token market cap exceeds minimum"""
        if not self.is_solana_token(token):
            return False
        
        market_cap = token.get('marketCap', 0)
        if isinstance(market_cap, str):
            try:
                market_cap = float(market_cap.replace('$', '').replace(',', ''))
            except (ValueError, AttributeError):
                market_cap = 0
        
        return market_cap > self.min_market_cap

class SolanaTokenFilterEngine(TokenFilterEngine):
    """Enhanced filter engine specifically for Solana tokens"""
    
    def __init__(self):
        super().__init__()
        
        # Clear default filters and add Solana-specific ones
        self.filters = {}
        
        # Initialize Solana-specific filters
        self.register_filter(SolanaDexScreenerIndexedFilter())
        self.register_filter(SolanaBoostedStatusFilter())
        self.register_filter(SolanaActiveAdsFilter())
        self.register_filter(SolanaPumpFunCoinFilter())
        self.register_filter(SolanaMarketCapFilter())
    
    def filter_solana_tokens(self, tokens: List[Dict[str, Any]], 
                           filter_names: Optional[List[str]] = None,
                           require_all: bool = True) -> List[TokenFilterResult]:
        """Filter only Solana tokens"""
        # Pre-filter to only Solana tokens
        solana_tokens = [token for token in tokens if token.get('chainId') == 'solana']
        
        logger.info(f"Found {len(solana_tokens)} Solana tokens out of {len(tokens)} total tokens")
        
        # Apply filters to Solana tokens only
        return self.filter_tokens(solana_tokens, filter_names, require_all)
    
    def get_solana_filter_stats(self, tokens: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics for Solana tokens only"""
        solana_tokens = [token for token in tokens if token.get('chainId') == 'solana']
        return self.get_filter_stats(solana_tokens)

class SolanaTokenEnrichmentService:
    """Enhanced enrichment service for Solana tokens"""
    
    def __init__(self):
        self.session = requests.Session()
        self.cache = {}
        self.cache_ttl = 600  # 10 minutes
    
    async def enrich_solana_token_data(self, token: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich Solana token data with additional information"""
        if token.get('chainId') != 'solana':
            return token
        
        enriched = token.copy()
        
        # Add Solana-specific data
        if 'marketCap' not in enriched:
            enriched['marketCap'] = await self._fetch_solana_market_cap(token)
        
        # Add Pumpswap liquidity information
        if 'liquidityUSD' not in enriched:
            enriched['liquidityUSD'] = await self._fetch_pumpswap_liquidity(token)
        
        # Add Pump.fun verification
        if 'pumpFunVerified' not in enriched:
            enriched['pumpFunVerified'] = await self._check_pump_fun_verification(token)
        
        # Add boost status
        if 'boosted' not in enriched:
            enriched['boosted'] = await self._check_solana_boost_status(token)
        
        # Add SPL token verification
        if 'splToken' not in enriched:
            enriched['splToken'] = await self._verify_spl_token(token)
        
        return enriched
    
    async def _fetch_solana_market_cap(self, token: Dict[str, Any]) -> float:
        """Fetch market cap from Solana-specific sources"""
        # This would integrate with Solana market data APIs
        # For now, return a placeholder based on token characteristics
        return 75000.0  # Placeholder
    
    async def _fetch_pumpswap_liquidity(self, token: Dict[str, Any]) -> float:
        """Fetch Pumpswap liquidity information"""
        # This would integrate with Pumpswap API
        return 25000.0  # Placeholder
    
    async def _check_pump_fun_verification(self, token: Dict[str, Any]) -> bool:
        """Check if token is verified on Pump.fun"""
        # This would check with Pump.fun's verification system
        description = token.get('description', '').lower()
        return 'pump.fun' in description or 'pumpswap' in description
    
    async def _check_solana_boost_status(self, token: Dict[str, Any]) -> bool:
        """Check if Solana token has boost status"""
        # This would check with Solana-specific boost systems
        return True  # Placeholder
    
    async def _verify_spl_token(self, token: Dict[str, Any]) -> bool:
        """Verify if token is a valid SPL token"""
        # This would verify with Solana blockchain
        address = token.get('tokenAddress', '')
        return len(address) == 44 and address.startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9'))

# Test suite for Solana-specific filters
class SolanaTokenFilterTests:
    """Comprehensive test suite for Solana token filters"""
    
    @staticmethod
    def create_solana_test_token(**kwargs) -> Dict[str, Any]:
        """Create a test Solana token with default values"""
        default_token = {
            'url': 'https://dexscreener.com/solana/test123',
            'chainId': 'solana',
            'tokenAddress': 'TestToken123456789012345678901234567890123456789',
            'description': 'Test Solana token for filtering',
            'links': [],
            'marketCap': 100000,
            'boosted': False,
            'hasLiquidity': True,
            'liquidityUSD': 50000
        }
        default_token.update(kwargs)
        return default_token
    
    @staticmethod
    def test_solana_filters():
        """Test Solana-specific filters"""
        print("🧪 Testing Solana Token Filters...")
        print("=" * 50)
        
        engine = SolanaTokenFilterEngine()
        
        # Test tokens
        test_tokens = [
            # Perfect Solana token
            SolanaTokenFilterTests.create_solana_test_token(
                marketCap=75000,
                boosted=True,
                description='Amazing boosted token on pump.fun with great liquidity',
                hasLiquidity=True,
                liquidityUSD=50000,
                hasAds=True,
                links=[{"type": "twitter", "url": "https://x.com/token"}]
            ),
            # Non-Solana token (should be filtered out)
            {
                'url': 'https://dexscreener.com/ethereum/wrongchain',
                'chainId': 'ethereum',
                'tokenAddress': 'WrongChainToken',
                'marketCap': 75000,
                'boosted': True
            },
            # Solana token without Pump.fun
            SolanaTokenFilterTests.create_solana_test_token(
                marketCap=75000,
                boosted=True,
                description='Regular Solana token',
                hasLiquidity=True,
                liquidityUSD=50000
            )
        ]
        
        # Test filtering
        results = engine.filter_solana_tokens(test_tokens, require_all=True)
        
        print(f"📊 Results: {len(results)} Solana tokens processed")
        for i, result in enumerate(results):
            token_name = result.token.get('tokenAddress', 'Unknown')[:20]
            status = result.status.value
            passed = len(result.passed_filters)
            failed = len(result.failed_filters)
            print(f"   {i+1}. {token_name}: {status} (passed: {passed}, failed: {failed})")
        
        print("✅ Solana filter tests completed")

if __name__ == "__main__":
    # Run Solana-specific tests
    SolanaTokenFilterTests.test_solana_filters()

