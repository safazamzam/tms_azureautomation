"""
Database Management Utilities
=============================
Centralized database connection and query management for the automation system.
"""

import logging
import pyodbc
import pytz
from datetime import datetime
from typing import Dict, Any, Optional


class SQLDatabaseManager:
    """Manages SQL database connections and queries across multiple databases."""
    
    def __init__(self, server: str, username: str, password: str):
        """Initialize database manager with connection details."""
        self.server = server
        self.username = username
        self.password = password
        self.timezone = pytz.timezone('Asia/Kolkata')
        self.logger = logging.getLogger(__name__)
    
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
        """
        Execute SQL query and return result.
        
        Args:
            database: Database name
            query: SQL query with {business_date} placeholder
            business_date: Business date in YYYY-MM-DD format
            
        Returns:
            Query result (count, timestamp, or row count)
        """
        try:
            # Replace date placeholder in query
            formatted_query = query.replace('{business_date}', business_date)
            
            # Log the query for debugging (but mask sensitive parts)
            masked_query = formatted_query
            if len(masked_query) > 200:
                masked_query = masked_query[:200] + "..."
            self.logger.debug(f"Executing query on {database}: {masked_query}")
            
            connection_string = self.get_connection_string(database)
            
            with pyodbc.connect(connection_string) as conn:
                cursor = conn.cursor()
                cursor.execute(formatted_query)
                
                # Handle different query types based on SQL structure
                query_upper = formatted_query.strip().upper()
                
                if query_upper.startswith('SELECT COUNT'):
                    result = cursor.fetchone()[0]
                    self.logger.debug(f"Count query result: {result}")
                    return result
                    
                elif query_upper.startswith('SELECT MAX'):
                    result = cursor.fetchone()[0]
                    if result:
                        # Convert UTC to IST if it's a timestamp
                        if isinstance(result, datetime):
                            utc_time = result.replace(tzinfo=pytz.UTC)
                            ist_time = utc_time.astimezone(self.timezone)
                            formatted_time = ist_time.strftime('%I:%M %p')
                            self.logger.debug(f"Timestamp query result (IST): {formatted_time}")
                            return formatted_time
                        else:
                            self.logger.debug(f"Max query result: {result}")
                            return result
                    else:
                        self.logger.warning("Max query returned None")
                        return None
                        
                else:
                    # For validation queries, return count of results
                    results = cursor.fetchall()
                    count = len(results)
                    self.logger.debug(f"Validation query returned {count} rows")
                    return count
                    
        except Exception as e:
            self.logger.error(f"Database query failed for {database}: {e}")
            raise
    
    def test_connection(self, database: str) -> bool:
        """
        Test database connection.
        
        Args:
            database: Database name to test
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            connection_string = self.get_connection_string(database)
            
            with pyodbc.connect(connection_string) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                
                if result and result[0] == 1:
                    self.logger.info(f"✅ Database connection test passed: {database}")
                    return True
                else:
                    self.logger.error(f"❌ Database connection test failed: {database}")
                    return False
                    
        except Exception as e:
            self.logger.error(f"❌ Database connection failed for {database}: {e}")
            return False
    
    def test_all_connections(self, databases: Dict[str, str]) -> bool:
        """
        Test all database connections.
        
        Args:
            databases: Dictionary of database aliases to names
            
        Returns:
            True if all connections successful, False otherwise
        """
        self.logger.info("🔍 Testing all database connections...")
        
        all_success = True
        for alias, db_name in databases.items():
            success = self.test_connection(db_name)
            if not success:
                all_success = False
                
        if all_success:
            self.logger.info("✅ All database connections successful")
        else:
            self.logger.error("❌ Some database connections failed")
            
        return all_success