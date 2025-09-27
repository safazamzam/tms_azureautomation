# Task 2 Dynamic Production Queries Guide

## Overview

I've created a new dynamic version of your production SQL queries in `task2_dynamic_queries.py`. These queries replace the static dates with business date parameters and are optimized for Azure MS SQL Server.

## Key Changes Made

### 1. **Static Date Replacement**
**Before (Static):**
```sql
select count(*) from dealer_return where plan_date = '2025-09-17' and deleted_flag <> 'Y'
```

**After (Dynamic):**
```sql
SELECT COUNT(*) 
FROM dealer_return 
WHERE CONVERT(DATE, plan_date) = '{business_date}' 
  AND deleted_flag <> 'Y'
```

### 2. **Azure SQL Server Optimization**
- Used `CONVERT(DATE, column)` for proper date comparison
- Added optimized versions using date ranges instead of CONVERT for better performance
- Proper SQL formatting for readability

### 3. **Query Categories**

#### **A. Standard Dynamic Queries**
- Use `CONVERT(DATE, column) = '{business_date}'`
- Compatible with existing query execution logic
- Direct replacements for your static queries

#### **B. Optimized Azure SQL Queries** 
- Use date ranges: `column >= '{business_date} 00:00:00.000' AND column < DATEADD(DAY, 1, '{business_date}')`
- Better performance for Azure SQL Server (avoids function calls on indexed columns)
- Recommended for production environments

## Available Dynamic Queries

### Data Collection Queries
| Query Name | Purpose | Table |
|------------|---------|--------|
| `MYTR_DEALER_RETURN_COUNT_QUERY` | Count dealer returns | dealer_return |
| `MYTR_MANUAL_ORDERS_COUNT_QUERY` | Count manual orders | manual_order |
| `TRANSPORTATION_TOTAL_ORDERS_QUERY` | Count transportation orders | order_header |
| `RPA_SENT_ORDERS_COUNT_QUERY` | Count RPA sent orders | order_header |

### Validation Queries
| Query Name | Purpose | Table |
|------------|---------|--------|
| `RPA_STATUS_VALIDATION_QUERY` | Check RPA non-sent records | RPA_HEADER + joins |
| `BATCH_CONTROL_VALIDATION_QUERY` | Check non-processed inbound | ORDER_BATCH_CONTROL |
| `BULK_PLAN_STATUS_VALIDATION_QUERY` | Check non-planned inbound | order_bulk_plan_status |

### Timestamp Collection Queries
| Query Name | Purpose | Table |
|------------|---------|--------|
| `MYTR_ORDERS_TIMESTAMP_QUERY` | MyTR completion time | ORDER_BATCH_CONTROL |
| `TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY` | TOS completion time | ORDER_BATCH_CONTROL |
| `INBOUND_BULK_PLAN_TIMESTAMP_QUERY` | Bulk plan completion time | order_bulk_plan_status |

### Optimized Performance Queries
| Query Name | Purpose | Performance Benefit |
|------------|---------|-------------------|
| `*_OPTIMIZED_QUERY` | All queries with `_OPTIMIZED` suffix | Uses date ranges for better indexing |

## How to Use the Dynamic Queries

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
# Use 'task2_dynamic' as the task identifier
query = query_manager.get_formatted_query(
    'task2_dynamic',                    # New task identifier
    'MYTR_DEALER_RETURN_COUNT_QUERY',  # Query name
    business_date                       # Business date in YYYY-MM-DD format
)
```

### 4. **Execute Query**
```python
# Execute with your existing database manager
result = db_manager.execute_query(database_name, query, business_date)
```

## Example Usage in Task 2

### Before (Using Static Queries)
```python
# Old static query from task2_prod_db_queries.py
query = "select count(*) from dealer_return where plan_date = '2025-09-17' and deleted_flag <> 'Y'"
result = db_manager.execute_query(db_mytr, query, business_date)
```

### After (Using Dynamic Queries) 
```python
# New dynamic query from task2_dynamic_queries.py
query = query_manager.get_formatted_query(
    'task2_dynamic', 
    'MYTR_DEALER_RETURN_COUNT_QUERY', 
    business_date
)
result = db_manager.execute_query(db_mytr, query, business_date)
```

## Migration Steps

### Step 1: Update Task 2 Implementation
Replace hardcoded queries in `task2_inbound.py` with dynamic queries:

```python
# Replace static queries like this:
dealer_return_query = query_manager.get_formatted_query(
    'task2_dynamic', 
    'MYTR_DEALER_RETURN_COUNT_QUERY', 
    business_date
)

manual_orders_query = query_manager.get_formatted_query(
    'task2_dynamic',
    'MYTR_MANUAL_ORDERS_COUNT_QUERY', 
    business_date
)

# Continue for all queries...
```

### Step 2: Choose Query Version
- **Standard**: Use regular query names for compatibility
- **Optimized**: Use `*_OPTIMIZED_QUERY` names for better Azure SQL performance

### Step 3: Test Execution
```bash
# Test the updated Task 2 
python src/main.py task2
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

## Query Formatting

All queries now support business date parameter:
- **Input Format**: `YYYY-MM-DD` (e.g., "2025-09-27")
- **Automatic Formatting**: Query manager handles the formatting
- **Azure SQL Compatible**: Uses proper CONVERT and DATEADD functions

## Example Formatted Output

**Input**: `business_date = "2025-09-27"`

**Query Template**:
```sql
SELECT COUNT(*) 
FROM dealer_return 
WHERE CONVERT(DATE, plan_date) = '{business_date}' 
  AND deleted_flag <> 'Y'
```

**Formatted Result**:
```sql
SELECT COUNT(*) 
FROM dealer_return 
WHERE CONVERT(DATE, plan_date) = '2025-09-27' 
  AND deleted_flag <> 'Y'
```

## Benefits

✅ **Dynamic Business Date**: No more manual date updates  
✅ **Azure SQL Optimized**: Proper syntax and performance considerations  
✅ **Centralized Management**: All queries in configuration files  
✅ **Performance Options**: Choose between standard and optimized versions  
✅ **Consistent Formatting**: Automated parameter substitution  
✅ **Easy Migration**: Drop-in replacement for existing static queries  

## Next Steps

1. **Update Task 2**: Replace static queries with dynamic versions
2. **Choose Performance Level**: Standard or optimized queries based on needs  
3. **Test Thoroughly**: Verify results match your existing static queries
4. **Monitor Performance**: Evaluate query execution times in production
5. **Consider Indexing**: Ensure proper indexes on date columns for optimal performance

Your production queries are now ready for dynamic business date handling with Azure MS SQL Server optimization!