#!/usr/bin/env python3
"""
Test Task 3 New Relic Integration
=================================
Quick test to verify the New Relic orderlines completion check works.
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task3_newrelic():
    """Test Task 3 New Relic integration"""
    print("🧪 Testing Task 3 New Relic Integration")
    print("=" * 50)
    
    try:
        # Import and test configuration
        from src.core.config import load_config
        print("✅ Configuration import successful")
        
        config = load_config()
        print("✅ Configuration loaded successfully")
        
        # Test Task 3 import
        from src.tasks.task3_outbound import Task3OutboundChecker
        print("✅ Task 3 import successful")
        
        # Test instance creation
        task3 = Task3OutboundChecker(config)
        print("✅ Task 3 instance created successfully")
        
        # Test New Relic monitor creation
        newrelic_monitor = task3.newrelic_monitor
        print("✅ New Relic monitor initialized")
        
        # Test query retrieval
        from src.utils.query_manager import SQLQueryManager
        query_manager = SQLQueryManager()
        newrelic_query = query_manager.get_query('task3', 'NEWRELIC_ORDERLINES_COMPLETION_QUERY')
        
        if newrelic_query:
            print("✅ New Relic query retrieved successfully")
            print(f"📋 Query: {newrelic_query.strip()}")
        else:
            print("❌ Failed to retrieve New Relic query")
            return False
        
        print("\n🎯 New Relic Integration Test Results:")
        print("=" * 50)
        print("✅ All imports working")
        print("✅ Configuration loaded")
        print("✅ New Relic monitor initialized") 
        print("✅ Query manager working")
        print("✅ New Relic orderlines query available")
        
        print("\n📝 Next Steps:")
        print("- Task 3 will now check New Relic logs first")
        print("- Retries every 5 minutes until orderlines completion found")
        print("- Expected pattern: 'MethodName : receiveQueueMessage | Total Orderlines in File'")
        print("- Only proceeds to database validation after New Relic confirmation")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_task3_newrelic()
    sys.exit(0 if success else 1)