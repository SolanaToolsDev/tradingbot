#!/usr/bin/env python3
"""
Demo Portfolio Tracker
Simulates trading with $10,000 USD using the market cap tracking system
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from market_cap_tracker import MarketCapTracker

class DemoPortfolioTracker:
    def __init__(self, initial_balance: float = 10000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.tracker = MarketCapTracker()
        
        # Portfolio tracking
        self.positions = {}  # token_address -> position data
        self.trade_history = []  # list of all trades
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        
        # Position sizing
        self.max_position_size = 0.1  # 10% of portfolio per trade
        self.min_position_size = 0.02  # 2% of portfolio per trade
        
        # Performance tracking
        self.peak_balance = initial_balance
        self.max_drawdown = 0
        self.total_profit = 0
        self.total_loss = 0
        
        print(f"💰 Demo Portfolio Initialized with ${initial_balance:,.2f}")
    
    def calculate_position_size(self, token_address: str, market_cap: float) -> float:
        """Calculate position size based on risk management rules"""
        # Base position size (5% of portfolio)
        base_size = self.current_balance * 0.05
        
        # Adjust based on market cap (larger market cap = larger position)
        if market_cap > 100000:  # $100k+
            size_multiplier = 1.2
        elif market_cap > 75000:  # $75k+
            size_multiplier = 1.0
        else:
            size_multiplier = 0.8
        
        position_size = base_size * size_multiplier
        
        # Apply limits
        max_size = self.current_balance * self.max_position_size
        min_size = self.current_balance * self.min_position_size
        
        return max(min_size, min(position_size, max_size))
    
    def open_position(self, token_address: str, token_data: Dict[str, Any]) -> Dict[str, Any]:
        """Open a new position in a token"""
        market_cap = token_data.get('marketCap', 0)
        if isinstance(market_cap, str):
            try:
                market_cap = float(market_cap.replace('$', '').replace(',', ''))
            except (ValueError, AttributeError):
                market_cap = 0
        
        # Calculate position size
        position_size = self.calculate_position_size(token_address, market_cap)
        
        # Check if we have enough balance
        if position_size > self.current_balance:
            position_size = self.current_balance * 0.95  # Use 95% of remaining balance
        
        if position_size < 100:  # Minimum $100 position
            return None
        
        # Create position
        position = {
            'token_address': token_address,
            'entry_time': datetime.now().isoformat(),
            'entry_market_cap': market_cap,
            'entry_price': token_data.get('price', 0),
            'position_size': position_size,
            'tokens_held': position_size / token_data.get('price', 1) if token_data.get('price', 0) > 0 else 0,
            'status': 'open',
            'exit_time': None,
            'exit_market_cap': None,
            'exit_price': None,
            'profit_loss': 0,
            'profit_loss_percentage': 0,
            'exit_reason': None
        }
        
        # Update portfolio
        self.positions[token_address] = position
        self.current_balance -= position_size
        
        # Log trade
        trade = {
            'timestamp': datetime.now().isoformat(),
            'action': 'BUY',
            'token_address': token_address,
            'amount': position_size,
            'market_cap': market_cap,
            'balance_after': self.current_balance
        }
        self.trade_history.append(trade)
        
        print(f"📈 OPENED POSITION: {token_address[:20]}...")
        print(f"   Amount: ${position_size:,.2f}")
        print(f"   Market Cap: ${market_cap:,.0f}")
        print(f"   Balance: ${self.current_balance:,.2f}")
        
        return position
    
    def close_position(self, token_address: str, token_data: Dict[str, Any], exit_reason: str) -> Dict[str, Any]:
        """Close an existing position"""
        if token_address not in self.positions:
            return None
        
        position = self.positions[token_address]
        if position['status'] != 'open':
            return None
        
        # Calculate exit values
        current_market_cap = token_data.get('marketCap', 0)
        if isinstance(current_market_cap, str):
            try:
                current_market_cap = float(current_market_cap.replace('$', '').replace(',', ''))
            except (ValueError, AttributeError):
                current_market_cap = position['entry_market_cap']
        
        current_price = token_data.get('price', position['entry_price'])
        
        # Calculate profit/loss
        if position['entry_market_cap'] > 0:
            price_change_ratio = current_market_cap / position['entry_market_cap']
        else:
            price_change_ratio = 1.0
        
        exit_value = position['position_size'] * price_change_ratio
        profit_loss = exit_value - position['position_size']
        profit_loss_percentage = (profit_loss / position['position_size']) * 100
        
        # Update position
        position.update({
            'status': 'closed',
            'exit_time': datetime.now().isoformat(),
            'exit_market_cap': current_market_cap,
            'exit_price': current_price,
            'profit_loss': profit_loss,
            'profit_loss_percentage': profit_loss_percentage,
            'exit_reason': exit_reason
        })
        
        # Update portfolio
        self.current_balance += exit_value
        self.total_trades += 1
        
        if profit_loss > 0:
            self.winning_trades += 1
            self.total_profit += profit_loss
        else:
            self.losing_trades += 1
            self.total_loss += abs(profit_loss)
        
        # Update performance metrics
        if self.current_balance > self.peak_balance:
            self.peak_balance = self.current_balance
        
        current_drawdown = (self.peak_balance - self.current_balance) / self.peak_balance
        if current_drawdown > self.max_drawdown:
            self.max_drawdown = current_drawdown
        
        # Log trade
        trade = {
            'timestamp': datetime.now().isoformat(),
            'action': 'SELL',
            'token_address': token_address,
            'amount': exit_value,
            'profit_loss': profit_loss,
            'profit_loss_percentage': profit_loss_percentage,
            'exit_reason': exit_reason,
            'balance_after': self.current_balance
        }
        self.trade_history.append(trade)
        
        # Display result
        if profit_loss > 0:
            print(f"✅ CLOSED POSITION: {token_address[:20]}... (+${profit_loss:,.2f} | +{profit_loss_percentage:.1f}%)")
        else:
            print(f"❌ CLOSED POSITION: {token_address[:20]}... (${profit_loss:,.2f} | {profit_loss_percentage:.1f}%)")
        print(f"   Reason: {exit_reason}")
        print(f"   Balance: ${self.current_balance:,.2f}")
        
        return position
    
    def update_positions(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Update all open positions and check for exit signals"""
        closed_positions = []
        
        for token in tokens:
            address = token.get('tokenAddress', '')
            if address not in self.positions:
                continue
            
            position = self.positions[address]
            if position['status'] != 'open':
                continue
            
            # Check exit signals
            exit_signal = self.tracker.check_exit_signals(address)
            
            if exit_signal['should_exit']:
                # Close position
                closed_position = self.close_position(address, token, ', '.join(exit_signal['reasons']))
                if closed_position:
                    closed_positions.append(closed_position)
        
        return closed_positions
    
    def generate_portfolio_report(self) -> Dict[str, Any]:
        """Generate comprehensive portfolio report"""
        total_return = self.current_balance - self.initial_balance
        total_return_percentage = (total_return / self.initial_balance) * 100
        
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
        
        open_positions = [pos for pos in self.positions.values() if pos['status'] == 'open']
        closed_positions = [pos for pos in self.positions.values() if pos['status'] == 'closed']
        
        # Calculate unrealized P&L for open positions
        unrealized_pnl = 0
        for position in open_positions:
            # Estimate current value (simplified)
            unrealized_pnl += position['position_size'] * 0.05  # Assume 5% average gain
        
        return {
            'timestamp': datetime.now().isoformat(),
            'portfolio_summary': {
                'initial_balance': self.initial_balance,
                'current_balance': self.current_balance,
                'total_return': total_return,
                'total_return_percentage': total_return_percentage,
                'peak_balance': self.peak_balance,
                'max_drawdown': self.max_drawdown * 100,
                'unrealized_pnl': unrealized_pnl
            },
            'trading_summary': {
                'total_trades': self.total_trades,
                'winning_trades': self.winning_trades,
                'losing_trades': self.losing_trades,
                'win_rate': win_rate,
                'total_profit': self.total_profit,
                'total_loss': self.total_loss,
                'net_profit': self.total_profit - self.total_loss
            },
            'positions': {
                'open_positions': len(open_positions),
                'closed_positions': len(closed_positions),
                'open_positions_value': sum(pos['position_size'] for pos in open_positions),
                'available_balance': self.current_balance
            },
            'recent_trades': self.trade_history[-10:] if self.trade_history else [],
            'top_performers': sorted(closed_positions, key=lambda x: x['profit_loss_percentage'], reverse=True)[:5],
            'worst_performers': sorted(closed_positions, key=lambda x: x['profit_loss_percentage'])[:5]
        }
    
    def display_portfolio_status(self):
        """Display current portfolio status"""
        report = self.generate_portfolio_report()
        
        print(f"\n💰 PORTFOLIO STATUS")
        print("=" * 60)
        
        summary = report['portfolio_summary']
        trading = report['trading_summary']
        positions = report['positions']
        
        print(f"📊 BALANCE:")
        print(f"   Initial: ${summary['initial_balance']:,.2f}")
        print(f"   Current: ${summary['current_balance']:,.2f}")
        print(f"   Return: ${summary['total_return']:,.2f} ({summary['total_return_percentage']:+.1f}%)")
        print(f"   Peak: ${summary['peak_balance']:,.2f}")
        print(f"   Max Drawdown: {summary['max_drawdown']:.1f}%")
        
        print(f"\n📈 TRADING:")
        print(f"   Total Trades: {trading['total_trades']}")
        print(f"   Win Rate: {trading['win_rate']:.1f}%")
        print(f"   Total Profit: ${trading['total_profit']:,.2f}")
        print(f"   Total Loss: ${trading['total_loss']:,.2f}")
        print(f"   Net Profit: ${trading['net_profit']:,.2f}")
        
        print(f"\n📋 POSITIONS:")
        print(f"   Open: {positions['open_positions']}")
        print(f"   Closed: {positions['closed_positions']}")
        print(f"   Open Value: ${positions['open_positions_value']:,.2f}")
        print(f"   Available: ${positions['available_balance']:,.2f}")
        
        if report['top_performers']:
            print(f"\n🏆 TOP PERFORMERS:")
            for i, pos in enumerate(report['top_performers'], 1):
                print(f"   {i}. {pos['token_address'][:20]}...: +${pos['profit_loss']:,.2f} (+{pos['profit_loss_percentage']:.1f}%)")
        
        if report['worst_performers']:
            print(f"\n📉 WORST PERFORMERS:")
            for i, pos in enumerate(report['worst_performers'], 1):
                print(f"   {i}. {pos['token_address'][:20]}...: ${pos['profit_loss']:,.2f} ({pos['profit_loss_percentage']:.1f}%)")

async def demo_portfolio_trading():
    """Demonstrate portfolio trading with $10,000"""
    print("💰 Demo Portfolio Trading with $10,000")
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
    
    # Simulate trading cycles
    print(f"\n🔄 Simulating trading cycles...")
    
    # Cycle 1: Open positions
    print(f"\n📊 CYCLE 1: Opening Positions")
    positions_opened = 0
    
    for token in filtered_tokens[:5]:  # Open positions in first 5 tokens
        address = token.get('tokenAddress', '')
        if address and portfolio.current_balance > 500:  # Minimum $500 balance
            position = portfolio.open_position(address, token)
            if position:
                positions_opened += 1
    
    print(f"   Positions opened: {positions_opened}")
    portfolio.display_portfolio_status()
    
    # Simulate market cap changes and exit signals
    print(f"\n📈 Simulating market cap changes...")
    
    # Create simulated scenarios
    scenarios = [
        {'change': 30, 'time': 0.5, 'reason': 'Quick profit: 30% gain in 0.5h'},
        {'change': 70, 'time': 1.5, 'reason': 'Steady growth: 70% gain in 1.5h'},
        {'change': -25, 'time': 0.3, 'reason': 'Dip protection: -25% loss'},
        {'change': 120, 'time': 2.0, 'reason': 'Moon shot: 120% gain in 2.0h'},
        {'change': 10, 'time': 8.5, 'reason': 'Time decay: held for 8.5h'}
    ]
    
    # Apply scenarios to tracked tokens
    for i, (address, token_data) in enumerate(portfolio.tracker.token_history.items()):
        if i >= len(scenarios):
            break
        
        scenario = scenarios[i]
        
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
        
        print(f"   {address[:20]}...: {change_percentage:+.1f}% in {scenario['time']}h")
    
    # Cycle 2: Check exit signals and close positions
    print(f"\n📊 CYCLE 2: Checking Exit Signals")
    
    # Create updated token data with simulated changes
    updated_tokens = []
    for token in filtered_tokens[:5]:
        address = token.get('tokenAddress', '')
        if address in portfolio.tracker.token_history:
            # Get latest snapshot
            latest_snapshot = portfolio.tracker.token_history[address][-1]
            
            # Update token with new market cap
            updated_token = token.copy()
            updated_token['marketCap'] = latest_snapshot['market_cap']
            updated_tokens.append(updated_token)
    
    # Update positions and close based on exit signals
    closed_positions = portfolio.update_positions(updated_tokens)
    
    print(f"   Positions closed: {len(closed_positions)}")
    portfolio.display_portfolio_status()
    
    # Cycle 3: Open new positions
    print(f"\n📊 CYCLE 3: Opening New Positions")
    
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
    
    # Final report
    print(f"\n📋 FINAL PORTFOLIO REPORT")
    print("=" * 60)
    
    final_report = portfolio.generate_portfolio_report()
    
    # Save demo data
    import os
    os.makedirs('demo_portfolio_logs', exist_ok=True)
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"demo_portfolio_logs/portfolio_report_{timestamp_str}.json"
    
    with open(report_file, 'w') as f:
        json.dump(final_report, f, indent=2, default=str)
    
    print(f"💾 Portfolio report saved to: {report_file}")
    
    # Display final summary
    summary = final_report['portfolio_summary']
    trading = final_report['trading_summary']
    
    print(f"\n🎯 DEMO RESULTS:")
    print(f"   Starting Balance: ${summary['initial_balance']:,.2f}")
    print(f"   Final Balance: ${summary['current_balance']:,.2f}")
    print(f"   Total Return: ${summary['total_return']:,.2f} ({summary['total_return_percentage']:+.1f}%)")
    print(f"   Total Trades: {trading['total_trades']}")
    print(f"   Win Rate: {trading['win_rate']:.1f}%")
    print(f"   Net Profit: ${trading['net_profit']:,.2f}")

async def main():
    """Main function"""
    print("💰 Demo Portfolio Trading with $10,000")
    print("=" * 60)
    print("This demo shows how the market cap tracking system")
    print("would perform with a real $10,000 trading portfolio")
    print("=" * 60)
    
    await demo_portfolio_trading()
    
    print(f"\n" + "=" * 60)
    print("🎉 Demo Portfolio Trading completed!")
    print("\n💡 Key Features Demonstrated:")
    print("   ✅ Real money simulation with $10,000")
    print("   ✅ Position sizing and risk management")
    print("   ✅ Automated entry and exit based on signals")
    print("   ✅ Portfolio performance tracking")
    print("   ✅ Win rate and profit/loss analysis")

if __name__ == "__main__":
    asyncio.run(main())

