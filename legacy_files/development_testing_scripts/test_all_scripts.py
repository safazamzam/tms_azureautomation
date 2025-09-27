#!/usr/bin/env python3
"""
Comprehensive Task Testing Suite
===============================
Test all tasks and components one by one with detailed reporting.
"""

import sys
import os
import traceback
from datetime import datetime

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class TestResults:
    """Track test results and generate reports"""
    
    def __init__(self):
        self.tests = []
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def add_result(self, test_name, status, message="", details=""):
        """Add a test result"""
        result = {
            'name': test_name,
            'status': status,  # 'PASS', 'FAIL', 'WARN'
            'message': message,
            'details': details,
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        self.tests.append(result)
        
        if status == 'PASS':
            self.passed += 1
        elif status == 'FAIL':
            self.failed += 1
        elif status == 'WARN':
            self.warnings += 1
    
    def print_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "="*80)
        print("🧪 COMPREHENSIVE TEST RESULTS SUMMARY")
        print("="*80)
        
        for test in self.tests:
            status_icon = "✅" if test['status'] == 'PASS' else "❌" if test['status'] == 'FAIL' else "⚠️"
            print(f"{status_icon} {test['name']} - {test['status']}")
            if test['message']:
                print(f"   💬 {test['message']}")
            if test['details'] and test['status'] == 'FAIL':
                print(f"   🔍 {test['details']}")
        
        print("\n" + "="*80)
        print(f"📊 FINAL RESULTS: {self.passed} PASSED | {self.failed} FAILED | {self.warnings} WARNINGS")
        
        success_rate = (self.passed / len(self.tests)) * 100 if self.tests else 0
        print(f"🎯 SUCCESS RATE: {success_rate:.1f}%")
        
        if self.failed == 0:
            print("🎉 ALL CRITICAL TESTS PASSED!")
        else:
            print("⚠️  Some tests failed - see details above")


def test_core_modules(results):
    """Test all core modules one by one"""
    print("🧪 Testing Core Modules")
    print("-" * 40)
    
    # Test configuration loading
    try:
        from core.config import load_config, validate_config
        config = load_config()
        results.add_result("Core Config Module", "PASS", "Configuration loaded successfully")
        print("✅ Config module working")
    except Exception as e:
        results.add_result("Core Config Module", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Config module error: {e}")
        return False  # Critical failure
    
    # Test database manager
    try:
        from core.database import SQLDatabaseManager
        # Test instantiation
        db_mgr = SQLDatabaseManager("test_server", "test_user", "test_pass")
        results.add_result("Core Database Module", "PASS", "SQLDatabaseManager created successfully")
        print("✅ Database manager working")
    except Exception as e:
        results.add_result("Core Database Module", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Database manager error: {e}")
    
    # Test blob storage
    try:
        from core.blob_storage import AzureBlobProcessor
        blob_processor = AzureBlobProcessor("test_connection_string")
        results.add_result("Core Blob Storage Module", "PASS", "AzureBlobProcessor created successfully")
        print("✅ Blob storage working")
    except Exception as e:
        results.add_result("Core Blob Storage Module", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Blob storage error: {e}")
    
    # Test scheduler
    try:
        from core.scheduler import TaskScheduler
        scheduler = TaskScheduler(config)
        results.add_result("Core Scheduler Module", "PASS", "TaskScheduler created successfully")
        print("✅ Scheduler working")
    except Exception as e:
        results.add_result("Core Scheduler Module", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Scheduler error: {e}")
    
    return True


def test_utilities(results):
    """Test utility modules"""
    print("\n🧪 Testing Utility Modules")
    print("-" * 40)
    
    # Test query manager
    try:
        from utils.query_manager import query_manager
        
        # Test query listing
        task2_queries = query_manager.list_available_queries('task2')
        if len(task2_queries) > 0:
            results.add_result("Query Manager - Listing", "PASS", f"Found {len(task2_queries)} Task 2 queries")
            print(f"✅ Query listing: {len(task2_queries)} queries found")
        else:
            results.add_result("Query Manager - Listing", "FAIL", "No queries found")
            print("❌ No queries found")
        
        # Test query formatting
        sample_query = query_manager.get_formatted_query('task2', 'MYTR_DEALER_RETURN_COUNT_QUERY', '2025-09-26')
        if sample_query and 'SELECT' in sample_query.upper() and '2025-09-26' in sample_query:
            results.add_result("Query Manager - Formatting", "PASS", "Query formatting working correctly")
            print("✅ Query formatting working")
        else:
            results.add_result("Query Manager - Formatting", "FAIL", "Query formatting not working")
            print("❌ Query formatting failed")
            
    except Exception as e:
        results.add_result("Query Manager", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Query manager error: {e}")
    
    # Test payload sender
    try:
        from utils.payload_sender import PayloadSender
        payload_sender = PayloadSender("http://test-endpoint.com")
        results.add_result("Payload Sender Module", "PASS", "PayloadSender created successfully")
        print("✅ Payload sender working")
    except Exception as e:
        results.add_result("Payload Sender Module", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Payload sender error: {e}")


def test_sql_queries(results):
    """Test SQL query configuration system"""
    print("\n🧪 Testing SQL Query System")
    print("-" * 40)
    
    try:
        from utils.query_manager import query_manager
        
        total_queries = 0
        for task_name in ['task1', 'task2', 'task3']:
            queries = query_manager.list_available_queries(task_name)
            total_queries += len(queries)
            
            if len(queries) > 0:
                results.add_result(f"SQL Queries - {task_name.upper()}", "PASS", f"{len(queries)} queries configured")
                print(f"✅ {task_name.upper()}: {len(queries)} queries")
            else:
                results.add_result(f"SQL Queries - {task_name.upper()}", "WARN", "No queries found")
                print(f"⚠️ {task_name.upper()}: No queries found")
        
        results.add_result("SQL Query System Overall", "PASS", f"Total {total_queries} queries configured across all tasks")
        print(f"✅ Total: {total_queries} queries configured")
        
    except Exception as e:
        results.add_result("SQL Query System", "FAIL", str(e), traceback.format_exc())
        print(f"❌ SQL query system error: {e}")


def test_task1(results):
    """Test Task 1 - Morning Data Collection"""
    print("\n🧪 Testing Task 1 - Morning Data Collection")
    print("-" * 40)
    
    try:
        # Test imports
        from tasks.task1_morning_data import NewRelicMonitor, AzureBlobProcessor, Task1MorningDataCollector
        results.add_result("Task 1 - Imports", "PASS", "All imports successful")
        print("✅ Imports successful")
        
        # Test configuration loading
        from core.config import load_config
        config = load_config()
        results.add_result("Task 1 - Configuration", "PASS", "Configuration loaded")
        print("✅ Configuration loaded")
        
        # Test main class instantiation
        task1 = Task1MorningDataCollector(config)
        results.add_result("Task 1 - Instantiation", "PASS", "Task1MorningDataCollector created successfully")
        print("✅ Task 1 instance created")
        
        # Test if run method exists
        if hasattr(task1, 'run_task1'):
            results.add_result("Task 1 - Run Method", "PASS", "run_task1() method available")
            print("✅ run_task1() method found")
        else:
            results.add_result("Task 1 - Run Method", "WARN", "run_task1() method not found")
            print("⚠️ run_task1() method not found")
        
        results.add_result("Task 1 Overall", "PASS", "Task 1 is ready to run")
        
    except Exception as e:
        results.add_result("Task 1 Overall", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Task 1 error: {e}")


def test_task2(results):
    """Test Task 2 - Inbound Operations"""
    print("\n🧪 Testing Task 2 - Inbound Operations")
    print("-" * 40)
    
    try:
        # Test imports
        from tasks.task2_inbound import Task2InboundChecker
        results.add_result("Task 2 - Imports", "PASS", "Task2InboundChecker imported successfully")
        print("✅ Imports successful")
        
        # Test configuration loading
        from core.config import load_config
        config = load_config()
        results.add_result("Task 2 - Configuration", "PASS", "Configuration loaded")
        print("✅ Configuration loaded")
        
        # Test main class instantiation
        task2 = Task2InboundChecker(config)
        results.add_result("Task 2 - Instantiation", "PASS", "Task2InboundChecker created successfully")
        print("✅ Task 2 instance created")
        
        # Test business date calculation
        business_date = task2.get_business_date()
        if business_date:
            results.add_result("Task 2 - Business Date", "PASS", f"Business date calculated: {business_date}")
            print(f"✅ Business date: {business_date}")
        else:
            results.add_result("Task 2 - Business Date", "FAIL", "Business date calculation failed")
            print("❌ Business date calculation failed")
        
        # Test if run method exists
        if hasattr(task2, 'run_task2'):
            results.add_result("Task 2 - Run Method", "PASS", "run_task2() method available")
            print("✅ run_task2() method found")
        else:
            results.add_result("Task 2 - Run Method", "FAIL", "run_task2() method not found")
            print("❌ run_task2() method not found")
        
        results.add_result("Task 2 Overall", "PASS", "Task 2 is ready to run")
        
    except Exception as e:
        results.add_result("Task 2 Overall", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Task 2 error: {e}")


def test_task3(results):
    """Test Task 3 - Outbound Operations"""
    print("\n🧪 Testing Task 3 - Outbound Operations")
    print("-" * 40)
    
    try:
        # Test imports
        from tasks.task3_outbound import Task3OutboundChecker
        results.add_result("Task 3 - Imports", "PASS", "Task3OutboundChecker imported successfully")
        print("✅ Imports successful")
        
        # Test configuration loading
        from core.config import load_config
        config = load_config()
        results.add_result("Task 3 - Configuration", "PASS", "Configuration loaded")
        print("✅ Configuration loaded")
        
        # Test main class instantiation
        task3 = Task3OutboundChecker(config)
        results.add_result("Task 3 - Instantiation", "PASS", "Task3OutboundChecker created successfully")
        print("✅ Task 3 instance created")
        
        # Test if run method exists
        if hasattr(task3, 'run_task3'):
            results.add_result("Task 3 - Run Method", "PASS", "run_task3() method available")
            print("✅ run_task3() method found")
        else:
            results.add_result("Task 3 - Run Method", "WARN", "run_task3() method not found")
            print("⚠️ run_task3() method not found")
        
        results.add_result("Task 3 Overall", "PASS", "Task 3 is ready to run")
        
    except Exception as e:
        results.add_result("Task 3 Overall", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Task 3 error: {e}")


def test_main_entry_point(results):
    """Test the main entry point"""
    print("\n🧪 Testing Main Entry Point")
    print("-" * 40)
    
    try:
        # Test main.py imports
        from main import AutomationApp
        results.add_result("Main Entry Point - Import", "PASS", "AutomationApp imported successfully")
        print("✅ Main entry point import successful")
        
        # Test help functionality
        app = AutomationApp()
        if hasattr(app, 'show_help'):
            results.add_result("Main Entry Point - Help", "PASS", "Help functionality available")
            print("✅ Help functionality available")
        
        results.add_result("Main Entry Point Overall", "PASS", "Main entry point ready")
        
    except Exception as e:
        results.add_result("Main Entry Point Overall", "FAIL", str(e), traceback.format_exc())
        print(f"❌ Main entry point error: {e}")


def main():
    """Run comprehensive test suite"""
    print("🚀 COMPREHENSIVE AUTOMATION SYSTEM TEST SUITE")
    print("=" * 80)
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    results = TestResults()
    
    # Run all tests
    test_core_modules(results)
    test_utilities(results)  
    test_sql_queries(results)
    test_task1(results)
    test_task2(results)
    test_task3(results)
    test_main_entry_point(results)
    
    # Print comprehensive summary
    results.print_summary()
    
    # Return success/failure for CI/CD
    return results.failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)