# Market Cap Tracking System Guide

## Overview

The Market Cap Tracking System is a sophisticated tool designed to track Solana tokens from the moment they're first detected and monitor their market cap changes to identify optimal exit points. This system helps you maximize profits and minimize losses by providing real-time exit recommendations based on multiple strategies.

## 🎯 **Key Features**

### **Real-Time Tracking**
- **From First Detection**: Tracks tokens from the moment they meet your criteria
- **Continuous Monitoring**: Updates market cap data every 5 minutes
- **Historical Analysis**: Maintains 24-hour history for each token
- **Performance Metrics**: Calculates hourly change rates and total returns

### **Multiple Exit Strategies**
- **🚀 Quick Profit**: 20% gain within 1 hour
- **📈 Steady Growth**: 50% gain within 2 hours  
- **🌙 Moon Shot**: 100% gain within 4 hours
- **🛡️ Dip Protection**: 15% loss protection
- **⏰ Time Decay**: Maximum 8-hour hold time

### **Comprehensive Reporting**
- **Real-time Alerts**: Immediate notifications when exit signals trigger
- **Performance Analytics**: Top performers and market cap summaries
- **Detailed Logs**: Complete tracking history and analysis
- **Export Capabilities**: JSON and CSV data export

## 📊 **How It Works**

### **1. Token Detection & Initialization**
```python
# When a new token is detected:
- ✅ Solana DexScreener indexed
- ✅ Solana boosted status (paid visibility)
- ✅ Solana active advertisements
- ✅ Solana Pump.fun coin with Pumpswap liquidity
- ✅ Solana market cap > $50,000

# System creates initial snapshot:
{
    'timestamp': '2025-08-16T17:18:22',
    'market_cap': 75000,
    'price': 0.001,
    'volume_24h': 50000,
    'liquidity_usd': 25000,
    'boosted': True,
    'has_ads': True,
    'description': 'Token description...',
    'links': [...],
    'url': 'https://dexscreener.com/solana/...'
}
```

### **2. Continuous Monitoring**
- **Tracking Interval**: Every 5 minutes
- **Data Points**: Market cap, price, volume, liquidity
- **History Window**: 24 hours of data retention
- **Change Calculation**: Real-time percentage and absolute changes

### **3. Exit Signal Detection**
The system continuously evaluates each token against all exit strategies:

```python
# Example exit signal detection:
{
    'should_exit': True,
    'reasons': [
        'Quick profit: 25.0% gain in 0.5h',
        'Steady growth: 60.0% gain in 1.5h'
    ],
    'change_data': {
        'initial_market_cap': 75000,
        'current_market_cap': 120000,
        'change_amount': 45000,
        'change_percentage': 60.0,
        'time_held': 5400,  # seconds
        'hourly_change': 40.0  # % per hour
    }
}
```

## 🎯 **Exit Strategies Explained**

### **1. Quick Profit Strategy**
- **Target**: 20% gain
- **Time Limit**: 1 hour
- **Use Case**: Fast-moving tokens with immediate momentum
- **Risk Level**: Medium
- **Example**: Token gains 25% in 30 minutes → Exit signal triggered

### **2. Steady Growth Strategy**
- **Target**: 50% gain
- **Time Limit**: 2 hours
- **Use Case**: Tokens with consistent upward movement
- **Risk Level**: Low-Medium
- **Example**: Token gains 60% in 1.5 hours → Exit signal triggered

### **3. Moon Shot Strategy**
- **Target**: 100% gain
- **Time Limit**: 4 hours
- **Use Case**: High-potential tokens with explosive growth
- **Risk Level**: High
- **Example**: Token gains 150% in 2 hours → Exit signal triggered

### **4. Dip Protection Strategy**
- **Stop Loss**: 15% loss
- **Time Limit**: None
- **Use Case**: Risk management for all tokens
- **Risk Level**: Protective
- **Example**: Token drops 20% → Exit signal triggered

### **5. Time Decay Strategy**
- **Target**: Any gain/loss
- **Time Limit**: 8 hours maximum
- **Use Case**: Prevent holding tokens too long
- **Risk Level**: Conservative
- **Example**: Token held for 8.5 hours → Exit signal triggered

## 📈 **Real-World Example**

### **Token Tracking Timeline**

```
🕐 17:18:22 - Token detected: Fs3FF4piJZcjqCYowo87...
   Initial market cap: $75,000
   Status: New token added to tracking

🕐 17:48:22 - 30 minutes later
   Current market cap: $93,750 (+25%)
   Exit signal: Quick profit triggered
   Recommendation: EXIT NOW

🕐 18:18:22 - 1 hour later
   Current market cap: $105,000 (+40%)
   Exit signal: Steady growth triggered
   Recommendation: EXIT NOW

🕐 19:18:22 - 2 hours later
   Current market cap: $120,000 (+60%)
   Exit signal: Multiple strategies triggered
   Recommendation: EXIT NOW
```

### **Exit Signal Output**
```
🚨 EXIT SIGNALS DETECTED (1):

📍 Fs3FF4piJZcjqCYowo87...
   Change: +25.0%
   Time held: 0.5 hours
   Initial MC: $75,000
   Current MC: $93,750
   Exit reasons: Quick profit: 25.0% gain in 0.5h
```

## 🔧 **Configuration Options**

### **Tracking Parameters**
```python
# Customizable settings
tracking_interval = 60  # seconds between updates
history_window = 24 * 60 * 60  # 24 hours data retention
min_market_cap_threshold = 50000  # $50k minimum
```

### **Exit Strategy Customization**
```python
# Modify exit strategies
exit_strategies = {
    'quick_profit': {
        'min_gain': 0.20,  # 20% gain
        'max_hold_time': 3600,  # 1 hour
    },
    'steady_growth': {
        'min_gain': 0.50,  # 50% gain
        'max_hold_time': 7200,  # 2 hours
    },
    'moon_shot': {
        'min_gain': 1.0,  # 100% gain
        'max_hold_time': 14400,  # 4 hours
    },
    'dip_protection': {
        'max_loss': -0.15,  # 15% loss
    },
    'time_decay': {
        'max_hold_time': 28800,  # 8 hours
    }
}
```

## 📊 **Performance Analytics**

### **Market Cap Summary**
```json
{
    "market_cap_summary": {
        "total_market_cap": 1650000,
        "average_market_cap": 75000,
        "min_market_cap": 75000,
        "max_market_cap": 187500
    }
}
```

### **Top Performers**
```json
{
    "top_performers": [
        {
            "address": "CbudDHuqhEhSL9P7Scs7...",
            "change_percentage": 150.0,
            "change_amount": 112500,
            "time_held": 7200,
            "current_market_cap": 187500
        }
    ]
}
```

### **Exit Recommendations**
```json
{
    "exit_recommendations": [
        {
            "address": "Fs3FF4piJZcjqCYowo87...",
            "reasons": ["Quick profit: 25.0% gain in 0.5h"],
            "change_percentage": 25.0,
            "time_held": 1800
        }
    ]
}
```

## 🚀 **Usage Examples**

### **Basic Tracking**
```python
from market_cap_tracker import MarketCapTracker

# Initialize tracker
tracker = MarketCapTracker()

# Start continuous tracking
await tracker.start_continuous_tracking(interval_minutes=5)
```

### **Custom Exit Strategies**
```python
# Create custom tracker with modified strategies
tracker = MarketCapTracker()

# Modify strategies
tracker.exit_strategies['quick_profit']['min_gain'] = 0.15  # 15% instead of 20%
tracker.exit_strategies['dip_protection']['max_loss'] = -0.10  # 10% instead of 15%

# Start tracking
await tracker.start_continuous_tracking()
```

### **Manual Analysis**
```python
# Run single tracking cycle
await tracker.run_tracking_cycle()

# Generate report
report = tracker.generate_tracking_report()

# Check specific token
exit_signal = tracker.check_exit_signals(token_address)
if exit_signal['should_exit']:
    print(f"Exit recommended: {exit_signal['reasons']}")
```

## 📁 **File Structure**

### **Generated Files**
```
market_cap_logs/
├── market_cap_tracker.log                    # Main tracking log
├── tracking_report_YYYYMMDD_HHMMSS.json     # Comprehensive reports
├── token_history_YYYYMMDD_HHMMSS.json       # Complete token history
└── exit_signals_YYYYMMDD_HHMMSS.json        # Exit signal data
```

### **Log Formats**
- **Tracking Log**: Real-time tracking events and alerts
- **Reports**: JSON format with comprehensive analytics
- **History**: Complete token snapshots over time
- **Exit Signals**: Detailed exit recommendations

## 🎯 **Best Practices**

### **1. Strategy Selection**
- **Conservative**: Use dip protection + time decay
- **Balanced**: Use steady growth + dip protection
- **Aggressive**: Use quick profit + moon shot

### **2. Risk Management**
- **Never invest more than you can afford to lose**
- **Use dip protection for all strategies**
- **Monitor exit signals regularly**
- **Don't override exit signals emotionally**

### **3. Performance Optimization**
- **Adjust tracking intervals based on market volatility**
- **Modify exit strategies based on market conditions**
- **Review and update strategies regularly**
- **Keep historical data for strategy refinement**

## 🔍 **Monitoring & Alerts**

### **Real-Time Alerts**
- **New Token Detection**: Immediate notification of new qualifying tokens
- **Exit Signal Triggers**: Instant alerts when exit conditions are met
- **Performance Milestones**: Notifications for significant gains/losses
- **System Status**: Health checks and error notifications

### **Log Monitoring**
```bash
# Monitor tracking logs
tail -f market_cap_logs/market_cap_tracker.log

# Check recent exit signals
grep "Exit signal" market_cap_logs/market_cap_tracker.log

# View performance summary
cat market_cap_logs/tracking_report_*.json | jq '.market_cap_summary'
```

## 🚨 **Exit Signal Examples**

### **Quick Profit Success**
```
📍 Fs3FF4piJZcjqCYowo87...
   Change: +25.0%
   Time held: 0.5 hours
   Initial MC: $75,000
   Current MC: $93,750
   Exit reasons: Quick profit: 25.0% gain in 0.5h
```

### **Dip Protection Triggered**
```
📍 67q5Q7MeH7nAoG5opyQV...
   Change: -20.0%
   Time held: 0.3 hours
   Initial MC: $75,000
   Current MC: $60,000
   Exit reasons: Dip protection: -20.0% loss
```

### **Multiple Strategies**
```
📍 CbudDHuqhEhSL9P7Scs7...
   Change: +150.0%
   Time held: 2.0 hours
   Initial MC: $75,000
   Current MC: $187,500
   Exit reasons: Moon shot: 150.0% gain in 2.0h
```

## 💡 **Advanced Features**

### **1. Strategy Combinations**
- Multiple exit strategies can trigger simultaneously
- System prioritizes most profitable exit conditions
- Custom strategy combinations for different market conditions

### **2. Performance Analytics**
- Hourly change rate calculations
- Risk-adjusted return metrics
- Historical performance analysis
- Strategy effectiveness tracking

### **3. Data Export**
- JSON format for programmatic analysis
- CSV export for spreadsheet analysis
- Real-time API access to tracking data
- Custom report generation

## 🎉 **Conclusion**

The Market Cap Tracking System provides a comprehensive solution for monitoring Solana tokens and identifying optimal exit points. With multiple exit strategies, real-time monitoring, and detailed analytics, you can:

- **Maximize Profits**: Catch quick gains and moon shots
- **Minimize Losses**: Protect against dips and time decay
- **Make Data-Driven Decisions**: Use comprehensive analytics
- **Automate Exit Timing**: Remove emotional decision-making
- **Track Performance**: Monitor strategy effectiveness

The system is designed to be flexible, reliable, and easy to use, providing you with the tools needed to succeed in the fast-paced world of Solana token trading.

