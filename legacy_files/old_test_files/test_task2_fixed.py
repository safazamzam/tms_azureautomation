#!/usr/bin/env python3
"""
Task 2 Test Runner - Windows Compatible (No Emojis)
Test script for Task 2 (Inbound Operations) without SQL database dependencies.
Uses mock data to validate the workflow and payload construction.
"""

import json
import logging
import sys
from datetime import datetime
import pytz
from config import load_config, validate_config
from main import AzureBlobProcessor, PayloadSender


class Task2TestRunner:
    """Test runner for Task 2 without SQL dependencies."""

    def __init__(self, config):
        self.config = config
        self.setup_logging()

        # Initialize components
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
        log_file = "task2_test.log"
        logging.basicConfig(
            level=getattr(logging, self.config['logging']['level']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )

    def is_task2_time(self) -> bool:
        """Mock time check - always returns True for testing."""
        return True  # Always return True for testing

    def get_business_date(self) -> str:
        """Get current business date for testing."""
        return datetime.now().strftime('%Y-%m-%d')

    def run_test_task2(self) -> bool:
        """Run Task 2 test with mock data."""
        logging.info("TESTING TASK 2 - Inbound Operations Check")
        logging.info("=" * 60)
        logging.info("NOTE: Using mock SQL data for testing purposes")
        
        try:
            # Mock business date
            business_date = self.get_business_date()
            logging.info(f"Testing with business date: {business_date}")
            
            # Step 1: Mock count data collection
            logging.info("Step 1: Collecting mock count data...")
            mytr_dr_count = 85  # Mock dealer return count
            mytr_mnl_count = 17  # Mock manual orders count
            mytr_total_count = mytr_dr_count + mytr_mnl_count  # Mock total
            rpa_count = 452  # Mock RPA count
            
            logging.info(f"  MyTR Dealer Return count: {mytr_dr_count}")
            logging.info(f"  MyTR Manual Orders count: {mytr_mnl_count}")
            logging.info(f"  RPA Orders count: {rpa_count}")
            logging.info(f"  Transportation Total count: {mytr_total_count}")
            
            # Step 2: Mock count validation
            logging.info("Step 2: Validating counts...")
            expected_total = mytr_dr_count + mytr_mnl_count
            if expected_total == mytr_total_count:
                logging.info("Count validation passed!")
            else:
                logging.error(f"Count validation failed! Expected {expected_total}, got {mytr_total_count}")
                return False
            
            # Step 3-6: Mock other validations
            logging.info("Step 3: Mock RPA status validation...")
            logging.info("RPA status validation passed! (mocked)")
            
            logging.info("Step 4: Mock batch control validation...")
            logging.info("Batch control validation passed! (mocked)")
            
            logging.info("Step 5: Mock bulk plan validation...")
            logging.info("Bulk plan status validation passed! (mocked)")
            
            # Step 6: Collect mock payload data
            logging.info("Step 6: Collecting mock payload data...")
            
            # Try to get real RPA timestamp from blob storage
            try:
                rpa_regular_container = self.config['azure']['rpa_regular_container']
                rpa_timestamp = self.blob_processor.get_file_timestamp(
                    rpa_regular_container, 'AB01TC.RPAOUT.txt', business_date
                )
                if not rpa_timestamp:
                    rpa_timestamp = datetime.now().strftime('%I:%M %p')
                    logging.info(f"Using mock RPA timestamp: {rpa_timestamp}")
            except Exception as e:
                logging.error(f"Error getting RPA timestamp: {e}")
                rpa_timestamp = datetime.now().strftime('%I:%M %p')
                logging.info(f"Using mock RPA timestamp: {rpa_timestamp}")
            
            # Mock other timestamps
            current_time = datetime.now().strftime('%I:%M %p')
            
            payload_data = {
                'mytr_orders_count': mytr_dr_count,  # Use dealer returns count
                'rpa_count': rpa_count,
                'RPA_Inbound_Orders_timestamp': rpa_timestamp,
                'MyTR_Orders_timestamp': current_time,
                'Transportation_Order_Service_timestamp': current_time,
                'Inbound_OTM_Bulk_Plan_Run_timestamp': current_time
            }
            
            # Construct final payload
            payload = {
                "task": "Task2",
                "status_color": "GREEN",
                **payload_data
            }
            
            logging.info("Task 2 test payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Ask user before sending
            user_input = input("\\nDo you want to send this test payload to your endpoint? (y/N): ").strip().lower()
            
            if user_input in ['y', 'yes']:
                success = self.payload_sender.send_payload(payload)
                if success:
                    logging.info("Task 2 test payload sent successfully!")
                    return True
                else:
                    logging.error("Failed to send Task 2 test payload")
                    return False
            else:
                logging.info("Task 2 test payload NOT sent (user choice)")
                logging.info("Test completed successfully without sending payload")
                return True
                
        except Exception as e:
            logging.error(f"Task 2 test failed with error: {e}")
            return False
    
    def run_test_task2_automated(self) -> bool:
        """Run automated Task 2 test without user interaction."""
        logging.info("TESTING TASK 2 - Inbound Operations Check")
        logging.info("=" * 60)
        logging.info("NOTE: Using mock SQL data for testing purposes")
        
        try:
            # Mock business date
            business_date = self.get_business_date()
            logging.info(f"Testing with business date: {business_date}")
            
            # Step 1: Mock count collection
            logging.info("Step 1: Collecting mock count data...")
            mytr_dr_count = 85
            mytr_mnl_count = 17
            mytr_total_count = mytr_dr_count + mytr_mnl_count
            rpa_count = 452
            
            logging.info(f"  MyTR counts: DR={mytr_dr_count}, Manual={mytr_mnl_count}, Total={mytr_total_count}")
            logging.info(f"  RPA Orders count: {rpa_count}")
            
            # Step 2: Mock count validation
            logging.info("Step 2: Validating counts...")
            expected_total = mytr_dr_count + mytr_mnl_count
            if expected_total == mytr_total_count:
                logging.info("Count validation passed!")
            else:
                logging.error(f"Count validation failed!")
                return False
            
            # Step 3-6: Mock other validations
            validations = [
                "rpa status validation", 
                "batch control validation", 
                "bulk plan validation"
            ]
            
            for step_num, validation_name in enumerate(validations, 3):
                logging.info(f"Step {step_num}: Mock {validation_name}...")
                logging.info(f"{validation_name.title()} passed! (mocked)")
            
            # Step 6: Collect mock payload data
            logging.info("Step 6: Collecting mock payload data...")
            
            current_time = datetime.now().strftime('%I:%M %p')
            payload_data = {
                'mytr_orders_count': mytr_dr_count,
                'rpa_count': rpa_count,
                'RPA_Inbound_Orders_timestamp': current_time,
                'MyTR_Orders_timestamp': current_time,
                'Transportation_Order_Service_timestamp': current_time,
                'Inbound_OTM_Bulk_Plan_Run_timestamp': current_time
            }
            
            payload = {
                "task": "Task2",
                "status_color": "GREEN",
                **payload_data
            }
            
            logging.info("Task 2 test payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Automatically send payload
            success = self.payload_sender.send_payload(payload)
            if success:
                logging.info("Task 2 test payload sent successfully!")
                return True
            else:
                logging.error("Failed to send Task 2 test payload")
                return False
                
        except Exception as e:
            logging.error(f"Task 2 test failed with error: {e}")
            return False


def main():
    """Main function to run Task 2 test."""
    print("TASK 2 TEST RUNNER")
    print("=" * 50)
    print("Testing Task 2 workflow with mock SQL data")
    print("This bypasses all time checks and SQL dependencies")
    print()
    
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        # Run test
        test_runner = Task2TestRunner(config)
        success = test_runner.run_test_task2()
        
        if success:
            print("\\nTask 2 test completed successfully!")
        else:
            print("\\nTask 2 test completed with issues")
            
    except Exception as e:
        logging.error(f"Task 2 test runner failed: {e}")
        print(f"\\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()