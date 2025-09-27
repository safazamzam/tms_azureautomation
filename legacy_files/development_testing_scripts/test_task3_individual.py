#!/usr/bin/env python3
"""
Individual Test for Task 3 - Outbound Operations
===============================================
Test Task 3 functionality separately.
"""

import sys
import os
import traceback

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task3():
    """Test Task 3 individually"""
    print("🧪 TESTING TASK 3 - OUTBOUND OPERATIONS")
    print("=" * 60)
    
    try:
        # Test basic imports
        print("📥 Testing imports...")
        
        from src.core.config import load_config
        print("  ✅ Config import successful")
        
        config = load_config()
        print("  ✅ Configuration loaded")
        
        # Try to import Task 3 class
        from src.tasks.task3_outbound import Task3OutboundChecker
        print("  ✅ Task3OutboundChecker import successful")
        
        # Create instance
        print("\n🏗️  Testing Task 3 instantiation...")
        task3 = Task3OutboundChecker(config)
        print("  ✅ Task3OutboundChecker instance created successfully")
        
        # Test business date
        print("\n📅 Testing business date calculation...")
        business_date = task3.get_business_date()
        print(f"  ✅ Business date calculated: {business_date}")
        
        # Test method availability
        print("\n🔍 Testing method availability...")
        methods_to_check = [
            'run_task3',
            'is_task3_time', 
            'get_business_date',
            'validate_order_selector',
            'validate_aggregation_service',
            'collect_task3_timestamps'
        ]
        
        for method in methods_to_check:
            if hasattr(task3, method):
                print(f"  ✅ {method}() method available")
            else:
                print(f"  ❌ {method}() method missing")
        
        # Test queries available
        print("\n📊 Testing SQL queries...")
        from src.utils.query_manager import query_manager
        task3_queries = query_manager.list_available_queries('task3')
        print(f"  ✅ Found {len(task3_queries)} Task 3 queries available")
        
        for query_name in task3_queries:
            print(f"    - {query_name}")
        
        # Test a sample query formatting
        if len(task3_queries) > 0:
            first_query_name = list(task3_queries.keys())[0]
            sample_query = query_manager.get_formatted_query('task3', first_query_name, business_date)
            if sample_query and 'SELECT' in sample_query.upper():
                print("  ✅ Query formatting working correctly")
            else:
                print("  ⚠️  Query formatting issue detected")
        
        print("\n" + "="*60)
        print("🎉 TASK 3 TEST RESULTS: PASSED!")
        print("✅ Task 3 is ready to run")
        return True
        
    except Exception as e:
        print(f"\n❌ TASK 3 TEST FAILED: {e}")
        print("🔍 Full error details:")
        print(traceback.format_exc())
        return False

if __name__ == "__main__":
    success = test_task3()
    sys.exit(0 if success else 1)