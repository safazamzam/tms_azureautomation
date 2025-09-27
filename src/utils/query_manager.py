"""
SQL Query Manager
================
Utility for managing and executing SQL queries from configuration files.
Provides centralized query handling with business date formatting.
"""

import logging
from typing import Dict, Any, Optional
from src.config.queries import task1_queries, task2_queries, task3_queries, task2_dynamic_queries, task3_dynamic_queries


class SQLQueryManager:
    """Manages SQL queries and provides formatted query execution."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._query_modules = {
            'task1': task1_queries,
            'task2': task2_queries, 
            'task2_dynamic': task2_dynamic_queries,
            'task3': task3_queries,
            'task3_dynamic': task3_dynamic_queries
        }
    
    def get_query(self, task: str, query_name: str) -> Optional[str]:
        """
        Get a SQL query from the specified task module.
        
        Args:
            task: Task identifier (task1, task2, task3)
            query_name: Name of the query constant
            
        Returns:
            SQL query string or None if not found
        """
        try:
            module = self._query_modules.get(task)
            if not module:
                self.logger.error(f"Task module '{task}' not found")
                return None
                
            query = getattr(module, query_name, None)
            if not query:
                self.logger.error(f"Query '{query_name}' not found in {task}")
                return None
                
            return query
            
        except Exception as e:
            self.logger.error(f"Error getting query {task}.{query_name}: {e}")
            return None
    
    def format_query(self, query: str, business_date: str, **kwargs) -> str:
        """
        Format a SQL query with business date and additional parameters.
        
        Args:
            query: SQL query string with placeholders
            business_date: Business date in YYYY-MM-DD format
            **kwargs: Additional parameters for query formatting
            
        Returns:
            Formatted SQL query string
        """
        try:
            # Create formatting dictionary with business_date and any additional params
            format_params = {'business_date': business_date}
            format_params.update(kwargs)
            
            return query.format(**format_params)
            
        except Exception as e:
            self.logger.error(f"Error formatting query: {e}")
            return query
    
    def get_formatted_query(self, task: str, query_name: str, business_date: str, **kwargs) -> Optional[str]:
        """
        Get and format a SQL query in one call.
        
        Args:
            task: Task identifier (task1, task2, task3)
            query_name: Name of the query constant
            business_date: Business date in YYYY-MM-DD format
            **kwargs: Additional parameters for query formatting
            
        Returns:
            Formatted SQL query string or None if not found
        """
        query = self.get_query(task, query_name)
        if not query:
            return None
            
        return self.format_query(query, business_date, **kwargs)
    
    def list_available_queries(self, task: str) -> Dict[str, str]:
        """
        List all available queries for a given task.
        
        Args:
            task: Task identifier (task1, task2, task3)
            
        Returns:
            Dictionary of query_name -> query_string
        """
        try:
            module = self._query_modules.get(task)
            if not module:
                self.logger.error(f"Task module '{task}' not found")
                return {}
                
            queries = {}
            for attr_name in dir(module):
                if attr_name.isupper() and attr_name.endswith('_QUERY'):
                    query_value = getattr(module, attr_name)
                    if isinstance(query_value, str):
                        queries[attr_name] = query_value
                        
            return queries
            
        except Exception as e:
            self.logger.error(f"Error listing queries for {task}: {e}")
            return {}
    
    def validate_query_syntax(self, query: str) -> bool:
        """
        Basic validation of SQL query syntax.
        
        Args:
            query: SQL query string to validate
            
        Returns:
            True if query appears valid, False otherwise
        """
        try:
            # Basic checks
            if not query or not query.strip():
                return False
                
            query_upper = query.strip().upper()
            
            # Check for basic SQL keywords
            valid_starts = ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'WITH']
            if not any(query_upper.startswith(start) for start in valid_starts):
                return False
                
            # Check for balanced parentheses
            if query.count('(') != query.count(')'):
                return False
                
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating query syntax: {e}")
            return False


# Global query manager instance
query_manager = SQLQueryManager()