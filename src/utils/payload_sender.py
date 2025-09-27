"""
Payload Sender Module
====================
Handles HTTP POST requests for sending payloads to endpoints.
"""

import logging
import requests
from typing import Dict, Optional


class PayloadSender:
    """Handles HTTP POST requests for sending payloads."""
    
    def __init__(self, endpoint_url: str, headers: Optional[Dict] = None):
        """
        Initialize PayloadSender.
        
        Args:
            endpoint_url: The URL endpoint to send payloads to
            headers: Optional HTTP headers (defaults to JSON content-type)
        """
        self.endpoint_url = endpoint_url
        self.headers = headers or {'Content-Type': 'application/json'}
        self.logger = logging.getLogger(__name__)
    
    def send_payload(self, payload: Dict) -> bool:
        """
        Send JSON payload to the configured endpoint.
        
        Args:
            payload: Dictionary payload to send as JSON
            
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
            
            self.logger.info(f"Payload sent successfully. Status: {response.status_code}")
            self.logger.debug(f"Response: {response.text}")
            return True
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to send payload: {e}")
            return False
    
    def test_connection(self) -> bool:
        """
        Test if the endpoint is reachable with a simple HEAD request.
        
        Returns:
            True if endpoint is reachable, False otherwise
        """
        try:
            response = requests.head(self.endpoint_url, timeout=10)
            self.logger.info(f"Endpoint test successful. Status: {response.status_code}")
            return True
        except requests.RequestException as e:
            self.logger.warning(f"Endpoint test failed: {e}")
            return False