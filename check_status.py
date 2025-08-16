#!/usr/bin/env python3
"""
Simple script to check the status of the Token Analytics Bot
"""

import json
import os
from datetime import datetime
import glob

def check_bot_status():
    """Check the current status of the token analytics bot"""
    
    print("🔍 Token Analytics Bot Status Check")
    print("=" * 50)
    
    # Check if logs directory exists
    if not os.path.exists("logs"):
        print("❌ Logs directory not found. Bot may not be running.")
        return
    
    # Check for log files
    log_files = glob.glob("logs/*.log")
    if not log_files:
        print("❌ No log files found. Bot may not be running.")
        return
    
    # Read the main log file
    main_log = "logs/token_analytics.log"
    if os.path.exists(main_log):
        with open(main_log, 'r') as f:
            lines = f.readlines()
        
        if lines:
            last_line = lines[-1].strip()
            print(f"📝 Last log entry: {last_line}")
            
            # Check if bot is running by looking for recent activity
            if "Analytics cycle completed" in last_line:
                print("✅ Bot appears to be running normally")
            elif "Bot crashed" in last_line:
                print("❌ Bot crashed - check logs for details")
            else:
                print("⚠️  Bot status unclear - check logs")
    
    # Check for recent data files
    print("\n📊 Recent Data Files:")
    print("-" * 30)
    
    # Raw data files
    raw_files = glob.glob("logs/raw_data_*.json")
    if raw_files:
        latest_raw = max(raw_files, key=os.path.getctime)
        print(f"📄 Latest raw data: {os.path.basename(latest_raw)}")
    
    # Processed CSV files
    csv_files = glob.glob("logs/processed_data_*.csv")
    if csv_files:
        latest_csv = max(csv_files, key=os.path.getctime)
        print(f"📊 Latest processed data: {os.path.basename(latest_csv)}")
    
    # Analytics reports
    report_files = glob.glob("logs/analytics_report_*.json")
    if report_files:
        latest_report = max(report_files, key=os.path.getctime)
        print(f"📈 Latest analytics report: {os.path.basename(latest_report)}")
        
        # Show latest analytics
        try:
            with open(latest_report, 'r') as f:
                report = json.load(f)
            
            print(f"\n📊 Latest Analytics Summary:")
            print(f"   Total unique tokens: {report.get('total_unique_tokens', 0)}")
            print(f"   Tokens by chain: {report.get('tokens_by_chain', {})}")
            print(f"   Timestamp: {report.get('timestamp', 'N/A')}")
        except Exception as e:
            print(f"   Error reading report: {e}")
    
    # Check if bot process is running
    print(f"\n🔍 Process Status:")
    print("-" * 20)
    
    import subprocess
    try:
        result = subprocess.run(['pgrep', '-f', 'token_analytics'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            pids = result.stdout.strip().split('\n')
            print(f"✅ Bot is running (PID: {', '.join(pids)})")
        else:
            print("❌ Bot process not found")
    except Exception as e:
        print(f"⚠️  Could not check process status: {e}")

if __name__ == "__main__":
    check_bot_status()

