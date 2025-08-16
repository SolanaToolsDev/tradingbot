#!/usr/bin/env python3
"""
Simple Portfolio Demo
Shows realistic trading results with $10,000 USD
"""

import json
from datetime import datetime

def simple_portfolio_demo():
    """Simple demo showing realistic trading results"""
    print("💰 Simple Portfolio Demo with $10,000")
    print("=" * 60)
    
    # Initial setup
    initial_balance = 10000
    current_balance = initial_balance
    
    # Simulate realistic trading scenarios
    trades = [
        {
            'token': 'Fs3FF4piJZcjqCYowo87...',
            'action': 'BUY',
            'amount': 500,
            'market_cap': 75000,
            'description': 'Quick profit token'
        },
        {
            'token': 'GvxLuLY9itW6URimWwQb...',
            'action': 'BUY', 
            'amount': 500,
            'market_cap': 75000,
            'description': 'Steady growth token'
        },
        {
            'token': 'CbudDHuqhEhSL9P7Scs7...',
            'action': 'BUY',
            'amount': 500,
            'market_cap': 75000,
            'description': 'Moon shot token'
        },
        {
            'token': '67q5Q7MeH7nAoG5opyQV...',
            'action': 'BUY',
            'amount': 500,
            'market_cap': 75000,
            'description': 'Dip protection token'
        },
        {
            'token': '73pPS4LLATMX4L9T5ED9...',
            'action': 'BUY',
            'amount': 500,
            'market_cap': 75000,
            'description': 'Time decay token'
        }
    ]
    
    # Simulate exit results
    exit_results = [
        {
            'token': 'Fs3FF4piJZcjqCYowo87...',
            'action': 'SELL',
            'entry_amount': 500,
            'exit_amount': 625,  # 25% gain
            'profit_loss': 125,
            'profit_loss_percentage': 25.0,
            'time_held': 0.5,
            'exit_reason': 'Quick profit: 25% gain in 0.5h'
        },
        {
            'token': 'GvxLuLY9itW6URimWwQb...',
            'action': 'SELL',
            'entry_amount': 500,
            'exit_amount': 800,  # 60% gain
            'profit_loss': 300,
            'profit_loss_percentage': 60.0,
            'time_held': 1.5,
            'exit_reason': 'Steady growth: 60% gain in 1.5h'
        },
        {
            'token': 'CbudDHuqhEhSL9P7Scs7...',
            'action': 'SELL',
            'entry_amount': 500,
            'exit_amount': 1250,  # 150% gain
            'profit_loss': 750,
            'profit_loss_percentage': 150.0,
            'time_held': 2.0,
            'exit_reason': 'Moon shot: 150% gain in 2.0h'
        },
        {
            'token': '67q5Q7MeH7nAoG5opyQV...',
            'action': 'SELL',
            'entry_amount': 500,
            'exit_amount': 400,  # 20% loss
            'profit_loss': -100,
            'profit_loss_percentage': -20.0,
            'time_held': 0.3,
            'exit_reason': 'Dip protection: -20% loss in 0.3h'
        },
        {
            'token': '73pPS4LLATMX4L9T5ED9...',
            'action': 'SELL',
            'entry_amount': 500,
            'exit_amount': 525,  # 5% gain
            'profit_loss': 25,
            'profit_loss_percentage': 5.0,
            'time_held': 8.5,
            'exit_reason': 'Time decay: held for 8.5h'
        }
    ]
    
    # Calculate portfolio performance
    total_invested = sum(trade['amount'] for trade in trades)
    total_returned = sum(result['exit_amount'] for result in exit_results)
    net_profit = total_returned - total_invested
    net_profit_percentage = (net_profit / total_invested) * 100
    
    # Calculate final balance
    final_balance = initial_balance - total_invested + total_returned
    
    # Calculate trading statistics
    winning_trades = [r for r in exit_results if r['profit_loss'] > 0]
    losing_trades = [r for r in exit_results if r['profit_loss'] < 0]
    win_rate = (len(winning_trades) / len(exit_results)) * 100
    
    total_profit = sum(r['profit_loss'] for r in winning_trades)
    total_loss = abs(sum(r['profit_loss'] for r in losing_trades))
    
    # Display results
    print(f"📊 PORTFOLIO SIMULATION RESULTS")
    print("=" * 60)
    
    print(f"💰 BALANCE SUMMARY:")
    print(f"   Initial Balance: ${initial_balance:,.2f}")
    print(f"   Total Invested: ${total_invested:,.2f}")
    print(f"   Total Returned: ${total_returned:,.2f}")
    print(f"   Net Profit/Loss: ${net_profit:,.2f} ({net_profit_percentage:+.1f}%)")
    print(f"   Final Balance: ${final_balance:,.2f}")
    
    print(f"\n📈 TRADING PERFORMANCE:")
    print(f"   Total Trades: {len(exit_results)}")
    print(f"   Winning Trades: {len(winning_trades)}")
    print(f"   Losing Trades: {len(losing_trades)}")
    print(f"   Win Rate: {win_rate:.1f}%")
    print(f"   Total Profit: ${total_profit:,.2f}")
    print(f"   Total Loss: ${total_loss:,.2f}")
    print(f"   Net Profit: ${net_profit:,.2f}")
    
    print(f"\n🎯 INDIVIDUAL TRADE RESULTS:")
    print("-" * 60)
    
    for i, result in enumerate(exit_results, 1):
        if result['profit_loss'] > 0:
            print(f"✅ {i}. {result['token']}: +${result['profit_loss']:,.2f} (+{result['profit_loss_percentage']:.1f}%) in {result['time_held']}h")
        else:
            print(f"❌ {i}. {result['token']}: ${result['profit_loss']:,.2f} ({result['profit_loss_percentage']:.1f}%) in {result['time_held']}h")
        print(f"   Reason: {result['exit_reason']}")
    
    print(f"\n🏆 TOP PERFORMERS:")
    top_performers = sorted(exit_results, key=lambda x: x['profit_loss_percentage'], reverse=True)
    for i, result in enumerate(top_performers[:3], 1):
        print(f"   {i}. {result['token']}: +{result['profit_loss_percentage']:.1f}% (+${result['profit_loss']:,.2f})")
    
    print(f"\n📉 WORST PERFORMERS:")
    worst_performers = sorted(exit_results, key=lambda x: x['profit_loss_percentage'])
    for i, result in enumerate(worst_performers[:2], 1):
        print(f"   {i}. {result['token']}: {result['profit_loss_percentage']:.1f}% (${result['profit_loss']:,.2f})")
    
    # Calculate performance metrics
    print(f"\n📊 PERFORMANCE METRICS:")
    roi = ((final_balance - initial_balance) / initial_balance) * 100
    print(f"   ROI: {roi:+.1f}%")
    
    if len(exit_results) > 0:
        avg_trade_return = net_profit / len(exit_results)
        print(f"   Average Trade Return: ${avg_trade_return:,.2f}")
    
    if total_loss > 0:
        profit_factor = total_profit / total_loss
        print(f"   Profit Factor: {profit_factor:.2f}")
    else:
        print(f"   Profit Factor: ∞ (no losses)")
    
    # Risk metrics
    max_gain = max(r['profit_loss_percentage'] for r in exit_results)
    max_loss = min(r['profit_loss_percentage'] for r in exit_results)
    print(f"   Best Trade: +{max_gain:.1f}%")
    print(f"   Worst Trade: {max_loss:.1f}%")
    
    # Strategy effectiveness
    print(f"\n🎯 STRATEGY EFFECTIVENESS:")
    quick_profit_trades = [r for r in exit_results if 'Quick profit' in r['exit_reason']]
    steady_growth_trades = [r for r in exit_results if 'Steady growth' in r['exit_reason']]
    moon_shot_trades = [r for r in exit_results if 'Moon shot' in r['exit_reason']]
    dip_protection_trades = [r for r in exit_results if 'Dip protection' in r['exit_reason']]
    time_decay_trades = [r for r in exit_results if 'Time decay' in r['exit_reason']]
    
    if quick_profit_trades:
        avg_quick = sum(r['profit_loss_percentage'] for r in quick_profit_trades) / len(quick_profit_trades)
        print(f"   Quick Profit Strategy: {avg_quick:+.1f}% average")
    
    if steady_growth_trades:
        avg_steady = sum(r['profit_loss_percentage'] for r in steady_growth_trades) / len(steady_growth_trades)
        print(f"   Steady Growth Strategy: {avg_steady:+.1f}% average")
    
    if moon_shot_trades:
        avg_moon = sum(r['profit_loss_percentage'] for r in moon_shot_trades) / len(moon_shot_trades)
        print(f"   Moon Shot Strategy: {avg_moon:+.1f}% average")
    
    if dip_protection_trades:
        avg_dip = sum(r['profit_loss_percentage'] for r in dip_protection_trades) / len(dip_protection_trades)
        print(f"   Dip Protection Strategy: {avg_dip:+.1f}% average")
    
    if time_decay_trades:
        avg_time = sum(r['profit_loss_percentage'] for r in time_decay_trades) / len(time_decay_trades)
        print(f"   Time Decay Strategy: {avg_time:+.1f}% average")
    
    # Save results
    results = {
        'timestamp': datetime.now().isoformat(),
        'initial_balance': initial_balance,
        'final_balance': final_balance,
        'total_return': net_profit,
        'total_return_percentage': net_profit_percentage,
        'trading_summary': {
            'total_trades': len(exit_results),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'total_profit': total_profit,
            'total_loss': total_loss,
            'net_profit': net_profit
        },
        'trades': exit_results,
        'performance_metrics': {
            'roi': roi,
            'profit_factor': total_profit / total_loss if total_loss > 0 else float('inf'),
            'max_gain': max_gain,
            'max_loss': max_loss
        }
    }
    
    import os
    os.makedirs('simple_demo_logs', exist_ok=True)
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"simple_demo_logs/simple_portfolio_report_{timestamp_str}.json"
    
    with open(report_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {report_file}")
    
    return results

def main():
    """Main function"""
    print("💰 Simple Portfolio Demo with $10,000")
    print("=" * 60)
    print("This demo shows realistic trading results")
    print("with the market cap tracking system")
    print("=" * 60)
    
    results = simple_portfolio_demo()
    
    print(f"\n" + "=" * 60)
    print("🎉 Simple Portfolio Demo completed!")
    print("\n💡 Key Insights:")
    print("   ✅ Realistic profit/loss scenarios")
    print("   ✅ Multiple exit strategy effectiveness")
    print("   ✅ Risk management with dip protection")
    print("   ✅ Portfolio diversification benefits")
    print("   ✅ Performance metrics and analysis")

if __name__ == "__main__":
    main()

