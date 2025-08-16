#!/usr/bin/env python3
"""
Test script for the token filtering system
Demonstrates the filtering functionality with various scenarios
"""

import asyncio
import json
from datetime import datetime
from token_filters import TokenFilterEngine, TokenEnrichmentService, TokenFilterTests
from enhanced_token_analytics import EnhancedTokenAnalyticsBot

def create_test_scenarios():
    """Create various test scenarios for filtering"""
    
    scenarios = {
        "perfect_token": {
            "url": "https://dexscreener.com/solana/perfect123",
            "chainId": "solana",
            "tokenAddress": "PerfectToken123456789",
            "description": "Amazing boosted token on pump.fun with great liquidity and active ads",
            "marketCap": 75000,
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 50000,
            "hasAds": True,
            "links": [
                {"type": "twitter", "url": "https://x.com/token"},
                {"type": "telegram", "url": "https://t.me/token"},
                {"label": "Website", "url": "https://token.com"}
            ]
        },
        
        "borderline_market_cap": {
            "url": "https://dexscreener.com/solana/borderline123",
            "chainId": "solana",
            "tokenAddress": "BorderlineToken123456789",
            "description": "Token with exactly $50,000 market cap on pump.fun",
            "marketCap": 50000,  # Exactly at threshold
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 25000,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "low_market_cap": {
            "url": "https://dexscreener.com/solana/lowcap123",
            "chainId": "solana",
            "tokenAddress": "LowCapToken123456789",
            "description": "Token with low market cap but otherwise good",
            "marketCap": 25000,  # Below threshold
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 10000,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "wrong_chain": {
            "url": "https://dexscreener.com/ethereum/wrongchain123",
            "chainId": "ethereum",  # Not Solana
            "tokenAddress": "WrongChainToken123456789",
            "description": "Token on wrong chain but otherwise good",
            "marketCap": 75000,
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 50000,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "no_liquidity": {
            "url": "https://dexscreener.com/solana/noliquidity123",
            "chainId": "solana",
            "tokenAddress": "NoLiquidityToken123456789",
            "description": "Token without liquidity",
            "marketCap": 75000,
            "boosted": True,
            "hasLiquidity": False,
            "liquidityUSD": 0,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "not_boosted": {
            "url": "https://dexscreener.com/solana/notboosted123",
            "chainId": "solana",
            "tokenAddress": "NotBoostedToken123456789",
            "description": "Token without boost status",
            "marketCap": 75000,
            "boosted": False,
            "hasLiquidity": True,
            "liquidityUSD": 50000,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "string_market_cap": {
            "url": "https://dexscreener.com/solana/stringcap123",
            "chainId": "solana",
            "tokenAddress": "StringCapToken123456789",
            "description": "Token with string market cap",
            "marketCap": "$75,000",  # String format
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 50000,
            "hasAds": True,
            "links": [{"type": "twitter", "url": "https://x.com/token"}]
        },
        
        "missing_fields": {
            "name": "MissingFieldsToken",
            "description": "Token with missing required fields"
            # Missing url, chainId, tokenAddress
        }
    }
    
    return scenarios

def test_individual_filters():
    """Test individual filters with various scenarios"""
    print("🧪 Testing Individual Filters...")
    print("=" * 50)
    
    engine = TokenFilterEngine()
    scenarios = create_test_scenarios()
    
    for scenario_name, token in scenarios.items():
        print(f"\n📊 Testing scenario: {scenario_name}")
        print(f"   Token: {token.get('tokenAddress', 'N/A')}")
        
        for filter_name in engine.list_filters():
            filter_obj = engine.get_filter(filter_name)
            try:
                result = filter_obj.filter(token)
                status = "✅ PASS" if result else "❌ FAIL"
                print(f"   {filter_name}: {status}")
            except Exception as e:
                print(f"   {filter_name}: ❌ ERROR - {e}")

def test_filter_combinations():
    """Test different filter combinations"""
    print("\n🔀 Testing Filter Combinations...")
    print("=" * 50)
    
    engine = TokenFilterEngine()
    scenarios = create_test_scenarios()
    tokens = list(scenarios.values())
    
    # Test 1: All filters, require all
    print("\n📊 Test 1: All filters, require all")
    results = engine.filter_tokens(tokens, require_all=True)
    valid_count = len([r for r in results if r.status.value == "valid"])
    print(f"   Valid tokens: {valid_count}/{len(tokens)}")
    
    # Test 2: All filters, require any
    print("\n📊 Test 2: All filters, require any")
    results = engine.filter_tokens(tokens, require_all=False)
    valid_count = len([r for r in results if r.status.value == "valid"])
    print(f"   Valid tokens: {valid_count}/{len(tokens)}")
    
    # Test 3: Only market cap filter
    print("\n📊 Test 3: Only market cap filter")
    results = engine.filter_tokens(tokens, filter_names=['market_cap'], require_all=True)
    valid_count = len([r for r in results if r.status.value == "valid"])
    print(f"   Valid tokens: {valid_count}/{len(tokens)}")
    
    # Test 4: Market cap + Pump.fun filters
    print("\n📊 Test 4: Market cap + Pump.fun filters")
    results = engine.filter_tokens(tokens, filter_names=['market_cap', 'pump_fun_coin'], require_all=True)
    valid_count = len([r for r in results if r.status.value == "valid"])
    print(f"   Valid tokens: {valid_count}/{len(tokens)}")

def test_filter_statistics():
    """Test filter statistics and performance"""
    print("\n📈 Testing Filter Statistics...")
    print("=" * 50)
    
    engine = TokenFilterEngine()
    scenarios = create_test_scenarios()
    tokens = list(scenarios.values())
    
    # Get filter statistics
    stats = engine.get_filter_stats(tokens)
    
    print(f"📊 Overall Statistics:")
    print(f"   Total tokens: {stats['total_tokens']}")
    print(f"   Passed tokens: {stats['passed_tokens']}")
    print(f"   Failed tokens: {stats['failed_tokens']}")
    print(f"   Average processing time: {stats['average_processing_time']:.4f}s")
    
    print(f"\n📊 Per-Filter Performance:")
    for filter_name, performance in stats['filter_performance'].items():
        pass_rate = performance['pass_rate'] * 100
        print(f"   {filter_name}: {performance['passed']}/{performance['passed'] + performance['failed']} ({pass_rate:.1f}%)")

def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n⚠️  Testing Edge Cases...")
    print("=" * 50)
    
    engine = TokenFilterEngine()
    
    # Test with empty token list
    print("\n📊 Test: Empty token list")
    results = engine.filter_tokens([])
    print(f"   Results: {len(results)}")
    
    # Test with None values
    print("\n📊 Test: Token with None values")
    token_with_none = {
        "url": None,
        "chainId": None,
        "tokenAddress": None,
        "marketCap": None
    }
    results = engine.filter_tokens([token_with_none])
    print(f"   Status: {results[0].status.value}")
    
    # Test with invalid market cap formats
    print("\n📊 Test: Invalid market cap formats")
    invalid_caps = [
        {"marketCap": "invalid"},
        {"marketCap": ""},
        {"marketCap": "abc123"},
        {"marketCap": "$abc,def"}
    ]
    
    for i, token in enumerate(invalid_caps):
        results = engine.filter_tokens([token], filter_names=['market_cap'])
        print(f"   Token {i+1}: {results[0].status.value}")

async def test_enhanced_bot():
    """Test the enhanced bot with filtering"""
    print("\n🤖 Testing Enhanced Bot...")
    print("=" * 50)
    
    # Create a mock bot instance for testing
    bot = EnhancedTokenAnalyticsBot(log_dir="test_logs")
    
    # Create test tokens
    scenarios = create_test_scenarios()
    test_tokens = list(scenarios.values())
    
    # Test enrichment
    print("\n📊 Testing token enrichment...")
    enriched_tokens = await bot.enrich_tokens(test_tokens)
    print(f"   Enriched {len(enriched_tokens)} tokens")
    
    # Test filtering
    print("\n📊 Testing filtering...")
    filtered_data = bot.apply_filters(enriched_tokens, require_all=True)
    print(f"   Filtered tokens: {len(filtered_data['filtered_tokens'])}/{len(enriched_tokens)}")
    
    # Show filter results
    for result in filtered_data['filter_results']:
        token_name = result.token.get('tokenAddress', 'Unknown')[:20]
        status = result.status.value
        passed = len(result.passed_filters)
        failed = len(result.failed_filters)
        print(f"   {token_name}: {status} (passed: {passed}, failed: {failed})")

def run_comprehensive_tests():
    """Run all comprehensive tests"""
    print("🚀 Running Comprehensive Token Filter Tests")
    print("=" * 60)
    
    # Run basic filter tests
    TokenFilterTests.run_all_tests()
    
    # Run individual filter tests
    test_individual_filters()
    
    # Run filter combination tests
    test_filter_combinations()
    
    # Run statistics tests
    test_filter_statistics()
    
    # Run edge case tests
    test_edge_cases()
    
    # Run enhanced bot tests
    asyncio.run(test_enhanced_bot())
    
    print("\n" + "=" * 60)
    print("🎉 All comprehensive tests completed!")

def demonstrate_filtering():
    """Demonstrate the filtering system with real-world examples"""
    print("\n🎯 Filtering System Demonstration")
    print("=" * 60)
    
    engine = TokenFilterEngine()
    
    # Create realistic token examples
    realistic_tokens = [
        {
            "url": "https://dexscreener.com/solana/realistic1",
            "chainId": "solana",
            "tokenAddress": "RealisticToken1",
            "description": "Amazing boosted token on pump.fun with great liquidity and active marketing campaign",
            "marketCap": 125000,
            "boosted": True,
            "hasLiquidity": True,
            "liquidityUSD": 75000,
            "hasAds": True,
            "links": [
                {"type": "twitter", "url": "https://x.com/token1"},
                {"type": "telegram", "url": "https://t.me/token1"},
                {"label": "Website", "url": "https://token1.com"}
            ]
        },
        {
            "url": "https://dexscreener.com/solana/realistic2",
            "chainId": "solana",
            "tokenAddress": "RealisticToken2",
            "description": "Regular token without boost",
            "marketCap": 35000,  # Below threshold
            "boosted": False,
            "hasLiquidity": True,
            "liquidityUSD": 15000,
            "hasAds": False,
            "links": []
        }
    ]
    
    print(f"📊 Testing {len(realistic_tokens)} realistic tokens...")
    
    # Apply all filters
    results = engine.filter_tokens(realistic_tokens, require_all=True)
    
    for i, result in enumerate(results):
        token = result.token
        print(f"\n🔍 Token {i+1}: {token['tokenAddress']}")
        print(f"   Market Cap: ${token['marketCap']:,}")
        print(f"   Boosted: {token['boosted']}")
        print(f"   Chain: {token['chainId']}")
        print(f"   Overall Status: {result.status.value}")
        print(f"   Passed Filters: {', '.join(result.passed_filters)}")
        print(f"   Failed Filters: {', '.join(result.failed_filters)}")
    
    # Show statistics
    stats = engine.get_filter_stats(realistic_tokens)
    print(f"\n📈 Filter Performance:")
    for filter_name, performance in stats['filter_performance'].items():
        pass_rate = performance['pass_rate'] * 100
        print(f"   {filter_name}: {pass_rate:.1f}% pass rate")

if __name__ == "__main__":
    # Run comprehensive tests
    run_comprehensive_tests()
    
    # Demonstrate filtering
    demonstrate_filtering()

