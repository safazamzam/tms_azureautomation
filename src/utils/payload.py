"""
Payload Utilities
=================
Centralized payload construction and sending for the automation system.
"""

import json
import logging
from typing import Dict, Any
import requests


class PayloadSender:
    """Handles payload construction and sending to endpoints."""
    
    def __init__(self, config: Dict):
        """Initialize payload sender with configuration."""
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def send_payload(self, payload: Dict[str, Any]) -> bool:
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
            
            self.logger.info(f"[SEND] Sending payload to endpoint")
            self.logger.info(f"[SEND] URL: {url[:50]}...")  # Truncate URL for security
            
            # Log payload in a formatted way
            payload_str = json.dumps(payload, indent=2)
            self.logger.info(f"[SEND] Payload:\n{payload_str}")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            self.logger.info(f"✅ Payload sent successfully. Status: {response.status_code}")
            
            # Log response if it has content
            if response.text:
                self.logger.debug(f"Response: {response.text}")
            
            return True
            
        except requests.Timeout:
            self.logger.error("❌ Payload send failed: Request timeout")
            return False
        except requests.ConnectionError:
            self.logger.error("❌ Payload send failed: Connection error")
            return False
        except requests.HTTPError as e:
            self.logger.error(f"❌ Payload send failed: HTTP error {e.response.status_code}")
            return False
        except Exception as e:
            self.logger.error(f"❌ Payload send failed: {e}")
            return False
    
    def construct_task1_payload(self, prepaid_time: str, regular_time: str, business_date: str) -> Dict[str, Any]:
        """
        Construct Task 1 payload.
        
        Args:
            prepaid_time: Prepaid file timestamp
            regular_time: Regular file timestamp  
            business_date: Business date
            
        Returns:
            Task 1 payload dictionary
        """
        return {
            "task": "Task1",
            "status_color": "GREEN" if (prepaid_time or regular_time) else "RED",
            "prepaid_timestamp": prepaid_time or "N/A",
            "regular_timestamp": regular_time or "N/A",
            "business_date": business_date
        }
    
    def construct_task2_payload(self, validation_results: Dict[str, bool], timestamps: Dict[str, str]) -> Dict[str, Any]:
        """
        Construct Task 2 payload.
        
        Args:
            validation_results: Dictionary of validation step results
            timestamps: Dictionary of collected timestamps
            
        Returns:
            Task 2 payload dictionary
        """
        # Determine overall status based on validation results
        all_passed = all(validation_results.values())
        status_color = "GREEN" if all_passed else "RED"
        
        return {
            "task": "Task2",
            "status_color": status_color,
            "RPA_Inbound_Orders_timestamp": timestamps.get('rpa_timestamp', 'N/A'),
            "MyTR_Orders_timestamp": timestamps.get('mytr_timestamp', 'N/A'),
            "Transportation_Order_Service_timestamp": timestamps.get('transportation_timestamp', 'N/A')
        }
    
    def construct_task3_payload(self, validation_results: Dict[str, bool], timestamps: Dict[str, str]) -> Dict[str, Any]:
        """
        Construct Task 3 payload.
        
        Args:
            validation_results: Dictionary of validation step results
            timestamps: Dictionary of collected timestamps
            
        Returns:
            Task 3 payload dictionary
        """
        # Determine overall status based on validation results
        all_passed = all(validation_results.values())
        status_color = "GREEN" if all_passed else "RED"
        
        return {
            "task": "Task3",
            "status_color": status_color,
            "RPA_Inbound_Orders_timestamp": timestamps.get('rpa_timestamp', 'N/A'),
            "MyTR_Orders_timestamp": timestamps.get('mytr_timestamp', 'N/A'),
            "Transportation_Order_Service_timestamp": timestamps.get('transportation_timestamp', 'N/A'),
            "Inbound_OTM_Bulk_Plan_Run_timestamp": timestamps.get('inbound_otm_timestamp', 'N/A'),
            "Order_Selector": timestamps.get('order_selector_timestamp', 'N/A'),
            "Aggergation": timestamps.get('aggregation_timestamp', 'N/A'),
            "Outbound_TOS": timestamps.get('outbound_tos_timestamp', 'N/A'),
            "Outbound_OTM": timestamps.get('outbound_otm_timestamp', 'N/A')
        }