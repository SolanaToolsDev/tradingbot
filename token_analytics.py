import requests
import json
import time
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import pandas as pd
from loguru import logger
import schedule
import os
from typing import Dict, List, Set, Any

class TokenAnalyticsBot:
    def __init__(self, log_dir: str = "logs"):
        self.api_url = "https://api.dexscreener.com/token-profiles/latest/v1"
        self.log_dir = log_dir
        self.unique_tokens_by_chain = defaultdict(set)
        self.token_counts_by_period = defaultdict(Counter)
        self.session = requests.Session()
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure logger
        logger.add(
            f"{log_dir}/token_analytics.log",
            rotation="1 day",
            retention="30 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
        
        logger.info("Token Analytics Bot initialized")
    
    def fetch_token_data(self) -> Dict[str, Any]:
        """Fetch token data from DexScreener API"""
        try:
            logger.info("Fetching token data from DexScreener API...")
            response = self.session.get(self.api_url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            # API returns a list directly, not wrapped in a "tokens" key
            if isinstance(data, list):
                logger.info(f"Successfully fetched {len(data)} tokens")
                return {"tokens": data}
            else:
                logger.warning(f"Unexpected API response format: {type(data)}")
                return {"tokens": []}
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from API: {e}")
            return {"tokens": []}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            return {"tokens": []}
    
    def filter_by_chain_id(self, tokens: List[Dict], chain_id: str = None) -> List[Dict]:
        """Filter tokens by chain ID"""
        if not chain_id:
            return tokens
        
        filtered_tokens = [
            token for token in tokens 
            if token.get('chainId') == chain_id
        ]
        
        logger.info(f"Filtered {len(filtered_tokens)} tokens for chain ID: {chain_id}")
        return filtered_tokens
    
    def save_to_logs(self, data: Dict[str, Any], timestamp: datetime) -> None:
        """Save data to timestamped log files"""
        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        
        # Save raw data
        raw_log_file = f"{self.log_dir}/raw_data_{timestamp_str}.json"
        with open(raw_log_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        # Save processed data as CSV
        if data.get('tokens'):
            df = pd.DataFrame(data['tokens'])
            csv_log_file = f"{self.log_dir}/processed_data_{timestamp_str}.csv"
            df.to_csv(csv_log_file, index=False)
            
            logger.info(f"Saved {len(data['tokens'])} tokens to {csv_log_file}")
    
    def track_unique_tokens(self, tokens: List[Dict], timestamp: datetime) -> None:
        """Track unique tokens by chain and time period"""
        current_hour = timestamp.replace(minute=0, second=0, microsecond=0)
        current_day = timestamp.replace(hour=0, minute=0, second=0, microsecond=0)
        
        for token in tokens:
            chain_id = token.get('chainId', 'unknown')
            token_address = token.get('address', 'unknown')
            
            # Track unique tokens by chain
            self.unique_tokens_by_chain[chain_id].add(token_address)
            
            # Track token counts by time period
            self.token_counts_by_period['hourly'][current_hour] += 1
            self.token_counts_by_period['daily'][current_day] += 1
        
        # Log current statistics
        total_unique = sum(len(tokens) for tokens in self.unique_tokens_by_chain.values())
        logger.info(f"Total unique tokens tracked: {total_unique}")
        
        for chain_id, unique_tokens in self.unique_tokens_by_chain.items():
            logger.info(f"Chain {chain_id}: {len(unique_tokens)} unique tokens")
    
    def generate_analytics_report(self) -> Dict[str, Any]:
        """Generate analytics report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_unique_tokens': sum(len(tokens) for tokens in self.unique_tokens_by_chain.values()),
            'tokens_by_chain': {chain: len(tokens) for chain, tokens in self.unique_tokens_by_chain.items()},
            'hourly_stats': {str(k): v for k, v in self.token_counts_by_period['hourly'].items()},
            'daily_stats': {str(k): v for k, v in self.token_counts_by_period['daily'].items()}
        }
        
        return report
    
    def save_analytics_report(self, report: Dict[str, Any]) -> None:
        """Save analytics report to file"""
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"{self.log_dir}/analytics_report_{timestamp_str}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Analytics report saved to {report_file}")
    
    def run_analytics_cycle(self, chain_id: str = None) -> None:
        """Run one complete analytics cycle"""
        timestamp = datetime.now()
        logger.info(f"Starting analytics cycle at {timestamp}")
        
        # Fetch data
        data = self.fetch_token_data()
        
        if not data.get('tokens'):
            logger.warning("No token data received, skipping cycle")
            return
        
        # Filter by chain ID
        filtered_tokens = self.filter_by_chain_id(data['tokens'], chain_id)
        
        # Save to logs
        self.save_to_logs(data, timestamp)
        
        # Track unique tokens
        self.track_unique_tokens(filtered_tokens, timestamp)
        
        # Generate and save analytics report
        report = self.generate_analytics_report()
        self.save_analytics_report(report)
        
        logger.info(f"Analytics cycle completed. Processed {len(filtered_tokens)} tokens")
    
    def start_scheduled_monitoring(self, interval_minutes: int = 5, chain_id: str = None) -> None:
        """Start scheduled monitoring"""
        logger.info(f"Starting scheduled monitoring every {interval_minutes} minutes")
        
        # Run initial cycle
        self.run_analytics_cycle(chain_id)
        
        # Schedule recurring runs
        schedule.every(interval_minutes).minutes.do(self.run_analytics_cycle, chain_id)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in scheduled monitoring: {e}")

def main():
    """Main function to run the token analytics bot"""
    print("🚀 Starting Token Analytics Bot...")
    print("=" * 50)
    
    # Initialize bot
    bot = TokenAnalyticsBot()
    
    # Configuration
    CHAIN_ID = None  # Set to specific chain ID (e.g., "ethereum", "bsc") or None for all chains
    INTERVAL_MINUTES = 5  # How often to fetch data
    
    print(f"📊 Monitoring all chains" if CHAIN_ID is None else f"📊 Monitoring chain: {CHAIN_ID}")
    print(f"⏰ Fetch interval: {INTERVAL_MINUTES} minutes")
    print(f"📁 Logs will be saved to: {bot.log_dir}")
    print("=" * 50)
    
    try:
        # Start scheduled monitoring
        bot.start_scheduled_monitoring(INTERVAL_MINUTES, CHAIN_ID)
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.error(f"Bot crashed: {e}")

if __name__ == "__main__":
    main()
