#!/usr/bin/env python3
"""
New Relic Log Monitor and Azure Blob File Processor

This script monitors New Relic logs for specific job completion messages,
checks Azure Blob Storage for corresponding files, and sends a payload
with file timestamps to a specified endpoint.

Author: Automation Script
Created: 2025-09-25
"""

import json
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import requests
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError
import time
import pytz
import signal


class NewRelicMonitor:
    """Handles New Relic API interactions for NRQL queries."""
    
    def __init__(self, account_id: str, api_key: str):
        self.account_id = account_id
        self.api_key = api_key
        # Use the correct GraphQL endpoint for NRQL queries
        self.base_url = "https://api.newrelic.com/graphql"
        self.headers = {
            'API-Key': api_key,
            'Content-Type': 'application/json'
        }
    
    def execute_nrql_query(self, query: str) -> Dict:
        """Execute NRQL query using GraphQL API and return results."""
        try:
            # GraphQL query structure for NRQL
            graphql_query = {
                "query": f"""
                {{
                  actor {{
                    account(id: {self.account_id}) {{
                      nrql(query: "{query}") {{
                        results
                      }}
                    }}
                  }}
                }}
                """
            }
            
            response = requests.post(self.base_url, headers=self.headers, json=graphql_query)
            response.raise_for_status()
            
            result = response.json()
            
            # Extract NRQL results from GraphQL response
            if 'data' in result and 'actor' in result['data']:
                nrql_data = result['data']['actor']['account']['nrql']
                return {'results': nrql_data['results']}
            else:
                logging.error(f"Unexpected GraphQL response structure: {result}")
                return {'results': []}
                
        except requests.RequestException as e:
            logging.error(f"New Relic API error: {e}")
            raise
    
    def check_job_completion_logs(self) -> bool:
        """Check if either prepaid or regular job completion logs exist."""
        prepaid_query = (
            "SELECT level, message FROM Log "
            "WHERE allColumnSearch('jdaPrePaidRpaJob job completed', insensitive: true) "
            "AND level='INFO' SINCE 24 hours ago"
        )
        
        regular_query = (
            "SELECT level, message FROM Log "
            "WHERE message LIKE '%jdaRegularRpaJob job completed%' "
            "SINCE 24 hours ago"
        )
        
        try:
            # Check prepaid job logs
            prepaid_results = self.execute_nrql_query(prepaid_query)
            prepaid_has_results = len(prepaid_results.get('results', [])) > 0
            
            if prepaid_has_results:
                logging.info("Found prepaid job completion logs")
                return True
            
            # Check regular job logs
            regular_results = self.execute_nrql_query(regular_query)
            regular_has_results = len(regular_results.get('results', [])) > 0
            
            if regular_has_results:
                logging.info("Found regular job completion logs")
                return True
            
            logging.info("No job completion logs found in the last 24 hours")
            return False
            
        except Exception as e:
            logging.error(f"Error checking New Relic logs: {e}")
            return False


class AzureBlobProcessor:
    """Handles Azure Blob Storage operations."""
    
    def __init__(self, connection_string: str, time_format: int = 12):
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.time_format = time_format
    
    def get_file_timestamp(self, container_name: str, file_pattern: str, date_str: str) -> Optional[str]:
        """
        Get the timestamp of a file matching the pattern for a specific date.
        
        Args:
            container_name: Azure blob container name
            file_pattern: File pattern (e.g., 'AB01TE.RPAOUT.txt')
            date_str: Date string in YYYY-MM-DD format
        
        Returns:
            Time string in HH:MM AM/PM format or None if file not found
        """
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            
            # List blobs with the date prefix
            blob_prefix = date_str
            blobs = container_client.list_blobs(name_starts_with=blob_prefix)
            
            for blob in blobs:
                if file_pattern in blob.name:
                    logging.info(f"Found file: {blob.name} in container: {container_name}")
                    
                    # Convert UTC timestamp to IST and format as time only
                    utc_time = blob.last_modified
                    ist_timezone = pytz.timezone('Asia/Kolkata')
                    ist_time = utc_time.replace(tzinfo=pytz.UTC).astimezone(ist_timezone)
                    
                    # Format based on configuration (12-hour or 24-hour)
                    if self.time_format == 24:
                        formatted_time = ist_time.strftime('%H:%M')  # 24-hour format: 23:34
                    else:
                        formatted_time = ist_time.strftime('%I:%M %p')  # 12-hour format: 11:34 PM
                    
                    logging.info(f"File timestamp: {utc_time.isoformat()} UTC -> {formatted_time} IST")
                    
                    return formatted_time
            
            logging.warning(f"No file matching pattern '{file_pattern}' found in container '{container_name}' for date {date_str}")
            return None
            
        except ResourceNotFoundError:
            logging.error(f"Container '{container_name}' not found")
            return None
        except Exception as e:
            logging.error(f"Error accessing Azure Blob Storage: {e}")
            return None
    
    def get_both_file_timestamps(self, date_str: str, prepaid_container: str, regular_container: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Get timestamps for both prepaid and regular files.
        
        Args:
            date_str: Date string in YYYY-MM-DD format
            prepaid_container: Name of the prepaid container
            regular_container: Name of the regular container
        
        Returns:
            Tuple of (prepaid_time, regular_time) in configured time format
        """
        prepaid_pattern = "AB01TE.RPAOUT.txt"
        regular_pattern = "AB01TC.RPAOUT.txt"
        
        prepaid_timestamp = self.get_file_timestamp(prepaid_container, prepaid_pattern, date_str)
        regular_timestamp = self.get_file_timestamp(regular_container, regular_pattern, date_str)
        
        return prepaid_timestamp, regular_timestamp
    
    def check_file_exists_pattern(self, container_name: str, file_pattern: str) -> bool:
        """
        Check if a file exists matching the pattern.
        
        Args:
            container_name: Azure blob container name
            file_pattern: File pattern (e.g., '2025-09-26*OTM_bulkplan_complete.txt')
        
        Returns:
            True if file exists, False otherwise
        """
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            
            # Extract date part from pattern for prefix search
            if '*' in file_pattern:
                prefix = file_pattern.split('*')[0]
                suffix = file_pattern.split('*')[1] if len(file_pattern.split('*')) > 1 else ''
            else:
                prefix = file_pattern
                suffix = ''
            
            # List blobs with the prefix
            blobs = container_client.list_blobs(name_starts_with=prefix)
            
            for blob in blobs:
                if suffix in blob.name or suffix == '':
                    logging.info(f"Found file: {blob.name} in container: {container_name}")
                    return True
            
            logging.warning(f"No file matching pattern '{file_pattern}' found in container '{container_name}'")
            return False
            
        except ResourceNotFoundError:
            logging.error(f"Container '{container_name}' not found")
            return False
        except Exception as e:
            logging.error(f"Error accessing Azure Blob Storage: {e}")
            return False


class PayloadSender:
    """Handles HTTP POST requests for sending payloads."""
    
    def __init__(self, endpoint_url: str, headers: Optional[Dict] = None):
        self.endpoint_url = endpoint_url
        self.headers = headers or {'Content-Type': 'application/json'}
    
    def send_payload(self, payload: Dict) -> bool:
        """
        Send JSON payload to the configured endpoint.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                self.endpoint_url,
                json=payload,
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            
            logging.info(f"Payload sent successfully. Status: {response.status_code}")
            logging.debug(f"Response: {response.text}")
            return True
            
        except requests.RequestException as e:
            logging.error(f"Failed to send payload: {e}")
            return False


class AutomationScript:
    """Main automation script orchestrator."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.ist_timezone = pytz.timezone(config['business']['timezone'])
        self.cutoff_time_str = config['business']['cutoff_time']
        self._interrupted = False
        self.setup_logging()
        self.setup_signal_handlers()
        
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
                logging.FileHandler('automation.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Reduce noise from Azure SDK
        logging.getLogger('azure').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            logging.info(f"Received signal {signum}. Setting interrupt flag...")
            self._interrupted = True
        
        signal.signal(signal.SIGINT, signal_handler)  # Ctrl+C
        signal.signal(signal.SIGTERM, signal_handler)  # Termination request
    
    def is_business_time(self) -> bool:
        """
        Check if current time is after configured business cutoff time.
        Files are typically received after the cutoff time, so we only check after this time.
        
        Returns:
            True if current time is after business cutoff, False otherwise
        """
        now_local = datetime.now(self.ist_timezone)
        
        # Parse cutoff time (format: HH:MM)
        try:
            cutoff_hour, cutoff_minute = map(int, self.cutoff_time_str.split(':'))
            cutoff_time = now_local.replace(hour=cutoff_hour, minute=cutoff_minute, second=0, microsecond=0)
        except (ValueError, AttributeError) as e:
            logging.error(f"Invalid cutoff time format: {self.cutoff_time_str}. Using default 09:30")
            cutoff_time = now_local.replace(hour=9, minute=30, second=0, microsecond=0)
        
        is_after_cutoff = now_local >= cutoff_time
        
        logging.info(f"Current {self.ist_timezone} time: {now_local.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        logging.info(f"Business cutoff time: {cutoff_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        logging.info(f"Is after business time cutoff: {is_after_cutoff}")
        
        return is_after_cutoff
    
    def get_current_business_date(self) -> str:
        """
        Get the current business date in YYYY-MM-DD format.
        For times before business cutoff, returns previous business day.
        For times after business cutoff, returns current date.
        
        Returns:
            Business date string in YYYY-MM-DD format
        """
        now_local = datetime.now(self.ist_timezone)
        
        # Parse cutoff time
        try:
            cutoff_hour, cutoff_minute = map(int, self.cutoff_time_str.split(':'))
        except (ValueError, AttributeError):
            cutoff_hour, cutoff_minute = 9, 30  # Default fallback
        
        # If it's before cutoff time, consider it as previous business day
        if now_local.hour < cutoff_hour or (now_local.hour == cutoff_hour and now_local.minute < cutoff_minute):
            # Go back to previous day
            business_date = now_local - timedelta(days=1)
            logging.info(f"Before business cutoff time, using previous business date: {business_date.strftime('%Y-%m-%d')}")
        else:
            business_date = now_local
            logging.info(f"After business cutoff time, using current date: {business_date.strftime('%Y-%m-%d')}")
        
        # No weekend exclusion - script runs every day including weekends
        return business_date.strftime('%Y-%m-%d')
    
    def check_newrelic_with_retry(self) -> bool:
        """
        Check New Relic logs with retry mechanism.
        Retries every 5 minutes (configurable) until logs are found.
        No retry limit unless configured.
        
        Returns:
            True when logs are found, False if max wait time exceeded
        """
        retry_interval = self.config['business']['newrelic_retry_interval']  # seconds
        max_wait_time = self.config['business']['newrelic_max_wait_time']  # seconds, 0 = unlimited
        
        start_time = datetime.now()
        attempt = 1
        
        logging.info(f"Starting New Relic log monitoring with {retry_interval}s retry interval")
        if max_wait_time > 0:
            logging.info(f"Maximum wait time: {max_wait_time}s ({max_wait_time/3600:.1f} hours)")
        else:
            logging.info("No maximum wait time limit - will retry indefinitely")
        
        while True:
            # Check for interruption
            if self._interrupted:
                logging.info("Script interruption detected. Stopping New Relic monitoring.")
                return False
                
            logging.info(f"Attempt #{attempt}: Checking New Relic logs for job completion")
            
            try:
                # Check for job completion logs
                if self.nr_monitor.check_job_completion_logs():
                    elapsed_time = (datetime.now() - start_time).total_seconds()
                    logging.info(f"[OK] Job completion logs found after {elapsed_time:.0f}s ({attempt} attempts)")
                    return True
                
                # Calculate elapsed time
                elapsed_time = (datetime.now() - start_time).total_seconds()
                
                # Check if we've exceeded max wait time (if configured)
                if max_wait_time > 0 and elapsed_time >= max_wait_time:
                    logging.error(f"[ERROR] Maximum wait time ({max_wait_time}s) exceeded. Stopping retry attempts.")
                    return False
                
                # Log current status
                logging.info(f"No job completion logs found yet. Elapsed time: {elapsed_time:.0f}s")
                
                # Show next retry time
                next_retry = datetime.now() + timedelta(seconds=retry_interval)
                logging.info(f"Next retry at: {next_retry.strftime('%H:%M:%S')} (in {retry_interval}s)")
                
                # Wait before next retry (with interrupt checking)
                for i in range(retry_interval):
                    if self._interrupted:
                        logging.info("Interruption detected during wait period.")
                        return False
                    time.sleep(1)
                
                attempt += 1
                
            except KeyboardInterrupt:
                logging.info("Script interrupted by user")
                return False
            except Exception as e:
                logging.error(f"Error during New Relic check (attempt #{attempt}): {e}")
                logging.info(f"Retrying in {retry_interval}s...")
                
                # Wait with interrupt checking
                for i in range(retry_interval):
                    if self._interrupted:
                        return False
                    time.sleep(1)
                
                attempt += 1
                
                # Still check max wait time even on errors
                elapsed_time = (datetime.now() - start_time).total_seconds()
                if max_wait_time > 0 and elapsed_time >= max_wait_time:
                    logging.error(f"[ERROR] Maximum wait time ({max_wait_time}s) exceeded. Stopping retry attempts.")
                    return False
    
    def run(self) -> bool:
        """
        Execute the main automation logic.
        
        Returns:
            True if successful, False otherwise
        """
        logging.info("Starting automation script execution")
        
        try:
            # Step 0: Check if it's business time (after configured cutoff)
            logging.info("Step 0: Checking business time conditions")
            if not self.is_business_time():
                logging.info(f"Current time is before business cutoff ({self.cutoff_time_str}). Files are typically received after this time. Exiting.")
                return False
            
            # Step 1: Check New Relic logs for job completion (with retry)
            logging.info("Step 1: Monitoring New Relic logs for job completion (with retry mechanism)")
            if not self.check_newrelic_with_retry():
                logging.info("New Relic monitoring stopped without finding expected logs. Exiting.")
                return False
            
            # Step 2: Get current business date and check for files
            business_date = self.get_current_business_date()
            logging.info(f"Step 2: Checking Azure Blob Storage for files from business date: {business_date}")
            
            prepaid_timestamp, regular_timestamp = self.blob_processor.get_both_file_timestamps(
                business_date, 
                self.config['azure']['prepaid_container'],
                self.config['azure']['regular_container']
            )
            
            # Step 3: Validate that both files were found
            if not prepaid_timestamp or not regular_timestamp:
                missing_files = []
                if not prepaid_timestamp:
                    missing_files.append("prepaid file")
                if not regular_timestamp:
                    missing_files.append("regular file")
                
                logging.error(f"Missing required files: {', '.join(missing_files)}")
                return False
            
            # Step 4: Construct payload with time-only format
            logging.info("Step 3: Constructing payload")
            payload = {
                "task": "Task1",
                "RegularFile": regular_timestamp,
                "PrepaidFile": prepaid_timestamp
            }
            
            logging.info(f"Payload constructed: {json.dumps(payload, indent=2)}")
            
            # Step 5: Send payload
            logging.info("Step 4: Sending payload to endpoint")
            success = self.payload_sender.send_payload(payload)
            
            if success:
                logging.info("Automation script completed successfully")
                return True
            else:
                logging.error("Failed to send payload")
                return False
                
        except Exception as e:
            logging.error(f"Unexpected error in automation script: {e}")
            return False


from config import load_config, validate_config


def main():
    """Main entry point."""
    try:
        config = load_config()
        validate_config(config)
        script = AutomationScript(config)
        success = script.run()
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()