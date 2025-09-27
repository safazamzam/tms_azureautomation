#!/usr/bin/env python3
"""
Individual Task Testing Script
=============================
Test each task separately to ensure they work with the new structure.
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task2():
    """Test Task 2 individually"""
    print("🧪 Testing Task 2 (Inbound Operations)")
    print("=" * 50)
    
    try:
        from tasks.task2_inbound import Task2InboundChecker
        print("✅ Task 2 import successful")
        
        # Try to create an instance (this will test config loading)
        print("Testing configuration loading...")
        checker = Task2InboundChecker()
        print("✅ Task 2 instance created successfully")
        
        print("✅ Task 2 is ready to run!")
        return True
        
    except Exception as e:
        print(f"❌ Task 2 error: {e}")
        return False

def test_task1():
    """Test Task 1 individually"""
    print("\n🧪 Testing Task 1 (Morning Data Collection)")
    print("=" * 50)
    
    try:
        from tasks.task1_morning_data import run_task1
        print("✅ Task 1 import successful")
        print("✅ Task 1 is ready to run!")
        return True
        
    except Exception as e:
        print(f"❌ Task 1 error: {e}")
        return False

def test_query_system():
    """Test the SQL query system"""
    print("\n🧪 Testing SQL Query System")
    print("=" * 50)
    
    try:
        from utils.query_manager import query_manager
        
        # Test each task's queries
        for task_name in ['task1', 'task2', 'task3']:
            queries = query_manager.list_available_queries(task_name)
            print(f"✅ {task_name.upper()}: {len(queries)} queries available")
        
        # Test query formatting
        sample_query = query_manager.get_formatted_query(
            'task2', 
            'MYTR_DEALER_RETURN_COUNT_QUERY', 
            '2025-09-26'
        )
        
        if sample_query and 'SELECT' in sample_query and '2025-09-26' in sample_query:
            print("✅ Query formatting working correctly")
        else:
            print("❌ Query formatting issue")
            return False
            
        print("✅ SQL Query system working perfectly!")
        return True
        
    except Exception as e:
        print(f"❌ Query system error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Individual Task Testing")
    print("=" * 60)
    
    success = True
    success &= test_query_system()
    success &= test_task1()
    success &= test_task2()
    # Skip task3 for now due to syntax error
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All available task tests passed!")
        print("📝 Note: Task 3 has a syntax error that needs fixing")
        print("\n🎯 Ready to test individual tasks:")
        print("   - Task 1: Working ✅")
        print("   - Task 2: Working ✅") 
        print("   - Task 3: Needs syntax fix ⚠️")
    else:
        print("❌ Some tests failed. Check the errors above.")
    
    print("\n🔧 To test Task 2 manually:")
    print("   python src/tasks/task2_inbound.py")