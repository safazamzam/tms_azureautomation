#!/usr/bin/env python3
"""
Task 2 Enhanced Features - Test Script
=====================================
This script demonstrates the new 15-minute timeout and email notification features for Task 2.
"""

import os
import sys
from datetime import datetime
import logging

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.config import load_config
from tasks.task2_inbound import Task2InboundChecker, EmailNotifier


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
            
            # Test sending test emails (optional)
            test_send = input("  Send test emails? (y/n): ").lower().strip() == 'y'
            
            if test_send:
                print("  Testing batch control alert...")
                batch_success = email_notifier.send_batch_control_alert("2025-09-27", 5, 15)
                print(f"  Batch Control Alert Result: {'✅ Success' if batch_success else '❌ Failed'}")
                
                print("  Testing bulk plan alert...")
                bulk_success = email_notifier.send_bulk_plan_alert("2025-09-27", 3, 15)
                print(f"  Bulk Plan Alert Result: {'✅ Success' if bulk_success else '❌ Failed'}")
                
                print("  Testing combined alert...")
                combined_success = email_notifier.send_combined_alert("2025-09-27", 5, 3, 15)
                print(f"  Combined Alert Result: {'✅ Success' if combined_success else '❌ Failed'}")
        else:
            print("  ⚠️  Email notifications are disabled")
            
    except Exception as e:
        print(f"  ❌ Error testing email configuration: {e}")


def test_task2_configuration():
    """Test Task 2 configuration settings."""
    print("\n⚙️  Testing Task 2 Configuration...")
    
    try:
        config = load_config()
        
        print(f"  Task 2 Cutoff Time: {config['task2']['cutoff_time']}")
        print(f"  Maximum Wait Time: {config['task2']['max_wait_time']} seconds ({config['task2']['max_wait_time']//60} minutes)")
        print(f"  Database Server: {config['sql']['server']}")
        print(f"  Transportation DB: {config['sql']['db_transportation']}")
        
        # Test Task2InboundChecker initialization
        checker = Task2InboundChecker(config)
        print(f"  Task 2 Checker: ✅ Initialized successfully")
        print(f"  Email Notifier: {'✅ Enabled' if checker.email_notifier.enabled else '⚠️  Disabled'}")
        print(f"  Max Wait Time: {checker.max_wait_time} seconds")
        
    except Exception as e:
        print(f"  ❌ Error testing Task 2 configuration: {e}")


def test_database_queries():
    """Test database query formatting."""
    print("\n🗃️  Testing Database Queries...")
    
    try:
        from utils.query_manager import query_manager
        
        business_date = "2025-09-27"
        
        # Test batch control validation query
        batch_query = query_manager.get_formatted_query('task2', 'BATCH_CONTROL_VALIDATION_QUERY', business_date)
        print(f"  Batch Control Query: ✅ Formatted successfully")
        print(f"    Query: {batch_query[:100]}...")
        
        # Test bulk plan validation query
        bulk_query = query_manager.get_formatted_query('task2', 'BULK_PLAN_STATUS_VALIDATION_QUERY', business_date)
        print(f"  Bulk Plan Query: ✅ Formatted successfully")
        print(f"    Query: {bulk_query[:100]}...")
        
    except Exception as e:
        print(f"  ❌ Error testing database queries: {e}")


def simulate_task2_execution():
    """Simulate Task 2 execution with different scenarios."""
    print("\n🎭 Simulating Task 2 Execution Scenarios...")
    
    scenarios = [
        "Normal execution (full Task 2 with timeouts)",
        "Demo timeout scenario (very short timeout)",
        "Skip simulation"
    ]
    
    print("Available scenarios:")
    for i, scenario in enumerate(scenarios, 1):
        print(f"  {i}. {scenario}")
    
    choice = input("\nSelect scenario (1-3): ").strip()
    
    if choice == "1":
        print("\n🏃 Running normal Task 2 execution...")
        try:
            config = load_config()
            checker = Task2InboundChecker(config)
            
            print("This will run the full Task 2 with current configuration:")
            print(f"  Maximum wait time: {config['task2']['max_wait_time']//60} minutes")
            print(f"  Email notifications: {'Enabled' if checker.email_notifier.enabled else 'Disabled'}")
            print(f"  Database monitoring: Batch Control + Bulk Plan Status")
            
            confirm = input("Continue? (y/n): ").lower().strip() == 'y'
            if confirm:
                success = checker.run_task2()
                print(f"\n📊 Task 2 Result: {'✅ Success' if success else '❌ Failed'}")
            else:
                print("Execution cancelled.")
                
        except Exception as e:
            print(f"❌ Error during execution: {e}")
            
    elif choice == "2":
        print("\n⏰ Demo: Database Timeout Scenario (30-second timeout)...")
        try:
            config = load_config()
            
            # Temporarily set very short timeout for demo
            original_timeout = config['task2']['max_wait_time']
            config['task2']['max_wait_time'] = 30  # 30 seconds
            
            checker = Task2InboundChecker(config)
            
            print("This will demonstrate timeout behavior with 30-second limit:")
            print(f"  Demo timeout: 30 seconds")
            print(f"  Email notifications: {'Enabled' if checker.email_notifier.enabled else 'Disabled'}")
            print("  Note: This may timeout quickly if database conditions aren't met")
            
            confirm = input("Continue? (y/n): ").lower().strip() == 'y'
            if confirm:
                success = checker.run_task2()
                print(f"\n📊 Demo Result: {'✅ Completed' if success else '❌ Error'}")
                print("This demonstrates how Task 2 handles database timeout scenarios.")
            else:
                print("Demo cancelled.")
                
        except Exception as e:
            print(f"❌ Error during demo: {e}")
    else:
        print("Simulation skipped.")


def show_monitoring_queries():
    """Show the actual SQL queries used for monitoring."""
    print("\n🔍 Database Monitoring Queries:")
    
    try:
        from utils.query_manager import query_manager
        
        business_date = "2025-09-27"
        
        print("\n📊 Batch Control Status Monitoring:")
        batch_query = query_manager.get_formatted_query('task2', 'BATCH_CONTROL_VALIDATION_QUERY', business_date)
        print(f"Query: {batch_query}")
        print("Purpose: Find INBOUND batch control records that are not 'Processed'")
        print("Success condition: Query returns 0 records\n")
        
        print("📊 Bulk Plan Status Monitoring:")
        bulk_query = query_manager.get_formatted_query('task2', 'BULK_PLAN_STATUS_VALIDATION_QUERY', business_date)
        print(f"Query: {bulk_query}")
        print("Purpose: Find INBOUND bulk plan records that are not 'planned'")
        print("Success condition: Query returns 0 records")
        
    except Exception as e:
        print(f"❌ Error showing monitoring queries: {e}")


def main():
    """Main test function."""
    print("=" * 70)
    print("🧪 Task 2 Enhanced Features - Test Suite")
    print("=" * 70)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Setup basic logging for testing
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
    
    # Run tests
    test_task2_configuration()
    test_database_queries()
    show_monitoring_queries()
    test_email_configuration()
    simulate_task2_execution()
    
    print("\n" + "=" * 70)
    print("🏁 Test Suite Complete")
    print("=" * 70)
    print()
    print("📚 For more information, see: TASK2_ENHANCED_FEATURES.md")
    print("💡 Key features:")
    print("   • 15-minute timeout for batch control status monitoring")
    print("   • 15-minute timeout for bulk plan status monitoring") 
    print("   • Email alerts for persistent non-processed/non-planned records")
    print("   • Comprehensive retry logic and progress tracking")
    print()


if __name__ == "__main__":
    main()