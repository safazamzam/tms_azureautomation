"""
Azure Blob Storage Utilities
============================
Centralized Azure blob storage operations for the automation system.
"""

import logging
from datetime import datetime
from typing import Optional
import pytz
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError


class AzureBlobProcessor:
    """Handles Azure Blob Storage operations across all tasks."""
    
    def __init__(self, connection_string: str, time_format: int = 12):
        """
        Initialize blob processor.
        
        Args:
            connection_string: Azure Storage connection string
            time_format: Time format (12 or 24 hour)
        """
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.time_format = time_format
        self.logger = logging.getLogger(__name__)
    
    def get_file_timestamp(self, container_name: str, file_pattern: str, date_str: str) -> Optional[str]:
        """
        Get the timestamp of a file matching the pattern for a specific date.
        
        Args:
            container_name: Azure blob container name
            file_pattern: File pattern (e.g., 'AB01TC.RPAOUT.txt')
            date_str: Date string in YYYY-MM-DD format
        
        Returns:
            Time string in configured format or None if file not found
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
            
            self.logger.warning(f"No file matching pattern '{file_pattern}' found in container '{container_name}' for date {date_str}")
            return None
            
        except ResourceNotFoundError:
            self.logger.error(f"Container '{container_name}' not found")
            return None
        except Exception as e:
            self.logger.error(f"Error accessing Azure Blob Storage: {e}")
            return None
    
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
            
            # Extract date prefix and file suffix from pattern
            if '*' in file_pattern:
                prefix, suffix = file_pattern.split('*', 1)
                blobs = container_client.list_blobs(name_starts_with=prefix)
                
                for blob in blobs:
                    if blob.name.endswith(suffix):
                        self.logger.info(f"Found file: {blob.name} in container: {container_name}")
                        return True
            else:
                # Direct file check
                blob_client = container_client.get_blob_client(file_pattern)
                if blob_client.exists():
                    self.logger.info(f"Found file: {file_pattern} in container: {container_name}")
                    return True
            
            self.logger.warning(f"No file matching pattern '{file_pattern}' found in container '{container_name}'")
            return False
            
        except ResourceNotFoundError:
            self.logger.error(f"Container '{container_name}' not found")
            return False
        except Exception as e:
            self.logger.error(f"Error checking Azure Blob Storage: {e}")
            return False
    
    def list_files_with_pattern(self, container_name: str, prefix: str = "") -> list:
        """
        List all files in container with optional prefix.
        
        Args:
            container_name: Azure blob container name
            prefix: Optional prefix to filter files
            
        Returns:
            List of blob names
        """
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            blobs = container_client.list_blobs(name_starts_with=prefix)
            
            file_list = [blob.name for blob in blobs]
            self.logger.info(f"Found {len(file_list)} files in container '{container_name}' with prefix '{prefix}'")
            
            return file_list
            
        except Exception as e:
            self.logger.error(f"Error listing files in Azure Blob Storage: {e}")
            return []