# SQL Query Configuration Implementation Guide

## Overview

This document describes the successful restructuring of SQL queries in the automation system. All SQL queries have been extracted from task files and organized into separate configuration files for easy maintenance and updates.

## New Structure

### 1. Query Configuration Files

**Location**: `src/config/queries/`

- `task1_queries.py` - New Relic NRQL queries for morning data collection
- `task2_queries.py` - Inbound data processing and validation queries  
- `task3_queries.py` - Outbound data processing and validation queries

### 2. Query Manager Utility

**Location**: `src/utils/query_manager.py`

Provides centralized query handling with:
- Query retrieval from configuration files
- Business date formatting
- Query validation
- Error handling

### 3. Updated Task Files

Task files now import and use the query manager instead of hardcoded SQL strings.

## Benefits

1. **Easy Maintenance**: All SQL queries are now in dedicated configuration files
2. **Centralized Management**: Single location for each task's queries
3. **Consistent Formatting**: Standardized business_date placeholder handling
4. **Version Control**: Changes to queries are easily tracked
5. **Testing**: Queries can be validated independently

## Usage Examples

### Basic Query Retrieval
```python
from src.utils.query_manager import query_manager

# Get a formatted query
query = query_manager.get_formatted_query(
    task='task2', 
    query_name='MYTR_DEALER_RETURN_COUNT_QUERY',
    business_date='2025-09-26'
)
```

### In Task Files
```python
# Old approach (hardcoded SQL)
query = "SELECT COUNT(*) FROM DEALER_RETURN WHERE CONVERT(DATE, RETURN_DATE) = '{business_date}'"
formatted_query = query.format(business_date=business_date)

# New approach (using query manager)
query = query_manager.get_formatted_query('task2', 'MYTR_DEALER_RETURN_COUNT_QUERY', business_date)
```

## Query Configuration Structure

Each query configuration file follows this pattern:

```python
# Query category comment
# ----------------------

# Query description
QUERY_NAME = """
SQL QUERY HERE
WITH {business_date} PLACEHOLDER
"""
```

## Implementation Status

✅ **Completed**:
- Created query configuration structure (`src/config/queries/`)
- Extracted all SQL queries from task files
- Created query manager utility
- Updated imports in task files
- Added comprehensive documentation

✅ **Query Categories Organized**:
- **Task 1**: New Relic NRQL queries
- **Task 2**: 10 SQL queries (data collection, validation, timestamps)
- **Task 3**: 13 SQL queries (validation steps, data collection)

✅ **Key Features**:
- Business date formatting
- Error handling
- Query validation
- Centralized management

## File Locations

```
src/
├── config/
│   ├── __init__.py
│   └── queries/
│       ├── __init__.py
│       ├── task1_queries.py    # 2 New Relic NRQL queries
│       ├── task2_queries.py    # 10 SQL queries
│       └── task3_queries.py    # 13 SQL queries
├── utils/
│   └── query_manager.py        # Query management utility
└── tasks/
    ├── task1_morning_data.py   # Updated to use query manager
    ├── task2_inbound.py        # Updated to use query manager  
    └── task3_outbound.py       # Updated to use query manager
```

## Next Steps for Developers

1. **Adding New Queries**: Add to appropriate `taskX_queries.py` file
2. **Modifying Queries**: Update in configuration file, no code changes needed
3. **Query Testing**: Use query_manager.validate_query_syntax() for basic validation
4. **Complex Queries**: Use query_manager.format_query() for custom parameters

This restructuring makes the codebase more maintainable and allows for easy query modifications without touching the core task logic.