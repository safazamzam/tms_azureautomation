#!/usr/bin/env python3
"""
Database Connection Test
Tests the SQL Server connection with current credentials
"""

import pyodbc
import logging
import sys
from config import load_config, validate_config


def test_database_connection():
    """Test database connection with current credentials."""
    
    print("[TEST] Database Connection Test")
    print("="*40)
    
    try:
        # Load configuration
        config = load_config()
        
        # Extract connection parameters
        server = config['sql']['server']
        username = config['sql']['username'] 
        password = config['sql']['password']
        
        print(f"Server: {server}")
        print(f"Username: {username}")
        print(f"Password: {'*' * len(password)}")
        print()
        
        # Test databases one by one
        databases = {
            'MyTR': config['sql']['db_mytr'],
            'Transportation': config['sql']['db_transportation'],
            'RPA': config['sql']['db_rpa'], 
            'Order Aggregation': config['sql']['db_order_aggregation']
        }
        
        for db_name, db_value in databases.items():
            print(f"Testing {db_name} Database: {db_value}")
            
            try:
                # Build connection string
                connection_string = (
                    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                    f"SERVER={server};"
                    f"DATABASE={db_value};"
                    f"UID={username};"
                    f"PWD={password};"
                    "Encrypt=yes;"
                    "TrustServerCertificate=no;"
                    "Connection Timeout=30;"
                )
                
                print(f"Connection string: {connection_string.replace(password, '*'*len(password))}")
                
                # Test connection
                conn = pyodbc.connect(connection_string)
                cursor = conn.cursor()
                
                # Test a simple query
                cursor.execute("SELECT 1 AS test_value")
                result = cursor.fetchone()
                
                if result and result[0] == 1:
                    print(f"✅ {db_name} Database: Connection successful!")
                else:
                    print(f"❌ {db_name} Database: Query test failed")
                
                cursor.close()
                conn.close()
                
            except Exception as e:
                print(f"❌ {db_name} Database: Connection failed")
                print(f"   Error: {e}")
            
            print()
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")


def main():
    """Main function."""
    test_database_connection()


if __name__ == "__main__":
    main()