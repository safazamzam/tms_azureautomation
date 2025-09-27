#!/usr/bin/env python3
"""
Basic SQL Server Authentication Test
Tests connection to master database to isolate authentication vs database access issues
"""

import pyodbc
from config import load_config, validate_config


def test_basic_auth():
    """Test basic authentication to SQL Server."""
    
    print("[TEST] Basic SQL Server Authentication Test")
    print("="*50)
    
    try:
        # Load configuration
        config = load_config()
        
        server = config['sql']['server']
        username = config['sql']['username'] 
        password = config['sql']['password']
        
        print(f"Testing connection to: {server}")
        print(f"Username: {username}")
        print()
        
        # Test 1: Connect to master database (should always exist)
        print("Test 1: Connecting to 'master' database...")
        try:
            master_conn_string = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={server};"
                f"DATABASE=master;"
                f"UID={username};"
                f"PWD={password};"
                "Encrypt=yes;"
                "TrustServerCertificate=no;"
                "Connection Timeout=30;"
            )
            
            conn = pyodbc.connect(master_conn_string)
            cursor = conn.cursor()
            
            # Test a simple query
            cursor.execute("SELECT @@VERSION as version")
            result = cursor.fetchone()
            
            print("✅ Authentication successful!")
            print(f"SQL Server Version: {result.version[:100]}...")
            
            cursor.close()
            conn.close()
            
            # Test 2: List available databases
            print("\\nTest 2: Listing available databases...")
            conn = pyodbc.connect(master_conn_string)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sys.databases WHERE database_id > 4 ORDER BY name")  # Skip system DBs
            databases = cursor.fetchall()
            
            print("Available databases:")
            for db in databases:
                print(f"  - {db.name}")
            
            cursor.close()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def main():
    """Main function."""
    success = test_basic_auth()
    
    if success:
        print("\\n" + "="*50)
        print("✅ AUTHENTICATION SUCCESSFUL!")
        print("The issue is likely database access permissions.")
        print("Check if 'shifthandoveradmin' has access to the specific databases.")
    else:
        print("\\n" + "="*50)
        print("❌ AUTHENTICATION FAILED!")
        print("Please verify:")
        print("1. Server name: shift-handover-db.database.windows.net")
        print("2. Username: shifthandoveradmin")
        print("3. Password in .env file")
        print("4. Network connectivity to Azure SQL")


if __name__ == "__main__":
    main()