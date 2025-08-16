"""
Solana Token Analytics Bot
Specialized analytics bot for Solana tokens with enhanced Pump.fun and Pumpswap integration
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
from solana_token_filters import SolanaTokenFilterEngine, SolanaTokenEnrichmentService

class SolanaTokenAnalyticsBot:
    def __init__(self, log_dir: str = "solana_logs"):
        self.api_url = "https://api.dexscreener.com/token-profiles/latest/v1"
        self.log_dir = log_dir
        self.solana_tokens_by_period = defaultdict(Counter)
        self.session = requests.Session()
        
        # Initialize Solana-specific filtering system
        self.filter_engine = SolanaTokenFilterEngine()
        self.enrichment_service = SolanaTokenEnrichmentService()
        
        # Solana-specific tracking
        self.solana_token_history = []
        self.pump_fun_tokens = set()
        self.boosted_solana_tokens = set()
        self.high_market_cap_solana_tokens = set()
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure logger
        logger.add(
            f"{log_dir}/solana_token_analytics.log",
            rotation="1 day",
            retention="30 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
        
        logger.info("Solana Token Analytics Bot initialized")
        logger.info(f"Available Solana filters: {', '.join(self.filter_engine.list_filters())}")
    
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
    
    def extract_solana_tokens(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract only Solana tokens from the token list"""
        solana_tokens = [token for token in tokens if token.get('chainId') == 'solana']
        logger.info(f"Extracted {len(solana_tokens)} Solana tokens from {len(tokens)} total tokens")
        return solana_tokens
    
    async def enrich_solana_tokens(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enrich Solana token data with additional information"""
        logger.info(f"Enriching {len(tokens)} Solana tokens with additional data...")
        
        enriched_tokens = []
        for token in tokens:
            try:
                enriched_token = await self.enrichment_service.enrich_solana_token_data(token)
                enriched_tokens.append(enriched_token)
            except Exception as e:
                logger.warning(f"Error enriching Solana token {token.get('tokenAddress', 'unknown')}: {e}")
                enriched_tokens.append(token)  # Use original token if enrichment fails
        
        logger.info(f"Successfully enriched {len(enriched_tokens)} Solana tokens")
        return enriched_tokens
    
    def apply_solana_filters(self, tokens: List[Dict[str, Any]], 
                           filter_names: Optional[List[str]] = None,
                           require_all: bool = True) -> Dict[str, Any]:
        """Apply Solana-specific filters to tokens"""
        logger.info(f"Applying Solana filters to {len(tokens)} tokens...")
        
        # Apply Solana-specific filtering
        filter_results = self.filter_engine.filter_solana_tokens(tokens, filter_names, require_all)
        
        # Get filtered tokens
        filtered_tokens = [result.token for result in filter_results if result.status.value == "valid"]
        
        # Get Solana-specific filter statistics
        filter_stats = self.filter_engine.get_solana_filter_stats(tokens)
        
        # Track Solana-specific metrics
        for token in filtered_tokens:
            token_address = token.get('tokenAddress', 'unknown')
            
            # Track Pump.fun tokens
            if any(indicator in token.get('description', '').lower() for indicator in ['pump.fun', 'pumpswap']):
                self.pump_fun_tokens.add(token_address)
            
            # Track boosted tokens
            if token.get('boosted', False):
                self.boosted_solana_tokens.add(token_address)
            
            # Track high market cap tokens
            market_cap = token.get('marketCap', 0)
            if isinstance(market_cap, str):
                try:
                    market_cap = float(market_cap.replace('$', '').replace(',', ''))
                except (ValueError, AttributeError):
                    market_cap = 0
            
            if market_cap > 100000:  # $100k threshold for "high" market cap
                self.high_market_cap_solana_tokens.add(token_address)
        
        # Store filter stats
        filter_stats['timestamp'] = datetime.now().isoformat()
        filter_stats['solana_specific'] = {
            'pump_fun_tokens_count': len(self.pump_fun_tokens),
            'boosted_tokens_count': len(self.boosted_solana_tokens),
            'high_market_cap_tokens_count': len(self.high_market_cap_solana_tokens)
        }
        
        logger.info(f"Solana filtering complete: {len(filtered_tokens)}/{len(tokens)} tokens passed filters")
        logger.info(f"Solana-specific stats: {filter_stats['solana_specific']}")
        
        return {
            'filtered_tokens': filtered_tokens,
            'filter_results': filter_results,
            'filter_stats': filter_stats
        }
    
    def save_solana_data(self, data: Dict[str, Any], filtered_data: Dict[str, Any], timestamp: datetime) -> None:
        """Save Solana-specific data to logs"""
        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        
        # Extract Solana tokens from raw data
        solana_tokens = self.extract_solana_tokens(data.get('tokens', []))
        
        # Save Solana tokens
        if solana_tokens:
            solana_file = f"{self.log_dir}/solana_tokens_{timestamp_str}.json"
            with open(solana_file, 'w') as f:
                json.dump(solana_tokens, f, indent=2, default=str)
            
            # Save as CSV
            df = pd.DataFrame(solana_tokens)
            csv_file = f"{self.log_dir}/solana_tokens_{timestamp_str}.csv"
            df.to_csv(csv_file, index=False)
            
            logger.info(f"Saved {len(solana_tokens)} Solana tokens to {csv_file}")
        
        # Save filtered Solana tokens
        if filtered_data['filtered_tokens']:
            filtered_file = f"{self.log_dir}/filtered_solana_tokens_{timestamp_str}.json"
            with open(filtered_file, 'w') as f:
                json.dump(filtered_data['filtered_tokens'], f, indent=2, default=str)
            
            # Save as CSV
            df = pd.DataFrame(filtered_data['filtered_tokens'])
            csv_file = f"{self.log_dir}/filtered_solana_tokens_{timestamp_str}.csv"
            df.to_csv(csv_file, index=False)
            
            logger.info(f"Saved {len(filtered_data['filtered_tokens'])} filtered Solana tokens to {csv_file}")
        
        # Save Solana filter statistics
        stats_file = f"{self.log_dir}/solana_filter_stats_{timestamp_str}.json"
        with open(stats_file, 'w') as f:
            json.dump(filtered_data['filter_stats'], f, indent=2, default=str)
        
        # Save detailed Solana filter results
        results_file = f"{self.log_dir}/solana_filter_results_{timestamp_str}.json"
        results_data = []
        for result in filtered_data['filter_results']:
            results_data.append({
                'token_address': result.token.get('tokenAddress'),
                'chain_id': result.token.get('chainId'),
                'status': result.status.value,
                'passed_filters': result.passed_filters,
                'failed_filters': result.failed_filters,
                'processing_time': result.processing_time,
                'is_pump_fun': any(indicator in result.token.get('description', '').lower() 
                                 for indicator in ['pump.fun', 'pumpswap']),
                'is_boosted': result.token.get('boosted', False),
                'market_cap': result.token.get('marketCap', 0)
            })
        
        with open(results_file, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)
    
    def track_solana_tokens(self, tokens: List[Dict[str, Any]], timestamp: datetime) -> None:
        """Track Solana tokens by time period"""
        current_hour = timestamp.replace(minute=0, second=0, microsecond=0)
        current_day = timestamp.replace(hour=0, minute=0, second=0, microsecond=0)
        
        for token in tokens:
            if token.get('chainId') == 'solana':
                # Track token counts by time period
                self.solana_tokens_by_period['hourly'][current_hour] += 1
                self.solana_tokens_by_period['daily'][current_day] += 1
        
        # Log current Solana statistics
        total_solana = sum(self.solana_tokens_by_period['daily'].values())
        logger.info(f"Total Solana tokens tracked: {total_solana}")
        logger.info(f"Pump.fun tokens: {len(self.pump_fun_tokens)}")
        logger.info(f"Boosted Solana tokens: {len(self.boosted_solana_tokens)}")
        logger.info(f"High market cap Solana tokens: {len(self.high_market_cap_solana_tokens)}")
    
    def generate_solana_analytics_report(self) -> Dict[str, Any]:
        """Generate Solana-specific analytics report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_solana_tokens_tracked': sum(self.solana_tokens_by_period['daily'].values()),
            'hourly_solana_stats': {str(k): v for k, v in self.solana_tokens_by_period['hourly'].items()},
            'daily_solana_stats': {str(k): v for k, v in self.solana_tokens_by_period['daily'].items()},
            'solana_specific_metrics': {
                'pump_fun_tokens_count': len(self.pump_fun_tokens),
                'boosted_tokens_count': len(self.boosted_solana_tokens),
                'high_market_cap_tokens_count': len(self.high_market_cap_solana_tokens),
                'pump_fun_tokens': list(self.pump_fun_tokens)[:10],  # First 10 for reference
                'boosted_tokens': list(self.boosted_solana_tokens)[:10],
                'high_market_cap_tokens': list(self.high_market_cap_solana_tokens)[:10]
            },
            'available_solana_filters': self.filter_engine.list_filters()
        }
        
        return report
    
    def save_solana_analytics_report(self, report: Dict[str, Any]) -> None:
        """Save Solana analytics report to file"""
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"{self.log_dir}/solana_analytics_report_{timestamp_str}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Solana analytics report saved to {report_file}")
    
    async def run_solana_analytics_cycle(self, 
                                       filter_names: Optional[List[str]] = None,
                                       require_all: bool = True) -> None:
        """Run one complete Solana analytics cycle"""
        timestamp = datetime.now()
        logger.info(f"Starting Solana analytics cycle at {timestamp}")
        
        # Fetch data
        data = self.fetch_token_data()
        
        if not data.get('tokens'):
            logger.warning("No token data received, skipping cycle")
            return
        
        # Extract Solana tokens
        solana_tokens = self.extract_solana_tokens(data['tokens'])
        
        if not solana_tokens:
            logger.warning("No Solana tokens found in this cycle")
            return
        
        # Enrich Solana tokens
        enriched_solana_tokens = await self.enrich_solana_tokens(solana_tokens)
        
        # Apply Solana filters
        filtered_data = self.apply_solana_filters(enriched_solana_tokens, filter_names, require_all)
        
        # Save all Solana data
        self.save_solana_data(data, filtered_data, timestamp)
        
        # Track Solana tokens
        self.track_solana_tokens(solana_tokens, timestamp)
        
        # Generate and save Solana analytics report
        report = self.generate_solana_analytics_report()
        self.save_solana_analytics_report(report)
        
        logger.info(f"Solana analytics cycle completed. Processed {len(solana_tokens)} Solana tokens, {len(filtered_data['filtered_tokens'])} passed filters")
    
    def start_solana_monitoring(self, 
                               interval_minutes: int = 5,
                               filter_names: Optional[List[str]] = None,
                               require_all: bool = True) -> None:
        """Start Solana-specific scheduled monitoring"""
        logger.info(f"Starting Solana monitoring every {interval_minutes} minutes")
        logger.info(f"Solana filters: {filter_names or 'all'}, Require all: {require_all}")
        
        # Run initial cycle
        asyncio.run(self.run_solana_analytics_cycle(filter_names, require_all))
        
        # Schedule recurring runs
        schedule.every(interval_minutes).minutes.do(
            lambda: asyncio.run(self.run_solana_analytics_cycle(filter_names, require_all))
        )
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Solana monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in Solana monitoring: {e}")

def main():
    """Main function to run the Solana token analytics bot"""
    print("🚀 Starting Solana Token Analytics Bot...")
    print("=" * 60)
    
    # Initialize Solana bot
    bot = SolanaTokenAnalyticsBot()
    
    # Configuration for Solana tokens
    FILTER_NAMES = None  # Use all Solana filters, or specify: ['solana_market_cap', 'solana_pump_fun_coin']
    REQUIRE_ALL = True   # True = token must pass ALL filters, False = token must pass ANY filter
    INTERVAL_MINUTES = 5
    
    print(f"📊 Available Solana filters: {', '.join(bot.filter_engine.list_filters())}")
    print(f"🔍 Using filters: {FILTER_NAMES or 'all'}")
    print(f"✅ Require all filters: {REQUIRE_ALL}")
    print(f"⏰ Fetch interval: {INTERVAL_MINUTES} minutes")
    print(f"📁 Solana logs will be saved to: {bot.log_dir}")
    print("=" * 60)
    
    try:
        # Start Solana monitoring
        bot.start_solana_monitoring(INTERVAL_MINUTES, FILTER_NAMES, REQUIRE_ALL)
    except KeyboardInterrupt:
        print("\n🛑 Solana bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.error(f"Solana bot crashed: {e}")

if __name__ == "__main__":
    main()

