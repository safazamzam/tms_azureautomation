#!/usr/bin/env python3
"""
Test script for the automation script components.
This script allows you to test individual components without running the full automation.
"""

import json
import logging
import sys
from datetime import datetime
from config import load_config, validate_config
from main import NewRelicMonitor, AzureBlobProcessor, PayloadSender


def test_newrelic_connection():
    """Test New Relic API connectivity and query execution."""
    print("\n=== Testing New Relic Connection ===")
    try:
        config = load_config()
        nr_monitor = NewRelicMonitor(
            config['newrelic']['account_id'],
            config['newrelic']['api_key']
        )
        
        # Test with a simple query first
        test_query = "SELECT count(*) FROM Log SINCE 1 hour ago"
        result = nr_monitor.execute_nrql_query(test_query)
        print(f"✅ New Relic API connection successful")
        print(f"Test query result: {json.dumps(result, indent=2)}")
        
        # Test the actual job completion check
        has_logs = nr_monitor.check_job_completion_logs()
        print(f"Job completion logs found: {has_logs}")
        
    except Exception as e:
        print(f"❌ New Relic connection failed: {e}")


def test_azure_blob_connection():
    """Test Azure Blob Storage connectivity and file checking."""
    print("\n=== Testing Azure Blob Storage Connection ===")
    try:
        config = load_config()
        # Test Azure Blob Storage access
        blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['business']['time_format']
        )
        
        # Test connection by listing containers
        containers = blob_processor.blob_service_client.list_containers()
        container_names = [container.name for container in containers]
        print(f"✅ Azure Blob Storage connection successful")
        print(f"Available containers: {container_names}")
        
        # Test file timestamp retrieval for current business date
        from main import AutomationScript
        temp_script = AutomationScript(config)
        business_date = temp_script.get_current_business_date()
        
        prepaid_timestamp, regular_timestamp = blob_processor.get_both_file_timestamps(
            business_date,
            config['azure']['prepaid_container'],
            config['azure']['regular_container']
        )
        
        print(f"\nFile check for business date {business_date}:")
        print(f"Prepaid file time: {prepaid_timestamp}")
        print(f"Regular file time: {regular_timestamp}")
        
        # Also show business time check
        is_business_time = temp_script.is_business_time()
        print(f"Is current time after business cutoff: {is_business_time}")
        
    except Exception as e:
        print(f"❌ Azure Blob Storage connection failed: {e}")


def test_endpoint_connection():
    """Test endpoint connectivity (without sending actual payload)."""
    print("\n=== Testing Endpoint Connection ===")
    try:
        config = load_config()
        
        # Create a test payload
        test_payload = {
            "task": "Test",
            "RegularFile": "11:34 PM",
            "PrepaidFile": "11:35 PM"
        }
        
        print(f"Test payload: {json.dumps(test_payload, indent=2)}")
        print(f"Endpoint URL: {config['endpoint']['url']}")
        
        # Note: We're not actually sending the test payload to avoid side effects
        # Just validate that we can create the PayloadSender
        payload_sender = PayloadSender(
            config['endpoint']['url'],
            config['endpoint']['headers']
        )
        print("✅ Endpoint configuration loaded successfully")
        print("Note: Test payload was not sent to avoid side effects")
        
    except Exception as e:
        print(f"❌ Endpoint configuration failed: {e}")


def test_configuration():
    """Test configuration loading and validation."""
    print("\n=== Testing Configuration ===")
    try:
        config = load_config()
        print("✅ Configuration loaded successfully")
        
        validate_config(config)
        print("✅ Configuration validation passed")
        
        # Print sanitized configuration (without sensitive data)
        sanitized_config = {
            'newrelic': {
                'account_id': config['newrelic']['account_id'],
                'api_key': f"{'*' * (len(config['newrelic']['api_key']) - 4)}{config['newrelic']['api_key'][-4:]}"
            },
            'azure': {
                'connection_string': "DefaultEndpointsProtocol=***;AccountName=***;..."
            },
            'endpoint': {
                'url': config['endpoint']['url'],
                'headers': {k: ('***' if k == 'Authorization' else v) for k, v in config['endpoint']['headers'].items()}
            },
            'logging': config['logging']
        }
        
        print(f"Sanitized configuration: {json.dumps(sanitized_config, indent=2)}")
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")


def test_business_time_logic():
    """Test business time and date calculation logic."""
    print("\n=== Testing Business Time Logic ===")
    try:
        config = load_config()
        from main import AutomationScript
        script = AutomationScript(config)
        
        # Test business time check
        is_business_time = script.is_business_time()
        print(f"✅ Business time check: {is_business_time}")
        
        # Test business date calculation
        business_date = script.get_current_business_date()
        print(f"✅ Current business date: {business_date}")
        
        # Show timezone and cutoff info
        print(f"Configured timezone: {config['business']['timezone']}")
        print(f"Configured cutoff time: {config['business']['cutoff_time']}")
        print(f"New Relic retry interval: {config['business']['newrelic_retry_interval']}s")
        print(f"New Relic max wait time: {config['business']['newrelic_max_wait_time']}s ({'unlimited' if config['business']['newrelic_max_wait_time'] == 0 else 'limited'})")
        print(f"Time format: {config['business']['time_format']}-hour ({'12:34 PM' if config['business']['time_format'] == 12 else '12:34'})")
        
    except Exception as e:
        print(f"❌ Business time logic test failed: {e}")


def test_newrelic_retry_logic():
    """Test New Relic retry mechanism (simulation only)."""
    print("\n=== Testing New Relic Retry Logic ===")
    try:
        config = load_config()
        
        print(f"Retry interval: {config['business']['newrelic_retry_interval']}s")
        print(f"Max wait time: {config['business']['newrelic_max_wait_time']}s")
        
        # Simulate retry logic without actual API calls
        print("✅ Retry configuration loaded successfully")
        print("Note: Actual retry testing requires running the main script")
        print("The script will retry every 5 minutes until logs are found")
        
    except Exception as e:
        print(f"❌ New Relic retry logic test failed: {e}")


def main():
    """Run all tests."""
    print("🧪 Starting automation script component tests...")
    
    # Set up basic logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
    
    try:
        test_configuration()
        test_business_time_logic()
        test_newrelic_retry_logic()
        test_newrelic_connection()
        test_azure_blob_connection()
        test_endpoint_connection()
        
        print("\n" + "="*50)
        print("🎉 All component tests completed!")
        print("If all tests passed, you can run the main script with: python main.py")
        
    except KeyboardInterrupt:
        print("\n❌ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error during testing: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()