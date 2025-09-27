#!/usr/bin/env python3
"""
Test script that runs the automation without business time restrictions.
This script is for testing purposes only and bypasses the 9:30 AM IST cutoff.
"""

import json
import logging
import sys
from datetime import datetime
from config import load_config, validate_config
from main import NewRelicMonitor, AzureBlobProcessor, PayloadSender


class TestAutomationScript:
    """Test version of the automation script without business time restrictions."""
    
    def __init__(self, config):
        self.config = config
        self.setup_logging()
        
        # Initialize components
        self.nr_monitor = NewRelicMonitor(
            config['newrelic']['account_id'],
            config['newrelic']['api_key']
        )
        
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
                logging.FileHandler('test_automation.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Reduce noise from Azure SDK
        logging.getLogger('azure').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    def get_test_business_date(self):
        """Get business date for testing - can be overridden."""
        # For testing, use today's date
        return datetime.now().strftime('%Y-%m-%d')
    
    def run_test(self):
        """Run the automation script in test mode (bypasses business time check)."""
        logging.info("🧪 STARTING TEST MODE - Business time check bypassed!")
        logging.info("=" * 60)
        
        try:
            # Step 1: Check New Relic logs (with single attempt for testing)
            logging.info("Step 1: Checking New Relic logs for job completion")
            if not self.nr_monitor.check_job_completion_logs():
                logging.warning("No New Relic job completion logs found.")
                logging.info("Continuing with test anyway...")
            else:
                logging.info("✅ New Relic job completion logs found!")
            
            # Step 2: Get test business date and check for files
            business_date = self.get_test_business_date()
            logging.info(f"Step 2: Checking Azure Blob Storage for files from date: {business_date}")
            
            prepaid_time, regular_time = self.blob_processor.get_both_file_timestamps(
                business_date, 
                self.config['azure']['prepaid_container'],
                self.config['azure']['regular_container']
            )
            
            # Step 3: Handle missing files for testing
            if not prepaid_time or not regular_time:
                missing_files = []
                if not prepaid_time:
                    missing_files.append("prepaid file")
                if not regular_time:
                    missing_files.append("regular file")
                
                logging.warning(f"Missing files: {', '.join(missing_files)}")
                
                # For testing, use mock times if files are missing
                if not prepaid_time:
                    prepaid_time = datetime.now().strftime('%I:%M %p')
                    logging.info(f"Using mock prepaid time: {prepaid_time}")
                
                if not regular_time:
                    regular_time = datetime.now().strftime('%I:%M %p')
                    logging.info(f"Using mock regular time: {regular_time}")
            
            # Step 4: Construct payload
            logging.info("Step 3: Constructing test payload")
            payload = {
                "task": "Task1",
                "RegularFile": regular_time,
                "PrepaidFile": prepaid_time
            }
            
            logging.info(f"Test payload constructed: {json.dumps(payload, indent=2)}")
            
            # Step 5: Ask user before sending
            logging.info("Step 4: Ready to send payload")
            
            user_input = input("\n🤔 Do you want to send this test payload to your endpoint? (y/N): ").strip().lower()
            
            if user_input in ['y', 'yes']:
                success = self.payload_sender.send_payload(payload)
                if success:
                    logging.info("✅ Test payload sent successfully!")
                    return True
                else:
                    logging.error("❌ Failed to send test payload")
                    return False
            else:
                logging.info("📋 Test payload NOT sent (user choice)")
                logging.info("Test completed successfully without sending payload")
                return True
                
        except Exception as e:
            logging.error(f"Test failed with error: {e}")
            return False
    
    def run_test_automated(self) -> bool:
        """Run automated test without user interaction (for comprehensive testing)."""
        logging.info("🧪 STARTING TEST MODE - Business time check bypassed!")
        logging.info("=" * 60)
        
        try:
            # Step 1: Test New Relic monitoring
            logging.info("Step 1: Checking New Relic logs for job completion")
            job_completed = self.newrelic_monitor.check_job_completion()
            
            if job_completed:
                logging.info("✅ New Relic job completion logs found!")
            else:
                logging.warning("⚠️ New Relic job completion not found, continuing with test")
            
            # Step 2: Test Azure blob processing
            business_date = datetime.now().strftime('%Y-%m-%d')
            logging.info(f"Step 2: Checking Azure Blob Storage for files from date: {business_date}")
            
            files_data = self.blob_processor.get_files_data(business_date)
            
            # Extract timestamps or use mock data
            prepaid_time = None
            regular_time = None
            
            if files_data.get('prepaid_file_found'):
                prepaid_time = files_data['prepaid_time']
            if files_data.get('regular_file_found'):  
                regular_time = files_data['regular_time']
                
            # Use mock times if files not found
            if not prepaid_time:
                prepaid_time = datetime.now().strftime('%I:%M %p')
                logging.info(f"Using mock prepaid time: {prepaid_time}")
                
            if not regular_time:
                regular_time = datetime.now().strftime('%I:%M %p')
                logging.info(f"Using mock regular time: {regular_time}")
        
            # Step 3: Construct payload
            logging.info("Step 3: Constructing test payload")
            payload = {
                "task": "Task1",
                "RegularFile": regular_time,
                "PrepaidFile": prepaid_time
            }
            
            logging.info(f"Test payload constructed: {json.dumps(payload, indent=2)}")
            
            # Step 4: Send payload automatically (no user interaction)
            logging.info("Step 4: Sending payload automatically...")
            success = self.payload_sender.send_payload(payload)
            
            if success:
                logging.info("✅ Test payload sent successfully!")
                return True
            else:
                logging.error("❌ Failed to send test payload")
                return False
                
        except Exception as e:
            logging.error(f"❌ Test failed with error: {e}")
            return False


def main():
    """Main test entry point."""
    print("🧪 AUTOMATION SCRIPT - TEST MODE")
    print("=" * 50)
    print("This test script bypasses business time restrictions")
    print("and allows you to run the automation anytime for testing.")
    print()
    
    try:
        config = load_config()
        validate_config(config)
        
        test_script = TestAutomationScript(config)
        success = test_script.run_test()
        
        if success:
            print("\n🎉 Test completed successfully!")
        else:
            print("\n❌ Test completed with issues - check logs for details")
        
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal test error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()