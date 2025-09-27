#!/usr/bin/env python3
"""
Create test blob file for RPA timestamp testing.
This creates a file with the format: YYYY-MM-DD-additional-chars-AB01TC.RPAOUT.txt
"""

import os
from azure.storage.blob import BlobServiceClient
from datetime import datetime
from dotenv import load_dotenv

def create_test_rpa_blob():
    """Create test RPA blob file in Azure Storage."""
    
    # Load environment variables
    load_dotenv()
    
    # Get Azure Storage connection
    connection_string = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
    if not connection_string:
        print("ERROR: AZURE_STORAGE_CONNECTION_STRING not found in .env file")
        return
    
    # Get today's date
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Create blob service client
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    
    # Container name from your config
    container_name = "ho-logs-files"
    
    # Create test file name with the pattern: YYYY-MM-DD-additional-chars-AB01TC.RPAOUT.txt
    test_file_name = f"{today}-RPA-PROCESSED-AB01TC.RPAOUT.txt"
    
    # Test file content
    test_content = f"""RPA Processing Complete
Date: {today}
Total Orders Processed: 412
Status: SUCCESS
Timestamp: {datetime.now().isoformat()}
"""
    
    try:
        # Get blob client
        blob_client = blob_service_client.get_blob_client(
            container=container_name, 
            blob=test_file_name
        )
        
        # Upload the test file
        blob_client.upload_blob(test_content, overwrite=True)
        
        print(f"✅ Successfully created test blob file:")
        print(f"   Container: {container_name}")
        print(f"   File: {test_file_name}")
        print(f"   Content size: {len(test_content)} bytes")
        print()
        print("Now you can test Task 2 and it should find the RPA timestamp!")
        
    except Exception as e:
        print(f"ERROR creating test blob file: {e}")

if __name__ == "__main__":
    create_test_rpa_blob()