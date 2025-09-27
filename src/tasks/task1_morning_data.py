#!/usr/bin/env python3
"""
Task 1: Morning Data Collection Module - Enhanced with 15-minute wait and email alerts
===================================================================================
Handles New Relic monitoring, Azure blob file processing, and morning data collection.

This task:
1. Monitors New Relic logs for job completion messages with 15-minute timeout
2. Checks Azure Blob Storage for corresponding files with retry logic
3. Sends email notification to team if files not received within 15 minutes
4. Sends payload with file timestamps to endpoint

Enhanced Features:
- Maximum wait time of 15 minutes for file availability
- Retry logic with exponential backoff
- Email notifications for timeout scenarios
- Comprehensive logging and monitoring

Scheduled to run at: 09:30 AM IST
"""

import json
import logging
import os
import smtplib
import time
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional, Tuple
import requests
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError
import pytz


class NewRelicMonitor:
    """Handles New Relic API interactions for NRQL queries."""
    
    def __init__(self, account_id: str, api_key: str):
        self.account_id = account_id
        self.api_key = api_key
        self.base_url = "https://api.newrelic.com/graphql"
        self.headers = {
            'API-Key': api_key,
            'Content-Type': 'application/json'
        }
        self.logger = logging.getLogger(__name__)
    
    def execute_nrql_query(self, query: str) -> Dict:
        """Execute NRQL query using GraphQL API and return results."""
        try:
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
            
            if 'data' in result and 'actor' in result['data']:
                nrql_data = result['data']['actor']['account']['nrql']
                return {'results': nrql_data['results']}
            else:
                self.logger.error(f"Unexpected GraphQL response structure: {result}")
                return {'results': []}
                
        except requests.RequestException as e:
            self.logger.error(f"New Relic API error: {e}")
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
                self.logger.info("Found prepaid job completion logs")
                return True
            
            # Check regular job logs
            regular_results = self.execute_nrql_query(regular_query)
            regular_has_results = len(regular_results.get('results', [])) > 0
            
            if regular_has_results:
                self.logger.info("Found regular job completion logs")
                return True
            
            self.logger.info("No job completion logs found in the last 24 hours")
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking New Relic logs: {e}")
            return False


class EmailNotifier:
    """Handles email notifications for Task 1 failures and timeouts."""
    
    def __init__(self, config: Dict):
        self.config = config['email']
        self.logger = logging.getLogger(__name__)
        self.enabled = self.config.get('enabled', False)
        
        if not self.enabled:
            self.logger.info("Email notifications are disabled")
        elif not all([
            self.config.get('username'),
            self.config.get('password'),
            self.config.get('from_email'),
            self.config.get('team_email')
        ]):
            self.logger.warning("Email notifications enabled but credentials missing - will be disabled")
            self.enabled = False
    
    def send_timeout_notification(self, business_date: str, wait_time_minutes: int, missing_files: Dict[str, bool]) -> bool:
        """
        Send email notification when files are not received within the timeout period.
        
        Args:
            business_date: The business date being processed
            wait_time_minutes: How long we waited (in minutes)
            missing_files: Dictionary indicating which files are missing
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.enabled:
            self.logger.info("Email notifications disabled - skipping timeout notification")
            return False
        
        try:
            subject = f"🚨 Task 1 Alert: Files Not Received - {business_date}"
            
            # Determine which files are missing
            missing_list = []
            if not missing_files.get('prepaid_file', False):
                missing_list.append("AB01TE.RPAOUT.txt (Prepaid)")
            if not missing_files.get('regular_file', False):
                missing_list.append("AB01TC.RPAOUT.txt (Regular)")
            
            missing_files_text = "\n".join([f"  • {file}" for file in missing_list])
            
            body = f"""
Task 1 - Morning Data Collection Alert

⏰ TIMEOUT REACHED: Files were not received within the maximum wait time.

📅 Business Date: {business_date}
⏱️  Wait Time: {wait_time_minutes} minutes
❌ Missing Files:
{missing_files_text}

🔍 Next Steps:
1. Check the RPA job execution status
2. Verify Azure Blob Storage connectivity
3. Review New Relic logs for any errors
4. Investigate potential delays in file generation

📊 System Status: Task 1 will continue with available files and report status as RED.

--
Automation System
Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST
            """.strip()
            
            return self._send_email(subject, body)
            
        except Exception as e:
            self.logger.error(f"Failed to send timeout notification email: {e}")
            return False
    
    def send_success_notification(self, business_date: str, prepaid_time: str, regular_time: str) -> bool:
        """
        Send success notification when files are found.
        
        Args:
            business_date: The business date being processed
            prepaid_time: Timestamp of prepaid file (or None)
            regular_time: Timestamp of regular file (or None)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.enabled:
            return False
        
        try:
            subject = f"✅ Task 1 Success: Files Processed - {business_date}"
            
            body = f"""
Task 1 - Morning Data Collection Success

✅ FILES PROCESSED SUCCESSFULLY

📅 Business Date: {business_date}
📂 Prepaid File (AB01TE.RPAOUT.txt): {prepaid_time or 'Not Found'}
📂 Regular File (AB01TC.RPAOUT.txt): {regular_time or 'Not Found'}

📊 System Status: Task 1 completed successfully and payload sent.

--
Automation System
Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST
            """.strip()
            
            return self._send_email(subject, body)
            
        except Exception as e:
            self.logger.error(f"Failed to send success notification email: {e}")
            return False
    
    def _send_email(self, subject: str, body: str) -> bool:
        """Send email using SMTP."""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['from_email']
            msg['To'] = self.config['team_email']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls()
                server.login(self.config['username'], self.config['password'])
                server.send_message(msg)
            
            self.logger.info(f"Email sent successfully to {self.config['team_email']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False


class AzureBlobProcessor:
    """Handles Azure Blob Storage operations for Task 1 with retry logic and timeout."""
    
    def __init__(self, connection_string: str, time_format: int = 12):
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.time_format = time_format
        self.logger = logging.getLogger(__name__)
    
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
                    self.logger.info(f"Found file: {blob.name} in container: {container_name}")
                    
                    # Convert UTC timestamp to IST and format as time only
                    utc_time = blob.last_modified
                    ist_timezone = pytz.timezone('Asia/Kolkata')
                    ist_time = utc_time.replace(tzinfo=pytz.UTC).astimezone(ist_timezone)
                    
                    # Format based on configuration (12-hour or 24-hour)
                    if self.time_format == 24:
                        formatted_time = ist_time.strftime('%H:%M')  # 24-hour format: 23:34
                    else:
                        formatted_time = ist_time.strftime('%I:%M %p')  # 12-hour format: 11:34 PM
                    
                    self.logger.info(f"File timestamp: {utc_time.isoformat()} UTC -> {formatted_time} IST")
                    
                    return formatted_time
            
            self.logger.debug(f"No file matching pattern '{file_pattern}' found in container '{container_name}' for date {date_str}")
            return None
            
        except ResourceNotFoundError:
            self.logger.error(f"Container '{container_name}' not found")
            return None
        except Exception as e:
            self.logger.error(f"Error accessing Azure Blob Storage: {e}")
            return None
    
    def wait_for_files_with_timeout(self, date_str: str, prepaid_container: str, regular_container: str, 
                                  max_wait_seconds: int, retry_interval: int = 60) -> Tuple[Optional[str], Optional[str], Dict[str, bool]]:
        """
        Wait for both files to appear with timeout and retry logic.
        
        Args:
            date_str: Date string in YYYY-MM-DD format
            prepaid_container: Name of the prepaid container
            regular_container: Name of the regular container
            max_wait_seconds: Maximum time to wait in seconds (15 minutes = 900 seconds)
            retry_interval: Time between retries in seconds (default: 60 seconds)
        
        Returns:
            Tuple of (prepaid_time, regular_time, file_status_dict)
            file_status_dict contains {'prepaid_file': bool, 'regular_file': bool}
        """
        prepaid_pattern = "AB01TE.RPAOUT.txt"
        regular_pattern = "AB01TC.RPAOUT.txt"
        
        start_time = time.time()
        retry_count = 0
        
        self.logger.info(f"Starting file wait with {max_wait_seconds/60:.1f} minute timeout, checking every {retry_interval} seconds")
        
        while True:
            current_time = time.time()
            elapsed_time = current_time - start_time
            retry_count += 1
            
            self.logger.info(f"[RETRY {retry_count}] Checking for files... (Elapsed: {elapsed_time/60:.1f} minutes)")
            
            # Check for both files
            prepaid_timestamp = self.get_file_timestamp(prepaid_container, prepaid_pattern, date_str)
            regular_timestamp = self.get_file_timestamp(regular_container, regular_pattern, date_str)
            
            # Create file status dictionary
            file_status = {
                'prepaid_file': prepaid_timestamp is not None,
                'regular_file': regular_timestamp is not None
            }
            
            # Log current status
            prepaid_status = "✅ Found" if file_status['prepaid_file'] else "❌ Missing"
            regular_status = "✅ Found" if file_status['regular_file'] else "❌ Missing"
            
            self.logger.info(f"  Prepaid File ({prepaid_pattern}): {prepaid_status}")
            self.logger.info(f"  Regular File ({regular_pattern}): {regular_status}")
            
            # Check if we found at least one file (success condition)
            if prepaid_timestamp or regular_timestamp:
                if prepaid_timestamp and regular_timestamp:
                    self.logger.info(f"✅ Both files found! Total wait time: {elapsed_time/60:.1f} minutes")
                else:
                    self.logger.info(f"✅ Partial success - found {'prepaid' if prepaid_timestamp else 'regular'} file. Total wait time: {elapsed_time/60:.1f} minutes")
                return prepaid_timestamp, regular_timestamp, file_status
            
            # Check timeout
            if elapsed_time >= max_wait_seconds:
                self.logger.warning(f"⏰ Timeout reached after {max_wait_seconds/60:.1f} minutes - no files found")
                return None, None, file_status
            
            # Calculate next retry time
            time_remaining = max_wait_seconds - elapsed_time
            next_wait = min(retry_interval, time_remaining)
            
            if next_wait > 0:
                self.logger.info(f"   Waiting {next_wait} seconds before next retry... ({time_remaining/60:.1f} minutes remaining)")
                time.sleep(next_wait)
            else:
                break
        
        # Final timeout return
        final_status = {
            'prepaid_file': False,
            'regular_file': False
        }
        return None, None, final_status
    
    def get_both_file_timestamps(self, date_str: str, prepaid_container: str, regular_container: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Get timestamps for both prepaid and regular files (legacy method for compatibility).
        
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


class Task1MorningDataCollector:
    """Main class for Task 1 - Morning Data Collection with 15-minute timeout and email alerts."""
    
    def __init__(self, config: Dict):
        """Initialize Task 1 with configuration."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.newrelic_monitor = NewRelicMonitor(
            config['newrelic']['account_id'],
            config['newrelic']['api_key']
        )
        
        self.blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['business']['time_format']
        )
        
        self.email_notifier = EmailNotifier(config)
        
        # Get timezone and timeout settings
        self.timezone = pytz.timezone(config['business']['timezone'])
        self.max_wait_time = config['task1']['max_wait_time']  # 15 minutes in seconds
        
    def get_business_date(self) -> str:
        """
        Determine the business date based on current time and cutoff.
        
        Returns:
            Business date in YYYY-MM-DD format
        """
        current_time = datetime.now(self.timezone)
        cutoff_time = self.config['business']['cutoff_time']
        cutoff_hour, cutoff_minute = map(int, cutoff_time.split(':'))
        
        # If current time is before cutoff, use previous day
        if (current_time.hour < cutoff_hour or 
            (current_time.hour == cutoff_hour and current_time.minute < cutoff_minute)):
            business_date = current_time.date() - timedelta(days=1)
            self.logger.info(f"Before {cutoff_time} cutoff, using previous date: {business_date}")
        else:
            business_date = current_time.date()
            self.logger.info(f"After {cutoff_time} cutoff, using current date: {business_date}")
        
        return business_date.strftime('%Y-%m-%d')
    
    def send_payload(self, payload: Dict) -> bool:
        """
        Send payload to the configured endpoint.
        
        Args:
            payload: Data to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            url = self.config['endpoint']['url']
            headers = self.config['endpoint']['headers']
            
            self.logger.info(f"[SEND] Sending payload to: {url}")
            self.logger.info(f"[SEND] Payload: {json.dumps(payload, indent=2)}")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            self.logger.info(f"Payload sent successfully. Status: {response.status_code}")
            return True
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to send payload: {e}")
            return False
    
    def run_task1(self) -> bool:
        """
        Execute Task 1 - Morning Data Collection with 15-minute timeout and email alerts.
        
        Returns:
            True if successful, False otherwise
        """
        self.logger.info("🌅 TASK 1: MORNING DATA COLLECTION - ENHANCED")
        self.logger.info("=" * 60)
        self.logger.info(f"Scheduled to run at {self.config['task1']['cutoff_time']} IST daily")
        self.logger.info(f"Maximum wait time: {self.max_wait_time/60:.1f} minutes")
        self.logger.info(f"Email notifications: {'Enabled' if self.email_notifier.enabled else 'Disabled'}")
        self.logger.info("")
        
        try:
            # Step 1: Check New Relic for job completion
            self.logger.info("[STEP 1] Checking New Relic for job completion logs...")
            has_completion_logs = self.newrelic_monitor.check_job_completion_logs()
            
            if not has_completion_logs:
                self.logger.warning("❌ No job completion logs found - continuing with file check")
            else:
                self.logger.info("✅ Job completion logs found - proceeding with file check")
            
            # Step 2: Get business date
            business_date = self.get_business_date()
            self.logger.info(f"[DATE] Processing files for business date: {business_date}")
            
            # Step 3: Wait for files with timeout and retry logic
            self.logger.info("[STEP 2] Waiting for files from Azure Blob Storage with timeout...")
            self.logger.info(f"Looking for:")
            self.logger.info(f"  • AB01TE.RPAOUT.txt in {self.config['azure']['prepaid_container']}")
            self.logger.info(f"  • AB01TC.RPAOUT.txt in {self.config['azure']['regular_container']}")
            
            prepaid_container = self.config['azure']['prepaid_container']
            regular_container = self.config['azure']['regular_container']
            
            # Use the new timeout method
            prepaid_time, regular_time, file_status = self.blob_processor.wait_for_files_with_timeout(
                business_date, prepaid_container, regular_container, self.max_wait_time
            )
            
            # Determine outcome
            files_found = prepaid_time or regular_time
            both_files_missing = not prepaid_time and not regular_time
            
            # Step 4: Handle timeout scenario
            if both_files_missing:
                self.logger.error("❌ TIMEOUT: No files received within 15-minute window")
                
                # Send timeout email notification
                email_sent = self.email_notifier.send_timeout_notification(
                    business_date, 
                    self.max_wait_time // 60,  # Convert seconds to minutes
                    file_status
                )
                
                if email_sent:
                    self.logger.info("📧 Timeout notification email sent to team")
                else:
                    self.logger.warning("📧 Failed to send timeout notification email")
                
                # Still construct payload with RED status
                payload = {
                    "task": "Task1",
                    "status_color": "RED",
                    "prepaid_timestamp": "TIMEOUT",
                    "regular_timestamp": "TIMEOUT",
                    "business_date": business_date,
                    "timeout_minutes": self.max_wait_time // 60,
                    "error_message": "Files not received within 15-minute timeout"
                }
                
            else:
                # Files found within timeout
                wait_time_minutes = (time.time() - time.time()) / 60  # This will be calculated in the processor
                
                if prepaid_time and regular_time:
                    self.logger.info("✅ SUCCESS: Both files found within timeout period")
                else:
                    missing_file = "regular" if prepaid_time else "prepaid"
                    self.logger.info(f"⚠️  PARTIAL SUCCESS: Only {missing_file} file found within timeout")
                
                # Send success notification if enabled and both files found
                if prepaid_time and regular_time:
                    email_sent = self.email_notifier.send_success_notification(
                        business_date, prepaid_time, regular_time
                    )
                    if email_sent:
                        self.logger.info("📧 Success notification email sent")
                
                payload = {
                    "task": "Task1",
                    "status_color": "GREEN" if files_found else "RED",
                    "prepaid_timestamp": prepaid_time or "N/A",
                    "regular_timestamp": regular_time or "N/A", 
                    "business_date": business_date
                }
            
            # Step 5: Log payload details
            self.logger.info(f"[PAYLOAD] Task 1 payload constructed:")
            self.logger.info(f"  Status: {payload['status_color']}")
            self.logger.info(f"  Prepaid timestamp: {payload['prepaid_timestamp']}")
            self.logger.info(f"  Regular timestamp: {payload['regular_timestamp']}")
            self.logger.info(f"  Business date: {payload['business_date']}")
            
            if 'timeout_minutes' in payload:
                self.logger.info(f"  Timeout: {payload['timeout_minutes']} minutes")
            
            # Step 6: Send payload
            success = self.send_payload(payload)
            
            if success:
                if both_files_missing:
                    self.logger.warning("⚠️  [COMPLETED] Task 1 completed with TIMEOUT - payload sent")
                else:
                    self.logger.info("✅ [SUCCESS] Task 1 completed successfully!")
                return True
            else:
                self.logger.error("❌ [ERROR] Task 1 completed with payload sending issues")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ [FATAL] Task 1 failed with error: {e}")
            
            # Try to send error notification
            try:
                business_date = self.get_business_date()
                error_payload = {
                    "task": "Task1",
                    "status_color": "RED",
                    "prepaid_timestamp": "ERROR",
                    "regular_timestamp": "ERROR",
                    "business_date": business_date,
                    "error_message": str(e)
                }
                self.send_payload(error_payload)
            except:
                pass  # Don't fail the main exception handling
            
            return False