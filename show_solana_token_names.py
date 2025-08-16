#!/usr/bin/env python3
"""
Show Solana Token Names
Displays detailed information about Solana tokens that meet the specific criteria
"""

import asyncio
import json
from datetime import datetime
from solana_token_filters import SolanaTokenFilterEngine, SolanaTokenEnrichmentService
from solana_token_analytics import SolanaTokenAnalyticsBot

async def show_solana_token_details():
    """Show detailed information about Solana tokens meeting criteria"""
    print("🔍 Solana Token Details - Tokens Meeting Your Criteria")
    print("=" * 80)
    
    # Initialize the Solana bot
    bot = SolanaTokenAnalyticsBot(log_dir="solana_detailed_logs")
    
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
    
    # Enrich Solana tokens
    print(f"\n🔧 Enriching Solana tokens with additional data...")
    enriched_solana_tokens = await bot.enrich_solana_tokens(solana_tokens)
    
    # Apply strict Solana filters (ALL criteria must be met)
    print(f"\n🎯 Applying STRICT Solana Filters (ALL criteria must be met)...")
    strict_results = bot.apply_solana_filters(enriched_solana_tokens, require_all=True)
    
    filtered_tokens = strict_results['filtered_tokens']
    print(f"\n📊 RESULTS: {len(filtered_tokens)} Solana tokens meet ALL your criteria")
    print("=" * 80)
    
    if not filtered_tokens:
        print("❌ No Solana tokens meet all the specified criteria")
        return
    
    # Display detailed information for each token
    for i, token in enumerate(filtered_tokens, 1):
        print(f"\n🎯 TOKEN #{i}")
        print("-" * 40)
        
        # Basic token information
        token_address = token.get('tokenAddress', 'N/A')
        name = token.get('name', 'N/A')
        symbol = token.get('symbol', 'N/A')
        description = token.get('description', 'N/A')
        
        print(f"📍 Address: {token_address}")
        print(f"🏷️  Name: {name}")
        print(f"💎 Symbol: {symbol}")
        print(f"📝 Description: {description[:100]}{'...' if len(description) > 100 else ''}")
        
        # Market information
        market_cap = token.get('marketCap', 'N/A')
        price = token.get('price', 'N/A')
        volume_24h = token.get('volume24h', 'N/A')
        liquidity_usd = token.get('liquidityUSD', 'N/A')
        
        print(f"💰 Market Cap: {market_cap}")
        print(f"💵 Price: {price}")
        print(f"📈 24h Volume: {volume_24h}")
        print(f"💧 Liquidity USD: {liquidity_usd}")
        
        # Criteria verification
        print(f"✅ DexScreener Indexed: {bool(token.get('url') and token.get('chainId') and token.get('tokenAddress'))}")
        print(f"✅ Boosted Status: {token.get('boosted', False)}")
        print(f"✅ Active Ads: {bool(token.get('hasAds') or token.get('advertising') or token.get('campaign_active') or token.get('links'))}")
        print(f"✅ Pump.fun Coin: {any(indicator in (token.get('description', '') + token.get('url', '')).lower() for indicator in ['pump.fun', 'pumpswap'])}")
        print(f"✅ Market Cap > $50k: {market_cap > 50000 if isinstance(market_cap, (int, float)) else 'N/A'}")
        
        # Links and social media
        links = token.get('links', [])
        if links:
            print(f"🔗 Links:")
            for link in links:
                link_type = link.get('type', 'unknown')
                link_url = link.get('url', 'N/A')
                print(f"   - {link_type}: {link_url}")
        
        # Additional metadata
        if token.get('tags'):
            print(f"🏷️  Tags: {', '.join(token.get('tags', []))}")
        
        if token.get('categories'):
            print(f"📂 Categories: {', '.join(token.get('categories', []))}")
    
    # Summary statistics
    print(f"\n" + "=" * 80)
    print(f"📊 SUMMARY STATISTICS")
    print("=" * 80)
    
    # Market cap distribution
    market_caps = [token.get('marketCap', 0) for token in filtered_tokens if isinstance(token.get('marketCap'), (int, float))]
    if market_caps:
        avg_market_cap = sum(market_caps) / len(market_caps)
        min_market_cap = min(market_caps)
        max_market_cap = max(market_caps)
        
        print(f"💰 Market Cap Analysis:")
        print(f"   Average: ${avg_market_cap:,.2f}")
        print(f"   Minimum: ${min_market_cap:,.2f}")
        print(f"   Maximum: ${max_market_cap:,.2f}")
    
    # Boost status analysis
    boosted_count = sum(1 for token in filtered_tokens if token.get('boosted', False))
    print(f"🚀 Boost Status: {boosted_count}/{len(filtered_tokens)} tokens are boosted ({boosted_count/len(filtered_tokens)*100:.1f}%)")
    
    # Pump.fun analysis
    pump_fun_count = sum(1 for token in filtered_tokens 
                        if any(indicator in (token.get('description', '') + token.get('url', '')).lower() 
                              for indicator in ['pump.fun', 'pumpswap']))
    print(f"🎮 Pump.fun Integration: {pump_fun_count}/{len(filtered_tokens)} tokens are Pump.fun related ({pump_fun_count/len(filtered_tokens)*100:.1f}%)")
    
    # Social media presence
    social_media_count = sum(1 for token in filtered_tokens if token.get('links'))
    print(f"📱 Social Media: {social_media_count}/{len(filtered_tokens)} tokens have social links ({social_media_count/len(filtered_tokens)*100:.1f}%)")
    
    # Token names list
    print(f"\n📋 TOKEN NAMES THAT MEET YOUR CRITERIA:")
    print("-" * 40)
    for i, token in enumerate(filtered_tokens, 1):
        name = token.get('name', 'Unknown')
        symbol = token.get('symbol', 'N/A')
        address = token.get('tokenAddress', 'N/A')[:20] + '...'
        print(f"{i:2d}. {name} ({symbol}) - {address}")
    
    # Export to file
    export_data = {
        'timestamp': datetime.now().isoformat(),
        'total_tokens_fetched': len(tokens),
        'solana_tokens_found': len(solana_tokens),
        'tokens_meeting_criteria': len(filtered_tokens),
        'criteria': [
            'Solana DexScreener indexed',
            'Solana boosted status (paid visibility)',
            'Solana active advertisements',
            'Solana Pump.fun coin with Pumpswap liquidity',
            'Solana market cap > $50,000'
        ],
        'tokens': [
            {
                'name': token.get('name', 'N/A'),
                'symbol': token.get('symbol', 'N/A'),
                'address': token.get('tokenAddress', 'N/A'),
                'description': token.get('description', 'N/A'),
                'market_cap': token.get('marketCap', 'N/A'),
                'price': token.get('price', 'N/A'),
                'boosted': token.get('boosted', False),
                'has_ads': bool(token.get('hasAds') or token.get('advertising') or token.get('campaign_active')),
                'is_pump_fun': any(indicator in (token.get('description', '') + token.get('url', '')).lower() 
                                 for indicator in ['pump.fun', 'pumpswap']),
                'links': token.get('links', [])
            }
            for token in filtered_tokens
        ]
    }
    
    # Save detailed results
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_file = f"solana_detailed_logs/solana_tokens_meeting_criteria_{timestamp_str}.json"
    
    with open(export_file, 'w') as f:
        json.dump(export_data, f, indent=2, default=str)
    
    print(f"\n💾 Detailed results saved to: {export_file}")
    
    # Show tokens that failed specific filters
    print(f"\n❌ TOKENS THAT FAILED SPECIFIC FILTERS:")
    print("-" * 40)
    
    failure_counts = {}
    for result in strict_results['filter_results']:
        if result.status.value != "valid":
            for failed_filter in result.failed_filters:
                failure_counts[failed_filter] = failure_counts.get(failed_filter, 0) + 1
    
    for filter_name, count in sorted(failure_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(solana_tokens) * 100
        print(f"   {filter_name}: {count} Solana tokens failed ({percentage:.1f}%)")
    
    # Show sample of failed tokens
    failed_tokens = [result.token for result in strict_results['filter_results'] if result.status.value != "valid"]
    if failed_tokens:
        print(f"\n📋 Sample of Failed Tokens:")
        for i, token in enumerate(failed_tokens[:3], 1):  # Show first 3
            name = token.get('name', 'Unknown')
            symbol = token.get('symbol', 'N/A')
            address = token.get('tokenAddress', 'N/A')[:20] + '...'
            print(f"   {i}. {name} ({symbol}) - {address}")

async def main():
    """Main function"""
    print("🔍 Solana Token Names and Details")
    print("=" * 80)
    print("Showing tokens that meet ALL criteria:")
    print("✅ Solana DexScreener indexed")
    print("✅ Solana boosted status (paid visibility)")
    print("✅ Solana active advertisements")
    print("✅ Solana Pump.fun coin with Pumpswap liquidity")
    print("✅ Solana market cap > $50,000")
    print("=" * 80)
    
    await show_solana_token_details()

if __name__ == "__main__":
    asyncio.run(main())

