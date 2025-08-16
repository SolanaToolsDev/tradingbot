"""
Enhanced Token Analytics Bot with Advanced Filtering
Integrates the token filtering system with the existing analytics functionality
"""

import requests
import json
import time
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import pandas as pd
from loguru import logger
import schedule
import os
from typing import Dict, List, Set, Any, Optional
import asyncio
from token_filters import TokenFilterEngine, TokenEnrichmentService, TokenFilterTests

class EnhancedTokenAnalyticsBot:
    def __init__(self, log_dir: str = "logs"):
        self.api_url = "https://api.dexscreener.com/token-profiles/latest/v1"
        self.log_dir = log_dir
        self.unique_tokens_by_chain = defaultdict(set)
        self.token_counts_by_period = defaultdict(Counter)
        self.session = requests.Session()
        
        # Initialize filtering system
        self.filter_engine = TokenFilterEngine()
        self.enrichment_service = TokenEnrichmentService()
        
        # Filtered token tracking
        self.filtered_tokens_by_chain = defaultdict(set)
        self.filter_stats_history = []
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure logger
        logger.add(
            f"{log_dir}/enhanced_token_analytics.log",
            rotation="1 day",
            retention="30 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
        
        logger.info("Enhanced Token Analytics Bot initialized")
        logger.info(f"Available filters: {', '.join(self.filter_engine.list_filters())}")
    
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
    
    async def enrich_tokens(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enrich token data with additional information"""
        logger.info(f"Enriching {len(tokens)} tokens with additional data...")
        
        enriched_tokens = []
        for token in tokens:
            try:
                enriched_token = await self.enrichment_service.enrich_token_data(token)
                enriched_tokens.append(enriched_token)
            except Exception as e:
                logger.warning(f"Error enriching token {token.get('tokenAddress', 'unknown')}: {e}")
                enriched_tokens.append(token)  # Use original token if enrichment fails
        
        logger.info(f"Successfully enriched {len(enriched_tokens)} tokens")
        return enriched_tokens
    
    def apply_filters(self, tokens: List[Dict[str, Any]], 
                     filter_names: Optional[List[str]] = None,
                     require_all: bool = True) -> Dict[str, Any]:
        """Apply filters to tokens and return results"""
        logger.info(f"Applying filters to {len(tokens)} tokens...")
        
        # Apply filters
        filter_results = self.filter_engine.filter_tokens(tokens, filter_names, require_all)
        
        # Get filtered tokens
        filtered_tokens = [result.token for result in filter_results if result.status.value == "valid"]
        
        # Get filter statistics
        filter_stats = self.filter_engine.get_filter_stats(tokens)
        
        # Track filtered tokens by chain
        for token in filtered_tokens:
            chain_id = token.get('chainId', 'unknown')
            token_address = token.get('tokenAddress', 'unknown')
            self.filtered_tokens_by_chain[chain_id].add(token_address)
        
        # Store filter stats
        filter_stats['timestamp'] = datetime.now().isoformat()
        self.filter_stats_history.append(filter_stats)
        
        logger.info(f"Filtering complete: {len(filtered_tokens)}/{len(tokens)} tokens passed filters")
        logger.info(f"Filter stats: {filter_stats}")
        
        return {
            'filtered_tokens': filtered_tokens,
            'filter_results': filter_results,
            'filter_stats': filter_stats
        }
    
    def save_filtered_data(self, filtered_data: Dict[str, Any], timestamp: datetime) -> None:
        """Save filtered data to logs"""
        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        
        # Save filtered tokens
        if filtered_data['filtered_tokens']:
            filtered_file = f"{self.log_dir}/filtered_tokens_{timestamp_str}.json"
            with open(filtered_file, 'w') as f:
                json.dump(filtered_data['filtered_tokens'], f, indent=2, default=str)
            
            # Save as CSV
            df = pd.DataFrame(filtered_data['filtered_tokens'])
            csv_file = f"{self.log_dir}/filtered_tokens_{timestamp_str}.csv"
            df.to_csv(csv_file, index=False)
            
            logger.info(f"Saved {len(filtered_data['filtered_tokens'])} filtered tokens to {csv_file}")
        
        # Save filter statistics
        stats_file = f"{self.log_dir}/filter_stats_{timestamp_str}.json"
        with open(stats_file, 'w') as f:
            json.dump(filtered_data['filter_stats'], f, indent=2, default=str)
        
        # Save detailed filter results
        results_file = f"{self.log_dir}/filter_results_{timestamp_str}.json"
        results_data = []
        for result in filtered_data['filter_results']:
            results_data.append({
                'token_address': result.token.get('tokenAddress'),
                'chain_id': result.token.get('chainId'),
                'status': result.status.value,
                'passed_filters': result.passed_filters,
                'failed_filters': result.failed_filters,
                'processing_time': result.processing_time
            })
        
        with open(results_file, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)
    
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
    
    def track_unique_tokens(self, tokens: List[Dict[str, Any]], timestamp: datetime) -> None:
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
    
    def generate_enhanced_analytics_report(self) -> Dict[str, Any]:
        """Generate enhanced analytics report with filtering data"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_unique_tokens': sum(len(tokens) for tokens in self.unique_tokens_by_chain.values()),
            'tokens_by_chain': {chain: len(tokens) for chain, tokens in self.unique_tokens_by_chain.items()},
            'filtered_tokens_by_chain': {chain: len(tokens) for chain, tokens in self.filtered_tokens_by_chain.items()},
            'hourly_stats': {str(k): v for k, v in self.token_counts_by_period['hourly'].items()},
            'daily_stats': {str(k): v for k, v in self.token_counts_by_period['daily'].items()},
            'filter_performance': {},
            'available_filters': self.filter_engine.list_filters()
        }
        
        # Add recent filter statistics
        if self.filter_stats_history:
            latest_stats = self.filter_stats_history[-1]
            report['latest_filter_stats'] = latest_stats
        
        return report
    
    def save_analytics_report(self, report: Dict[str, Any]) -> None:
        """Save analytics report to file"""
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"{self.log_dir}/enhanced_analytics_report_{timestamp_str}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Enhanced analytics report saved to {report_file}")
    
    async def run_enhanced_analytics_cycle(self, 
                                         filter_names: Optional[List[str]] = None,
                                         require_all: bool = True) -> None:
        """Run one complete enhanced analytics cycle with filtering"""
        timestamp = datetime.now()
        logger.info(f"Starting enhanced analytics cycle at {timestamp}")
        
        # Fetch data
        data = self.fetch_token_data()
        
        if not data.get('tokens'):
            logger.warning("No token data received, skipping cycle")
            return
        
        # Enrich tokens with additional data
        enriched_tokens = await self.enrich_tokens(data['tokens'])
        
        # Apply filters
        filtered_data = self.apply_filters(enriched_tokens, filter_names, require_all)
        
        # Save all data
        self.save_to_logs(data, timestamp)
        self.save_filtered_data(filtered_data, timestamp)
        
        # Track unique tokens (both all and filtered)
        self.track_unique_tokens(data['tokens'], timestamp)
        
        # Generate and save enhanced analytics report
        report = self.generate_enhanced_analytics_report()
        self.save_analytics_report(report)
        
        logger.info(f"Enhanced analytics cycle completed. Processed {len(data['tokens'])} tokens, {len(filtered_data['filtered_tokens'])} passed filters")
    
    def start_enhanced_monitoring(self, 
                                 interval_minutes: int = 5,
                                 filter_names: Optional[List[str]] = None,
                                 require_all: bool = True) -> None:
        """Start enhanced scheduled monitoring"""
        logger.info(f"Starting enhanced scheduled monitoring every {interval_minutes} minutes")
        logger.info(f"Filters: {filter_names or 'all'}, Require all: {require_all}")
        
        # Run initial cycle
        asyncio.run(self.run_enhanced_analytics_cycle(filter_names, require_all))
        
        # Schedule recurring runs
        schedule.every(interval_minutes).minutes.do(
            lambda: asyncio.run(self.run_enhanced_analytics_cycle(filter_names, require_all))
        )
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Enhanced monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in enhanced scheduled monitoring: {e}")

def main():
    """Main function to run the enhanced token analytics bot"""
    print("🚀 Starting Enhanced Token Analytics Bot...")
    print("=" * 60)
    
    # Initialize bot
    bot = EnhancedTokenAnalyticsBot()
    
    # Configuration
    FILTER_NAMES = None  # Use all filters, or specify: ['dex_screener_indexed', 'market_cap', 'pump_fun_coin']
    REQUIRE_ALL = True   # True = token must pass ALL filters, False = token must pass ANY filter
    INTERVAL_MINUTES = 5
    
    print(f"📊 Available filters: {', '.join(bot.filter_engine.list_filters())}")
    print(f"🔍 Using filters: {FILTER_NAMES or 'all'}")
    print(f"✅ Require all filters: {REQUIRE_ALL}")
    print(f"⏰ Fetch interval: {INTERVAL_MINUTES} minutes")
    print(f"📁 Logs will be saved to: {bot.log_dir}")
    print("=" * 60)
    
    try:
        # Start enhanced monitoring
        bot.start_enhanced_monitoring(INTERVAL_MINUTES, FILTER_NAMES, REQUIRE_ALL)
    except KeyboardInterrupt:
        print("\n🛑 Enhanced bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.error(f"Enhanced bot crashed: {e}")

if __name__ == "__main__":
    main()

