#!/usr/bin/env python3
"""
Task 2 SQL Query Debug - Show MyTR Orders Timestamp Query
This script demonstrates the exact SQL queries used for MyTR_Orders_timestamp
"""

import logging
import sys
from datetime import datetime
from config import load_config, validate_config


def show_mytr_sql_queries():
    """Display the SQL queries used for MyTR Orders timestamp collection."""
    
    print("="*60)
    print("TASK 2 - MyTR ORDERS TIMESTAMP SQL QUERIES")
    print("="*60)
    print()
    
    # Get current business date for demonstration
    business_date = datetime.now().strftime('%Y-%m-%d')
    print(f"Business Date: {business_date}")
    print()
    
    print("1. MyTR_Orders_timestamp Query:")
    print("-" * 40)
    mytr_query = """
    SELECT MAX(RECORD_CREATE_TMS) FROM ORDER_BATCH_CONTROL 
    WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
    AND release_type LIKE '%MYTR%'
    """
    
    # Show the template query
    print("Template Query:")
    print(mytr_query.strip())
    print()
    
    # Show the actual query with date substituted
    actual_query = mytr_query.format(business_date=business_date)
    print("Actual Query (with current date):")
    print(actual_query.strip())
    print()
    
    print("Query Explanation:")
    print("- Searches ORDER_BATCH_CONTROL table in Transportation database")
    print("- Filters records for current business date using CONVERT(DATE, ...)")
    print("- Filters for MyTR releases using 'release_type LIKE '%MYTR%'")
    print("- Returns the maximum (latest) RECORD_CREATE_TMS timestamp")
    print()
    
    print("2. Related Transportation Queries:")
    print("-" * 40)
    
    tos_query = """
    SELECT MAX(record_create_tms) AS "TOS Completion" 
    FROM ORDER_BATCH_CONTROL 
    WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
    AND direction = 'INBOUND'
    """
    
    bulk_plan_query = """
    SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
    FROM order_bulk_plan_status 
    WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
    AND direction = 'INBOUND'
    """
    
    print("Transportation Order Service Query:")
    print(tos_query.format(business_date=business_date).strip())
    print()
    
    print("Inbound OTM Bulk Plan Query:")
    print(bulk_plan_query.format(business_date=business_date).strip())
    print()
    
    print("="*60)
    print("To see these queries in action, check the logs when running Task 2!")
    print("="*60)


def main():
    """Main function."""
    try:
        show_mytr_sql_queries()
        
    except Exception as e:
        print(f"Error displaying SQL queries: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()