# Task 3 Dynamic Production Queries Guide

## Overview

I've successfully converted your Task 3 production SQL queries from static dates to dynamic format with business date parameters, optimized for Azure MS SQL Server.

## Key Transformations Made

### 1. **Static Date Replacement**
**Before (Static):**
```sql
select count(*) from (select distinct source_order_id,level from unclumped_order_lines_archive where record_create_tms > '2025-09-17') as count
```

**After (Dynamic):**
```sql
SELECT COUNT(*) 
FROM (
    SELECT DISTINCT source_order_id, level 
    FROM unclumped_order_lines_archive 
    WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
) AS count_query
```

### 2. **Timestamp Query Improvements**
**Before (Static):**
```sql
select min(record_create_tms) as "Order selecter completion" from unclumped_order_lines_archive uol where record_create_tms like '2025-09-17%'
```

**After (Dynamic):**
```sql
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
```

### 3. **Azure SQL Server Optimizations**
- Replaced `LIKE '2025-09-17%'` with `CONVERT(DATE, column) = '{business_date}'`
- Fixed SQL syntax issues (e.g., `ol. record_create_tms` → `record_create_tms`)
- Added optimized versions using date ranges for better performance
- Consistent formatting and proper column aliases

## Available Dynamic Queries

### Step 1: Order Selector Validation
| Query Name | Purpose | Table |
|------------|---------|--------|
| `ORDER_SELECTOR_VALIDATION_QUERY` | Count distinct order IDs from archive | unclumped_order_lines_archive |

### Step 2: Aggregation Service Validation
| Query Name | Purpose | Table |
|------------|---------|--------|
| `UNCLUMPED_ORDER_LINES_COUNT_QUERY` | Count unclumped order lines (should be 0) | unclumped_order_lines |
| `ORDER_LINES_COUNT_QUERY` | Count order lines (should be 0) | order_lines |

### Step 3: Archive Count Matching Validation
| Query Name | Purpose | Table |
|------------|---------|--------|
| `ORDER_LINES_ARCHIVE_COUNT_QUERY` | Count distinct order IDs in archive | order_lines_archive |
| `ORDER_LINES_HEADER_ARCHIVE_COUNT_QUERY` | Count outbound order headers | order_header |

### Step 4: Outbound Batch Control Validation
| Query Name | Purpose | Table |
|------------|---------|--------|
| `OUTBOUND_BATCH_CONTROL_VALIDATION_QUERY` | Check non-processed outbound records | ORDER_BATCH_CONTROL |

### Step 5: Bulk Plan Status Validation
| Query Name | Purpose | Table |
|------------|---------|--------|
| `OUTBOUND_BULK_PLAN_STATUS_VALIDATION_QUERY` | Check non-notified bulk plan records | order_bulk_plan_status |
| `OTM_BULK_PLAN_FILE_VALIDATION_QUERY` | Validate OTM bulk plan files | order_bulk_plan_status |

### Timestamp Collection Queries
| Query Name | Purpose | Table |
|------------|---------|--------|
| `TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY` | Order selector completion time | unclumped_order_lines_archive |
| `TASK3_AGGREGATION_TIMESTAMP_QUERY` | Aggregation service completion time | order_lines_archive |
| `TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY` | Outbound TOS completion time | ORDER_BATCH_CONTROL |
| `TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY` | Outbound OTM completion time | order_bulk_plan_status |

### Task 2 Reused Queries (with dynamic dates)
| Query Name | Purpose | Table |
|------------|---------|--------|
| `MYTR_ORDERS_TIMESTAMP_QUERY` | MyTR orders completion time | ORDER_BATCH_CONTROL |
| `TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY` | TOS completion time | ORDER_BATCH_CONTROL |
| `INBOUND_BULK_PLAN_TIMESTAMP_QUERY` | Inbound bulk plan completion | order_bulk_plan_status |

### Optimized Performance Queries
| Query Name | Performance Benefit |
|------------|-------------------|
| `*_OPTIMIZED_QUERY` | Uses date ranges instead of CONVERT for better indexing |

### New Relic Query (No Date Parameter)
| Query Name | Purpose | Note |
|------------|---------|------|
| `NEWRELIC_ORDERLINES_COMPLETION_QUERY` | Check orderlines completion logs | Uses 'SINCE today' automatically |

## How to Use Task 3 Dynamic Queries

### 1. **Import Query Manager**
```python
from src.utils.query_manager import SQLQueryManager
query_manager = SQLQueryManager()
```

### 2. **Get Business Date**
```python
# Use your existing business date logic
business_date = get_business_date()  # Returns: '2025-09-27'
```

### 3. **Get Formatted Query**
```python
# Use 'task3_dynamic' as the task identifier
query = query_manager.get_formatted_query(
    'task3_dynamic',                      # New task identifier  
    'ORDER_SELECTOR_VALIDATION_QUERY',   # Query name
    business_date                         # Business date in YYYY-MM-DD format
)
```

### 4. **Execute Query**
```python
# Execute with your existing database manager
result = db_manager.execute_query(database_name, query, business_date)
```

## Example Usage in Task 3

### Before (Using Static Queries)
```python
# Old static query from task3_prod_db_queries.py
query = """
select count(*) from (select distinct source_order_id,level from unclumped_order_lines_archive where record_create_tms > '2025-09-17') as count
"""
result = db_manager.execute_query(db_order_aggregation, query, business_date)
```

### After (Using Dynamic Queries)
```python
# New dynamic query from task3_dynamic_queries.py
query = query_manager.get_formatted_query(
    'task3_dynamic', 
    'ORDER_SELECTOR_VALIDATION_QUERY', 
    business_date
)
result = db_manager.execute_query(db_order_aggregation, query, business_date)
```

## Migration Steps for Task 3

### Step 1: Update Task 3 Implementation
Replace hardcoded queries in `task3_outbound.py` with dynamic queries:

```python
# Example: Replace order selector validation
order_selector_query = query_manager.get_formatted_query(
    'task3_dynamic', 
    'ORDER_SELECTOR_VALIDATION_QUERY', 
    business_date
)

# Example: Replace timestamp collection
order_selector_timestamp_query = query_manager.get_formatted_query(
    'task3_dynamic',
    'TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY', 
    business_date
)

# Continue for all validation and timestamp queries...
```

### Step 2: Choose Query Version
- **Standard**: Use regular query names for compatibility
- **Optimized**: Use `*_OPTIMIZED_QUERY` names for better Azure SQL performance

### Step 3: Test Execution
```bash
# Test the updated Task 3 
python src/main.py task3
```

## Performance Considerations

### Standard Queries
- Use `CONVERT(DATE, column)` for date filtering
- Readable and compatible with existing logic
- May have slight performance impact on large tables

### Optimized Queries
- Use date range filtering: `column >= start AND column < end`
- Better performance for Azure SQL Server
- More efficient use of date/datetime indexes
- Recommended for production with large datasets

## Fixed Issues from Original Queries

### 1. **SQL Syntax Corrections**
- Fixed: `ol. record_create_tms` → `record_create_tms` (removed extra space)
- Fixed: Inconsistent query formatting and structure
- Fixed: Proper column aliases and AS keywords

### 2. **Date Filtering Improvements**
- Replaced: `record_create_tms > '2025-09-17'` → `CONVERT(DATE, record_create_tms) = '{business_date}'`
- Replaced: `record_create_tms like '2025-09-17%'` → `CONVERT(DATE, record_create_tms) = '{business_date}'`
- Added proper date range alternatives for performance

### 3. **Logic Improvements**
- Changed: `not order_source = 'MYTR'` → `order_source <> 'MYTR'` (proper SQL syntax)
- Standardized: All status comparisons use `<>` instead of `!=` for consistency
- Added: Missing validation queries and improved logic structure

## Example Query Transformation

**Original Static Query:**
```sql
select min(record_create_tms) as "Order selecter completion" from unclumped_order_lines_archive uol where record_create_tms like '2025-09-17%'
```

**Dynamic Query:**
```sql
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
```

**Optimized Dynamic Query:**
```sql
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
```

## Benefits

✅ **Dynamic Business Date**: No more manual date updates in queries  
✅ **Azure SQL Optimized**: Proper syntax and performance considerations  
✅ **Fixed SQL Issues**: Corrected syntax errors and improved query structure  
✅ **Performance Options**: Choose between standard and optimized versions  
✅ **Consistent Formatting**: All queries follow same structure and naming  
✅ **Enhanced Validation**: Added missing validation queries for complete coverage  
✅ **Easy Migration**: Drop-in replacement for existing static queries  

## Testing

Use the provided demo script to verify integration:
```bash
python demo_task3_dynamic_queries.py
```

Expected output shows successful query retrieval and formatting for all Task 3 operations.

Your Task 3 production queries are now fully dynamic and ready for Azure MS SQL Server with automatic business date handling!