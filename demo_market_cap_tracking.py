#!/usr/bin/env python3
"""
Market Cap Tracking Demonstration
Shows how the market cap tracking system works for optimal exit timing
"""

import asyncio
import json
from datetime import datetime, timedelta
from market_cap_tracker import MarketCapTracker

async def demo_market_cap_tracking():
    """Demonstrate market cap tracking functionality"""
    print("📈 Market Cap Tracking Demonstration")
    print("=" * 60)
    
    # Initialize tracker
    tracker = MarketCapTracker(log_dir="demo_tracking_logs")
    
    # Fetch current token data
    print("📡 Fetching current token data...")
    data = tracker.bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    solana_tokens = tracker.bot.extract_solana_tokens(tokens)
    print(f"✅ Found {len(solana_tokens)} Solana tokens")
    
    # Enrich and filter tokens
    print("🔧 Enriching and filtering tokens...")
    enriched_tokens = await tracker.bot.enrich_solana_tokens(solana_tokens)
    filtered_data = tracker.bot.apply_solana_filters(enriched_tokens, require_all=True)
    filtered_tokens = filtered_data['filtered_tokens']
    
    print(f"🎯 {len(filtered_tokens)} tokens meet all criteria")
    
    # Simulate tracking over time
    print(f"\n🔄 Simulating market cap tracking over time...")
    
    # Initial tracking
    print("📊 Cycle 1: Initial tracking")
    tracking_results = tracker.update_token_tracking(filtered_tokens)
    print(f"   New tokens detected: {len(tracking_results['new_tokens'])}")
    print(f"   Total tokens tracked: {tracking_results['total_tracked']}")
    
    # Simulate market cap changes
    print(f"\n📈 Simulating market cap changes...")
    
    # Create simulated market cap changes
    simulated_changes = {
        'quick_profit': {'change': 25, 'time': 0.5},  # 25% gain in 30 minutes
        'steady_growth': {'change': 60, 'time': 1.5},  # 60% gain in 1.5 hours
        'moon_shot': {'change': 150, 'time': 2.0},     # 150% gain in 2 hours
        'dip_protection': {'change': -20, 'time': 0.3}, # 20% loss in 18 minutes
        'time_decay': {'change': 5, 'time': 8.5}       # 5% gain in 8.5 hours
    }
    
    # Apply simulated changes to tracked tokens
    for i, (address, token_data) in enumerate(tracker.token_history.items()):
        if i >= len(simulated_changes):
            break
        
        # Get the change scenario
        scenario_name = list(simulated_changes.keys())[i]
        scenario = simulated_changes[scenario_name]
        
        # Create a new snapshot with changed market cap
        original_snapshot = token_data[0]
        original_mc = original_snapshot['market_cap']
        
        # Calculate new market cap
        change_percentage = scenario['change']
        new_mc = original_mc * (1 + change_percentage / 100)
        
        # Create new snapshot with simulated time and market cap
        new_snapshot = original_snapshot.copy()
        new_snapshot['timestamp'] = (datetime.now() + timedelta(hours=scenario['time'])).isoformat()
        new_snapshot['market_cap'] = new_mc
        
        # Add to history
        tracker.token_history[address].append(new_snapshot)
        
        print(f"   {address[:20]}...: {change_percentage:+.1f}% in {scenario['time']}h ({scenario_name})")
    
    # Check exit signals
    print(f"\n🔍 Checking exit signals...")
    exit_signals = []
    
    for address in tracker.token_history:
        exit_signal = tracker.check_exit_signals(address)
        if exit_signal['should_exit']:
            exit_signals.append({
                'address': address,
                'reasons': exit_signal['reasons'],
                'change_data': exit_signal['change_data']
            })
    
    # Display results
    print(f"\n📊 TRACKING RESULTS:")
    print("=" * 60)
    
    print(f"Total tokens tracked: {len(tracker.token_history)}")
    print(f"Exit signals detected: {len(exit_signals)}")
    
    if exit_signals:
        print(f"\n🚨 EXIT SIGNALS:")
        for signal in exit_signals:
            address = signal['address']
            reasons = signal['reasons']
            change_data = signal['change_data']
            
            print(f"\n📍 {address[:20]}...")
            print(f"   Change: {change_data['change_percentage']:+.1f}%")
            print(f"   Time held: {change_data['time_held']/3600:.1f} hours")
            print(f"   Initial MC: ${change_data['initial_market_cap']:,.0f}")
            print(f"   Current MC: ${change_data['current_market_cap']:,.0f}")
            print(f"   Exit reasons: {', '.join(reasons)}")
    
    # Generate and display report
    print(f"\n📋 GENERATING TRACKING REPORT...")
    report = tracker.generate_tracking_report()
    
    print(f"\n📈 MARKET CAP SUMMARY:")
    if report['market_cap_summary']:
        summary = report['market_cap_summary']
        print(f"   Total market cap: ${summary['total_market_cap']:,.0f}")
        print(f"   Average market cap: ${summary['average_market_cap']:,.0f}")
        print(f"   Min market cap: ${summary['min_market_cap']:,.0f}")
        print(f"   Max market cap: ${summary['max_market_cap']:,.0f}")
    
    print(f"\n🏆 TOP PERFORMERS:")
    for i, performer in enumerate(report['top_performers'][:5], 1):
        print(f"   {i}. {performer['address'][:20]}...: {performer['change_percentage']:+.1f}% in {performer['time_held']/3600:.1f}h")
    
    # Save demonstration data
    tracker.save_tracking_data(report)
    
    print(f"\n💾 Demonstration data saved to: demo_tracking_logs/")
    
    # Show exit strategy details
    print(f"\n🎯 EXIT STRATEGY DETAILS:")
    print("=" * 60)
    
    for strategy_name, strategy in tracker.exit_strategies.items():
        print(f"\n{strategy_name.upper().replace('_', ' ')}:")
        print(f"   Description: {strategy['description']}")
        
        if 'min_gain' in strategy:
            print(f"   Min gain: {strategy['min_gain']*100:.0f}%")
        if 'max_hold_time' in strategy:
            print(f"   Max hold time: {strategy['max_hold_time']/3600:.1f} hours")
        if 'max_loss' in strategy:
            print(f"   Max loss: {strategy['max_loss']*100:.0f}%")

def demo_exit_strategy_calculation():
    """Demonstrate exit strategy calculations"""
    print(f"\n🧮 EXIT STRATEGY CALCULATION DEMO:")
    print("=" * 60)
    
    # Example scenarios
    scenarios = [
        {
            'name': 'Quick Profit Success',
            'initial_mc': 75000,
            'current_mc': 90000,
            'time_held': 1800,  # 30 minutes
            'expected': 'quick_profit'
        },
        {
            'name': 'Steady Growth Success',
            'initial_mc': 75000,
            'current_mc': 120000,
            'time_held': 5400,  # 1.5 hours
            'expected': 'steady_growth'
        },
        {
            'name': 'Moon Shot Success',
            'initial_mc': 75000,
            'current_mc': 187500,
            'time_held': 7200,  # 2 hours
            'expected': 'moon_shot'
        },
        {
            'name': 'Dip Protection Triggered',
            'initial_mc': 75000,
            'current_mc': 60000,
            'time_held': 1800,  # 30 minutes
            'expected': 'dip_protection'
        },
        {
            'name': 'Time Decay Triggered',
            'initial_mc': 75000,
            'current_mc': 78750,
            'time_held': 28800,  # 8 hours
            'expected': 'time_decay'
        }
    ]
    
    tracker = MarketCapTracker()
    
    for scenario in scenarios:
        print(f"\n📊 {scenario['name']}:")
        
        # Calculate change
        change_amount = scenario['current_mc'] - scenario['initial_mc']
        change_percentage = (change_amount / scenario['initial_mc']) * 100
        hours_held = scenario['time_held'] / 3600
        
        print(f"   Initial MC: ${scenario['initial_mc']:,.0f}")
        print(f"   Current MC: ${scenario['current_mc']:,.0f}")
        print(f"   Change: {change_percentage:+.1f}%")
        print(f"   Time held: {hours_held:.1f} hours")
        
        # Check which exit strategies would trigger
        exit_reasons = []
        for strategy_name, strategy in tracker.exit_strategies.items():
            if strategy_name == 'quick_profit':
                if change_percentage >= strategy['min_gain'] * 100 and scenario['time_held'] <= strategy['max_hold_time']:
                    exit_reasons.append(strategy_name)
            elif strategy_name == 'steady_growth':
                if change_percentage >= strategy['min_gain'] * 100 and scenario['time_held'] <= strategy['max_hold_time']:
                    exit_reasons.append(strategy_name)
            elif strategy_name == 'moon_shot':
                if change_percentage >= strategy['min_gain'] * 100 and scenario['time_held'] <= strategy['max_hold_time']:
                    exit_reasons.append(strategy_name)
            elif strategy_name == 'dip_protection':
                if change_percentage <= strategy['max_loss'] * 100:
                    exit_reasons.append(strategy_name)
            elif strategy_name == 'time_decay':
                if scenario['time_held'] >= strategy['max_hold_time']:
                    exit_reasons.append(strategy_name)
        
        if exit_reasons:
            print(f"   ✅ Exit signals: {', '.join(exit_reasons)}")
            if scenario['expected'] in exit_reasons:
                print(f"   🎯 Expected strategy triggered: {scenario['expected']}")
            else:
                print(f"   ⚠️  Expected strategy not triggered: {scenario['expected']}")
        else:
            print(f"   ❌ No exit signals")

async def main():
    """Main demonstration function"""
    print("📈 Market Cap Tracking System Demonstration")
    print("=" * 60)
    print("This demo shows how the system tracks tokens and identifies optimal exit points")
    print("=" * 60)
    
    # Run main demonstration
    await demo_market_cap_tracking()
    
    # Run exit strategy calculation demo
    demo_exit_strategy_calculation()
    
    print(f"\n" + "=" * 60)
    print("🎉 Market Cap Tracking Demonstration completed!")
    print("\n💡 Key Features Demonstrated:")
    print("   ✅ Real-time token tracking from first detection")
    print("   ✅ Market cap change monitoring")
    print("   ✅ Multiple exit strategy evaluation")
    print("   ✅ Optimal exit timing recommendations")
    print("   ✅ Comprehensive reporting and logging")

if __name__ == "__main__":
    asyncio.run(main())

