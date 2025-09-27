#!/usr/bin/env python3
"""
Task 3 Dynamic Queries Usage Example
===================================
Demonstrates how to use the new dynamic production queries for Task 3 with business date.
"""

import sys
import os
from datetime import datetime

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demonstrate_task3_dynamic_queries():
    """Demonstrate usage of Task 3 dynamic queries."""
    print("📊 Task 3 Dynamic Queries Demonstration")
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
        
        # Demonstrate validation queries
        print("🔍 VALIDATION QUERIES:")
        print("-" * 25)
        
        validation_queries = [
            ("ORDER_SELECTOR_VALIDATION_QUERY", "Order Selector Validation"),
            ("UNCLUMPED_ORDER_LINES_COUNT_QUERY", "Unclumped Order Lines Count"),
            ("ORDER_LINES_COUNT_QUERY", "Order Lines Count"),
            ("OUTBOUND_BATCH_CONTROL_VALIDATION_QUERY", "Outbound Batch Control Validation"),
            ("OUTBOUND_BULK_PLAN_STATUS_VALIDATION_QUERY", "Outbound Bulk Plan Status Validation")
        ]
        
        for query_name, description in validation_queries:
            query = query_manager.get_formatted_query('task3_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                # Extract table name for display
                if 'FROM' in query.upper():
                    table_part = query.upper().split('FROM')[1].split('WHERE')[0].strip()
                    print(f"   Table: {table_part}")
                if '{business_date}' in query_name or 'CONVERT(DATE' in query:
                    print(f"   → Business Date Filter: {business_date}")
                print()
            else:
                print(f"❌ Failed to get query: {query_name}")
        
        # Demonstrate timestamp collection queries  
        print("⏰ TIMESTAMP COLLECTION QUERIES:")
        print("-" * 35)
        
        timestamp_queries = [
            ("TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY", "Order Selector Completion Time"),
            ("TASK3_AGGREGATION_TIMESTAMP_QUERY", "Aggregation Service Completion Time"),
            ("TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY", "Outbound TOS Completion Time"),
            ("TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY", "Outbound OTM Completion Time")
        ]
        
        for query_name, description in timestamp_queries:
            query = query_manager.get_formatted_query('task3_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                # Extract table name for display
                table_part = query.upper().split('FROM')[1].split('WHERE')[0].strip()
                print(f"   Table: {table_part}")
                print(f"   → Business Date Filter: {business_date}")
                print()
        
        # Demonstrate archive count matching queries
        print("📊 ARCHIVE COUNT MATCHING:")
        print("-" * 30)
        
        archive_queries = [
            ("ORDER_LINES_ARCHIVE_COUNT_QUERY", "Order Lines Archive Count"),
            ("ORDER_LINES_HEADER_ARCHIVE_COUNT_QUERY", "Order Header Archive Count")
        ]
        
        for query_name, description in archive_queries:
            query = query_manager.get_formatted_query('task3_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                table_part = query.upper().split('FROM')[1].split('WHERE')[0].strip()
                print(f"   Table: {table_part}")
                print(f"   → Business Date Filter: {business_date}")
                print()
        
        # Demonstrate optimized queries
        print("⚡ OPTIMIZED AZURE SQL QUERIES:")
        print("-" * 35)
        
        optimized_queries = [
            ("TASK3_ORDER_SELECTOR_TIMESTAMP_OPTIMIZED_QUERY", "Optimized Order Selector Timestamp"),
            ("TASK3_AGGREGATION_TIMESTAMP_OPTIMIZED_QUERY", "Optimized Aggregation Timestamp"),
            ("TASK3_OUTBOUND_TOS_TIMESTAMP_OPTIMIZED_QUERY", "Optimized Outbound TOS Timestamp")
        ]
        
        for query_name, description in optimized_queries:
            query = query_manager.get_formatted_query('task3_dynamic', query_name, business_date)
            if query:
                print(f"✅ {description}:")
                print(f"   Uses date range: {business_date} 00:00:00.000 to next day")
                print(f"   → Better performance for Azure SQL Server")
                print()
        
        # Show actual formatted query example
        print("🔍 EXAMPLE FORMATTED QUERY:")
        print("-" * 30)
        sample_query = query_manager.get_formatted_query(
            'task3_dynamic', 
            'ORDER_SELECTOR_VALIDATION_QUERY', 
            business_date
        )
        
        if sample_query:
            print("Query Name: ORDER_SELECTOR_VALIDATION_QUERY")
            print("Formatted SQL:")
            print(sample_query)
            print()
        
        # New Relic query (no date parameter)
        print("🔍 NEW RELIC QUERY (No Date Parameter):")
        print("-" * 40)
        newrelic_query = query_manager.get_query('task3_dynamic', 'NEWRELIC_ORDERLINES_COMPLETION_QUERY')
        if newrelic_query:
            print("Query Name: NEWRELIC_ORDERLINES_COMPLETION_QUERY")
            print("NRQL Query:")
            print(newrelic_query.strip())
            print("→ Uses 'SINCE today' for automatic date filtering")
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
    'task3_dynamic',                     # Use 'task3_dynamic' instead of 'task3' 
    'ORDER_SELECTOR_VALIDATION_QUERY',  # Query name
    business_date                        # Business date in YYYY-MM-DD format
)

# Execute query with your database manager
result = db_manager.execute_query(database_name, query, business_date)
        """)
        
        print("✅ Task 3 dynamic queries demonstration complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = demonstrate_task3_dynamic_queries()
    sys.exit(0 if success else 1)