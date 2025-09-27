#!/usr/bin/env python3
"""
Test script for Task 3 Enhanced Features
Tests email notifications, timeout logic, and database validation methods.
"""

import sys
import os
import logging
import time
from datetime import datetime

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import Task 3 components
from core.config import load_config
from tasks.task3_outbound import Task3OutboundChecker, EmailNotifier

def test_task3_enhanced():
    """Test Task 3 enhanced features."""
    print("=" * 70)
    print("🧪 Task 3 Enhanced Features - Test Suite")
    print("=" * 70)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Load configuration
        config = load_config()
        print("⚙️  Testing Task 3 Configuration...")
        
        # Get Task 3 configuration
        task3_config = config.get('tasks', {}).get('task3', {})
        
        print(f"  Task 3 Cutoff Time: {task3_config.get('cutoff_time', 'Not set')}")
        print(f"  New Relic Timeout: {task3_config.get('newrelic_max_wait_time', 0)/60} minutes")
        print(f"  Batch Control Timeout: {task3_config.get('batch_control_max_wait_time', 0)/60} minutes")
        print(f"  Bulk Plan Timeout: {task3_config.get('bulk_plan_max_wait_time', 0)/60} minutes")
        
        # Initialize Task 3 checker
        task3_checker = Task3OutboundChecker(config)
        print(f"  Task 3 Checker: ✅ Initialized successfully")
        
        # Test email notifier
        email_notifier = EmailNotifier(config)
        email_status = "✅ Enabled" if email_notifier.enabled else "⚠️  Disabled"
        print(f"  Email Notifier: {email_status}")
        print()
        
        # Test timeout configurations
        print("🔧 Testing Timeout Configurations...")
        test_timeouts = {
            'New Relic Orderlines': task3_config.get('newrelic_max_wait_time', 0),
            'Batch Control': task3_config.get('batch_control_max_wait_time', 0),
            'Bulk Plan Status': task3_config.get('bulk_plan_max_wait_time', 0)
        }
        
        for test_name, timeout_seconds in test_timeouts.items():
            timeout_minutes = timeout_seconds / 60 if timeout_seconds > 0 else 0
            status = "✅ Configured" if timeout_seconds > 0 else "❌ Not set"
            print(f"  {test_name}: {timeout_minutes} minutes - {status}")
        print()
        
        # Test database queries
        print("🗃️  Testing Database Queries...")
        business_date = datetime.now().strftime('%Y-%m-%d')
        
        # Test batch control validation query
        batch_query = f"""
        SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
        WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
        AND DIRECTION = 'OUTBOUND' 
        AND STATUS != 'Processed'
        """
        print(f"  Batch Control Query: ✅ Formatted successfully")
        print(f"    Query: {batch_query[:80]}...")
        
        # Test bulk plan validation query  
        bulk_query = f"""
        SELECT COUNT(*) FROM order_bulk_plan_status 
        WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
        AND direction = 'OUTBOUND' 
        AND status != 'NOTIFIED'
        """
        print(f"  Bulk Plan Query: ✅ Formatted successfully") 
        print(f"    Query: {bulk_query[:80]}...")
        print()
        
        # Display detailed monitoring queries
        print("🔍 Database Monitoring Queries:")
        print()
        
        print("📊 New Relic Orderlines Completion:")
        print("Query: NEWRELIC_ORDERLINES_COMPLETION_QUERY (NRQL)")
        print("Purpose: Find 'Total Orderlines in File' completion message")
        print("Success condition: Message contains 'receiveQueueMessage' AND 'Total Orderlines in File'")
        print()
        
        print("📊 Outbound Batch Control Status Monitoring:")
        print("Query:")
        print(batch_query.strip())
        print("Purpose: Find OUTBOUND batch control records that are not 'Processed'")
        print("Success condition: Query returns 0 records")
        print()
        
        print("📊 Bulk Plan Status Monitoring:")
        print("Query:")
        print(bulk_query.strip())
        print("Purpose: Find OUTBOUND bulk plan records that are not 'NOTIFIED'")
        print("Success condition: Query returns 0 records")
        print()
        
        # Test email configuration
        print("📧 Testing Email Configuration...")
        email_config = config.get('email', {})
        print(f"  Email Enabled: {email_config.get('enabled', False)}")
        
        if not email_config.get('enabled', False):
            print("  ⚠️  Email notifications are disabled")
        else:
            print(f"  SMTP Server: {email_config.get('smtp_server', 'Not set')}")
            print(f"  SMTP Port: {email_config.get('smtp_port', 'Not set')}")
            print(f"  From Email: {email_config.get('from_email', 'Not set')}")
            print(f"  Team Email: {email_config.get('team_email', 'Not set')}")
        print()
        
        # Test scenario simulation
        print("🎭 Simulating Task 3 Execution Scenarios...")
        print("Available scenarios:")
        print("  1. Normal execution (full Task 3 with timeouts)")
        print("  2. Demo timeout scenario (very short timeout)")
        print("  3. Skip simulation")
        print()
        
        choice = input("Select scenario (1-3): ").strip()
        
        if choice == "1":
            print()
            print("🏃 Running normal Task 3 execution...")
            print("This will run the full Task 3 with current configuration:")
            print(f"  New Relic timeout: {task3_config.get('newrelic_max_wait_time', 0)/60} minutes")
            print(f"  Batch control timeout: {task3_config.get('batch_control_max_wait_time', 0)/60} minutes")
            print(f"  Bulk plan timeout: {task3_config.get('bulk_plan_max_wait_time', 0)/60} minutes")
            print(f"  Email notifications: {'Enabled' if email_notifier.enabled else 'Disabled'}")
            
            confirm = input("Continue? (y/n): ").strip().lower()
            if confirm == 'y':
                result = task3_checker.run_task3()
                status = "✅ Success" if result else "❌ Failed"
                print(f"📊 Task 3 Result: {status}")
            
        elif choice == "2":
            print()
            print("🕐 Demo timeout scenario...")
            print("⚠️  This would simulate quick timeouts for testing")
            print("📧 Email alerts would be triggered quickly")
            print("⚠️  Not implemented in test script - use with caution in development")
            
        elif choice == "3":
            print("⏭️  Skipping simulation")
        else:
            print("❌ Invalid choice")
        
        print()
        print("=" * 70)
        print("🏁 Test Suite Complete")
        print("=" * 70)
        print()
        print("📚 For more information, see: TASK3_ENHANCED_FEATURES.md")
        print("💡 Key features:")
        print("   • 15-minute timeout for New Relic orderlines completion (BLOCKER)")
        print("   • 15-minute timeout for outbound batch control validation (WARNING)") 
        print("   • 20-minute timeout for bulk plan status validation (WARNING)")
        print("   • Email alerts for all timeout scenarios")
        print("   • Comprehensive retry logic and progress tracking")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_task3_enhanced()