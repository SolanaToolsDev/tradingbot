#!/usr/bin/env python3
"""
Solana Token Filtering Demonstration
Shows the Solana-specific filtering system with real token data
"""

import asyncio
import json
from datetime import datetime
from solana_token_filters import SolanaTokenFilterEngine, SolanaTokenEnrichmentService
from solana_token_analytics import SolanaTokenAnalyticsBot

async def demo_solana_real_world_filtering():
    """Demonstrate Solana filtering with real token data"""
    print("🌐 Solana Token Filtering Demonstration")
    print("=" * 60)
    
    # Initialize the Solana bot
    bot = SolanaTokenAnalyticsBot(log_dir="solana_demo_logs")
    
    # Fetch real token data
    print("📡 Fetching real token data from DexScreener API...")
    data = bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    print(f"✅ Fetched {len(tokens)} total tokens")
    
    # Extract Solana tokens
    solana_tokens = bot.extract_solana_tokens(tokens)
    print(f"🔍 Found {len(solana_tokens)} Solana tokens")
    
    # Show sample of Solana tokens
    print(f"\n📊 Sample of Solana tokens:")
    for i, token in enumerate(solana_tokens[:5]):
        print(f"   {i+1}. {token.get('tokenAddress', 'N/A')[:20]}...")
        print(f"      Description: {token.get('description', 'N/A')[:50]}...")
        print(f"      Market Cap: {token.get('marketCap', 'N/A')}")
        print(f"      Boosted: {token.get('boosted', 'N/A')}")
    
    # Enrich Solana tokens
    print(f"\n🔧 Enriching Solana tokens with additional data...")
    enriched_solana_tokens = await bot.enrich_solana_tokens(solana_tokens)
    
    # Apply different Solana filter combinations
    print(f"\n🔍 Applying Solana Filters...")
    
    # 1. All Solana filters (strict mode)
    print(f"\n📊 1. All Solana Filters (Strict Mode - Must pass ALL filters)")
    strict_results = bot.apply_solana_filters(enriched_solana_tokens, require_all=True)
    strict_count = len(strict_results['filtered_tokens'])
    print(f"   Result: {strict_count}/{len(solana_tokens)} Solana tokens passed ({strict_count/len(solana_tokens)*100:.1f}%)")
    
    # 2. All Solana filters (lenient mode)
    print(f"\n📊 2. All Solana Filters (Lenient Mode - Must pass ANY filter)")
    lenient_results = bot.apply_solana_filters(enriched_solana_tokens, require_all=False)
    lenient_count = len(lenient_results['filtered_tokens'])
    print(f"   Result: {lenient_count}/{len(solana_tokens)} Solana tokens passed ({lenient_count/len(solana_tokens)*100:.1f}%)")
    
    # 3. Market cap only
    print(f"\n📊 3. Solana Market Cap Filter Only (>$50k)")
    market_cap_results = bot.apply_solana_filters(enriched_solana_tokens, filter_names=['solana_market_cap'], require_all=True)
    market_cap_count = len(market_cap_results['filtered_tokens'])
    print(f"   Result: {market_cap_count}/{len(solana_tokens)} Solana tokens passed ({market_cap_count/len(solana_tokens)*100:.1f}%)")
    
    # 4. Pump.fun + Market cap
    print(f"\n📊 4. Solana Pump.fun + Market Cap Filters")
    pump_market_results = bot.apply_solana_filters(enriched_solana_tokens, filter_names=['solana_pump_fun_coin', 'solana_market_cap'], require_all=True)
    pump_market_count = len(pump_market_results['filtered_tokens'])
    print(f"   Result: {pump_market_count}/{len(solana_tokens)} Solana tokens passed ({pump_market_count/len(solana_tokens)*100:.1f}%)")
    
    # Show detailed Solana filter statistics
    print(f"\n📈 Detailed Solana Filter Statistics:")
    stats = strict_results['filter_stats']
    for filter_name, performance in stats['filter_performance'].items():
        pass_rate = performance['pass_rate'] * 100
        print(f"   {filter_name}: {performance['passed']}/{performance['passed'] + performance['failed']} ({pass_rate:.1f}%)")
    
    # Show Solana-specific metrics
    if 'solana_specific' in stats:
        solana_metrics = stats['solana_specific']
        print(f"\n🔍 Solana-Specific Metrics:")
        print(f"   Pump.fun tokens: {solana_metrics.get('pump_fun_tokens_count', 0)}")
        print(f"   Boosted tokens: {solana_metrics.get('boosted_tokens_count', 0)}")
        print(f"   High market cap tokens: {solana_metrics.get('high_market_cap_tokens_count', 0)}")
    
    # Show filtered Solana tokens details
    if strict_results['filtered_tokens']:
        print(f"\n🎯 Solana tokens that passed ALL filters:")
        for i, token in enumerate(strict_results['filtered_tokens'][:5]):  # Show first 5
            print(f"   {i+1}. {token.get('tokenAddress', 'N/A')[:20]}...")
            print(f"      Chain: {token.get('chainId', 'N/A')}")
            print(f"      Market Cap: {token.get('marketCap', 'N/A')}")
            print(f"      Boosted: {token.get('boosted', 'N/A')}")
            print(f"      Has Liquidity: {token.get('hasLiquidity', 'N/A')}")
            print(f"      Description: {token.get('description', 'N/A')[:50]}...")
    
    # Show Solana tokens that failed specific filters
    print(f"\n❌ Solana Filter Failures:")
    failure_counts = {}
    for result in strict_results['filter_results']:
        for failed_filter in result.failed_filters:
            failure_counts[failed_filter] = failure_counts.get(failed_filter, 0) + 1
    
    for filter_name, count in sorted(failure_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(solana_tokens) * 100
        print(f"   {filter_name}: {count} Solana tokens failed ({percentage:.1f}%)")

def demo_solana_custom_filters():
    """Demonstrate creating and using custom Solana filters"""
    print(f"\n🔧 Custom Solana Filter Demonstration")
    print("=" * 60)
    
    from solana_token_filters import SolanaTokenFilter
    
    # Create a custom Solana filter
    class SolanaHighLiquidityFilter(SolanaTokenFilter):
        """Custom filter for Solana tokens with high liquidity"""
        
        def __init__(self, min_liquidity: float = 100000):
            super().__init__("solana_high_liquidity", f"Solana token liquidity > ${min_liquidity:,}")
            self.min_liquidity = min_liquidity
        
        def filter(self, token: dict) -> bool:
            if not self.is_solana_token(token):
                return False
            
            liquidity = token.get('liquidityUSD', 0)
            if isinstance(liquidity, str):
                try:
                    liquidity = float(liquidity.replace('$', '').replace(',', ''))
                except (ValueError, AttributeError):
                    liquidity = 0
            return liquidity > self.min_liquidity
    
    # Create Solana filter engine and add custom filter
    engine = SolanaTokenFilterEngine()
    custom_filter = SolanaHighLiquidityFilter(min_liquidity=50000)
    engine.register_filter(custom_filter)
    
    print(f"✅ Created custom Solana filter: {custom_filter.name}")
    print(f"   Description: {custom_filter.description}")
    
    # Test with sample Solana data
    test_solana_tokens = [
        {
            "chainId": "solana",
            "liquidityUSD": 75000,
            "tokenAddress": "HighLiquiditySolanaToken"
        },
        {
            "chainId": "solana",
            "liquidityUSD": 25000,
            "tokenAddress": "LowLiquiditySolanaToken"
        },
        {
            "chainId": "ethereum",  # Should be filtered out
            "liquidityUSD": 100000,
            "tokenAddress": "WrongChainToken"
        }
    ]
    
    results = engine.filter_solana_tokens(test_solana_tokens, filter_names=['solana_high_liquidity'])
    
    print(f"\n📊 Custom Solana Filter Results:")
    for result in results:
        token_name = result.token.get('tokenAddress', 'Unknown')
        liquidity = result.token.get('liquidityUSD', 0)
        status = "✅ PASS" if result.status.value == "valid" else "❌ FAIL"
        print(f"   {token_name}: ${liquidity:,} - {status}")

def demo_solana_performance():
    """Demonstrate Solana-specific performance optimization"""
    print(f"\n⚡ Solana Performance Optimization Demonstration")
    print("=" * 60)
    
    engine = SolanaTokenFilterEngine()
    
    # Create a large Solana dataset for performance testing
    print("📊 Creating large Solana dataset for performance testing...")
    large_solana_dataset = []
    for i in range(1000):
        token = {
            "url": f"https://dexscreener.com/solana/token{i}",
            "chainId": "solana",
            "tokenAddress": f"SolanaToken{i}123456789012345678901234567890123456789",
            "description": f"Solana token {i} on pump.fun with great liquidity" if i % 3 == 0 else f"Regular Solana token {i}",
            "marketCap": 50000 + (i * 1000),
            "boosted": i % 4 == 0,
            "hasLiquidity": i % 5 != 0,
            "liquidityUSD": 10000 + (i * 500),
            "hasAds": i % 6 == 0,
            "links": [{"type": "twitter", "url": f"https://x.com/solana{i}"}] if i % 2 == 0 else []
        }
        large_solana_dataset.append(token)
    
    print(f"✅ Created {len(large_solana_dataset)} test Solana tokens")
    
    # Test performance
    import time
    start_time = time.time()
    
    results = engine.filter_solana_tokens(large_solana_dataset, require_all=True)
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    valid_count = len([r for r in results if r.status.value == "valid"])
    
    print(f"\n📈 Solana Performance Results:")
    print(f"   Total Solana tokens processed: {len(large_solana_dataset)}")
    print(f"   Valid Solana tokens found: {valid_count}")
    print(f"   Processing time: {processing_time:.4f} seconds")
    print(f"   Solana tokens per second: {len(large_solana_dataset) / processing_time:.1f}")
    print(f"   Average time per Solana token: {processing_time / len(large_solana_dataset) * 1000:.2f} ms")

async def main():
    """Main Solana demonstration function"""
    print("🚀 Solana Token Filtering System Demonstration")
    print("=" * 60)
    
    # Run real-world Solana filtering demo
    await demo_solana_real_world_filtering()
    
    # Run custom Solana filter demo
    demo_solana_custom_filters()
    
    # Run Solana performance demo
    demo_solana_performance()
    
    print(f"\n" + "=" * 60)
    print("🎉 Solana Demonstration completed!")
    print("\n💡 Solana-Specific Features Demonstrated:")
    print("   ✅ Solana-only token filtering")
    print("   ✅ Enhanced Pump.fun and Pumpswap integration")
    print("   ✅ SPL token verification")
    print("   ✅ Solana-specific market cap analysis")
    print("   ✅ Solana boost status tracking")
    print("   ✅ High-performance Solana token processing")

if __name__ == "__main__":
    asyncio.run(main())

