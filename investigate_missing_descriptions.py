#!/usr/bin/env python3
"""
Investigate Missing Descriptions
Analyze why some tokens don't have descriptions in the DexScreener API
"""

import asyncio
import json
from solana_token_analytics import SolanaTokenAnalyticsBot

async def investigate_missing_descriptions():
    """Investigate why some tokens don't have descriptions"""
    print("🔍 Investigating Missing Token Descriptions")
    print("=" * 60)
    
    # Initialize the Solana bot
    bot = SolanaTokenAnalyticsBot()
    
    # Fetch real token data
    print("📡 Fetching raw token data from DexScreener API...")
    data = bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    solana_tokens = bot.extract_solana_tokens(tokens)
    
    print(f"✅ Found {len(solana_tokens)} Solana tokens")
    print()
    
    # Analyze descriptions
    tokens_with_desc = []
    tokens_without_desc = []
    
    for token in solana_tokens:
        description = token.get('description', '')
        name = token.get('name', '')
        symbol = token.get('symbol', '')
        address = token.get('tokenAddress', '')
        
        if description and description.strip():
            tokens_with_desc.append(token)
        else:
            tokens_without_desc.append(token)
    
    print(f"📊 DESCRIPTION ANALYSIS:")
    print(f"   Tokens WITH descriptions: {len(tokens_with_desc)} ({len(tokens_with_desc)/len(solana_tokens)*100:.1f}%)")
    print(f"   Tokens WITHOUT descriptions: {len(tokens_without_desc)} ({len(tokens_without_desc)/len(solana_tokens)*100:.1f}%)")
    print()
    
    # Show tokens without descriptions
    print("❌ TOKENS WITHOUT DESCRIPTIONS:")
    print("-" * 60)
    
    for i, token in enumerate(tokens_without_desc, 1):
        address = token.get('tokenAddress', 'N/A')
        name = token.get('name', 'N/A')
        symbol = token.get('symbol', 'N/A')
        url = token.get('url', 'N/A')
        
        print(f"{i:2d}. Address: {address}")
        print(f"    Name: {name}")
        print(f"    Symbol: {symbol}")
        print(f"    URL: {url}")
        
        # Show all available fields for this token
        print(f"    Available fields: {list(token.keys())}")
        print()
    
    # Show sample tokens with descriptions
    print("✅ SAMPLE TOKENS WITH DESCRIPTIONS:")
    print("-" * 60)
    
    for i, token in enumerate(tokens_with_desc[:5], 1):  # Show first 5
        address = token.get('tokenAddress', 'N/A')
        name = token.get('name', 'N/A')
        symbol = token.get('symbol', 'N/A')
        description = token.get('description', 'N/A')
        
        print(f"{i:2d}. Address: {address}")
        print(f"    Name: {name}")
        print(f"    Symbol: {symbol}")
        print(f"    Description: {description[:100]}{'...' if len(description) > 100 else ''}")
        print()
    
    # Analyze the raw API response structure
    print("🔧 RAW API DATA ANALYSIS:")
    print("-" * 60)
    
    # Show the structure of the first token
    if tokens:
        first_token = tokens[0]
        print(f"📋 Sample token structure:")
        print(f"   Total fields: {len(first_token)}")
        print(f"   Field names: {list(first_token.keys())}")
        print()
        
        # Check for alternative description fields
        description_fields = ['description', 'desc', 'about', 'summary', 'info', 'details']
        print(f"🔍 Checking for description-related fields:")
        
        for field in description_fields:
            if field in first_token:
                value = first_token[field]
                print(f"   ✅ '{field}': {str(value)[:50]}{'...' if len(str(value)) > 50 else ''}")
            else:
                print(f"   ❌ '{field}': Not found")
    
    # Check if there are other text fields that might contain descriptions
    print(f"\n🔍 Looking for other text fields that might contain descriptions:")
    
    text_fields = []
    for token in tokens[:3]:  # Check first 3 tokens
        for key, value in token.items():
            if isinstance(value, str) and len(value) > 20:  # Potential description field
                if key not in text_fields:
                    text_fields.append(key)
    
    print(f"   Potential text fields: {text_fields}")
    
    # Analyze why descriptions might be missing
    print(f"\n🤔 POSSIBLE REASONS FOR MISSING DESCRIPTIONS:")
    print("-" * 60)
    print("1. 🆕 New tokens that haven't been fully indexed yet")
    print("2. 📝 Token creators haven't provided descriptions")
    print("3. 🔄 API data is still being updated")
    print("4. 🏷️  Tokens are using different field names for descriptions")
    print("5. 🚫 Some tokens intentionally have no descriptions")
    print("6. 📊 DexScreener API limitations for certain tokens")
    
    # Check if tokens without descriptions are newer
    print(f"\n📅 ANALYZING TOKEN AGE (if available):")
    
    # Look for timestamp or creation date fields
    timestamp_fields = ['createdAt', 'timestamp', 'date', 'created', 'launched']
    for field in timestamp_fields:
        if any(field in token for token in tokens[:3]):
            print(f"   ✅ Found timestamp field: '{field}'")
        else:
            print(f"   ❌ No timestamp field: '{field}'")
    
    # Export detailed analysis
    analysis_data = {
        'total_solana_tokens': len(solana_tokens),
        'tokens_with_descriptions': len(tokens_with_desc),
        'tokens_without_descriptions': len(tokens_without_desc),
        'description_percentage': len(tokens_with_desc) / len(solana_tokens) * 100,
        'tokens_without_desc': [
            {
                'address': token.get('tokenAddress'),
                'name': token.get('name'),
                'symbol': token.get('symbol'),
                'url': token.get('url'),
                'available_fields': list(token.keys())
            }
            for token in tokens_without_desc
        ],
        'sample_tokens_with_desc': [
            {
                'address': token.get('tokenAddress'),
                'name': token.get('name'),
                'symbol': token.get('symbol'),
                'description': token.get('description')
            }
            for token in tokens_with_desc[:5]
        ]
    }
    
    # Save analysis
    import os
    os.makedirs('analysis_logs', exist_ok=True)
    
    with open('analysis_logs/missing_descriptions_analysis.json', 'w') as f:
        json.dump(analysis_data, f, indent=2, default=str)
    
    print(f"\n💾 Analysis saved to: analysis_logs/missing_descriptions_analysis.json")

async def main():
    """Main function"""
    await investigate_missing_descriptions()

if __name__ == "__main__":
    asyncio.run(main())

