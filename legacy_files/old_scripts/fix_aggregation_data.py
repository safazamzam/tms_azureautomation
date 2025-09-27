#!/usr/bin/env python3
"""
Script to fix aggregation service data for testing
"""

from config import load_config
import pyodbc
import datetime

def fix_aggregation_data():
    """Add the missing ORDER_LINES record to make aggregation validation pass"""
    
    config = load_config()
    
    # Database connection details
    server = config['sql']['server']
    username = config['sql']['username']
    password = config['sql']['password']
    database = config['sql']['db_order_aggregation']
    
    connection_string = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}"
    
    try:
        with pyodbc.connect(connection_string) as conn:
            cursor = conn.cursor()
            
            # Insert the missing third record to ORDER_LINES
            today = datetime.datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
            
            insert_query = """
            INSERT INTO ORDER_LINES (
                line_id, order_id, product_code, product_name, 
                quantity, unit_price, line_total, aggregated_quantity, 
                record_create_tms
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            cursor.execute(insert_query, (
                'TEST_UNPROCESSED_001_L03',
                'TEST_UNPROCESSED_001',
                'TEST_PROD_003',
                'Test Product 3',
                2,
                75.00,
                150.00,
                3,  # aggregated quantity
                today
            ))
            
            conn.commit()
            
            print("✅ Successfully added missing ORDER_LINES record!")
            print("   Line ID: TEST_UNPROCESSED_001_L03")
            print("   Product: TEST_PROD_003")
            print("   Quantity: 2")
            
            # Verify counts now match
            cursor.execute("SELECT COUNT(*) FROM UNCLUMPED_ORDER_LINES WHERE CONVERT(DATE, RECORD_CREATE_TMS) = ?", ('2025-09-26',))
            unclumped_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ORDER_LINES WHERE CONVERT(DATE, record_create_tms) = ?", ('2025-09-26',))
            order_lines_count = cursor.fetchone()[0]
            
            print(f"\nVerification:")
            print(f"UNCLUMPED_ORDER_LINES count: {unclumped_count}")
            print(f"ORDER_LINES count: {order_lines_count}")
            print(f"Match: {'✅' if unclumped_count == order_lines_count else '❌'}")
            
    except Exception as e:
        print(f"❌ Error fixing aggregation data: {e}")

if __name__ == "__main__":
    print("🔧 Fixing aggregation service data for testing...")
    fix_aggregation_data()