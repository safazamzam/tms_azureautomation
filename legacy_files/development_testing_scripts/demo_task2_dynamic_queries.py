#!/usr/bin/env python3
"""
Task 2 Dynamic Queries Usage Example
===================================
Demonstrates how to use the new dynamic production queries with business date.
"""

import sys
import os
from datetime import datetime

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demonstrate_dynamic_queries():
    """Demonstrate usage of Task 2 dynamic queries."""
    print("📊 Task 2 Dynamic Queries Demonstration")
    print("=" * 50)
    
    try:
        # Import query manager
        from src.utils.query_manager import SQLQueryManager
        query_manager = SQLQueryManager()
        print("✅ Query manager imported successfully")
        
        # Example business date (you would get this from your system)
        business_date = "2025-09-27"  # Current date format: YYYY-MM-DD
        
        print(f"🗓️ Using business date: {business_date}")
        print()
        
        # Demonstrate data collection queries
        print("📋 DATA COLLECTION QUERIES:")
        print("-" * 30)
        
        collection_queries = [
            ("MYTR_DEALER_RETURN_COUNT_QUERY", "MyTR Dealer Returns Count"),
            ("MYTR_MANUAL_ORDERS_COUNT_QUERY", "MyTR Manual Orders Count"), 
            ("TRANSPORTATION_TOTAL_ORDERS_QUERY", "Transportation Total Orders Count"),
            ("RPA_SENT_ORDERS_COUNT_QUERY", "RPA Sent Orders Count")
        ]
        
        for query_name, description in collection_queries:
            query = query_manager.get_formatted_query('task2_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                print(f"   {query.strip().split('FROM')[1].split('WHERE')[0].strip()}")
                print(f"   → Business Date: {business_date}")
                print()
            else:
                print(f"❌ Failed to get query: {query_name}")
        
        # Demonstrate timestamp collection queries  
        print("⏰ TIMESTAMP COLLECTION QUERIES:")
        print("-" * 35)
        
        timestamp_queries = [
            ("MYTR_ORDERS_TIMESTAMP_QUERY", "MyTR Orders Completion Time"),
            ("TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY", "TOS Completion Time"),
            ("INBOUND_BULK_PLAN_TIMESTAMP_QUERY", "Bulk Plan Completion Time")
        ]
        
        for query_name, description in timestamp_queries:
            query = query_manager.get_formatted_query('task2_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                # Extract table name for display
                table_part = query.strip().split('FROM')[1].split('WHERE')[0].strip()
                print(f"   Table: {table_part}")
                print(f"   → Business Date Filter: {business_date}")
                print()
        
        # Demonstrate optimized queries
        print("⚡ OPTIMIZED AZURE SQL QUERIES:")
        print("-" * 35)
        
        optimized_queries = [
            ("MYTR_ORDERS_TIMESTAMP_OPTIMIZED_QUERY", "Optimized MyTR Timestamp"),
            ("TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_OPTIMIZED_QUERY", "Optimized TOS Timestamp"),
            ("MYTR_DEALER_RETURN_COUNT_OPTIMIZED_QUERY", "Optimized Dealer Returns Count")
        ]
        
        for query_name, description in optimized_queries:
            query = query_manager.get_formatted_query('task2_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                print(f"   Uses date range: {business_date} 00:00:00.000 to next day")
                print(f"   → Better performance for Azure SQL Server")
                print()
        
        # Show actual formatted query example
        print("🔍 EXAMPLE FORMATTED QUERY:")
        print("-" * 30)
        sample_query = query_manager.get_formatted_query(
            'task2_dynamic', 
            'MYTR_DEALER_RETURN_COUNT_QUERY', 
            business_date
        )
        
        if sample_query:
            print("Query Name: MYTR_DEALER_RETURN_COUNT_QUERY")
            print("Formatted SQL:")
            print(sample_query)
            print()
        
        # Usage instructions
        print("📖 USAGE IN YOUR CODE:")
        print("-" * 25)
        print("""
# Import query manager
from src.utils.query_manager import SQLQueryManager
query_manager = SQLQueryManager()

# Get current business date
business_date = get_business_date()  # Your date logic: '2025-09-27'

# Get formatted query
query = query_manager.get_formatted_query(
    'task2_dynamic',                    # Use 'task2_dynamic' instead of 'task2' 
    'MYTR_DEALER_RETURN_COUNT_QUERY',  # Query name
    business_date                       # Business date in YYYY-MM-DD format
)

# Execute query with your database manager
result = db_manager.execute_query(database_name, query, business_date)
        """)
        
        print("✅ Dynamic queries demonstration complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = demonstrate_dynamic_queries()
    sys.exit(0 if success else 1)