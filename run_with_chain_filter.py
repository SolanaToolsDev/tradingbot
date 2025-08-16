#!/usr/bin/env python3
"""
Script to run the Token Analytics Bot with specific chain filtering
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from token_analytics import TokenAnalyticsBot

def main():
    """Run the bot with chain filtering"""
    
    print("🚀 Starting Token Analytics Bot with Chain Filtering...")
    print("=" * 60)
    
    # Available chains
    chains = {
        "1": ("ethereum", "Ethereum"),
        "2": ("bsc", "Binance Smart Chain"),
        "3": ("polygon", "Polygon"),
        "4": ("arbitrum", "Arbitrum"),
        "5": ("optimism", "Optimism"),
        "6": ("avalanche", "Avalanche"),
        "7": ("fantom", "Fantom"),
        "8": ("cronos", "Cronos"),
        "9": ("solana", "Solana"),
        "0": (None, "All Chains")
    }
    
    print("Available chains:")
    for key, (chain_id, name) in chains.items():
        print(f"  {key}: {name}")
    
    print("\nEnter your choice (0-9): ", end="")
    
    try:
        choice = input().strip()
        if choice not in chains:
            print("❌ Invalid choice. Using all chains.")
            chain_id = None
            chain_name = "All Chains"
        else:
            chain_id, chain_name = chains[choice]
        
        print(f"\n📊 Selected: {chain_name}")
        print(f"⏰ Fetch interval: 5 minutes")
        print(f"📁 Logs will be saved to: logs/")
        print("=" * 60)
        
        # Initialize and run bot
        bot = TokenAnalyticsBot()
        
        try:
            bot.start_scheduled_monitoring(5, chain_id)
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
        except Exception as e:
            print(f"❌ Error: {e}")
            
    except KeyboardInterrupt:
        print("\n🛑 Cancelled by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()

