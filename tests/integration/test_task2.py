#!/usr/bin/env python3
"""
Test script for Task 2 without SQL database dependencies.
This script simulates the Task 2 workflow with mock data for testing purposes.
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
logging.FileHandler('test_task2.log'),
logging.StreamHandler(sys.stdout)
]
)

def is_task2_time(self) -> bool:
"""Check if current time is after 10:35 AM IST (bypassed for testing)."""
return True # Always return True for testing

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
mytr_dr_count = 85 # Mock dealer return count
mytr_mnl_count = 17 # Mock manual orders count
mytr_total_count = 102 # Mock total count

logging.info(f" MyTR Dealer Return count: {mytr_dr_count}")
logging.info(f" MyTR Manual Orders count: {mytr_mnl_count}")
logging.info(f" Transportation Total count: {mytr_total_count}")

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
rpa_regular_container = self.config['azure'].get('rpa_regular_container', 'ia-tmsprod-rpa-blob-archive-regular')
rpa_timestamp = self.blob_processor.get_file_timestamp(
business_date, rpa_regular_container, 'AB01TC.RPAOUT.txt'
)
if not rpa_timestamp:
rpa_timestamp = datetime.now().strftime('%I:%M %p')
logging.info(f"Using mock RPA timestamp: {rpa_timestamp}")
except Exception as e:
rpa_timestamp = datetime.now().strftime('%I:%M %p')
logging.info(f"Using mock RPA timestamp due to error: {rpa_timestamp}")

# Mock other timestamps
current_time = datetime.now().strftime('%I:%M %p')

payload_data = {
'mytr_orders_count': mytr_dr_count, # Using dealer return count
'rpa_count': 452, # Mock RPA count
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
user_input = input("\nDo you want to send this test payload to your endpoint? (y/N): ").strip().lower()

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
logging.info(" Step 1: Collecting mock count data...")
mytr_dealer_return = 85
mytr_manual_orders = 17
transportation_total = mytr_dealer_return + mytr_manual_orders # 102

logging.info(f" MyTR Dealer Return count: {mytr_dealer_return}")
logging.info(f" MyTR Manual Orders count: {mytr_manual_orders}")
logging.info(f" Transportation Total count: {transportation_total}")

# Step 2: Mock validation
logging.info(" Step 2: Validating counts...")
validation_passed = (mytr_dealer_return + mytr_manual_orders == transportation_total)
logging.info(" Count validation passed!")

# Steps 3-5: Mock other validations
mock_validations = [
("RPA status validation", True),
("batch control validation", True), 
("bulk plan validation", True)
]

for step_num, (validation_name, result) in enumerate(mock_validations, 3):
logging.info(f" Step {step_num}: Mock {validation_name}...")
logging.info(f" {validation_name.title()} passed! (mocked)")

# Step 6: Mock payload construction
logging.info(" Step 6: Collecting mock payload data...")

# Try to get real RPA timestamp, fallback to mock
rpa_timestamp = self.get_rpa_timestamp(business_date)

# Mock payload data
payload = {
"task": "Task2",
"status_color": "GREEN",
"mytr_orders_count": mytr_dealer_return,
"rpa_count": 452, # Mock RPA count
"RPA_Inbound_Orders_timestamp": rpa_timestamp,
"MyTR_Orders_timestamp": rpa_timestamp,
"Transportation_Order_Service_timestamp": rpa_timestamp,
"Inbound_OTM_Bulk_Plan_Run_timestamp": rpa_timestamp
}

logging.info(" Task 2 test payload constructed:")
logging.info(json.dumps(payload, indent=2))

# Send payload automatically (no user interaction)
logging.info("Sending payload automatically...")
success = self.payload_sender.send_payload(payload)

if success:
logging.info(" Task 2 test payload sent successfully!")
return True
else:
logging.error(" Failed to send Task 2 test payload")
return False

except Exception as e:
logging.error(f" Task 2 test failed with error: {e}")
return False


def main():
"""Main entry point for Task 2 testing."""
print("[TEST] TASK 2 TEST RUNNER")
print("=" * 50)
print("Testing Task 2 workflow with mock SQL data")
print("This bypasses all time checks and SQL dependencies")
print()

try:
config = load_config()
validate_config(config)

test_runner = Task2TestRunner(config)
success = test_runner.run_test_task2()

if success:
print("\n Task 2 test completed successfully!")
else:
print("\n Task 2 test completed with issues")

sys.exit(0 if success else 1)

except ValueError as e:
print(f"Configuration error: {e}")
sys.exit(1)
except KeyboardInterrupt:
print("\n Task 2 test interrupted by user")
sys.exit(1)
except Exception as e:
logging.error(f"Fatal error: {e}")
sys.exit(1)


if __name__ == "__main__":
main()