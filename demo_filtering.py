#!/usr/bin/env python3
"""
Demonstration script for the token filtering system
Shows how to use the filters with real token data from DexScreener API
"""

import asyncio
import json
from datetime import datetime
from token_filters import TokenFilterEngine
from enhanced_token_analytics import EnhancedTokenAnalyticsBot

async def demo_real_world_filtering():
    """Demonstrate filtering with real token data"""
    print("🌐 Real-World Token Filtering Demonstration")
    print("=" * 60)
    
    # Initialize the enhanced bot
    bot = EnhancedTokenAnalyticsBot(log_dir="demo_logs")
    
    # Fetch real token data
    print("📡 Fetching real token data from DexScreener API...")
    data = bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    print(f"✅ Fetched {len(tokens)} real tokens")
    
    # Show sample of raw tokens
    print(f"\n📊 Sample of raw tokens:")
    for i, token in enumerate(tokens[:3]):
        print(f"   {i+1}. {token.get('tokenAddress', 'N/A')[:20]}... ({token.get('chainId', 'N/A')})")
        print(f"      Market Cap: {token.get('marketCap', 'N/A')}")
        print(f"      Description: {token.get('description', 'N/A')[:50]}...")
    
    # Enrich tokens
    print(f"\n🔧 Enriching tokens with additional data...")
    enriched_tokens = await bot.enrich_tokens(tokens)
    
    # Apply different filter combinations
    print(f"\n🔍 Applying Filters...")
    
    # 1. All filters (strict mode)
    print(f"\n📊 1. All Filters (Strict Mode - Must pass ALL filters)")
    strict_results = bot.apply_filters(enriched_tokens, require_all=True)
    strict_count = len(strict_results['filtered_tokens'])
    print(f"   Result: {strict_count}/{len(tokens)} tokens passed ({strict_count/len(tokens)*100:.1f}%)")
    
    # 2. All filters (lenient mode)
    print(f"\n📊 2. All Filters (Lenient Mode - Must pass ANY filter)")
    lenient_results = bot.apply_filters(enriched_tokens, require_all=False)
    lenient_count = len(lenient_results['filtered_tokens'])
    print(f"   Result: {lenient_count}/{len(tokens)} tokens passed ({lenient_count/len(tokens)*100:.1f}%)")
    
    # 3. Market cap only
    print(f"\n📊 3. Market Cap Filter Only (>$50k)")
    market_cap_results = bot.apply_filters(enriched_tokens, filter_names=['market_cap'], require_all=True)
    market_cap_count = len(market_cap_results['filtered_tokens'])
    print(f"   Result: {market_cap_count}/{len(tokens)} tokens passed ({market_cap_count/len(tokens)*100:.1f}%)")
    
    # 4. Pump.fun + Market cap
    print(f"\n📊 4. Pump.fun + Market Cap Filters")
    pump_market_results = bot.apply_filters(enriched_tokens, filter_names=['pump_fun_coin', 'market_cap'], require_all=True)
    pump_market_count = len(pump_market_results['filtered_tokens'])
    print(f"   Result: {pump_market_count}/{len(tokens)} tokens passed ({pump_market_count/len(tokens)*100:.1f}%)")
    
    # Show detailed filter statistics
    print(f"\n📈 Detailed Filter Statistics:")
    stats = strict_results['filter_stats']
    for filter_name, performance in stats['filter_performance'].items():
        pass_rate = performance['pass_rate'] * 100
        print(f"   {filter_name}: {performance['passed']}/{performance['passed'] + performance['failed']} ({pass_rate:.1f}%)")
    
    # Show filtered tokens details
    if strict_results['filtered_tokens']:
        print(f"\n🎯 Tokens that passed ALL filters:")
        for i, token in enumerate(strict_results['filtered_tokens'][:5]):  # Show first 5
            print(f"   {i+1}. {token.get('tokenAddress', 'N/A')[:20]}...")
            print(f"      Chain: {token.get('chainId', 'N/A')}")
            print(f"      Market Cap: {token.get('marketCap', 'N/A')}")
            print(f"      Boosted: {token.get('boosted', 'N/A')}")
            print(f"      Has Liquidity: {token.get('hasLiquidity', 'N/A')}")
    
    # Show tokens that failed specific filters
    print(f"\n❌ Common Filter Failures:")
    failure_counts = {}
    for result in strict_results['filter_results']:
        for failed_filter in result.failed_filters:
            failure_counts[failed_filter] = failure_counts.get(failed_filter, 0) + 1
    
    for filter_name, count in sorted(failure_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(tokens) * 100
        print(f"   {filter_name}: {count} tokens failed ({percentage:.1f}%)")

def demo_custom_filters():
    """Demonstrate creating and using custom filters"""
    print(f"\n🔧 Custom Filter Demonstration")
    print("=" * 60)
    
    from token_filters import TokenFilter
    
    # Create a custom filter
    class HighLiquidityFilter(TokenFilter):
        """Custom filter for tokens with high liquidity"""
        
        def __init__(self, min_liquidity: float = 100000):
            super().__init__("high_liquidity", f"Token liquidity > ${min_liquidity:,}")
            self.min_liquidity = min_liquidity
        
        def filter(self, token: dict) -> bool:
            liquidity = token.get('liquidityUSD', 0)
            if isinstance(liquidity, str):
                try:
                    liquidity = float(liquidity.replace('$', '').replace(',', ''))
                except (ValueError, AttributeError):
                    liquidity = 0
            return liquidity > self.min_liquidity
    
    # Create filter engine and add custom filter
    engine = TokenFilterEngine()
    custom_filter = HighLiquidityFilter(min_liquidity=50000)
    engine.register_filter(custom_filter)
    
    print(f"✅ Created custom filter: {custom_filter.name}")
    print(f"   Description: {custom_filter.description}")
    
    # Test with sample data
    test_tokens = [
        {"liquidityUSD": 75000, "tokenAddress": "HighLiquidityToken"},
        {"liquidityUSD": 25000, "tokenAddress": "LowLiquidityToken"},
        {"liquidityUSD": 100000, "tokenAddress": "VeryHighLiquidityToken"}
    ]
    
    results = engine.filter_tokens(test_tokens, filter_names=['high_liquidity'])
    
    print(f"\n📊 Custom Filter Results:")
    for result in results:
        token_name = result.token.get('tokenAddress', 'Unknown')
        liquidity = result.token.get('liquidityUSD', 0)
        status = "✅ PASS" if result.status.value == "valid" else "❌ FAIL"
        print(f"   {token_name}: ${liquidity:,} - {status}")

def demo_performance_optimization():
    """Demonstrate performance optimization features"""
    print(f"\n⚡ Performance Optimization Demonstration")
    print("=" * 60)
    
    engine = TokenFilterEngine()
    
    # Create a large dataset for performance testing
    print("📊 Creating large dataset for performance testing...")
    large_dataset = []
    for i in range(1000):
        token = {
            "url": f"https://dexscreener.com/solana/token{i}",
            "chainId": "solana" if i % 2 == 0 else "ethereum",
            "tokenAddress": f"Token{i}",
            "description": f"Token {i} on pump.fun with great liquidity" if i % 3 == 0 else f"Regular token {i}",
            "marketCap": 50000 + (i * 1000),
            "boosted": i % 4 == 0,
            "hasLiquidity": i % 5 != 0,
            "liquidityUSD": 10000 + (i * 500),
            "hasAds": i % 6 == 0,
            "links": [{"type": "twitter", "url": f"https://x.com/token{i}"}] if i % 2 == 0 else []
        }
        large_dataset.append(token)
    
    print(f"✅ Created {len(large_dataset)} test tokens")
    
    # Test performance
    import time
    start_time = time.time()
    
    results = engine.filter_tokens(large_dataset, require_all=True)
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    valid_count = len([r for r in results if r.status.value == "valid"])
    
    print(f"\n📈 Performance Results:")
    print(f"   Total tokens processed: {len(large_dataset)}")
    print(f"   Valid tokens found: {valid_count}")
    print(f"   Processing time: {processing_time:.4f} seconds")
    print(f"   Tokens per second: {len(large_dataset) / processing_time:.1f}")
    print(f"   Average time per token: {processing_time / len(large_dataset) * 1000:.2f} ms")

async def main():
    """Main demonstration function"""
    print("🚀 Token Filtering System Demonstration")
    print("=" * 60)
    
    # Run real-world filtering demo
    await demo_real_world_filtering()
    
    # Run custom filter demo
    demo_custom_filters()
    
    # Run performance demo
    demo_performance_optimization()
    
    print(f"\n" + "=" * 60)
    print("🎉 Demonstration completed!")
    print("\n💡 Key Features Demonstrated:")
    print("   ✅ Real-time token filtering from DexScreener API")
    print("   ✅ Composable filter system with multiple criteria")
    print("   ✅ Custom filter creation and registration")
    print("   ✅ Performance optimization with caching")
    print("   ✅ Comprehensive error handling and edge cases")
    print("   ✅ Detailed statistics and reporting")

if __name__ == "__main__":
    asyncio.run(main())

