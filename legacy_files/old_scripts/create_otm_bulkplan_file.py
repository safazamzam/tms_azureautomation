#!/usr/bin/env python3
"""
Script to create OTM bulk plan complete file in Azure blob storage for testing
"""

import os
from datetime import datetime
from azure.storage.blob import BlobServiceClient
from config import load_config

def create_otm_bulkplan_file():
    """Create OTM bulk plan complete file for current date"""
    
    # Load configuration
    config = load_config()
    
    # Get blob storage configuration
    connection_string = config['azure']['connection_string']
    container_name = config['azure']['otm_bulkplan_container']
    
    # Create blob service client
    blob_service = BlobServiceClient.from_connection_string(connection_string)
    
    # Get current date
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    # Create filename pattern: YYYY-MM-DD*OTM_bulkplan_complete.txt
    filename = f"{current_date}_OTM_bulkplan_complete.txt"
    
    # Create file content
    content = f"""OTM Bulk Plan Complete Report
Date: {current_date}
Time: {datetime.now().strftime('%H:%M:%S')}
Status: COMPLETED
Bulk Plans Processed: 100
Orders Notified: 2500
Processing Duration: 45 minutes

This file indicates that the OTM bulk plan processing has completed successfully
for business date {current_date}.
"""
    
    try:
        # Upload the file
        blob_client = blob_service.get_blob_client(container=container_name, blob=filename)
        blob_client.upload_blob(content.encode('utf-8'), overwrite=True)
        
        print(f"✅ Successfully created OTM bulk plan file: {filename}")
        print(f"   Container: {container_name}")
        print(f"   Content length: {len(content)} bytes")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to create OTM bulk plan file: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Creating OTM bulk plan complete file for testing...")
    success = create_otm_bulkplan_file()
    if success:
        print("✅ OTM bulk plan file created successfully!")
    else:
        print("❌ Failed to create OTM bulk plan file")