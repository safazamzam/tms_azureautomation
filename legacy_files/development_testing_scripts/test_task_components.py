#!/usr/bin/env python3
"""
Simple test to verify individual task functionality
"""
import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task_imports():
    """Test if we can import the task modules"""
    print("🧪 Testing Task Imports")
    print("=" * 40)
    
    try:
        # Test basic imports first
        print("Testing basic imports...")
        from src.core.config import load_config
        print("✅ Config import successful")
        
        from src.utils.query_manager import query_manager
        print("✅ Query manager import successful")
        
        from src.core.database import SQLDatabaseManager
        print("✅ Database manager import successful")
        
        print("\n🎯 Basic imports working!")
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_query_manager():
    """Test query manager functionality"""
    print("\n🧪 Testing Query Manager")
    print("=" * 40)
    
    try:
        from src.utils.query_manager import query_manager
        
        # Test listing queries
        task2_queries = query_manager.list_available_queries('task2')
        print(f"✅ Found {len(task2_queries)} Task 2 queries")
        
        # Test getting a specific query
        query = query_manager.get_formatted_query('task2', 'MYTR_DEALER_RETURN_COUNT_QUERY', '2025-09-26')
        if query:
            print("✅ Query formatting successful")
        else:
            print("❌ Query formatting failed")
            
        return True
        
    except Exception as e:
        print(f"❌ Query manager error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Individual Task Components")
    print("=" * 50)
    
    success = True
    success &= test_task_imports()
    success &= test_query_manager()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ All component tests passed!")
    else:
        print("❌ Some tests failed. Check the errors above.")