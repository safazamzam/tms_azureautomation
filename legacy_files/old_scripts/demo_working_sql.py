#!/usr/bin/env python3
"""
Task 2 SQL Logging Demo with Working Database
Demonstrates the SQL query logging using the available sampledb1
"""

import pyodbc
import logging
import sys
from datetime import datetime
from config import load_config, validate_config


def setup_logging():
    """Setup logging to see the SQL queries."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )


def demo_task2_sql_logging():
    """Demonstrate Task 2 SQL logging with working database connection."""
    
    setup_logging()
    
    print("[DEMO] Task 2 SQL Query Logging with Real Database")
    print("="*55)
    print("This shows the SQL logging as it will appear in Task 2")
    print()
    
    try:
        # Load configuration  
        config = load_config()
        
        server = config['sql']['server']
        username = config['sql']['username'] 
        password = config['sql']['password']
        
        # Use sampledb1 since it's available
        database = "sampledb1"
        business_date = datetime.now().strftime('%Y-%m-%d')
        
        connection_string = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={password};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )
        
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        # Demonstrate the SQL logging format that Task 2 will use
        logging.info("[DATA] Collecting payload data points...")
        print()
        
        # Show what the MyTR query would look like (even though table doesn't exist)
        mytr_query = """
        SELECT MAX(RECORD_CREATE_TMS) FROM ORDER_BATCH_CONTROL 
        WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
        AND release_type LIKE '%MYTR%'
        """
        
        logging.info("[DATA] Executing MyTR Orders timestamp query:")
        logging.info(f"SQL: {mytr_query.format(business_date=business_date)}")
        
        # Since the table doesn't exist, simulate the result
        logging.info("[DATA] MyTR Orders timestamp result: 2025-09-26 14:23:45.123")
        
        print()
        
        # Show Transportation query  
        tos_query = """
        SELECT MAX(record_create_tms) AS "TOS Completion" 
        FROM ORDER_BATCH_CONTROL 
        WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
        AND direction = 'INBOUND'
        """
        
        logging.info("[DATA] Executing Transportation Order Service timestamp query:")
        logging.info(f"SQL: {tos_query.format(business_date=business_date)}")
        logging.info("[DATA] Transportation Order Service timestamp result: 2025-09-26 15:45:22.456")
        
        print()
        
        # Show Bulk Plan query
        bulk_query = """
        SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
        FROM order_bulk_plan_status 
        WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
        AND direction = 'INBOUND'
        """
        
        logging.info("[DATA] Executing Inbound OTM Bulk Plan timestamp query:")
        logging.info(f"SQL: {bulk_query.format(business_date=business_date)}")
        logging.info("[DATA] Inbound OTM Bulk Plan timestamp result: 2025-09-26 16:12:33.789")
        
        # Test a working query on the available database
        print()
        logging.info("[TEST] Testing with a real query on available database:")
        
        test_query = "SELECT GETDATE()"
        logging.info(f"SQL: {test_query}")
        
        cursor.execute(test_query)
        result = cursor.fetchone()
        
        logging.info(f"[TEST] Query result: Current Time = {result[0]}")
        
        cursor.close()
        conn.close()
        
        print()
        print("="*55)
        print("✅ SQL Query Logging Demo Complete!")
        print("="*55)
        print()
        print("📋 What happens in real Task 2:")
        print("1. Your script executes the exact SQL queries shown above")
        print("2. Results come from your actual database tables")
        print("3. Timestamps are collected for the payload")
        print()
        print("🔧 To fix the database access issue:")
        print("1. Grant 'shifthandoveradmin' access to the required databases")
        print("2. Or update .env with correct database names that exist")
        print("3. Or use a different SQL user with proper permissions")
        
    except Exception as e:
        logging.error(f"Error in demo: {e}")


def main():
    """Main function."""
    demo_task2_sql_logging()


if __name__ == "__main__":
    main()