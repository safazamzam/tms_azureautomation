#!/usr/bin/env python3
"""
Debug blob search to see what files exist and why the search isn't finding the RPA file.
"""

import os
from azure.storage.blob import BlobServiceClient
from datetime import datetime
from dotenv import load_dotenv

def debug_blob_search():
    """Debug blob search functionality."""
    
    # Load environment variables
    load_dotenv()
    
    # Get Azure Storage connection
    connection_string = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
    if not connection_string:
        print("ERROR: AZURE_STORAGE_CONNECTION_STRING not found in .env file")
        return
    
    # Create blob service client
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    
    # Container name from your config
    container_name = "ho-logs-files"
    date_str = "2025-09-26"
    file_pattern = "AB01TC.RPAOUT.txt"
    
    try:
        container_client = blob_service_client.get_container_client(container_name)
        
        print(f"🔍 DEBUGGING BLOB SEARCH")
        print(f"Container: {container_name}")
        print(f"Date prefix: {date_str}")
        print(f"File pattern: {file_pattern}")
        print("=" * 50)
        
        # List ALL blobs first
        print(f"\n📁 ALL BLOBS in container '{container_name}':")
        all_blobs = container_client.list_blobs()
        all_count = 0
        for blob in all_blobs:
            all_count += 1
            print(f"   {all_count}. {blob.name} (modified: {blob.last_modified})")
        
        if all_count == 0:
            print("   (No blobs found in container)")
            return
        
        # List blobs with date prefix
        print(f"\n🗓️ BLOBS with date prefix '{date_str}':")
        date_blobs = container_client.list_blobs(name_starts_with=date_str)
        date_count = 0
        for blob in date_blobs:
            date_count += 1
            print(f"   {date_count}. {blob.name}")
            print(f"      Modified: {blob.last_modified}")
            print(f"      Contains '{file_pattern}': {file_pattern in blob.name}")
        
        if date_count == 0:
            print(f"   (No blobs found with prefix '{date_str}')")
        
        # Test the exact search logic
        print(f"\n🎯 SEARCH LOGIC TEST:")
        print(f"Looking for files that:")
        print(f"  1. Start with: '{date_str}'")
        print(f"  2. Contain: '{file_pattern}'")
        
        search_blobs = container_client.list_blobs(name_starts_with=date_str)
        found_match = False
        for blob in search_blobs:
            if file_pattern in blob.name:
                found_match = True
                print(f"  ✅ MATCH FOUND: {blob.name}")
                
                # Convert timestamp
                utc_time = blob.last_modified
                ist_time = utc_time.replace(tzinfo=None)  # Simplified for debug
                print(f"     Timestamp: {utc_time} UTC")
                print(f"     Would return: {ist_time.strftime('%I:%M %p')} IST")
                
        if not found_match:
            print("  ❌ NO MATCHES FOUND")
            
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    debug_blob_search()