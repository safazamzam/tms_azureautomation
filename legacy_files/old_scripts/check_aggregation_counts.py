#!/usr/bin/env python3
"""
Script to check current counts in aggregation service tables
"""

from config import load_config
import pyodbc
import logging

def check_counts():
    """Check current counts for debugging aggregation service validation"""
    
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
            
            # Check unclumped count for today
            today = "2025-09-26"
            
            print(f"Checking counts for date: {today}")
            print("="*50)
            
            # Unclumped query
            unclumped_query = """
            SELECT COUNT(*) 
            FROM UNCLUMPED_ORDER_LINES 
            WHERE CONVERT(DATE, RECORD_CREATE_TMS) = ?
            """
            cursor.execute(unclumped_query, (today,))
            unclumped_count = cursor.fetchone()[0]
            
            # Order lines query
            order_lines_query = """
            SELECT COUNT(*) 
            FROM ORDER_LINES 
            WHERE CONVERT(DATE, record_create_tms) = ?
            """
            cursor.execute(order_lines_query, (today,))
            order_lines_count = cursor.fetchone()[0]
            
            print(f"UNCLUMPED_ORDER_LINES count: {unclumped_count}")
            print(f"ORDER_LINES count: {order_lines_count}")
            print(f"Difference: {unclumped_count - order_lines_count}")
            
            # Show actual records
            print("\nUNCLUMPED_ORDER_LINES records:")
            cursor.execute("SELECT line_id, order_id, product_code, quantity FROM UNCLUMPED_ORDER_LINES WHERE CONVERT(DATE, RECORD_CREATE_TMS) = ?", (today,))
            for row in cursor.fetchall():
                print(f"  {row[0]} | {row[1]} | {row[2]} | Qty: {row[3]}")
                
            print("\nORDER_LINES records:")
            cursor.execute("SELECT line_id, order_id, product_code, quantity FROM ORDER_LINES WHERE CONVERT(DATE, record_create_tms) = ?", (today,))
            for row in cursor.fetchall():
                print(f"  {row[0]} | {row[1]} | {row[2]} | Qty: {row[3]}")
                
    except Exception as e:
        print(f"Error checking counts: {e}")

if __name__ == "__main__":
    check_counts()