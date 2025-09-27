#!/usr/bin/env python3
"""
SQL Query Manager Demo Script
============================

This script demonstrates how to use the new SQL query configuration system.
Run this script to see how queries are loaded and formatted.
"""

import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from utils.query_manager import query_manager

def demo_query_retrieval():
    """Demonstrate basic query retrieval and formatting."""
    print("="*60)
    print("SQL Query Manager Demo")
    print("="*60)
    
    # Set a sample business date
    business_date = "2025-09-26"
    print(f"Using business date: {business_date}")
    print()
    
    # Demo Task 2 queries
    print("📊 TASK 2 QUERIES:")
    print("-" * 40)
    
    # Get and display a formatted query
    query_name = "MYTR_DEALER_RETURN_COUNT_QUERY"
    query = query_manager.get_formatted_query('task2', query_name, business_date)
    if query:
        print(f"✅ {query_name}:")
        print(query.strip())
        print()
    
    # Get another query
    query_name = "RPA_STATUS_VALIDATION_QUERY" 
    query = query_manager.get_formatted_query('task2', query_name, business_date)
    if query:
        print(f"✅ {query_name}:")
        print(query.strip())
        print()
    
    # Demo Task 3 queries
    print("📈 TASK 3 QUERIES:")
    print("-" * 40)
    
    query_name = "ORDER_SELECTOR_VALIDATION_QUERY"
    query = query_manager.get_formatted_query('task3', query_name, business_date)
    if query:
        print(f"✅ {query_name}:")
        print(query.strip())
        print()

def demo_query_listing():
    """Demonstrate listing all available queries for a task."""
    print("📋 AVAILABLE QUERIES BY TASK:")
    print("-" * 40)
    
    for task in ['task1', 'task2', 'task3']:
        print(f"\n🔧 {task.upper()} Queries:")
        queries = query_manager.list_available_queries(task)
        
        for i, (query_name, query) in enumerate(queries.items(), 1):
            # Show just the first line of each query for brevity
            first_line = query.strip().split('\n')[0] if query.strip() else ""
            print(f"  {i:2d}. {query_name}")
            print(f"      {first_line}...")
            
    print(f"\nTotal queries configured: {sum(len(query_manager.list_available_queries(task)) for task in ['task1', 'task2', 'task3'])}")

def demo_query_validation():
    """Demonstrate query validation."""
    print("\n🔍 QUERY VALIDATION DEMO:")
    print("-" * 40)
    
    # Test valid query
    valid_query = "SELECT COUNT(*) FROM DEALER_RETURN WHERE CONVERT(DATE, RETURN_DATE) = '2025-09-26'"
    is_valid = query_manager.validate_query_syntax(valid_query)
    print(f"✅ Valid query: {is_valid}")
    print(f"   Query: {valid_query}")
    
    # Test invalid query
    invalid_query = "INVALID SQL SYNTAX"
    is_valid = query_manager.validate_query_syntax(invalid_query)
    print(f"\n❌ Invalid query: {is_valid}")
    print(f"   Query: {invalid_query}")

if __name__ == "__main__":
    try:
        demo_query_retrieval()
        demo_query_listing() 
        demo_query_validation()
        
        print("\n" + "="*60)
        print("✅ Demo completed successfully!")
        print("✅ SQL queries are now properly structured and ready to use.")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error running demo: {e}")
        print("Make sure you're running this from the automation directory.")
        sys.exit(1)