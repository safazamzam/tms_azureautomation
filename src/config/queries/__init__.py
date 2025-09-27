"""
SQL Queries Configuration Package
=================================

This package contains all SQL queries organized by task for easy maintenance and updates.

Usage:
    from src.config.queries.task2_queries import MYTR_DEALER_RETURN_COUNT_QUERY
    from src.config.queries.task3_queries import ORDER_SELECTOR_VALIDATION_QUERY

Structure:
    - task1_queries.py: New Relic NRQL queries for morning data collection
    - task2_queries.py: Inbound data processing and validation queries
    - task3_queries.py: Outbound data processing and validation queries

Each query file contains:
    - Data collection queries
    - Validation queries
    - Timestamp queries
    - Properly formatted SQL with business_date placeholders
"""

# Import all query modules for easy access
from . import task1_queries
from . import task2_queries
from . import task3_queries

__all__ = ['task1_queries', 'task2_queries', 'task3_queries']