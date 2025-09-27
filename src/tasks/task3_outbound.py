#!/usr/bin/env python3
"""
Task 3: Outbound Operations Automation Script
Executes at 12:35 PM IST daily to check outbound processing status.

This script:
1. First checks New Relic logs for "Total Orderlines in File" completion message
2. Retries New Relic query every 5 minutes until expected data is found
3. Then validates outbound operations across multiple SQL databases
4. Checks file existence in Azure blob storage  
5. Collects data points from various sources (reusing some from Task 2)
6. Constructs payload with timestamps and validation status
7. Sends status to webhook endpoint
"""

import json
import logging
import sys
import pyodbc
import pytz
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple
from src.core.config import load_config, validate_config
from src.core.database import SQLDatabaseManager
from src.core.blob_storage import AzureBlobProcessor
from src.utils.payload_sender import PayloadSender
from src.utils.query_manager import SQLQueryManager
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Initialize query manager instance
query_manager = SQLQueryManager()


class EmailNotifier:
    """Handles email notifications for Task 3 timeout alerts."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.email_config = config.get('email', {})
        self.enabled = self.email_config.get('enabled', False)
        self.logger = logging.getLogger(__name__)
        
        if self.enabled:
            self.logger.info("Email notifications are enabled for Task 3")
        else:
            self.logger.info("Email notifications are disabled")
    
    def send_newrelic_timeout_alert(self, timeout_minutes: int, business_date: str) -> bool:
        """Send email alert for New Relic orderlines completion timeout."""
        if not self.enabled:
            self.logger.info("Email notifications disabled - skipping New Relic timeout alert")
            return True
        
        subject = f"🚨 Task 3 Alert: New Relic Orderlines Completion Timeout ({business_date})"
        
        body = f"""
        <html>
        <body>
        <h2>🚨 Task 3 Alert: New Relic Orderlines Completion Timeout</h2>
        <p><strong>Business Date:</strong> {business_date}</p>
        <p><strong>Timeout Duration:</strong> {timeout_minutes} minutes</p>
        
        <h3>Issue Details:</h3>
        <ul>
        <li>New Relic NRQL query for 'Total Orderlines in File' completion message has not returned expected results</li>
        <li>The system waited for {timeout_minutes} minutes without finding the completion message</li>
        <li>Expected pattern: 'receiveQueueMessage' AND 'Total Orderlines in File' with level='INFO'</li>
        </ul>
        
        <h3>Impact:</h3>
        <ul>
        <li>Task 3 outbound processing has been halted</li>
        <li>Subsequent validation steps will not execute</li>
        <li>Manual intervention required to verify orderlines processing completion</li>
        </ul>
        
        <h3>Recommended Actions:</h3>
        <ol>
        <li>Check New Relic logs manually for orderlines processing completion</li>
        <li>Verify if orderlines processing is actually complete</li>
        <li>If complete, restart Task 3 or continue with manual validation</li>
        <li>If not complete, investigate orderlines processing issues</li>
        </ol>
        
        <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST</p>
        <p><strong>Task:</strong> Task 3 - Outbound Operations Check</p>
        </body>
        </html>
        """
        
        return self._send_email(subject, body)
    
    def send_batch_control_timeout_alert(self, timeout_minutes: int, business_date: str, non_processed_count: int) -> bool:
        """Send email alert for outbound batch control validation timeout."""
        if not self.enabled:
            self.logger.info("Email notifications disabled - skipping batch control timeout alert")
            return True
        
        subject = f"🚨 Task 3 Alert: Outbound Batch Control Timeout ({business_date})"
        
        body = f"""
        <html>
        <body>
        <h2>🚨 Task 3 Alert: Outbound Batch Control Validation Timeout</h2>
        <p><strong>Business Date:</strong> {business_date}</p>
        <p><strong>Timeout Duration:</strong> {timeout_minutes} minutes</p>
        <p><strong>Non-Processed Records:</strong> {non_processed_count}</p>
        
        <h3>Issue Details:</h3>
        <ul>
        <li>Outbound batch control records are still showing status other than 'Processed'</li>
        <li>The system waited for {timeout_minutes} minutes for all records to reach 'Processed' status</li>
        <li>Found {non_processed_count} records that are not in 'Processed' status</li>
        </ul>
        
        <h3>Database Query:</h3>
        <pre>SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND DIRECTION = 'OUTBOUND' 
AND STATUS != 'Processed'</pre>
        
        <h3>Impact:</h3>
        <ul>
        <li>Outbound batch processing may not be complete</li>
        <li>Data integrity issues possible</li>
        <li>Downstream processes may be affected</li>
        </ul>
        
        <h3>Recommended Actions:</h3>
        <ol>
        <li>Check ORDER_BATCH_CONTROL table for non-processed outbound records</li>
        <li>Investigate why these records haven't reached 'Processed' status</li>
        <li>Manual intervention may be required to complete processing</li>
        <li>Verify with operations team for any known issues</li>
        </ol>
        
        <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST</p>
        <p><strong>Task:</strong> Task 3 - Outbound Operations Check</p>
        </body>
        </html>
        """
        
        return self._send_email(subject, body)
    
    def send_bulk_plan_timeout_alert(self, timeout_minutes: int, business_date: str, non_notified_count: int) -> bool:
        """Send email alert for bulk plan status validation timeout."""
        if not self.enabled:
            self.logger.info("Email notifications disabled - skipping bulk plan timeout alert")
            return True
        
        subject = f"🚨 Task 3 Alert: Bulk Plan Status Timeout ({business_date})"
        
        body = f"""
        <html>
        <body>
        <h2>🚨 Task 3 Alert: Bulk Plan Status Validation Timeout</h2>
        <p><strong>Business Date:</strong> {business_date}</p>
        <p><strong>Timeout Duration:</strong> {timeout_minutes} minutes</p>
        <p><strong>Non-Notified Records:</strong> {non_notified_count}</p>
        
        <h3>Issue Details:</h3>
        <ul>
        <li>Outbound bulk plan records are still showing status other than 'NOTIFIED'</li>
        <li>The system waited for {timeout_minutes} minutes for all records to reach 'NOTIFIED' status</li>
        <li>Found {non_notified_count} records that are not in 'NOTIFIED' status</li>
        </ul>
        
        <h3>Database Query:</h3>
        <pre>SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'OUTBOUND' 
AND status != 'NOTIFIED'</pre>
        
        <h3>Impact:</h3>
        <ul>
        <li>Bulk plan processing may not be complete</li>
        <li>OTM bulk plan notifications may not have been sent</li>
        <li>Downstream bulk plan processes may be affected</li>
        </ul>
        
        <h3>Recommended Actions:</h3>
        <ol>
        <li>Check order_bulk_plan_status table for non-notified outbound records</li>
        <li>Investigate why these records haven't reached 'NOTIFIED' status</li>
        <li>Verify OTM bulk plan notification processes</li>
        <li>Manual intervention may be required to complete notifications</li>
        </ol>
        
        <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST</p>
        <p><strong>Task:</strong> Task 3 - Outbound Operations Check</p>
        </body>
        </html>
        """
        
        return self._send_email(subject, body)
    
    def send_combined_timeout_alert(self, business_date: str, newrelic_timeout: bool, 
                                  batch_timeout: bool, batch_count: int,
                                  bulk_timeout: bool, bulk_count: int) -> bool:
        """Send combined email alert for multiple timeout issues."""
        if not self.enabled:
            self.logger.info("Email notifications disabled - skipping combined timeout alert")
            return True
        
        subject = f"🚨 Task 3 Critical Alert: Multiple Timeout Issues ({business_date})"
        
        issues_list = []
        if newrelic_timeout:
            issues_list.append("New Relic orderlines completion timeout (15 minutes)")
        if batch_timeout:
            issues_list.append(f"Outbound batch control timeout (15 minutes) - {batch_count} non-processed records")
        if bulk_timeout:
            issues_list.append(f"Bulk plan status timeout (20 minutes) - {bulk_count} non-notified records")
        
        issues_html = "\n".join([f"<li>{issue}</li>" for issue in issues_list])
        
        body = f"""
        <html>
        <body>
        <h2>🚨 Task 3 Critical Alert: Multiple Timeout Issues</h2>
        <p><strong>Business Date:</strong> {business_date}</p>
        
        <h3>Multiple Issues Detected:</h3>
        <ul>
        {issues_html}
        </ul>
        
        <h3>Critical Impact:</h3>
        <ul>
        <li>Task 3 outbound processing has encountered multiple failures</li>
        <li>System-wide validation issues detected</li>
        <li>Immediate attention required from operations team</li>
        <li>Multiple downstream processes may be affected</li>
        </ul>
        
        <h3>Urgent Actions Required:</h3>
        <ol>
        <li>Escalate to operations team immediately</li>
        <li>Perform manual validation of all failed components</li>
        <li>Check system health and processing status</li>
        <li>Coordinate with technical teams for resolution</li>
        </ol>
        
        <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST</p>
        <p><strong>Task:</strong> Task 3 - Outbound Operations Check</p>
        <p><strong>Severity:</strong> CRITICAL</p>
        </body>
        </html>
        """
        
        return self._send_email(subject, body)
    
    def _send_email(self, subject: str, body: str) -> bool:
        """Send email using SMTP configuration."""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.email_config.get('from_email')
            msg['To'] = self.email_config.get('team_email')
            
            # Attach HTML body
            html_part = MIMEText(body, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.email_config.get('smtp_server'), 
                            self.email_config.get('smtp_port')) as server:
                server.starttls()
                server.login(self.email_config.get('username'), 
                           self.email_config.get('password'))
                
                server.send_message(msg)
            
            self.logger.info(f"Email sent successfully: {subject}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False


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
    
    def check_orderlines_completion_logs(self) -> bool:
        """Check New Relic logs for 'Total Orderlines in File' completion message."""
        orderlines_query = query_manager.get_query('task3', 'NEWRELIC_ORDERLINES_COMPLETION_QUERY')
        
        if not orderlines_query:
            self.logger.error("Could not retrieve NEWRELIC_ORDERLINES_COMPLETION_QUERY")
            return False
        
        try:
            results = self.execute_nrql_query(orderlines_query)
            logs = results.get('results', [])
            
            if not logs:
                self.logger.info("No orderlines completion logs found")
                return False
            
            # Check if any log contains the expected message pattern
            for log in logs:
                message = log.get('message', '')
                level = log.get('level', '')
                
                # Expected pattern: MethodName : receiveQueueMessage | Total Orderlines in File
                if ('receiveQueueMessage' in message and 
                    'Total Orderlines in File' in message and 
                    level == 'INFO'):
                    self.logger.info(f"Found orderlines completion log: {message}")
                    return True
            
            self.logger.info("Found logs but none match expected pattern")
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking New Relic orderlines logs: {e}")
            return False


class SQLDatabaseManager:
    """Manages SQL database connections and queries for Task 3."""
    
    def __init__(self, server: str, username: str, password: str):
        self.server = server
        self.username = username
        self.password = password
        self.timezone = pytz.timezone('Asia/Kolkata')  # IST timezone
    
    def get_connection_string(self, database: str) -> str:
        """Generate connection string for specific database."""
        return (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={self.server};"
            f"DATABASE={database};"
            f"UID={self.username};"
            f"PWD={self.password};"
            f"Encrypt=yes;"
            f"TrustServerCertificate=no;"
            f"Connection Timeout=30;"
        )
    
    def execute_query(self, database: str, query: str, business_date: str) -> Any:
        """Execute SQL query and return result."""
        try:
            # Replace date placeholder in query with proper SQL Server date format
            formatted_query = query.replace('{business_date}', business_date)
            
            connection_string = self.get_connection_string(database)
            
            with pyodbc.connect(connection_string) as conn:
                cursor = conn.cursor()
                cursor.execute(formatted_query)
                
                # Handle different query types
                if formatted_query.strip().upper().startswith('SELECT COUNT'):
                    result = cursor.fetchone()[0]
                    logging.info(f"Count query result: {result}")
                    return result
                elif formatted_query.strip().upper().startswith('SELECT MIN') or formatted_query.strip().upper().startswith('SELECT MAX'):
                    result = cursor.fetchone()[0]
                    if result:
                        # Convert UTC to IST if it's a timestamp
                        if isinstance(result, datetime):
                            utc_time = result.replace(tzinfo=pytz.UTC)
                            ist_time = utc_time.astimezone(self.timezone)
                            formatted_time = ist_time.strftime('%I:%M %p')
                            logging.info(f"Timestamp query result (IST): {formatted_time}")
                            return formatted_time
                        else:
                            logging.info(f"Query result: {result}")
                            return result
                    else:
                        logging.warning("Query returned None")
                        return None
                else:
                    # For validation queries, return count of results
                    results = cursor.fetchall()
                    count = len(results)
                    logging.info(f"Validation query returned {count} rows")
                    return count
                    
        except Exception as e:
            logging.error(f"Database query failed for {database}: {e}")
            raise


class Task3OutboundChecker:
    """Main class for Task 3 outbound operations checking."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.setup_logging()
        
        # Initialize New Relic monitor
        self.newrelic_monitor = NewRelicMonitor(
            config['newrelic']['account_id'],
            config['newrelic']['api_key']
        )
        
        # Initialize database manager
        self.db_manager = SQLDatabaseManager(
            config['sql']['server'],
            config['sql']['username'],
            config['sql']['password']
        )
        
        # Initialize blob processor
        self.blob_processor = AzureBlobProcessor(
            config['azure']['connection_string'],
            config['business']['time_format']
        )
        
        # Initialize payload sender
        self.payload_sender = PayloadSender(
            config['endpoint']['url'],
            config['endpoint'].get('headers', {})
        )
        
        # Initialize email notifier for timeout alerts
        self.email_notifier = EmailNotifier(config)
        
        # Database names
        self.db_mytr = config['sql']['db_mytr']
        self.db_transportation = config['sql']['db_transportation']
        self.db_order_aggregation = config['sql']['db_order_aggregation']
    
    def setup_logging(self):
        """Configure logging settings."""
        log_level = self.config.get('logging', {}).get('level', 'INFO')
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format,
            handlers=[
                logging.FileHandler('task3_outbound.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Reduce noise from database drivers
        logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    def is_task3_time(self) -> bool:
        """Check if current time is after 12:35 PM IST."""
        ist_tz = pytz.timezone(self.config['business']['timezone'])
        now_local = datetime.now(ist_tz)
        
        cutoff_time = self.config.get('task3', {}).get('cutoff_time', '12:35')
        cutoff_hour, cutoff_minute = map(int, cutoff_time.split(':'))
        
        logging.info(f"Current time (IST): {now_local.strftime('%H:%M')}")
        logging.info(f"Task 3 cutoff time: {cutoff_time}")
        
        if now_local.hour < cutoff_hour or (now_local.hour == cutoff_hour and now_local.minute < cutoff_minute):
            logging.info(f"Current time is before Task 3 cutoff ({cutoff_time})")
            return False
        
        return True
    
    def get_business_date(self) -> str:
        """Get current business date (no weekend exclusion)."""
        ist_tz = pytz.timezone(self.config['business']['timezone'])
        now_local = datetime.now(ist_tz)
        
        cutoff_time = self.config.get('task3', {}).get('cutoff_time', '12:35')
        cutoff_hour, cutoff_minute = map(int, cutoff_time.split(':'))
        
        if now_local.hour < cutoff_hour or (now_local.hour == cutoff_hour and now_local.minute < cutoff_minute):
            business_date = now_local - timedelta(days=1)
            logging.info(f"Before Task 3 cutoff, using previous date: {business_date.strftime('%Y-%m-%d')}")
        else:
            business_date = now_local
            logging.info(f"After Task 3 cutoff, using current date: {business_date.strftime('%Y-%m-%d')}")
        
        return business_date.strftime('%Y-%m-%d')
    
    def check_newrelic_orderlines_completion_with_timeout(self, business_date: str) -> bool:
        """
        Check New Relic logs for 'Total Orderlines in File' completion message with 15-minute timeout.
        Sends email alert if timeout is reached.
        
        Returns:
            True if log message is found, False if timeout exceeded
        """
        logging.info("[CHECK] 🔍 New Relic Orderlines Completion Check with Timeout")
        logging.info("======================================================================")
        
        # Get timeout configuration (15 minutes = 900 seconds)
        max_wait_time = self.config.get('tasks', {}).get('task3', {}).get('newrelic_max_wait_time', 900)
        retry_interval = 60  # Check every minute
        
        logging.info(f"Maximum wait time: {max_wait_time/60} minutes")
        logging.info(f"Retry interval: {retry_interval} seconds")
        
        start_time = datetime.now()
        attempt = 1
        
        while True:
            try:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.info(f"[ATTEMPT {attempt}] Elapsed: {elapsed_time/60:.1f}min - Checking New Relic logs...")
                
                # Check New Relic logs for orderlines completion
                if self.newrelic_monitor.check_orderlines_completion_logs():
                    logging.info("[SUCCESS] ✅ Found 'Total Orderlines in File' completion message!")
                    logging.info("[OK] Expected pattern found: MethodName : receiveQueueMessage | Total Orderlines in File")
                    return True
                
                # Check if timeout exceeded
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] ❌ Max wait time of {max_wait_time/60} minutes exceeded")
                    logging.error("[FAILED] New Relic orderlines completion timeout - sending email alert")
                    
                    # Send email alert
                    self.email_notifier.send_newrelic_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date
                    )
                    
                    return False
                
                # Wait before next retry
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[WAIT] Orderlines completion not found. Waiting {retry_interval} seconds...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
                
            except Exception as e:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.error(f"[ERROR] New Relic check failed on attempt {attempt}: {e}")
                
                # Check if timeout exceeded after error
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] Max wait time exceeded after error - sending email alert")
                    
                    # Send email alert
                    self.email_notifier.send_newrelic_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date
                    )
                    
                    return False
                
                # Wait before retry after error
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[RETRY] Waiting {retry_interval} seconds before retry after error...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
    
    def validate_order_selector(self, business_date: str) -> bool:
        """Step 1: Validate Order Selector - check unclumped_order_lines_archive count."""
        logging.info("[STEP] Step 1: Order Selector Validation...")
        
        order_selector_query = query_manager.get_formatted_query('task3', 'ORDER_SELECTOR_VALIDATION_QUERY', business_date)
        
        if not order_selector_query:
            logging.error("[ERROR] Could not retrieve ORDER_SELECTOR_VALIDATION_QUERY")
            return False
        
        try:
            count = self.db_manager.execute_query(self.db_order_aggregation, order_selector_query, business_date)
            logging.info(f"Order Selector - unclumped order lines archive count: {count}")
            
            if count > 0:
                logging.info("[OK] Order Selector validation passed! Found processed order lines")
                return True
            else:
                logging.warning("⚠️ Order Selector validation - No order lines found in archive")
                return True  # This might be expected in some cases
                
        except Exception as e:
            logging.error(f"[ERROR] Order Selector validation failed with error: {e}")
            return False
    
    def validate_aggregation_service(self, business_date: str) -> bool:
        """Step 2: Validate Aggregation Service - main tables should be empty."""
        logging.info("[STEP] Step 2: Aggregation Service Validation...")
        
        try:
            # Check UNCLUMPED_ORDER_LINES table should be 0
            unclumped_query = "SELECT COUNT(*) FROM UNCLUMPED_ORDER_LINES"
            unclumped_count = self.db_manager.execute_query(self.db_order_aggregation, unclumped_query, business_date)
            
            # Check ORDER_LINES table should be 0
            order_lines_query = "SELECT COUNT(*) FROM ORDER_LINES"
            order_lines_count = self.db_manager.execute_query(self.db_order_aggregation, order_lines_query, business_date)
            
            logging.info(f"Unclumped order lines count: {unclumped_count}")
            logging.info(f"Order lines count: {order_lines_count}")
            
            if unclumped_count == 0 and order_lines_count == 0:
                logging.info("[OK] Aggregation Service validation passed! Main tables are empty")
                return True
            else:
                logging.error(f"[ERROR] Aggregation Service validation failed! Unclumped: {unclumped_count}, Order lines: {order_lines_count}")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] Aggregation Service validation failed with error: {e}")
            return False
    
    def validate_archive_count_match(self, business_date: str) -> bool:
        """Step 3: Validate archive count matches order header count."""
        logging.info("[STEP] Step 3: Archive Count Matching Validation...")
        
        try:
            # Get order_lines_archive count
            archive_query = """
            SELECT COUNT(DISTINCT order_id) 
            FROM order_lines_archive 
            WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
            """
            archive_count = self.db_manager.execute_query(self.db_order_aggregation, archive_query, business_date)
            
            # Get ORDER_LINES_HEADER_ARCHIVE count
            header_query = """
            SELECT COUNT(*) 
            FROM ORDER_LINES_HEADER_ARCHIVE 
            WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
            """
            header_count = self.db_manager.execute_query(self.db_order_aggregation, header_query, business_date)
            
            logging.info(f"Order lines archive count: {archive_count}")
            logging.info(f"Order header count: {header_count}")
            
            if archive_count == header_count:
                logging.info("[OK] Archive count validation passed! Counts match")
                return True
            else:
                logging.error(f"[ERROR] Archive count validation failed! Archive: {archive_count}, Header: {header_count}")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] Archive count validation failed with error: {e}")
            return False
    
    def validate_outbound_batch_control_with_timeout(self, business_date: str) -> bool:
        """Step 4: Validate outbound batch control status with 15-minute timeout."""
        logging.info("[STEP] 🔍 Step 4: Outbound Batch Control Validation with Timeout")
        logging.info("======================================================================")
        
        # Get timeout configuration (15 minutes = 900 seconds)
        max_wait_time = self.config.get('tasks', {}).get('task3', {}).get('batch_control_max_wait_time', 900)
        retry_interval = 60  # Check every minute
        
        logging.info(f"Maximum wait time: {max_wait_time/60} minutes")
        logging.info(f"Retry interval: {retry_interval} seconds")
        
        batch_validation_query = """
        SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
        WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
        AND DIRECTION = 'OUTBOUND' 
        AND STATUS != 'Processed' 
        """
        
        start_time = datetime.now()
        attempt = 1
        
        while True:
            try:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.info(f"[ATTEMPT {attempt}] Elapsed: {elapsed_time/60:.1f}min - Checking outbound batch control status...")
                
                # Execute validation query
                non_processed_count = self.db_manager.execute_query(
                    self.db_transportation, 
                    batch_validation_query, 
                    business_date
                )
                
                logging.info(f"[RESULT] Non-processed outbound batch records: {non_processed_count}")
                
                # Check if validation passed
                if non_processed_count == 0:
                    logging.info("[SUCCESS] ✅ Outbound batch control validation passed! All records are 'Processed'")
                    return True
                
                # Check if timeout exceeded
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] ❌ Max wait time of {max_wait_time/60} minutes exceeded")
                    logging.error(f"[FAILED] Still found {non_processed_count} non-'Processed' records - sending email alert")
                    
                    # Send email alert
                    self.email_notifier.send_batch_control_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date,
                        non_processed_count=non_processed_count
                    )
                    
                    return False
                
                # Wait before next retry
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[WAIT] Found {non_processed_count} non-processed records. Waiting {retry_interval} seconds...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
                
            except Exception as e:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.error(f"[ERROR] Outbound batch control validation failed on attempt {attempt}: {e}")
                
                # Check if timeout exceeded after error
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] Max wait time exceeded after error - sending email alert")
                    
                    # Send email alert (unknown count due to error)
                    self.email_notifier.send_batch_control_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date,
                        non_processed_count=-1  # Indicates error
                    )
                    
                    return False
                
                # Wait before retry after error
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[RETRY] Waiting {retry_interval} seconds before retry after error...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
    
    def validate_bulk_plan_status_with_timeout(self, business_date: str) -> bool:
        """Step 5: Validate bulk plan status with 20-minute timeout."""
        logging.info("[STEP] 🔍 Step 5: Bulk Plan Status Validation with Timeout")
        logging.info("======================================================================")
        
        # Get timeout configuration (20 minutes = 1200 seconds)
        max_wait_time = self.config.get('tasks', {}).get('task3', {}).get('bulk_plan_max_wait_time', 1200)
        retry_interval = 60  # Check every minute
        
        logging.info(f"Maximum wait time: {max_wait_time/60} minutes")
        logging.info(f"Retry interval: {retry_interval} seconds")
        
        bulk_plan_validation_query = """
        SELECT COUNT(*) FROM order_bulk_plan_status 
        WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
        AND direction = 'OUTBOUND' 
        AND status != 'NOTIFIED' 
        """
        
        start_time = datetime.now()
        attempt = 1
        
        while True:
            try:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.info(f"[ATTEMPT {attempt}] Elapsed: {elapsed_time/60:.1f}min - Checking bulk plan status...")
                
                # Execute validation query
                non_notified_count = self.db_manager.execute_query(
                    self.db_transportation, 
                    bulk_plan_validation_query, 
                    business_date
                )
                
                logging.info(f"[RESULT] Non-notified bulk plan records: {non_notified_count}")
                
                # Check if validation passed
                if non_notified_count == 0:
                    logging.info("[SUCCESS] ✅ Bulk plan status validation passed! All records are 'NOTIFIED'")
                    return True
                
                # Check if timeout exceeded
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] ❌ Max wait time of {max_wait_time/60} minutes exceeded")
                    logging.error(f"[FAILED] Still found {non_notified_count} non-'NOTIFIED' records - sending email alert")
                    
                    # Send email alert
                    self.email_notifier.send_bulk_plan_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date,
                        non_notified_count=non_notified_count
                    )
                    
                    return False
                
                # Wait before next retry
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[WAIT] Found {non_notified_count} non-notified records. Waiting {retry_interval} seconds...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
                
            except Exception as e:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                logging.error(f"[ERROR] Bulk plan status validation failed on attempt {attempt}: {e}")
                
                # Check if timeout exceeded after error
                if elapsed_time >= max_wait_time:
                    logging.error(f"[TIMEOUT] Max wait time exceeded after error - sending email alert")
                    
                    # Send email alert (unknown count due to error)
                    self.email_notifier.send_bulk_plan_timeout_alert(
                        timeout_minutes=int(max_wait_time/60),
                        business_date=business_date,
                        non_notified_count=-1  # Indicates error
                    )
                    
                    return False
                
                # Wait before retry after error
                remaining_time = (max_wait_time - elapsed_time) / 60
                logging.info(f"[RETRY] Waiting {retry_interval} seconds before retry after error...")
                logging.info(f"[INFO] Time remaining: {remaining_time:.1f} minutes")
                
                time.sleep(retry_interval)
                attempt += 1
    
    def validate_otm_bulkplan_file(self, business_date: str) -> bool:
        """Step 6: Validate OTM bulk plan completion file exists."""
        logging.info("[STEP] Step 6: OTM Bulk Plan File Validation...")
        
        try:
            container_name = self.config['azure']['otm_bulkplan_container']
            file_pattern = f"{business_date}*OTM_bulkplan_complete.txt"
            
            # Check if file exists with the pattern
            file_found = self.blob_processor.check_file_exists_pattern(container_name, file_pattern)
            
            if file_found:
                logging.info(f"[OK] OTM Bulk Plan file validation passed! Found file matching: {file_pattern}")
                return True
            else:
                logging.error(f"[ERROR] OTM Bulk Plan file validation failed! No file found matching: {file_pattern}")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] OTM Bulk Plan file validation failed with error: {e}")
            return False
    
    def collect_task2_timestamps(self, business_date: str) -> Dict[str, str]:
        """Collect timestamps from Task 2 related queries."""
        logging.info("[DATA] Collecting Task 2 related timestamps...")
        
        try:
            # RPA_Inbound_Orders_timestamp from blob storage
            rpa_regular_container = self.config['azure']['rpa_regular_container']
            rpa_timestamp = self.blob_processor.get_file_timestamp(
                rpa_regular_container, 'AB01TC.RPAOUT.txt', business_date
            )
            if not rpa_timestamp:
                rpa_timestamp = "N/A"
            
            # MyTR_Orders_timestamp
            mytr_timestamp_query = """
            SELECT MAX(RECORD_CREATE_TMS) FROM ORDER_BATCH_CONTROL 
            WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
            AND release_type LIKE '%MYTR%'
            """
            mytr_timestamp = self.db_manager.execute_query(self.db_transportation, mytr_timestamp_query, business_date)
            
            # Transportation_Order_Service_timestamp
            tos_timestamp_query = """
            SELECT MAX(record_create_tms) AS "TOS Completion" 
            FROM ORDER_BATCH_CONTROL 
            WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
            AND direction = 'INBOUND'
            """
            tos_timestamp = self.db_manager.execute_query(self.db_transportation, tos_timestamp_query, business_date)
            
            # Inbound_OTM_Bulk_Plan_Run_timestamp
            inbound_bulk_timestamp_query = """
            SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
            FROM order_bulk_plan_status 
            WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
            AND direction = 'INBOUND'
            """
            inbound_bulk_timestamp = self.db_manager.execute_query(self.db_transportation, inbound_bulk_timestamp_query, business_date)
            
            return {
                'RPA_Inbound_Orders_timestamp': rpa_timestamp,
                'MyTR_Orders_timestamp': mytr_timestamp or "N/A",
                'Transportation_Order_Service_timestamp': tos_timestamp or "N/A",
                'Inbound_OTM_Bulk_Plan_Run_timestamp': inbound_bulk_timestamp or "N/A"
            }
            
        except Exception as e:
            logging.error(f"Error collecting Task 2 timestamps: {e}")
            return {
                'RPA_Inbound_Orders_timestamp': "N/A",
                'MyTR_Orders_timestamp': "N/A", 
                'Transportation_Order_Service_timestamp': "N/A",
                'Inbound_OTM_Bulk_Plan_Run_timestamp': "N/A"
            }
    
    def collect_task3_timestamps(self, business_date: str) -> Dict[str, str]:
        """Collect Task 3 specific timestamps."""
        logging.info("[DATA] Collecting Task 3 specific timestamps...")
        
        try:
            # Order_Selector timestamp
            order_selector_query = query_manager.get_formatted_query('task3', 'TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY', business_date)
            order_selector_timestamp = self.db_manager.execute_query(self.db_order_aggregation, order_selector_query, business_date) if order_selector_query else None
            
            # Aggregation timestamp
            aggregation_query = query_manager.get_formatted_query('task3', 'TASK3_AGGREGATION_TIMESTAMP_QUERY', business_date)
            aggregation_timestamp = self.db_manager.execute_query(self.db_order_aggregation, aggregation_query, business_date) if aggregation_query else None
            
            # Outbound Transportation timestamp
            outbound_tos_query = query_manager.get_formatted_query('task3', 'TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY', business_date)
            outbound_tos_timestamp = self.db_manager.execute_query(self.db_transportation, outbound_tos_query, business_date) if outbound_tos_query else None
            
            # Outbound OTM Bulk Plan timestamp  
            outbound_otm_query = query_manager.get_formatted_query('task3', 'TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY', business_date)
            outbound_otm_timestamp = self.db_manager.execute_query(self.db_transportation, outbound_otm_query, business_date) if outbound_otm_query else None
            
            return {
                'Order_Selector': order_selector_timestamp or "N/A",
                'Aggergation': aggregation_timestamp or "N/A",  # Note: keeping the typo as per user's requirement
                'Outbound_TOS': outbound_tos_timestamp or "N/A",
                'Outbound_OTM': outbound_otm_timestamp or "N/A"
            }
            
        except Exception as e:
            logging.error(f"Error collecting Task 3 timestamps: {e}")
            return {
                'Order_Selector': "N/A",
                'Aggergation': "N/A",
                'Outbound_TOS': "N/A", 
                'Outbound_OTM': "N/A"
            }
    
    def run_task3(self) -> bool:
        """Execute Task 3 outbound checking process with enhanced timeout logic."""
        logging.info("🔄 TASK 3: OUTBOUND OPERATIONS CHECK - ENHANCED")
        logging.info("======================================================================")
        
        # Get timeout configurations
        task3_config = self.config.get('tasks', {}).get('task3', {})
        newrelic_timeout = task3_config.get('newrelic_max_wait_time', 900) / 60  # Convert to minutes
        batch_timeout = task3_config.get('batch_control_max_wait_time', 900) / 60
        bulk_timeout = task3_config.get('bulk_plan_max_wait_time', 1200) / 60
        
        logging.info(f"New Relic orderlines timeout: {newrelic_timeout} minutes")
        logging.info(f"Batch control timeout: {batch_timeout} minutes") 
        logging.info(f"Bulk plan status timeout: {bulk_timeout} minutes")
        logging.info(f"Email notifications: {'Enabled' if self.email_notifier.enabled else 'Disabled'}")
        logging.info("")
        
        try:
            # Check if it's the right time for Task 3
            if not self.is_task3_time():
                logging.info("[TIME] Not yet time for Task 3 execution")
                return False
            
            # Get business date
            business_date = self.get_business_date()
            logging.info(f"[DATE] Processing outbound data for date: {business_date}")
            
            # Step 0: Check New Relic for orderlines completion with timeout (PREREQUISITE)
            logging.info("[CHECK] Step 0: Checking New Relic for 'Total Orderlines in File' completion with timeout...")
            newrelic_success = self.check_newrelic_orderlines_completion_with_timeout(business_date)
            if not newrelic_success:
                logging.error("[ERROR] New Relic orderlines completion check failed/timed out - stopping Task 3")
                return False
            
            logging.info("[OK] New Relic orderlines completion confirmed! Proceeding with validations...")
            
            # Run standard validations (Steps 1-3)
            logging.info("[CHECK] Steps 1-3: Running standard validations...")
            standard_validations = [
                ("Order Selector", self.validate_order_selector(business_date)),
                ("Aggregation Service", self.validate_aggregation_service(business_date)),
                ("Archive Count Match", self.validate_archive_count_match(business_date))
            ]
            
            # Run enhanced timeout validations (Steps 4-5)
            logging.info("[CHECK] Steps 4-5: Running enhanced timeout validations...")
            batch_success = self.validate_outbound_batch_control_with_timeout(business_date)
            bulk_success = self.validate_bulk_plan_status_with_timeout(business_date)
            
            # Run final validation (Step 6)
            logging.info("[CHECK] Step 6: Running OTM bulk plan file validation...")
            file_success = self.validate_otm_bulkplan_file(business_date)
            
            # Combine all validation results
            timeout_validations = [
                ("Outbound Batch Control (Timeout)", batch_success),
                ("Bulk Plan Status (Timeout)", bulk_success),
                ("OTM Bulk Plan File", file_success)
            ]
            
            validations = standard_validations + timeout_validations
            
            # Check if all validations passed
            failed_validations = [name for name, result in validations if not result]
            
            if failed_validations:
                logging.error(f"[ERROR] Task 3 validations failed: {', '.join(failed_validations)}")
                return False
            
            logging.info("[OK] All Task 3 validations passed! Collecting timestamps...")
            
            # Collect all timestamps
            task2_timestamps = self.collect_task2_timestamps(business_date)
            task3_timestamps = self.collect_task3_timestamps(business_date)
            
            # Construct final payload
            payload = {
                "task": "Task3",
                "status_color": "GREEN",
                **task2_timestamps,
                **task3_timestamps
            }
            
            logging.info(f"[SEND] Task 3 payload constructed:")
            logging.info(json.dumps(payload, indent=2))
            
            # Send payload
            success = self.payload_sender.send_payload(payload)
            
            if success:
                logging.info("[OK] Task 3 completed successfully!")
                return True
            else:
                logging.error("[ERROR] Failed to send Task 3 payload")
                return False
                
        except Exception as e:
            logging.error(f"[ERROR] Task 3 failed with error: {e}")
            return False


def main():
    """Main entry point for Task 3."""
    print("🔄 TASK 3: OUTBOUND OPERATIONS CHECKER")
    print("=" * 50)
    print("Scheduled to run at 12:35 PM IST daily")
    print()
    
    try:
        config = load_config()
        validate_config(config)
        
        # Add SQL configuration validation
        required_sql_keys = ['sql.server', 'sql.username', 'sql.password', 'sql.db_order_aggregation']
        missing_keys = []
        
        for key in required_sql_keys:
            keys = key.split('.')
            temp_config = config
            try:
                for k in keys:
                    temp_config = temp_config[k]
            except KeyError:
                missing_keys.append(key)
        
        if missing_keys:
            raise ValueError(f"Missing SQL configuration keys: {', '.join(missing_keys)}")
        
        task3_checker = Task3OutboundChecker(config)
        success = task3_checker.run_task3()
        
        if success:
            print("\n[SUCCESS] Task 3 completed successfully!")
        else:
            print("\n[ERROR] Task 3 completed with issues - check logs for details")
        
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Task 3 interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal Task 3 error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()