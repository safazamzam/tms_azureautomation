#!/usr/bin/env python3
"""
Task 1 Enhanced Features - Test Script
=====================================
This script demonstrates the new 15-minute timeout and email notification features.
"""

import os
import sys
from datetime import datetime
import logging

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.config import load_config
from tasks.task1_morning_data import Task1MorningDataCollector, EmailNotifier
from utils.logging_config import setup_logging


def test_email_configuration():
    """Test email configuration and connectivity."""
    print("📧 Testing Email Configuration...")
    
    try:
        config = load_config()
        email_notifier = EmailNotifier(config)
        
        print(f"  Email Enabled: {email_notifier.enabled}")
        
        if email_notifier.enabled:
            print(f"  SMTP Server: {email_notifier.config['smtp_server']}:{email_notifier.config['smtp_port']}")
            print(f"  From Email: {email_notifier.config['from_email']}")
            print(f"  Team Email: {email_notifier.config['team_email']}")
            
            # Test sending a test email (optional)
            test_send = input("  Send test email? (y/n): ").lower().strip() == 'y'
            
            if test_send:
                success = email_notifier.send_timeout_notification(
                    "2025-09-27",
                    15,
                    {'prepaid_file': False, 'regular_file': False}
                )
                print(f"  Test Email Result: {'✅ Success' if success else '❌ Failed'}")
        else:
            print("  ⚠️  Email notifications are disabled")
            
    except Exception as e:
        print(f"  ❌ Error testing email configuration: {e}")


def test_task1_configuration():
    """Test Task 1 configuration settings."""
    print("\n⚙️  Testing Task 1 Configuration...")
    
    try:
        config = load_config()
        
        print(f"  Task 1 Cutoff Time: {config['task1']['cutoff_time']}")
        print(f"  Maximum Wait Time: {config['task1']['max_wait_time']} seconds ({config['task1']['max_wait_time']//60} minutes)")
        print(f"  Business Timezone: {config['business']['timezone']}")
        print(f"  Time Format: {config['business']['time_format']}-hour")
        
        # Test Task1MorningDataCollector initialization
        collector = Task1MorningDataCollector(config)
        print(f"  Task 1 Collector: ✅ Initialized successfully")
        print(f"  Email Notifier: {'✅ Enabled' if collector.email_notifier.enabled else '⚠️  Disabled'}")
        
    except Exception as e:
        print(f"  ❌ Error testing Task 1 configuration: {e}")


def test_azure_connection():
    """Test Azure Blob Storage connectivity."""
    print("\n☁️  Testing Azure Blob Storage Connection...")
    
    try:
        config = load_config()
        
        from tasks.task1_morning_data import AzureBlobProcessor
        blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['business']['time_format']
        )
        
        print(f"  Prepaid Container: {config['azure']['prepaid_container']}")
        print(f"  Regular Container: {config['azure']['regular_container']}")
        
        # Test connection (without actual file check)
        print(f"  Azure Blob Processor: ✅ Initialized successfully")
        
    except Exception as e:
        print(f"  ❌ Error testing Azure connection: {e}")


def simulate_task1_execution():
    """Simulate Task 1 execution with different scenarios."""
    print("\n🎭 Simulating Task 1 Execution Scenarios...")
    
    scenarios = [
        "Normal execution (check for files)",
        "Demo timeout scenario (very short timeout)",
        "Skip simulation"
    ]
    
    print("Available scenarios:")
    for i, scenario in enumerate(scenarios, 1):
        print(f"  {i}. {scenario}")
    
    choice = input("\nSelect scenario (1-3): ").strip()
    
    if choice == "1":
        print("\n🏃 Running normal Task 1 execution...")
        try:
            config = load_config()
            collector = Task1MorningDataCollector(config)
            
            print("This will run the full Task 1 with current configuration:")
            print(f"  Maximum wait time: {config['task1']['max_wait_time']//60} minutes")
            print(f"  Email notifications: {'Enabled' if collector.email_notifier.enabled else 'Disabled'}")
            
            confirm = input("Continue? (y/n): ").lower().strip() == 'y'
            if confirm:
                success = collector.run_task1()
                print(f"\n📊 Task 1 Result: {'✅ Success' if success else '❌ Failed'}")
            else:
                print("Execution cancelled.")
                
        except Exception as e:
            print(f"❌ Error during execution: {e}")
            
    elif choice == "2":
        print("\n⏰ Demo: Timeout Scenario (30-second timeout)...")
        try:
            config = load_config()
            
            # Temporarily set very short timeout for demo
            original_timeout = config['task1']['max_wait_time']
            config['task1']['max_wait_time'] = 30  # 30 seconds
            
            collector = Task1MorningDataCollector(config)
            
            print("This will demonstrate timeout behavior with 30-second limit:")
            print(f"  Demo timeout: 30 seconds")
            print(f"  Email notifications: {'Enabled' if collector.email_notifier.enabled else 'Disabled'}")
            
            confirm = input("Continue? (y/n): ").lower().strip() == 'y'
            if confirm:
                success = collector.run_task1()
                print(f"\n📊 Demo Result: {'✅ Completed' if success else '❌ Error'}")
                print("This demonstrates how Task 1 handles timeout scenarios.")
            else:
                print("Demo cancelled.")
                
        except Exception as e:
            print(f"❌ Error during demo: {e}")
    else:
        print("Simulation skipped.")


def main():
    """Main test function."""
    print("=" * 60)
    print("🧪 Task 1 Enhanced Features - Test Suite")
    print("=" * 60)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Setup basic logging for testing
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
    
    # Run tests
    test_task1_configuration()
    test_azure_connection()
    test_email_configuration()
    simulate_task1_execution()
    
    print("\n" + "=" * 60)
    print("🏁 Test Suite Complete")
    print("=" * 60)
    print()
    print("📚 For more information, see: TASK1_ENHANCED_FEATURES.md")
    print()


if __name__ == "__main__":
    main()