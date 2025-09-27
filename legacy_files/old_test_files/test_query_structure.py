#!/usr/bin/env python3
"""Simple test to verify query configuration structure works"""

import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    # Test importing query modules
    from config.queries import task1_queries, task2_queries, task3_queries
    print("✅ All query modules imported successfully")
    
    # Count queries in each task
    task1_queries_count = len([attr for attr in dir(task1_queries) if attr.endswith('_QUERY')])
    task2_queries_count = len([attr for attr in dir(task2_queries) if attr.endswith('_QUERY')])
    task3_queries_count = len([attr for attr in dir(task3_queries) if attr.endswith('_QUERY')])
    
    print(f"📊 Task 1 queries: {task1_queries_count}")
    print(f"📊 Task 2 queries: {task2_queries_count}")
    print(f"📊 Task 3 queries: {task3_queries_count}")
    print(f"📊 Total queries: {task1_queries_count + task2_queries_count + task3_queries_count}")
    
    # Test a sample query
    print(f"\n📝 Sample query from Task 2:")
    print(task2_queries.MYTR_DEALER_RETURN_COUNT_QUERY.strip())
    
    print("\n✅ SQL query structure test passed!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)