#!/usr/bin/env python3
"""
Market Cap Tracker
Tracks Solana tokens from first detection and monitors market cap changes for optimal exit timing
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from collections import defaultdict, deque
import pandas as pd
from loguru import logger
import os
from typing import Dict, List, Any, Optional, Tuple
from solana_token_analytics import SolanaTokenAnalyticsBot

class MarketCapTracker:
    def __init__(self, log_dir: str = "market_cap_logs"):
        self.log_dir = log_dir
        self.bot = SolanaTokenAnalyticsBot()
        
        # Tracking data structures
        self.token_history = {}  # token_address -> list of snapshots
        self.first_seen = {}     # token_address -> first detection time
        self.current_market_caps = {}  # token_address -> current market cap
        self.exit_signals = {}   # token_address -> exit recommendations
        
        # Configuration
        self.tracking_interval = 60  # seconds
        self.history_window = 24 * 60 * 60  # 24 hours in seconds
        self.min_market_cap_threshold = 50000  # $50k minimum
        
        # Exit strategy parameters
        self.exit_strategies = {
            'quick_profit': {
                'min_gain': 0.20,  # 20% gain
                'max_hold_time': 3600,  # 1 hour
                'description': 'Quick profit exit - 20% gain within 1 hour'
            },
            'steady_growth': {
                'min_gain': 0.50,  # 50% gain
                'max_hold_time': 7200,  # 2 hours
                'description': 'Steady growth exit - 50% gain within 2 hours'
            },
            'moon_shot': {
                'min_gain': 1.0,  # 100% gain
                'max_hold_time': 14400,  # 4 hours
                'description': 'Moon shot exit - 100% gain within 4 hours'
            },
            'dip_protection': {
                'max_loss': -0.15,  # 15% loss
                'description': 'Dip protection exit - 15% loss'
            },
            'time_decay': {
                'max_hold_time': 28800,  # 8 hours
                'description': 'Time decay exit - hold for max 8 hours'
            }
        }
        
        # Create log directory
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure logger
        logger.add(
            f"{log_dir}/market_cap_tracker.log",
            rotation="1 day",
            retention="30 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
        
        logger.info("Market Cap Tracker initialized")
    
    def create_token_snapshot(self, token: Dict[str, Any]) -> Dict[str, Any]:
        """Create a snapshot of token data at current time"""
        return {
            'timestamp': datetime.now().isoformat(),
            'market_cap': token.get('marketCap', 0),
            'price': token.get('price', 0),
            'volume_24h': token.get('volume24h', 0),
            'liquidity_usd': token.get('liquidityUSD', 0),
            'boosted': token.get('boosted', False),
            'has_ads': bool(token.get('hasAds') or token.get('advertising')),
            'description': token.get('description', ''),
            'links': token.get('links', []),
            'url': token.get('url', '')
        }
    
    def calculate_market_cap_change(self, token_address: str) -> Dict[str, Any]:
        """Calculate market cap change for a token"""
        if token_address not in self.token_history or len(self.token_history[token_address]) < 2:
            return {
                'initial_market_cap': 0,
                'current_market_cap': 0,
                'change_amount': 0,
                'change_percentage': 0,
                'time_held': 0,
                'hourly_change': 0
            }
        
        history = self.token_history[token_address]
        initial = history[0]
        current = history[-1]
        
        initial_mc = initial['market_cap']
        current_mc = current['market_cap']
        
        change_amount = current_mc - initial_mc
        change_percentage = (change_amount / initial_mc * 100) if initial_mc > 0 else 0
        
        # Calculate time held
        initial_time = datetime.fromisoformat(initial['timestamp'])
        current_time = datetime.fromisoformat(current['timestamp'])
        time_held = (current_time - initial_time).total_seconds()
        
        # Calculate hourly change rate
        hours_held = time_held / 3600
        hourly_change = change_percentage / hours_held if hours_held > 0 else 0
        
        return {
            'initial_market_cap': initial_mc,
            'current_market_cap': current_mc,
            'change_amount': change_amount,
            'change_percentage': change_percentage,
            'time_held': time_held,
            'hourly_change': hourly_change
        }
    
    def check_exit_signals(self, token_address: str) -> Dict[str, Any]:
        """Check if any exit signals are triggered for a token"""
        if token_address not in self.token_history:
            return {'should_exit': False, 'reason': 'No history'}
        
        change_data = self.calculate_market_cap_change(token_address)
        time_held = change_data['time_held']
        change_percentage = change_data['change_percentage']
        
        exit_reasons = []
        
        # Check each exit strategy
        for strategy_name, strategy in self.exit_strategies.items():
            if strategy_name == 'quick_profit':
                if change_percentage >= strategy['min_gain'] * 100 and time_held <= strategy['max_hold_time']:
                    exit_reasons.append(f"Quick profit: {change_percentage:.1f}% gain in {time_held/3600:.1f}h")
            
            elif strategy_name == 'steady_growth':
                if change_percentage >= strategy['min_gain'] * 100 and time_held <= strategy['max_hold_time']:
                    exit_reasons.append(f"Steady growth: {change_percentage:.1f}% gain in {time_held/3600:.1f}h")
            
            elif strategy_name == 'moon_shot':
                if change_percentage >= strategy['min_gain'] * 100 and time_held <= strategy['max_hold_time']:
                    exit_reasons.append(f"Moon shot: {change_percentage:.1f}% gain in {time_held/3600:.1f}h")
            
            elif strategy_name == 'dip_protection':
                if change_percentage <= strategy['max_loss'] * 100:
                    exit_reasons.append(f"Dip protection: {change_percentage:.1f}% loss")
            
            elif strategy_name == 'time_decay':
                if time_held >= strategy['max_hold_time']:
                    exit_reasons.append(f"Time decay: held for {time_held/3600:.1f}h")
        
        should_exit = len(exit_reasons) > 0
        
        return {
            'should_exit': should_exit,
            'reasons': exit_reasons,
            'change_data': change_data
        }
    
    def update_token_tracking(self, tokens: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Update tracking for all tokens"""
        current_time = datetime.now()
        new_tokens = []
        updated_tokens = []
        exit_signals = []
        
        for token in tokens:
            address = token.get('tokenAddress', '')
            if not address:
                continue
            
            market_cap = token.get('marketCap', 0)
            if isinstance(market_cap, str):
                try:
                    market_cap = float(market_cap.replace('$', '').replace(',', ''))
                except (ValueError, AttributeError):
                    market_cap = 0
            
            # Skip tokens below threshold
            if market_cap < self.min_market_cap_threshold:
                continue
            
            # Create snapshot
            snapshot = self.create_token_snapshot(token)
            
            # Check if this is a new token
            if address not in self.token_history:
                self.token_history[address] = []
                self.first_seen[address] = current_time
                new_tokens.append(address)
                logger.info(f"New token detected: {address[:20]}... (MC: ${market_cap:,.0f})")
            
            # Add snapshot to history
            self.token_history[address].append(snapshot)
            
            # Keep only recent history
            cutoff_time = current_time - timedelta(seconds=self.history_window)
            self.token_history[address] = [
                s for s in self.token_history[address]
                if datetime.fromisoformat(s['timestamp']) > cutoff_time
            ]
            
            # Update current market cap
            self.current_market_caps[address] = market_cap
            updated_tokens.append(address)
            
            # Check exit signals
            exit_signal = self.check_exit_signals(address)
            if exit_signal['should_exit']:
                self.exit_signals[address] = exit_signal
                exit_signals.append({
                    'address': address,
                    'reasons': exit_signal['reasons'],
                    'change_data': exit_signal['change_data']
                })
                logger.warning(f"Exit signal for {address[:20]}...: {', '.join(exit_signal['reasons'])}")
        
        return {
            'new_tokens': new_tokens,
            'updated_tokens': updated_tokens,
            'exit_signals': exit_signals,
            'total_tracked': len(self.token_history)
        }
    
    def generate_tracking_report(self) -> Dict[str, Any]:
        """Generate a comprehensive tracking report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_tracked_tokens': len(self.token_history),
            'active_tokens': len([addr for addr in self.token_history if len(self.token_history[addr]) > 0]),
            'exit_signals_count': len(self.exit_signals),
            'market_cap_summary': {},
            'top_performers': [],
            'exit_recommendations': []
        }
        
        # Calculate market cap summary
        if self.current_market_caps:
            total_mc = sum(self.current_market_caps.values())
            avg_mc = total_mc / len(self.current_market_caps)
            report['market_cap_summary'] = {
                'total_market_cap': total_mc,
                'average_market_cap': avg_mc,
                'min_market_cap': min(self.current_market_caps.values()),
                'max_market_cap': max(self.current_market_caps.values())
            }
        
        # Find top performers
        performers = []
        for address in self.token_history:
            if len(self.token_history[address]) >= 2:
                change_data = self.calculate_market_cap_change(address)
                performers.append({
                    'address': address,
                    'change_percentage': change_data['change_percentage'],
                    'change_amount': change_data['change_amount'],
                    'time_held': change_data['time_held'],
                    'current_market_cap': change_data['current_market_cap']
                })
        
        # Sort by percentage change
        performers.sort(key=lambda x: x['change_percentage'], reverse=True)
        report['top_performers'] = performers[:10]  # Top 10
        
        # Generate exit recommendations
        for address, exit_signal in self.exit_signals.items():
            report['exit_recommendations'].append({
                'address': address,
                'reasons': exit_signal['reasons'],
                'change_percentage': exit_signal['change_data']['change_percentage'],
                'time_held': exit_signal['change_data']['time_held']
            })
        
        return report
    
    def save_tracking_data(self, report: Dict[str, Any]) -> None:
        """Save tracking data to files"""
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save comprehensive report
        report_file = f"{self.log_dir}/tracking_report_{timestamp_str}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Save token history
        history_file = f"{self.log_dir}/token_history_{timestamp_str}.json"
        with open(history_file, 'w') as f:
            json.dump(self.token_history, f, indent=2, default=str)
        
        # Save exit signals
        if self.exit_signals:
            exit_file = f"{self.log_dir}/exit_signals_{timestamp_str}.json"
            with open(exit_file, 'w') as f:
                json.dump(self.exit_signals, f, indent=2, default=str)
        
        logger.info(f"Tracking data saved: {report_file}")
    
    async def run_tracking_cycle(self) -> None:
        """Run one tracking cycle"""
        logger.info("Starting market cap tracking cycle")
        
        # Fetch current token data
        data = self.bot.fetch_token_data()
        if not data.get('tokens'):
            logger.warning("No token data received")
            return
        
        # Extract and enrich Solana tokens
        solana_tokens = self.bot.extract_solana_tokens(data['tokens'])
        enriched_tokens = await self.bot.enrich_solana_tokens(solana_tokens)
        
        # Apply filters to get tokens meeting criteria
        filtered_data = self.bot.apply_solana_filters(enriched_tokens, require_all=True)
        filtered_tokens = filtered_data['filtered_tokens']
        
        # Update tracking
        tracking_results = self.update_token_tracking(filtered_tokens)
        
        # Generate report
        report = self.generate_tracking_report()
        
        # Save data
        self.save_tracking_data(report)
        
        # Log results
        logger.info(f"Tracking cycle completed:")
        logger.info(f"  - New tokens: {len(tracking_results['new_tokens'])}")
        logger.info(f"  - Updated tokens: {len(tracking_results['updated_tokens'])}")
        logger.info(f"  - Exit signals: {len(tracking_results['exit_signals'])}")
        logger.info(f"  - Total tracked: {tracking_results['total_tracked']}")
        
        # Display exit signals
        if tracking_results['exit_signals']:
            print(f"\n🚨 EXIT SIGNALS DETECTED ({len(tracking_results['exit_signals'])}):")
            for signal in tracking_results['exit_signals']:
                address = signal['address']
                reasons = signal['reasons']
                change_pct = signal['change_data']['change_percentage']
                time_held = signal['change_data']['time_held'] / 3600  # hours
                print(f"   {address[:20]}...: {change_pct:+.1f}% in {time_held:.1f}h - {', '.join(reasons)}")
    
    async def start_continuous_tracking(self, interval_minutes: int = 5) -> None:
        """Start continuous market cap tracking"""
        logger.info(f"Starting continuous market cap tracking every {interval_minutes} minutes")
        
        # Run initial cycle
        await self.run_tracking_cycle()
        
        # Schedule recurring tracking
        while True:
            try:
                await asyncio.sleep(interval_minutes * 60)
                await self.run_tracking_cycle()
            except KeyboardInterrupt:
                logger.info("Tracking stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in tracking cycle: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying

async def main():
    """Main function"""
    print("📈 Market Cap Tracker - Optimal Exit Timing")
    print("=" * 60)
    print("Tracking Solana tokens for optimal exit points...")
    print("Exit strategies:")
    print("  🚀 Quick profit: 20% gain within 1 hour")
    print("  📈 Steady growth: 50% gain within 2 hours")
    print("  🌙 Moon shot: 100% gain within 4 hours")
    print("  🛡️  Dip protection: 15% loss")
    print("  ⏰ Time decay: max 8 hours hold")
    print("=" * 60)
    
    tracker = MarketCapTracker()
    
    try:
        await tracker.start_continuous_tracking(interval_minutes=5)
    except KeyboardInterrupt:
        print("\n🛑 Tracking stopped by user")

if __name__ == "__main__":
    asyncio.run(main())

