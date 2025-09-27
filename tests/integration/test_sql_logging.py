#!/usr/bin/env python3
"""
Task 2 SQL Query Logger Test
Shows the SQL queries being executed for timestamp collection
"""

import logging
import sys
from datetime import datetime
from config import load_config, validate_config
from task2_inbound import Task2InboundChecker


def test_sql_logging():
    """Test the SQL query logging in Task 2."""
    
    print("[TEST] Testing Task 2 SQL Query Logging")
    print("="*50)
    print("This will show you the actual SQL queries being executed")
    print()
    
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        # Create Task 2 checker instance
        task2_checker = Task2InboundChecker(config)
        
        # Get business date
        business_date = datetime.now().strftime('%Y-%m-%d')
        
        print(f"Testing with business date: {business_date}")
        print()
        print("Executing collect_payload_data method to see SQL queries...")
        print("-" * 50)
        
        # Call the payload data collection method which will show SQL queries
        payload_data = task2_checker.collect_payload_data(business_date)
        
        print("-" * 50)
        print("Payload data collected:")
        print(f"MyTR Orders Count: {payload_data.get('mytr_orders_count', 'N/A')}")
        print(f"RPA Count: {payload_data.get('rpa_count', 'N/A')}")
        print(f"MyTR Orders Timestamp: {payload_data.get('MyTR_Orders_timestamp', 'N/A')}")
        print(f"TOS Timestamp: {payload_data.get('Transportation_Order_Service_timestamp', 'N/A')}")
        print(f"Bulk Plan Timestamp: {payload_data.get('Inbound_OTM_Bulk_Plan_Run_timestamp', 'N/A')}")
        
    except Exception as e:
        logging.error(f"Error testing SQL logging: {e}")
        print(f"Error: {e}")


def main():
    """Main function."""
    test_sql_logging()


if __name__ == "__main__":
    main()