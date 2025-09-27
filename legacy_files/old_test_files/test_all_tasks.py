#!/usr/bin/env python3
"""
All-Tasks Test Runner
Comprehensive testing script that runs all three automation tasks sequentially
with mock data and bypassed time restrictions.

Task 1: New Relic + Azure Blob Processing
Task 2: Inbound Operations + SQL Validation  
Task 3: New Relic Prerequisite + Outbound Operations + SQL Validation
"""

import sys
import time
import logging
from datetime import datetime
from config import load_config, validate_config


def setup_logging():
    """Configure logging for comprehensive testing."""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler('test_all_tasks.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )


class AllTasksTestRunner:
    """Comprehensive test runner for all automation tasks."""
    
    def __init__(self, config):
        self.config = config
        self.results = {}
        
    def run_all_tests(self) -> dict:
        """Run all task tests sequentially."""
        print("🧪 ALL-TASKS COMPREHENSIVE TEST RUNNER")
        print("=" * 60)
        print("Testing all three automation tasks with mock data")
        print("This bypasses all time checks and external dependencies")
        print("=" * 60)
        
        # Test Task 1
        print("\n🔄 STARTING TASK 1 TEST...")
        print("-" * 40)
        task1_result = self.test_task1()
        self.results['Task1'] = task1_result
        print(f"Task 1 Result: {'✅ PASSED' if task1_result else '❌ FAILED'}")
        
        # Wait between tests
        print("\n⏳ Waiting 3 seconds before next test...")
        time.sleep(3)
        
        # Test Task 2  
        print("\n🔄 STARTING TASK 2 TEST...")
        print("-" * 40)
        task2_result = self.test_task2()
        self.results['Task2'] = task2_result
        print(f"Task 2 Result: {'✅ PASSED' if task2_result else '❌ FAILED'}")
        
        # Wait between tests
        print("\n⏳ Waiting 3 seconds before next test...")
        time.sleep(3)
        
        # Test Task 3
        print("\n🔄 STARTING TASK 3 TEST...")
        print("-" * 40)
        task3_result = self.test_task3()
        self.results['Task3'] = task3_result
        print(f"Task 3 Result: {'✅ PASSED' if task3_result else '❌ FAILED'}")
        
        return self.results
    
    def test_task1(self) -> bool:
        """Test Task 1 with mock data."""
        try:
            # Import and run Task 1 test
            from test_script import TestAutomationScript
            
            test_script = TestAutomationScript(self.config)
            # Run without user interaction for automated testing
            success = test_script.run_test_automated()
            
            logging.info(f"Task 1 test completed: {'Success' if success else 'Failed'}")
            return success
            
        except Exception as e:
            logging.error(f"Task 1 test failed with error: {e}")
            return False
    
    def test_task2(self) -> bool:
        """Test Task 2 with mock data."""
        try:
            # Import and run Task 2 test
            from test_task2 import Task2TestRunner
            
            test_runner = Task2TestRunner(self.config)
            # Run without user interaction for automated testing
            success = test_runner.run_test_task2_automated()
            
            logging.info(f"Task 2 test completed: {'Success' if success else 'Failed'}")
            return success
            
        except Exception as e:
            logging.error(f"Task 2 test failed with error: {e}")
            return False
    
    def test_task3(self) -> bool:
        """Test Task 3 with mock data."""
        try:
            # Import and run Task 3 test
            from test_task3 import Task3TestRunner
            
            test_runner = Task3TestRunner(self.config)
            # Run without user interaction for automated testing
            success = test_runner.run_test_task3_automated()
            
            logging.info(f"Task 3 test completed: {'Success' if success else 'Failed'}")
            return success
            
        except Exception as e:
            logging.error(f"Task 3 test failed with error: {e}")
            return False
    
    def print_summary(self):
        """Print comprehensive test summary."""
        print("\n" + "=" * 60)
        print("🎯 COMPREHENSIVE TEST RESULTS SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results.values() if result)
        failed_tests = total_tests - passed_tests
        
        for task, result in self.results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{task}: {status}")
        
        print("-" * 60)
        print(f"📊 SUMMARY: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Your automation system is working correctly.")
        else:
            print(f"⚠️  {failed_tests} test(s) failed. Please check the logs for details.")
        
        print(f"📝 Detailed logs saved to: test_all_tasks.log")


def main():
    """Main function to run comprehensive tests."""
    try:
        # Setup logging
        setup_logging()
        
        # Load configuration
        config = load_config()
        if not validate_config(config):
            print("❌ Configuration validation failed!")
            return
        
        print(f"Loaded configuration from {config.get('config_source', 'unknown')}")
        
        # Run all tests
        test_runner = AllTasksTestRunner(config)
        results = test_runner.run_all_tests()
        
        # Print summary
        test_runner.print_summary()
        
        # Return appropriate exit code
        if all(results.values()):
            sys.exit(0)  # All tests passed
        else:
            sys.exit(1)  # Some tests failed
            
    except KeyboardInterrupt:
        print("\n🛑 Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal error in test runner: {e}")
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()