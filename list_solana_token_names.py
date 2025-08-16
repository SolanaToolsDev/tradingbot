#!/usr/bin/env python3
"""
List Solana Token Names
Simple script to show just the names of tokens meeting criteria
"""

import asyncio
from solana_token_analytics import SolanaTokenAnalyticsBot

async def list_solana_token_names():
    """List just the names of Solana tokens meeting criteria"""
    print("📋 Solana Token Names - Tokens Meeting Your Criteria")
    print("=" * 60)
    
    # Initialize the Solana bot
    bot = SolanaTokenAnalyticsBot()
    
    # Fetch real token data
    data = bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    solana_tokens = bot.extract_solana_tokens(tokens)
    
    # Enrich and filter Solana tokens
    enriched_solana_tokens = await bot.enrich_solana_tokens(solana_tokens)
    strict_results = bot.apply_solana_filters(enriched_solana_tokens, require_all=True)
    
    filtered_tokens = strict_results['filtered_tokens']
    
    print(f"📊 Found {len(filtered_tokens)} Solana tokens meeting ALL criteria:")
    print("✅ Solana DexScreener indexed")
    print("✅ Solana boosted status (paid visibility)")
    print("✅ Solana active advertisements")
    print("✅ Solana Pump.fun coin with Pumpswap liquidity")
    print("✅ Solana market cap > $50,000")
    print()
    
    if not filtered_tokens:
        print("❌ No Solana tokens meet all the specified criteria")
        return
    
    # Display token names and addresses
    print("🎯 TOKEN NAMES AND ADDRESSES:")
    print("-" * 60)
    
    for i, token in enumerate(filtered_tokens, 1):
        name = token.get('name', 'Unknown')
        symbol = token.get('symbol', 'N/A')
        address = token.get('tokenAddress', 'N/A')
        description = token.get('description', 'N/A')
        
        # Clean up description for display
        if description and description != 'N/A':
            clean_desc = description[:50] + '...' if len(description) > 50 else description
        else:
            clean_desc = 'No description'
        
        print(f"{i:2d}. {name} ({symbol})")
        print(f"    Address: {address}")
        print(f"    Description: {clean_desc}")
        print()
    
    # Summary
    print("=" * 60)
    print(f"📈 SUMMARY: {len(filtered_tokens)} tokens found")
    print(f"💰 All tokens have market cap > $50,000")
    print(f"🚀 All tokens are boosted (paid visibility)")
    print(f"📱 All tokens have active advertisements")

async def main():
    """Main function"""
    await list_solana_token_names()

if __name__ == "__main__":
    asyncio.run(main())

