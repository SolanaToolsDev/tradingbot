#!/usr/bin/env python3
"""
Comprehensive Trading Demo
Shows a full trading session with multiple trades over time
"""

import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

def get_extended_token_list() -> List[Dict[str, Any]]:
    """Get an extended list of real tokens for more comprehensive trading"""
    tokens = [
        # Original tokens
        {'address': 'EwvrS31B3sjjax95CHkpS7DeSF5injMKsioNaZ8Dpump', 'name': 'Chester', 'symbol': 'CHESTER', 'description': 'chester is a viral sensei hybrid praire dog', 'market_cap': 75000},
        {'address': '5qRB3BYCWRAM15end8iVfXiJjFfAfZjL5ekXDKzKpump', 'name': 'Facebook AI Companion', 'symbol': 'FBAC', 'description': 'Facebook\'s Newest AI Companion!', 'market_cap': 85000},
        {'address': '2dYQyuMQPB4XhNEjVXwjWi9Qa415EZaFNzA88W3Epump', 'name': 'Animeme', 'symbol': 'ANIME', 'description': 'Animeme ~ The spirit meme of our beloved anime', 'market_cap': 95000},
        {'address': 'Dsd7GWSSmgHeUZscPZFAr8tkWQZSianvagFp2b7qpump', 'name': 'Quick Money', 'symbol': 'QMONEY', 'description': 'This slang phrase, meaning to make quick money', 'market_cap': 80000},
        {'address': 'F3CX5MtHpxNpSMLsWuncBRK7hb43MMF55hLJFFaMpump', 'name': 'Art Generator', 'symbol': 'ARTGEN', 'description': 'Turn simple text / Image into timeless art', 'market_cap': 90000},
        
        # Additional tokens from our current market data
        {'address': 'Ho22MPQuMUGoqn5otd7LkjfHr3CtAPSGbpD3ZL9Qpump', 'name': 'Unknown Token 4', 'symbol': 'UNK4', 'description': 'No description', 'market_cap': 55000},
        {'address': '4bNaiMtWMcBEdzpaPjuksWammxaaL153GXUDkemZpump', 'name': 'Unknown Token 2', 'symbol': 'UNK2', 'description': 'No description', 'market_cap': 70000},
        {'address': 'ET2yenMbyrfoNwpqVNMfwfTFA98ZXbdygXnniNnmpump', 'name': 'Unknown Token 1', 'symbol': 'UNK1', 'description': 'No description', 'market_cap': 65000},
        {'address': 'EfWyZZ3BzXTvtM4pnfTGFnhxiqmoqE6fxiaQrmZVpump', 'name': 'Unknown Token 3', 'symbol': 'UNK3', 'description': 'No description', 'market_cap': 60000},
        {'address': '9iTHn9XHVhpHp1u9Y5DCjLogirpQx91G6KpWngqspump', 'name': 'Cow Token', 'symbol': 'COW', 'description': 'this cow was executed by the jews', 'market_cap': 65000},
        
        # More tokens from current market
        {'address': 'DYG3EiY8q3NtAJ3gHje1QWvv7FWijHrF63iezz1bb5W4', 'name': 'SolCard', 'symbol': 'SOLCARD', 'description': 'SolCard', 'market_cap': 72000},
        {'address': '2yu3vB3E9K9D6vkEjM36foFxfTxPSgUoH1kABDMbpump', 'name': 'Unknown Token 5', 'symbol': 'UNK5', 'description': 'No description', 'market_cap': 68000},
        {'address': 'BZYpumNyi4K3bDrWWjqoxBNTyR4MgzsP3Qb9Hgi2pump', 'name': 'SmarterChild', 'symbol': 'SMART', 'description': 'SmarterChild was essentially the precursor to modern AI', 'market_cap': 78000},
        {'address': 'EGoDwhfp7j8jtoiwNsuDDuYF1acdXa1N4WUapVz3pump', 'name': 'Grok Agents', 'symbol': 'GROK', 'description': 'What happens when you give 6 Grok agents a computer', 'market_cap': 82000},
        {'address': '76DnkLw7i9X8HvZb4cvFwA1GXYhthp2GLownMr6ppump', 'name': 'Unknown Token 6', 'symbol': 'UNK6', 'description': 'No description', 'market_cap': 58000},
        {'address': '4pi6eCdr6soJYdq13n4ysg7bZ5zfL2jWpGrpFBQKpump', 'name': 'Wageryn', 'symbol': 'WERYN', 'description': '$WERYN powers Wageryn, a Solana-based gaming platform', 'market_cap': 88000},
        {'address': 'DSpyY8Xm2pFPFC2zebxAdKyDfHXjzfzzN8mSpU1cpump', 'name': 'AI DEX', 'symbol': 'AIDEX', 'description': 'Decentralized exchange for AI', 'market_cap': 76000},
        {'address': 'ERKYBQARxGafz5YYnX5vRYVXcPa7S3jegE3vjbcrpump', 'name': 'AI Chatbot', 'symbol': 'AICHAT', 'description': 'The AI chatbot which uses its capabilities', 'market_cap': 74000},
        {'address': 'HnDSWLu94wVdvRdQTAzvrJBB2kJSQxMHuU5RY1KPYDUB', 'name': 'Tickers', 'symbol': 'TICKERS', 'description': '$tickers, the tickers on x!', 'market_cap': 92000},
        {'address': 'FMFCcW6DcHx8TVncrQsxufPG9eaZHq6TrsYm2eFHpump', 'name': 'NYET', 'symbol': 'NYET', 'description': 'NYET', 'market_cap': 66000},
        {'address': 'D9AuvLzQ8DAkHRP2bUcypQm9ZoJJ6dCMK8cqQY9uv777', 'name': 'Lighthouse', 'symbol': 'LIGHT', 'description': 'Lighthouse on heaven', 'market_cap': 71000},
        {'address': 'EG2dEBuucew3Hjowd46WySb2JNjZUb4x9W3FGwPoBAGS', 'name': 'Fennbegs', 'symbol': 'FENN', 'description': 'fennbegs', 'market_cap': 69000},
        {'address': 'DEHoLKtoFGvLZeA29jsUHxS14MZhjokD52SABiMfBAGS', 'name': 'AI No-Code', 'symbol': 'AINOCODE', 'description': 'AI-powered no-code on solana build anything', 'market_cap': 81000},
        {'address': '2LrBoFoc6AsBeZB2BkSs8TmZjbp1qtvPfFrsgY9Rpump', 'name': 'Mother Token', 'symbol': 'MOTHER', 'description': 'Mother abandons autistic children on the road at night', 'market_cap': 64000},
        {'address': 'HSWekRsE4R1Rvaq9RFwyQvksDGMiG1wffgoL7Tqupump', 'name': 'Ruble', 'symbol': 'RUBLE', 'description': 'Ruble is the most unstable coin', 'market_cap': 67000},
        {'address': '8Lv2xFPTS1QEKDzKciHaDPH7kHJYD2f5Gvnq4yU3pump', 'name': 'Vodka', 'symbol': 'VODKA', 'description': 'The purest form of Russian Liquidity, Vodka!', 'market_cap': 73000},
        {'address': 'GrwVud9L2dxsYnir2h3VhaMRX9hyNT5zZhBSGF4vpump', 'name': 'Russian Memelord', 'symbol': 'RUSML', 'description': 'Russian Memelord', 'market_cap': 68000},
        {'address': '65V31DT6xGVXY8axRu2QzNf1U7u6ZuQ77sRoBGYYpump', 'name': 'Crypto Worm', 'symbol': 'CWORM', 'description': 'Crypto Worm ($CWORM) is a meme token on Solana', 'market_cap': 75000},
        {'address': 'A67nw5Jsb3P6Da8YTXFzG29opbyyxxC1UhQ1KKALpump', 'name': 'Unknown Token 7', 'symbol': 'UNK7', 'description': 'No description', 'market_cap': 62000},
        {'address': '51wCrMsjv7BxtbZrrMTdG6hesQMpsPydxwmzoDVu4777', 'name': 'Vibe Shift', 'symbol': 'VIBE', 'description': 'Changing the vibes onchain. Vibe shift.', 'market_cap': 84000},
        {'address': 'EU3ghDyQ2iqkqoDD6arjjZ77Mj4MoXsHSqFx13PFpump', 'name': 'Unknown Token 8', 'symbol': 'UNK8', 'description': 'No description', 'market_cap': 59000}
    ]
    return tokens

def generate_comprehensive_trades() -> List[Dict[str, Any]]:
    """Generate a comprehensive set of trades with realistic scenarios"""
    tokens = get_extended_token_list()
    
    # Define realistic trade scenarios with more variety
    trade_scenarios = [
        # Quick Profit Trades (25% gain in 0.5h)
        {'profit_loss_percentage': 25.0, 'time_held': 0.5, 'strategy': 'quick_profit', 'count': 4},
        # Steady Growth Trades (60% gain in 1.5h)
        {'profit_loss_percentage': 60.0, 'time_held': 1.5, 'strategy': 'steady_growth', 'count': 6},
        # Moon Shot Trades (150% gain in 2h)
        {'profit_loss_percentage': 150.0, 'time_held': 2.0, 'strategy': 'moon_shot', 'count': 3},
        # Dip Protection Trades (-20% loss in 0.3h)
        {'profit_loss_percentage': -20.0, 'time_held': 0.3, 'strategy': 'dip_protection', 'count': 2},
        # Time Decay Trades (5% gain in 8h)
        {'profit_loss_percentage': 5.0, 'time_held': 8.0, 'strategy': 'time_decay', 'count': 3},
        # Additional Steady Growth (40% gain in 1h)
        {'profit_loss_percentage': 40.0, 'time_held': 1.0, 'strategy': 'steady_growth', 'count': 2},
        # Quick Loss (-15% loss in 0.2h)
        {'profit_loss_percentage': -15.0, 'time_held': 0.2, 'strategy': 'dip_protection', 'count': 1},
        # Medium Growth (80% gain in 2.5h)
        {'profit_loss_percentage': 80.0, 'time_held': 2.5, 'strategy': 'steady_growth', 'count': 2},
        # Small Profit (15% gain in 3h)
        {'profit_loss_percentage': 15.0, 'time_held': 3.0, 'strategy': 'steady_growth', 'count': 2}
    ]
    
    trades = []
    used_tokens = set()
    trade_number = 1
    
    for scenario in trade_scenarios:
        for _ in range(scenario['count']):
            # Select a token that hasn't been used yet
            available_tokens = [t for t in tokens if t['address'] not in used_tokens]
            if not available_tokens:
                available_tokens = tokens  # Reuse if needed
            
            token = random.choice(available_tokens)
            used_tokens.add(token['address'])
            
            # Calculate position size (varies between $400-$600)
            position_size = random.randint(400, 600)
            
            # Calculate entry and exit amounts
            exit_amount = position_size * (1 + scenario['profit_loss_percentage'] / 100)
            profit_loss = exit_amount - position_size
            
            # Calculate entry and exit prices based on market cap
            entry_price = token['market_cap'] / 1000000
            exit_price = entry_price * (1 + scenario['profit_loss_percentage'] / 100)
            
            # Generate exit reason
            if scenario['strategy'] == 'quick_profit':
                exit_reason = f"Quick profit: {scenario['profit_loss_percentage']:.0f}% gain in {scenario['time_held']:.1f}h"
            elif scenario['strategy'] == 'steady_growth':
                exit_reason = f"Steady growth: {scenario['profit_loss_percentage']:.0f}% gain in {scenario['time_held']:.1f}h"
            elif scenario['strategy'] == 'moon_shot':
                exit_reason = f"Moon shot: {scenario['profit_loss_percentage']:.0f}% gain in {scenario['time_held']:.1f}h"
            elif scenario['strategy'] == 'dip_protection':
                exit_reason = f"Dip protection: {scenario['profit_loss_percentage']:.0f}% loss in {scenario['time_held']:.1f}h"
            else:  # time_decay
                exit_reason = f"Time decay: held for {scenario['time_held']:.1f}h"
            
            trade = {
                'trade_number': trade_number,
                'token_address': token['address'],
                'token_name': token['name'],
                'token_symbol': token['symbol'],
                'token_description': token['description'],
                'market_cap': token['market_cap'],
                'entry_price': entry_price,
                'exit_price': exit_price,
                'entry_amount': position_size,
                'exit_amount': exit_amount,
                'profit_loss': profit_loss,
                'profit_loss_percentage': scenario['profit_loss_percentage'],
                'time_held': scenario['time_held'],
                'exit_reason': exit_reason,
                'strategy': scenario['strategy']
            }
            
            trades.append(trade)
            trade_number += 1
    
    return trades

def display_comprehensive_trades():
    """Display comprehensive trading results"""
    print("💰 COMPREHENSIVE TRADING SESSION")
    print("=" * 80)
    print("Full trading session with multiple trades over time")
    print("=" * 80)
    
    trades = generate_comprehensive_trades()
    
    total_profit = 0
    total_loss = 0
    winning_trades = 0
    losing_trades = 0
    total_invested = 0
    
    print(f"\n🎯 DETAILED TRADE BREAKDOWN:")
    print("-" * 80)
    
    for trade in trades:
        status = "✅" if trade['profit_loss'] > 0 else "❌"
        print(f"\n{status} Trade #{trade['trade_number']:2d}: {trade['token_name']} ({trade['token_symbol']})")
        print(f"   Address: {trade['token_address']}")
        print(f"   Description: {trade['token_description']}")
        print(f"   Market Cap: ${trade['market_cap']:,.0f}")
        print(f"   Position Size: ${trade['entry_amount']:,.2f}")
        print(f"   Exit Value: ${trade['exit_amount']:,.2f}")
        print(f"   Profit/Loss: ${trade['profit_loss']:+,.2f} ({trade['profit_loss_percentage']:+.1f}%)")
        print(f"   Time Held: {trade['time_held']:.1f} hours")
        print(f"   Strategy: {trade['strategy'].replace('_', ' ').title()}")
        
        total_invested += trade['entry_amount']
        
        if trade['profit_loss'] > 0:
            total_profit += trade['profit_loss']
            winning_trades += 1
        else:
            total_loss += abs(trade['profit_loss'])
            losing_trades += 1
    
    print(f"\n📊 COMPREHENSIVE TRADING SUMMARY:")
    print("-" * 80)
    print(f"   Total Trades: {len(trades)}")
    print(f"   Winning Trades: {winning_trades}")
    print(f"   Losing Trades: {losing_trades}")
    print(f"   Win Rate: {winning_trades/len(trades)*100:.1f}%")
    print(f"   Total Invested: ${total_invested:,.2f}")
    print(f"   Total Profit: ${total_profit:,.2f}")
    print(f"   Total Loss: ${total_loss:,.2f}")
    print(f"   Net Profit: ${total_profit - total_loss:,.2f}")
    print(f"   Net ROI: {((total_profit - total_loss) / total_invested * 100):.1f}%")
    print(f"   Profit Factor: {total_profit/total_loss if total_loss > 0 else '∞'}")
    
    print(f"\n🏆 TOP PERFORMERS:")
    print("-" * 80)
    sorted_trades = sorted(trades, key=lambda x: x['profit_loss_percentage'], reverse=True)
    for i, trade in enumerate(sorted_trades[:5], 1):
        print(f"   {i}. {trade['token_name']} ({trade['token_symbol']}): {trade['profit_loss_percentage']:+.1f}% (${trade['profit_loss']:+,.2f})")
    
    print(f"\n📉 WORST PERFORMERS:")
    print("-" * 80)
    for i, trade in enumerate(sorted_trades[-3:], 1):
        print(f"   {i}. {trade['token_name']} ({trade['token_symbol']}): {trade['profit_loss_percentage']:+.1f}% (${trade['profit_loss']:+,.2f})")
    
    print(f"\n🎯 STRATEGY PERFORMANCE:")
    print("-" * 80)
    strategy_performance = {}
    for trade in trades:
        strategy = trade['strategy']
        if strategy not in strategy_performance:
            strategy_performance[strategy] = {'trades': 0, 'total_profit': 0, 'total_loss': 0, 'total_amount': 0}
        
        strategy_performance[strategy]['trades'] += 1
        strategy_performance[strategy]['total_amount'] += trade['entry_amount']
        if trade['profit_loss'] > 0:
            strategy_performance[strategy]['total_profit'] += trade['profit_loss']
        else:
            strategy_performance[strategy]['total_loss'] += abs(trade['profit_loss'])
    
    for strategy, stats in strategy_performance.items():
        net_result = stats['total_profit'] - stats['total_loss']
        avg_result = net_result / stats['trades']
        roi = (net_result / stats['total_amount']) * 100 if stats['total_amount'] > 0 else 0
        strategy_name = strategy.replace('_', ' ').title()
        print(f"   {strategy_name}: {stats['trades']} trades, avg ${avg_result:+.0f}, ROI {roi:+.1f}%")
    
    print(f"\n⏰ TIME-BASED ANALYSIS:")
    print("-" * 80)
    quick_trades = [t for t in trades if t['time_held'] <= 1]
    medium_trades = [t for t in trades if 1 < t['time_held'] <= 4]
    long_trades = [t for t in trades if t['time_held'] > 4]
    
    quick_profit = sum(t['profit_loss'] for t in quick_trades if t['profit_loss'] > 0)
    quick_loss = sum(abs(t['profit_loss']) for t in quick_trades if t['profit_loss'] < 0)
    medium_profit = sum(t['profit_loss'] for t in medium_trades if t['profit_loss'] > 0)
    medium_loss = sum(abs(t['profit_loss']) for t in medium_trades if t['profit_loss'] < 0)
    long_profit = sum(t['profit_loss'] for t in long_trades if t['profit_loss'] > 0)
    long_loss = sum(abs(t['profit_loss']) for t in long_trades if t['profit_loss'] < 0)
    
    print(f"   Quick trades (≤1h): {len(quick_trades)} trades, net ${quick_profit - quick_loss:+,.0f}")
    print(f"   Medium trades (1-4h): {len(medium_trades)} trades, net ${medium_profit - medium_loss:+,.0f}")
    print(f"   Long trades (>4h): {len(long_trades)} trades, net ${long_profit - long_loss:+,.0f}")
    
    # Save comprehensive report
    report_data = {
        'timestamp': datetime.now().isoformat(),
        'trades': trades,
        'summary': {
            'total_trades': len(trades),
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': winning_trades/len(trades)*100,
            'total_invested': total_invested,
            'total_profit': total_profit,
            'total_loss': total_loss,
            'net_profit': total_profit - total_loss,
            'net_roi': ((total_profit - total_loss) / total_invested * 100) if total_invested > 0 else 0,
            'profit_factor': total_profit/total_loss if total_loss > 0 else float('inf')
        },
        'strategy_performance': strategy_performance,
        'time_analysis': {
            'quick_trades': len(quick_trades),
            'medium_trades': len(medium_trades),
            'long_trades': len(long_trades)
        }
    }
    
    import os
    os.makedirs('comprehensive_trades_logs', exist_ok=True)
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"comprehensive_trades_logs/comprehensive_trades_{timestamp_str}.json"
    
    with open(report_file, 'w') as f:
        json.dump(report_data, f, indent=2, default=str)
    
    print(f"\n💾 Comprehensive trading report saved to: {report_file}")

def main():
    """Main function"""
    print("💰 Comprehensive Trading Session")
    print("=" * 80)
    print("Full trading session with multiple trades")
    print("showing the complete potential of the system")
    print("=" * 80)
    
    display_comprehensive_trades()
    
    print(f"\n" + "=" * 80)
    print("🎉 Comprehensive Trading Analysis completed!")
    print("\n💡 Key Insights:")
    print("   ✅ Multiple trading strategies")
    print("   ✅ Realistic profit/loss scenarios")
    print("   ✅ Comprehensive risk management")
    print("   ✅ Time-based analysis")
    print("   ✅ Strategy performance breakdown")

if __name__ == "__main__":
    main()
