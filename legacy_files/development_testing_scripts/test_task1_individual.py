#!/usr/bin/env python3
"""
Task 1 Individual Test
======================
Test Task 1 (Morning Data Collection) with proper configuration
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_task1():
    """Test Task 1 functionality"""
    print("🧪 Testing Task 1 (Morning Data Collection)")
    print("=" * 50)
    
    try:
        # Import Task 1
        from tasks.task1_morning_data import NewRelicMonitor, AzureBlobProcessor, Task1MorningDataCollector
        print("✅ Task 1 imports successful")
        
        # Test configuration
        from core.config import load_config
        config = load_config()
        print("✅ Configuration loaded")
        
        # Test creating Task 1 instance
        print("Creating Task1MorningDataCollector instance...")
        task1 = Task1MorningDataCollector(config)
        print("✅ Task1MorningDataCollector created successfully!")
        
        print("\n🎯 Task 1 is ready to run!")
        print("📋 Key components:")
        print("   - NewRelicMonitor: For NRQL queries")
        print("   - AzureBlobProcessor: For Azure blob operations")
        print("   - Task1MorningDataCollector: Main orchestrator")
        
        return True
        
    except Exception as e:
        print(f"❌ Task 1 error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Task 1 Individual Testing")
    print("=" * 60)
    
    success = test_task1()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Task 1 test completed successfully!")
        print("\n🔧 To run Task 1 with real data:")
        print("   1. Configure your .env file with New Relic and Azure credentials")
        print("   2. Run: python -c \"import sys; sys.path.insert(0, 'src'); from tasks.task1_morning_data import Task1MorningData; from core.config import load_config; task1 = Task1MorningData(load_config()); task1.run_task1()\"")
    else:
        print("❌ Task 1 test failed. Check the errors above.")