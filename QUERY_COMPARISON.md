# Query Comparison: Static vs Dynamic

## Your Original Static Queries (task2_prod_db_queries.py)

### MyTR Dealer Return Count
```sql
-- STATIC (Original)
select count(*) from dealer_return where plan_date = '2025-09-17' and deleted_flag <> 'Y'

-- DYNAMIC (New)
SELECT COUNT(*) 
FROM dealer_return 
WHERE CONVERT(DATE, plan_date) = '{business_date}' 
  AND deleted_flag <> 'Y'
```

### MyTR Manual Orders Count
```sql
-- STATIC (Original) 
select count(*) from manual_order where CONVERT(DATE,plan_datetime) like  '2025-09-17%' and bulk_plan = 'Y'

-- DYNAMIC (New)
SELECT COUNT(*) 
FROM manual_order 
WHERE CONVERT(DATE, plan_datetime) = '{business_date}' 
  AND bulk_plan = 'Y'
```

### RPA Status Validation (Complex Query)
```sql
-- STATIC (Original) - Uses NULL/GETDATE()
... DATENAME(WEEKDAY, COALESCE(NULL, GETDATE())) ...
... CAST(DATEADD(DAY, DEF.E_PICKUP_OFFSET, COALESCE(NULL, GETDATE())) AS DATE) ...

-- DYNAMIC (New) - Uses business_date parameter
... DATENAME(WEEKDAY, '{business_date}') ...  
... CAST(DATEADD(DAY, DEF.E_PICKUP_OFFSET, '{business_date}') AS DATE) ...
```

## Usage Comparison

### Before (Static)
```python
# Had to manually update date in query files
query = """
select count(*) from dealer_return 
where plan_date = '2025-09-17' and deleted_flag <> 'Y'
"""
result = db_manager.execute_query(db_name, query, business_date)
```

### After (Dynamic)  
```python
# Date automatically inserted from business_date parameter
query = query_manager.get_formatted_query(
    'task2_dynamic', 
    'MYTR_DEALER_RETURN_COUNT_QUERY',
    business_date  # '2025-09-27' 
)
result = db_manager.execute_query(db_name, query, business_date)
```

## Key Improvements

1. **No Manual Date Updates**: Business date injected automatically
2. **Azure SQL Optimized**: Proper CONVERT syntax and performance
3. **Consistent Formatting**: All queries follow same pattern
4. **Performance Options**: Standard and optimized versions available
5. **Centralized**: All queries in dedicated configuration file