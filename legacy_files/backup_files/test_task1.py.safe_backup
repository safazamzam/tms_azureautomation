#!/usr/bin/env python3
"""
Task 1 Test Runner - Windows Compatible (No Emojis)
Test script for Task 1 (New Relic + Azure Blob monitoring) without dependencies.
Uses mock data to validate the workflow and payload construction.
"""

import json
import logging
import sys
from datetime import datetime
import pytz
from config import load_config, validate_config
from main import NewRelicMonitor, AzureBlobProcessor, PayloadSender


class Task1TestRunner:
    """Test runner for Task 1 without external dependencies."""

    def __init__(self, config):
        self.config = config
        self.setup_logging()

        # Initialize components
        self.newrelic_monitor = NewRelicMonitor(
            config['newrelic']['account_id'],
            config['newrelic']['api_key']
        )
        self.blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['logging']['level']
        )
        self.payload_sender = PayloadSender(
            config['endpoint']['url'],
            config['endpoint']['headers'].get('Authorization')
        )

    def setup_logging(self):
        """Configure logging settings."""
        log_file = "task1_test.log"
        logging.basicConfig(
            level=getattr(logging, self.config['logging']['level']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )

    def get_business_date(self) -> str:
        """Get current business date for testing."""
        return datetime.now().strftime('%Y-%m-%d')

    def run_test_task1(self) -> bool:
        """Run Task 1 test with mock data."""
        logging.info("[TEST] TESTING TASK 1 - New Relic + Azure Blob Monitoring")
        logging.info("=" * 65)
        logging.info("NOTE: Using mock data for testing purposes")
        
        try:
            # Mock business date
            business_date = self.get_business_date()
            logging.info(f"[DATE] Testing with business date: {business_date}")
            
            # Step 1: Mock New Relic job completion check
            logging.info("[STEP] Step 1: Mock New Relic job completion check...")
            logging.info("[OK] New Relic job completion check passed! (mocked)")
            
            # Step 2: Mock Azure Blob timestamp collection
            logging.info("[STEP] Step 2: Mock Azure Blob timestamp collection...")
            
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Mock regular file timestamp
            regular_timestamp = current_time
            logging.info(f"Regular file timestamp: {regular_timestamp}")
            
            # Mock prepaid file timestamp  
            prepaid_timestamp = current_time
            logging.info(f"Prepaid file timestamp: {prepaid_timestamp}")
            
            # Construct Task 1 payload
            payload = {
                "task": "Task1",
                "RegularFile": regular_timestamp,
                "PrepaidFile": prepaid_timestamp
            }
            
            logging.info("[SEND] Task 1 test payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Ask user before sending
            user_input = input("\\nDo you want to send this test payload to your endpoint? (y/N): ").strip().lower()
            
            if user_input in ['y', 'yes']:
                success = self.payload_sender.send_payload(payload)
                if success:
                    logging.info("[OK] Task 1 test payload sent successfully!")
                    return True
                else:
                    logging.error("[ERROR] Failed to send Task 1 test payload")
                    return False
            else:
                logging.info("Task 1 test payload NOT sent (user choice)")
                logging.info("Test completed successfully without sending payload")
                return True
                
        except Exception as e:
            logging.error(f"[ERROR] Task 1 test failed with error: {e}")
            return False

    def run_test_task1_automated(self) -> bool:
        """Run automated Task 1 test without user interaction."""
        logging.info("[TEST] TESTING TASK 1 - Automated Run")
        logging.info("=" * 40)
        
        try:
            business_date = self.get_business_date()
            logging.info(f"[DATE] Testing with business date: {business_date}")
            
            # Mock timestamps
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            payload = {
                "task": "Task1",
                "RegularFile": current_time,
                "PrepaidFile": current_time
            }
            
            logging.info("[SEND] Task 1 automated payload:")
            logging.info(json.dumps(payload, indent=2))
            
            # Automatically send payload
            success = self.payload_sender.send_payload(payload)
            if success:
                logging.info("[OK] Task 1 automated payload sent successfully!")
                return True
            else:
                logging.error("[ERROR] Failed to send Task 1 automated payload")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] Task 1 automated test failed: {e}")
            return False


def main():
    """Main function to run Task 1 test."""
    print("[TEST] TASK 1 TEST RUNNER")
    print("=" * 25)
    print("Testing Task 1 workflow with mock data")
    print("New Relic monitoring + Azure blob processing")
    print()
    
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        # Run test
        test_runner = Task1TestRunner(config)
        success = test_runner.run_test_task1()
        
        if success:
            print("\\n[OK] Task 1 test completed successfully!")
        else:
            print("\\n[ERROR] Task 1 test completed with issues")
            
    except Exception as e:
        logging.error(f"[ERROR] Task 1 test runner failed: {e}")
        print(f"\\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()