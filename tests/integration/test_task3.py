#!/usr/bin/env python3
"""
Task 3 Test Runner - Windows Compatible (No Emojis)
Test script for Task 3 (Outbound Operations) without SQL database dependencies.
Uses mock data to validate the workflow and payload construction.
"""

import json
import logging
import sys
from datetime import datetime
import pytz
from config import load_config, validate_config
from main import AzureBlobProcessor, PayloadSender


class Task3TestRunner:
    """Test runner for Task 3 without SQL dependencies."""
    
    def __init__(self, config):
        self.config = config
        self.setup_logging()
        
        # Initialize components
        self.blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['business']['time_format']
        )
        
        self.payload_sender = PayloadSender(
            config['endpoint']['url'],
            config['endpoint'].get('headers', {})
        )
    
    def setup_logging(self):
        """Configure logging settings."""
        log_level = self.config.get('logging', {}).get('level', 'INFO')
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format,
            handlers=[
                logging.FileHandler('test_task3.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def is_task3_time(self) -> bool:
        """Check if current time is after 12:35 PM IST (bypassed for testing)."""
        return True  # Always return True for testing
    
    def get_business_date(self) -> str:
        """Get current business date for testing."""
        return datetime.now().strftime('%Y-%m-%d')
    
    def check_newrelic_orderlines_completion(self) -> bool:
        """Mock New Relic orderlines completion check for testing."""
        logging.info("[CHECK] [TEST] Checking New Relic for 'Total Orderlines in File' completion...")
        logging.info("[OK] [TEST] Mock New Relic check passed - orderlines completion confirmed!")
        return True
    
    def run_test_task3(self) -> bool:
        """Run Task 3 test with mock data."""
        logging.info("[TEST] TESTING TASK 3 - Outbound Operations Check")
        logging.info("=" * 60)
        logging.info("NOTE: Using mock SQL data for testing purposes")
        
        try:
            # Mock business date
            business_date = self.get_business_date()
            logging.info(f"[DATE] Testing with business date: {business_date}")
            
            # Step 0: Check New Relic for orderlines completion (PREREQUISITE)
            logging.info("[CHECK] Step 0: Checking New Relic for 'Total Orderlines in File' completion...")
            if not self.check_newrelic_orderlines_completion():
                logging.error("[ERROR] New Relic orderlines completion check failed - stopping Task 3")
                return False
            
            logging.info("[OK] New Relic orderlines completion confirmed! Proceeding with validations...")
            
            # Step 1-6: Mock validations
            validations = [
                ("Order Selector", True),
                ("Aggregation Service", True),
                ("Archive Count Match", True),
                ("Outbound Batch Control", True),
                ("Bulk Plan Status", True),
                ("OTM Bulk Plan File", True)  # Mock as successful
            ]
            
            for step, (validation_name, result) in enumerate(validations, 1):
                logging.info(f"[STEP] Step {step}: {validation_name} Validation...")
                if result:
                    logging.info(f"[OK] {validation_name} validation passed! (mocked)")
                else:
                    logging.error(f"[ERROR] {validation_name} validation failed! (mocked)")
                    return False
            
            logging.info("[OK] All Task 3 validations passed! Collecting timestamps...")
            
            # Step 7: Collect mock timestamps
            logging.info("[DATA] Collecting mock timestamps...")
            
            # Try to get real timestamps from blob storage if available
            try:
                rpa_regular_container = self.config['azure'].get('rpa_regular_container', 'ia-tmsprod-rpa-blob-archive-regular')
                rpa_timestamp = self.blob_processor.get_file_timestamp(
                    rpa_regular_container, 'AB01TC.RPAOUT.txt', business_date
                )
                if not rpa_timestamp:
                    rpa_timestamp = "07:10 PM"  # Mock timestamp
                    logging.info(f"Using mock RPA timestamp: {rpa_timestamp}")
            except Exception:
                rpa_timestamp = "07:10 PM"
                logging.info(f"Using mock RPA timestamp: {rpa_timestamp}")
            
            # Mock other timestamps (as per user's example)
            current_time = datetime.now().strftime('%I:%M %p')
            
            # Task 2 related timestamps (some from previous processing)
            task2_timestamps = {
                'RPA_Inbound_Orders_timestamp': rpa_timestamp,
                'MyTR_Orders_timestamp': '10:00 PM',
                'Transportation_Order_Service_timestamp': '10:10 PM', 
                'Inbound_OTM_Bulk_Plan_Run_timestamp': '10:20 PM'
            }
            
            # Task 3 specific timestamps
            task3_timestamps = {
                'Order_Selector': '10:20 PM',
                'Aggergation': '10:20 PM',  # Note: keeping the typo as per user's requirement
                'Outbound_TOS': '10:20 PM',
                'Outbound_OTM': '10:20 PM'
            }
            
            # Construct final payload
            payload = {
                "task": "Task3",
                "status_color": "GREEN",
                **task2_timestamps,
                **task3_timestamps
            }
            
            logging.info("[SEND] Task 3 test payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Ask user before sending
            user_input = input("\n[THINK] Do you want to send this test payload to your endpoint? (y/N): ").strip().lower()
            
            if user_input in ['y', 'yes']:
                success = self.payload_sender.send_payload(payload)
                if success:
                    logging.info("[OK] Task 3 test payload sent successfully!")
                    return True
                else:
                    logging.error("[ERROR] Failed to send Task 3 test payload")
                    return False
            else:
                logging.info("[STEP] Task 3 test payload NOT sent (user choice)")
                logging.info("Test completed successfully without sending payload")
                return True
                
        except Exception as e:
            logging.error(f"[ERROR] Task 3 test failed with error: {e}")
            return False
    
    def run_test_task3_automated(self) -> bool:
        """Run automated Task 3 test without user interaction."""
        logging.info("[TEST] TESTING TASK 3 - Outbound Operations Check")
        logging.info("=" * 60)
        logging.info("NOTE: Using mock SQL data for testing purposes")
        
        try:
            # Mock business date
            business_date = self.get_business_date()
            logging.info(f"[DATE] Testing with business date: {business_date}")
            
            # Step 0: Check New Relic for orderlines completion (PREREQUISITE)
            logging.info("[CHECK] Step 0: Checking New Relic for 'Total Orderlines in File' completion...")
            if not self.check_newrelic_orderlines_completion():
                logging.error("[ERROR] New Relic orderlines completion check failed - stopping Task 3")
                return False
            
            logging.info("[OK] New Relic orderlines completion confirmed! Proceeding with validations...")
            
            # Step 1-6: Mock validations
            validations = [
                ("Order Selector", True),
                ("Aggregation Service", True),
                ("Archive Count Match", True),
                ("Outbound Batch Control", True),
                ("Bulk Plan Status", True),
                ("OTM Bulk Plan File", True)  # Mock as successful
            ]
            
            for step, (validation_name, result) in enumerate(validations, 1):
                logging.info(f"[STEP] Step {step}: {validation_name} Validation...")
                if result:
                    logging.info(f"[OK] {validation_name} validation passed! (mocked)")
                else:
                    logging.error(f"[ERROR] {validation_name} validation failed!")
                    return False
            
            logging.info("[OK] All Task 3 validations passed! Collecting timestamps...")
            
            # Mock timestamp collection
            logging.info("[DATA] Collecting mock timestamps...")
            
            # Try to get real RPA timestamp, fallback to mock
            rpa_timestamp = self.get_rpa_timestamp(business_date)
            
            # Mock Task 3 specific timestamps
            current_time = datetime.now().strftime('%I:%M %p')
            
            # Mock payload construction
            payload = {
                "task": "Task3",
                "status_color": "GREEN",
                "RPA_Inbound_Orders_timestamp": rpa_timestamp,
                "MyTR_Orders_timestamp": current_time,
                "Transportation_Order_Service_timestamp": current_time,
                "Inbound_OTM_Bulk_Plan_Run_timestamp": current_time,
                "Order_Selector": current_time,
                "Aggergation": current_time,  # Keeping the typo for consistency
                "Outbound_TOS": current_time,
                "Outbound_OTM": current_time
            }
            
            logging.info("[SEND] Task 3 test payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Send payload automatically (no user interaction)
            logging.info("Sending payload automatically...")
            success = self.payload_sender.send_payload(payload)
            
            if success:
                logging.info("[OK] Task 3 test payload sent successfully!")
                return True
            else:
                logging.error("[ERROR] Failed to send Task 3 test payload")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] Task 3 test failed with error: {e}")
            return False


def main():
    """Main entry point for Task 3 testing."""
    print("[TEST] TASK 3 TEST RUNNER")
    print("=" * 50)
    print("Testing Task 3 workflow with mock SQL data")
    print("This bypasses all time checks and SQL dependencies")
    print()
    
    try:
        config = load_config()
        validate_config(config)
        
        test_runner = Task3TestRunner(config)
        success = test_runner.run_test_task3()
        
        if success:
            print("\n[SUCCESS] Task 3 test completed successfully!")
        else:
            print("\n[ERROR] Task 3 test completed with issues")
        
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Task 3 test interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()