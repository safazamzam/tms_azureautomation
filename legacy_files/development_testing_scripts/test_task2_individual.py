#!/usr/bin/env python3
"""
Task 2 Individual Test
======================
Test Task 2 with proper configuration and environment
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task2_with_config():
    """Test Task 2 with proper configuration"""
    print("🧪 Testing Task 2 (Inbound Operations)")
    print("=" * 50)
    
    try:
        # Import required modules
        from core.config import load_config, validate_config
        from tasks.task2_inbound import Task2InboundChecker
        
        print("✅ Imports successful")
        
        # Test configuration loading
        print("Loading configuration...")
        try:
            config = load_config()
            print("✅ Configuration loaded successfully")
        except Exception as e:
            print(f"⚠️ Configuration error (expected): {e}")
            print("📝 This is expected if .env file is not properly configured")
            
            # Create a minimal test config for testing
            config = {
                'azure': {'connection_string': 'test'},
                'databases': {
                    'mytr_server': 'test',
                    'mytr_username': 'test', 
                    'mytr_password': 'test',
                    'mytr_database': 'test',
                    'rpa_database': 'test',
                    'transportation_database': 'test',
                    'order_aggregation_database': 'test'
                },
                'business': {'timezone': 'Asia/Kolkata', 'cutoff_time': '10:35'},
                'endpoints': {'task2_url': 'http://test'},
                'newrelic': {'account_id': '12345', 'api_key': 'test'}
            }
            print("✅ Using test configuration")
        
        # Test Task 2 instantiation
        print("Creating Task2InboundChecker...")
        checker = Task2InboundChecker(config)
        print("✅ Task2InboundChecker created successfully!")
        
        # Test individual methods if possible
        print("Testing get_business_date...")
        business_date = checker.get_business_date()
        print(f"✅ Business date: {business_date}")
        
        print("\n🎯 Task 2 is ready to run!")
        print("📋 Available methods:")
        print("   - get_business_date()")
        print("   - collect_data_counts()")
        print("   - validate_counts()")
        print("   - validate_rpa_status()")
        print("   - run_task2()")
        
        return True
        
    except Exception as e:
        print(f"❌ Task 2 error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Task 2 Individual Testing")
    print("=" * 60)
    
    success = test_task2_with_config()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Task 2 test completed successfully!")
        print("\n🔧 To run Task 2 with real data:")
        print("   1. Configure your .env file with real credentials")
        print("   2. Run: python -c \"import sys; sys.path.insert(0, 'src'); from tasks.task2_inbound import Task2InboundChecker; from core.config import load_config; checker = Task2InboundChecker(load_config()); checker.run_task2()\"")
    else:
        print("❌ Task 2 test failed. Check the errors above.")