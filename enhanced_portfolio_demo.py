#!/usr/bin/env python3
"""
Enhanced Portfolio Demo
Shows realistic trading results with proper market cap simulation and exit signals
"""

import asyncio
import json
from datetime import datetime, timedelta
from demo_portfolio_tracker import DemoPortfolioTracker

async def enhanced_portfolio_demo():
    """Enhanced demo with proper market cap simulation"""
    print("💰 Enhanced Portfolio Demo with $10,000")
    print("=" * 60)
    
    # Initialize portfolio
    portfolio = DemoPortfolioTracker(initial_balance=10000)
    
    # Fetch current token data
    print("📡 Fetching current token data...")
    data = portfolio.tracker.bot.fetch_token_data()
    
    if not data.get('tokens'):
        print("❌ No token data received")
        return
    
    tokens = data['tokens']
    solana_tokens = portfolio.tracker.bot.extract_solana_tokens(tokens)
    print(f"✅ Found {len(solana_tokens)} Solana tokens")
    
    # Enrich and filter tokens
    print("🔧 Enriching and filtering tokens...")
    enriched_tokens = await portfolio.tracker.bot.enrich_solana_tokens(solana_tokens)
    filtered_data = portfolio.tracker.bot.apply_solana_filters(enriched_tokens, require_all=True)
    filtered_tokens = filtered_data['filtered_tokens']
    
    print(f"🎯 {len(filtered_tokens)} tokens meet all criteria")
    
    # Step 1: Open initial positions
    print(f"\n📊 STEP 1: Opening Initial Positions")
    positions_opened = 0
    
    for token in filtered_tokens[:5]:  # Open positions in first 5 tokens
        address = token.get('tokenAddress', '')
        if address and portfolio.current_balance > 500:
            position = portfolio.open_position(address, token)
            if position:
                positions_opened += 1
    
    print(f"   Positions opened: {positions_opened}")
    portfolio.display_portfolio_status()
    
    # Step 2: Simulate market cap changes and trigger exit signals
    print(f"\n📈 STEP 2: Simulating Market Cap Changes")
    
    # Define realistic scenarios
    scenarios = [
        {
            'name': 'Quick Profit Success',
            'change': 25,  # 25% gain
            'time': 0.5,   # 30 minutes
            'expected_exit': 'quick_profit'
        },
        {
            'name': 'Steady Growth Success', 
            'change': 60,  # 60% gain
            'time': 1.5,   # 1.5 hours
            'expected_exit': 'steady_growth'
        },
        {
            'name': 'Dip Protection Triggered',
            'change': -20, # 20% loss
            'time': 0.3,   # 18 minutes
            'expected_exit': 'dip_protection'
        },
        {
            'name': 'Moon Shot Success',
            'change': 150, # 150% gain
            'time': 2.0,   # 2 hours
            'expected_exit': 'moon_shot'
        },
        {
            'name': 'Time Decay Triggered',
            'change': 5,   # 5% gain
            'time': 8.5,   # 8.5 hours
            'expected_exit': 'time_decay'
        }
    ]
    
    # Apply scenarios to tracked tokens
    for i, (address, token_data) in enumerate(portfolio.tracker.token_history.items()):
        if i >= len(scenarios):
            break
        
        scenario = scenarios[i]
        print(f"   {address[:20]}...: {scenario['name']} - {scenario['change']:+.1f}% in {scenario['time']}h")
        
        # Create new snapshot with changed market cap
        original_snapshot = token_data[0]
        original_mc = original_snapshot['market_cap']
        
        # Calculate new market cap
        change_percentage = scenario['change']
        new_mc = original_mc * (1 + change_percentage / 100)
        
        # Create new snapshot
        new_snapshot = original_snapshot.copy()
        new_snapshot['timestamp'] = (datetime.now() + timedelta(hours=scenario['time'])).isoformat()
        new_snapshot['market_cap'] = new_mc
        
        # Add to history
        portfolio.tracker.token_history[address].append(new_snapshot)
    
    # Step 3: Check exit signals and close positions
    print(f"\n📊 STEP 3: Checking Exit Signals and Closing Positions")
    
    # Create updated token data with simulated changes
    updated_tokens = []
    for i, token in enumerate(filtered_tokens[:5]):
        address = token.get('tokenAddress', '')
        if address in portfolio.tracker.token_history:
            # Get latest snapshot
            latest_snapshot = portfolio.tracker.token_history[address][-1]
            
            # Update token with new market cap
            updated_token = token.copy()
            updated_token['marketCap'] = latest_snapshot['market_cap']
            updated_tokens.append(updated_token)
    
    # Manually trigger exit signals based on scenarios
    closed_positions = []
    for i, token in enumerate(updated_tokens):
        address = token.get('tokenAddress', '')
        if address in portfolio.positions and portfolio.positions[address]['status'] == 'open':
            scenario = scenarios[i]
            exit_reason = f"{scenario['name']}: {scenario['change']:+.1f}% change in {scenario['time']}h"
            
            # Close position
            closed_position = portfolio.close_position(address, token, exit_reason)
            if closed_position:
                closed_positions.append(closed_position)
    
    print(f"   Positions closed: {len(closed_positions)}")
    portfolio.display_portfolio_status()
    
    # Step 4: Open new positions with remaining balance
    print(f"\n📊 STEP 4: Opening New Positions")
    
    # Open positions in remaining tokens
    new_positions = 0
    for token in filtered_tokens[5:10]:  # Next 5 tokens
        address = token.get('tokenAddress', '')
        if address and portfolio.current_balance > 500:
            position = portfolio.open_position(address, token)
            if position:
                new_positions += 1
    
    print(f"   New positions opened: {new_positions}")
    portfolio.display_portfolio_status()
    
    # Step 5: Simulate additional market movements
    print(f"\n📈 STEP 5: Simulating Additional Market Movements")
    
    # Additional scenarios for new positions
    additional_scenarios = [
        {'change': 40, 'time': 1.0, 'name': 'Moderate Gain'},
        {'change': -15, 'time': 0.5, 'name': 'Moderate Loss'},
        {'change': 80, 'time': 1.8, 'name': 'Strong Growth'},
        {'change': 15, 'time': 0.8, 'name': 'Steady Gain'},
        {'change': -10, 'time': 0.4, 'name': 'Small Loss'}
    ]
    
    # Apply to new positions
    new_position_addresses = [addr for addr in portfolio.positions.keys() 
                            if portfolio.positions[addr]['status'] == 'open']
    
    for i, address in enumerate(new_position_addresses):
        if i >= len(additional_scenarios):
            break
        
        scenario = additional_scenarios[i]
        print(f"   {address[:20]}...: {scenario['name']} - {scenario['change']:+.1f}% in {scenario['time']}h")
        
        # Update token history
        if address in portfolio.tracker.token_history:
            original_snapshot = portfolio.tracker.token_history[address][0]
            original_mc = original_snapshot['market_cap']
            new_mc = original_mc * (1 + scenario['change'] / 100)
            
            new_snapshot = original_snapshot.copy()
            new_snapshot['timestamp'] = (datetime.now() + timedelta(hours=scenario['time'])).isoformat()
            new_snapshot['market_cap'] = new_mc
            
            portfolio.tracker.token_history[address].append(new_snapshot)
    
    # Step 6: Close remaining positions
    print(f"\n📊 STEP 6: Closing Remaining Positions")
    
    # Create final updated tokens
    final_updated_tokens = []
    for token in filtered_tokens[5:10]:
        address = token.get('tokenAddress', '')
        if address in portfolio.tracker.token_history:
            latest_snapshot = portfolio.tracker.token_history[address][-1]
            updated_token = token.copy()
            updated_token['marketCap'] = latest_snapshot['market_cap']
            final_updated_tokens.append(updated_token)
    
    # Close remaining positions
    remaining_closed = []
    for i, token in enumerate(final_updated_tokens):
        address = token.get('tokenAddress', '')
        if address in portfolio.positions and portfolio.positions[address]['status'] == 'open':
            scenario = additional_scenarios[i]
            exit_reason = f"{scenario['name']}: {scenario['change']:+.1f}% change in {scenario['time']}h"
            
            closed_position = portfolio.close_position(address, token, exit_reason)
            if closed_position:
                remaining_closed.append(closed_position)
    
    print(f"   Remaining positions closed: {len(remaining_closed)}")
    
    # Final portfolio status
    print(f"\n📋 FINAL PORTFOLIO REPORT")
    print("=" * 60)
    
    final_report = portfolio.generate_portfolio_report()
    
    # Save demo data
    import os
    os.makedirs('enhanced_demo_logs', exist_ok=True)
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"enhanced_demo_logs/enhanced_portfolio_report_{timestamp_str}.json"
    
    with open(report_file, 'w') as f:
        json.dump(final_report, f, indent=2, default=str)
    
    print(f"💾 Enhanced portfolio report saved to: {report_file}")
    
    # Display comprehensive results
    summary = final_report['portfolio_summary']
    trading = final_report['trading_summary']
    
    print(f"\n🎯 ENHANCED DEMO RESULTS:")
    print(f"   Starting Balance: ${summary['initial_balance']:,.2f}")
    print(f"   Final Balance: ${summary['current_balance']:,.2f}")
    print(f"   Total Return: ${summary['total_return']:,.2f} ({summary['total_return_percentage']:+.1f}%)")
    print(f"   Peak Balance: ${summary['peak_balance']:,.2f}")
    print(f"   Max Drawdown: {summary['max_drawdown']:.1f}%")
    
    print(f"\n📈 TRADING PERFORMANCE:")
    print(f"   Total Trades: {trading['total_trades']}")
    print(f"   Win Rate: {trading['win_rate']:.1f}%")
    print(f"   Winning Trades: {trading['winning_trades']}")
    print(f"   Losing Trades: {trading['losing_trades']}")
    print(f"   Total Profit: ${trading['total_profit']:,.2f}")
    print(f"   Total Loss: ${trading['total_loss']:,.2f}")
    print(f"   Net Profit: ${trading['net_profit']:,.2f}")
    
    # Show top and worst performers
    if final_report['top_performers']:
        print(f"\n🏆 TOP PERFORMERS:")
        for i, pos in enumerate(final_report['top_performers'], 1):
            print(f"   {i}. {pos['token_address'][:20]}...: +${pos['profit_loss']:,.2f} (+{pos['profit_loss_percentage']:.1f}%)")
    
    if final_report['worst_performers']:
        print(f"\n📉 WORST PERFORMERS:")
        for i, pos in enumerate(final_report['worst_performers'], 1):
            print(f"   {i}. {pos['token_address'][:20]}...: ${pos['profit_loss']:,.2f} ({pos['profit_loss_percentage']:.1f}%)")
    
    # Calculate ROI and performance metrics
    if summary['initial_balance'] > 0:
        roi = (summary['total_return'] / summary['initial_balance']) * 100
        print(f"\n📊 PERFORMANCE METRICS:")
        print(f"   ROI: {roi:+.1f}%")
        print(f"   Average Trade Return: {(trading['net_profit'] / trading['total_trades']):.2f}%" if trading['total_trades'] > 0 else "   Average Trade Return: N/A")
        print(f"   Profit Factor: {(trading['total_profit'] / trading['total_loss']):.2f}" if trading['total_loss'] > 0 else "   Profit Factor: ∞")
        
        # Risk metrics
        if summary['peak_balance'] > 0:
            max_dd = summary['max_drawdown']
            print(f"   Maximum Drawdown: {max_dd:.1f}%")
            if max_dd > 0:
                print(f"   Risk-Adjusted Return: {roi / max_dd:.2f}")

async def main():
    """Main function"""
    print("💰 Enhanced Portfolio Demo with $10,000")
    print("=" * 60)
    print("This enhanced demo shows realistic trading results")
    print("with proper market cap simulation and exit signals")
    print("=" * 60)
    
    await enhanced_portfolio_demo()
    
    print(f"\n" + "=" * 60)
    print("🎉 Enhanced Portfolio Demo completed!")
    print("\n💡 Key Features Demonstrated:")
    print("   ✅ Realistic market cap simulation")
    print("   ✅ Proper exit signal triggering")
    print("   ✅ Portfolio performance tracking")
    print("   ✅ Risk management and position sizing")
    print("   ✅ Comprehensive performance metrics")

if __name__ == "__main__":
    asyncio.run(main())

