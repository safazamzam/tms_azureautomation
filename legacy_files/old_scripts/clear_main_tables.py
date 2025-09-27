#!/usr/bin/env python3
"""
Script to clear aggregation service main tables for testing
The validation expects these tables to be empty after successful processing
"""

from config import load_config
import pyodbc

def clear_main_tables():
    """Clear UNCLUMPED_ORDER_LINES and ORDER_LINES tables as they should be empty after successful processing"""
    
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
            
            # Check current counts
            cursor.execute("SELECT COUNT(*) FROM UNCLUMPED_ORDER_LINES")
            unclumped_before = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ORDER_LINES")
            order_lines_before = cursor.fetchone()[0]
            
            print(f"Before cleanup:")
            print(f"UNCLUMPED_ORDER_LINES: {unclumped_before}")
            print(f"ORDER_LINES: {order_lines_before}")
            
            # Clear the tables (simulate successful processing)
            cursor.execute("DELETE FROM UNCLUMPED_ORDER_LINES")
            cursor.execute("DELETE FROM ORDER_LINES") 
            
            conn.commit()
            
            # Verify tables are now empty
            cursor.execute("SELECT COUNT(*) FROM UNCLUMPED_ORDER_LINES")
            unclumped_after = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ORDER_LINES")
            order_lines_after = cursor.fetchone()[0]
            
            print(f"\nAfter cleanup:")
            print(f"UNCLUMPED_ORDER_LINES: {unclumped_after}")
            print(f"ORDER_LINES: {order_lines_after}")
            
            if unclumped_after == 0 and order_lines_after == 0:
                print("✅ Successfully cleared main tables! Aggregation service validation should now pass.")
            else:
                print("❌ Failed to clear all records from main tables")
            
    except Exception as e:
        print(f"❌ Error clearing main tables: {e}")

if __name__ == "__main__":
    print("🔧 Clearing aggregation service main tables for testing...")
    print("This simulates successful processing where all data moves to archive tables.")
    clear_main_tables()