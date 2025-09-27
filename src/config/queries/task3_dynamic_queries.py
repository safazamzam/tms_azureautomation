# Task 3: Dynamic Production SQL Queries for Azure MS SQL Database
# ================================================================
# Dynamic outbound data processing queries with business date parameter
# Compatible with Azure MS SQL Server database

# New Relic Query - Orderlines Completion Check
# ---------------------------------------------

# Check New Relic logs for orderlines processing completion (NRQL - no date parameter needed)
NEWRELIC_ORDERLINES_COMPLETION_QUERY = """
SELECT `level`, `message` 
FROM Log 
WHERE allColumnSearch('Total Orderlines in File', insensitive: true) 
  AND allColumnSearch('receiveQueueMessage', insensitive: true) 
  AND level='INFO' 
SINCE today
"""

# Step 1: Order Selector Validation
# ---------------------------------

# Check unclumped_order_lines_archive count - Dynamic business date
ORDER_SELECTOR_VALIDATION_QUERY = """
SELECT COUNT(*) 
FROM (
    SELECT DISTINCT source_order_id, level 
    FROM unclumped_order_lines_archive 
    WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
) AS count_query
"""

# Task 3 Timestamps Collection Queries
# ------------------------------------

# Order Selector timestamp query - Dynamic business date
TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY = """
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Aggregation Service timestamp query - Dynamic business date
TASK3_AGGREGATION_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "Aggregation Service completion" 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Outbound Transportation timestamp query - Dynamic business date
TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "Outbound TOS Completion"
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
  AND DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp query - Dynamic business date
TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
  AND direction = 'OUTBOUND'
"""

# Step 2: Aggregation Service Validation
# --------------------------------------

# Check UNCLUMPED_ORDER_LINES table (should be 0) - No date filter needed
UNCLUMPED_ORDER_LINES_COUNT_QUERY = """
SELECT COUNT(*) 
FROM unclumped_order_lines
"""

# Check ORDER_LINES table (should be 0) - No date filter needed
ORDER_LINES_COUNT_QUERY = """
SELECT COUNT(*) 
FROM order_lines
"""

# Step 3: Archive Count Matching Validation
# -----------------------------------------

# Get order_lines_archive count (distinct order IDs) - Dynamic business date
ORDER_LINES_ARCHIVE_COUNT_QUERY = """
SELECT COUNT(DISTINCT order_id) 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Get ORDER_HEADER count for outbound records - Dynamic business date
ORDER_LINES_HEADER_ARCHIVE_COUNT_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE CONVERT(DATE, record_create_date) = '{business_date}' 
  AND direction = 'OUTBOUND' 
  AND order_source <> 'MYTR'
"""

# Step 4: Outbound Batch Control Validation
# -----------------------------------------

# Check for non-processed outbound batch records - Dynamic business date
OUTBOUND_BATCH_CONTROL_VALIDATION_QUERY = """
SELECT status 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
  AND direction = 'OUTBOUND' 
  AND status <> 'Processed'  
ORDER BY record_create_tms DESC
"""

# Step 5: Bulk Plan Status Validation
# -----------------------------------

# Check for non-notified outbound bulk plan records - Dynamic business date
OUTBOUND_BULK_PLAN_STATUS_VALIDATION_QUERY = """
SELECT status 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
  AND status <> 'NOTIFIED' 
ORDER BY record_update_tms DESC
"""

# Step 6: OTM Bulk Plan File Validation
# -------------------------------------

# Additional validation query for OTM bulk plan file existence
OTM_BULK_PLAN_FILE_VALIDATION_QUERY = """
SELECT COUNT(*) 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
  AND direction = 'OUTBOUND'
  AND status = 'NOTIFIED'
"""

# Data Collection for Timestamps (Task 2 Reused)
# -----------------------------------------------

# MyTR Orders timestamp (reused from Task 2) - Dynamic business date
MYTR_ORDERS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "MyTR Orders Completion"
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
  AND release_type LIKE '%MYTR%'
"""

# Transportation Order Service timestamp (reused from Task 2) - Dynamic business date
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
  AND direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp (reused from Task 2) - Dynamic business date
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
  AND direction = 'INBOUND'
"""

# Order Selector Service timestamp - Dynamic business date
ORDER_SELECTOR_SERVICE_TIMESTAMP_QUERY = """
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Aggregation Service timestamp - Dynamic business date
AGGREGATION_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "Aggregation Service completion" 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Transportation Order Service Outbound timestamp - Dynamic business date
TRANSPORTATION_ORDER_SERVICE_OUTBOUND_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "Outbound TOS Completion"
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
  AND DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp - Dynamic business date
OUTBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
  AND direction = 'OUTBOUND'
"""

# Additional Azure SQL Server Optimized Queries
# ==============================================

# Optimized versions using date ranges for better performance

# Order Selector timestamp with date range optimization
TASK3_ORDER_SELECTOR_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
"""

# Aggregation Service timestamp with date range optimization
TASK3_AGGREGATION_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(record_create_tms) AS "Aggregation Service completion" 
FROM order_lines_archive 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
"""

# Outbound Transportation timestamp with date range optimization
TASK3_OUTBOUND_TOS_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "Outbound TOS Completion"
FROM ORDER_BATCH_CONTROL 
WHERE RECORD_CREATE_TMS >= '{business_date} 00:00:00.000'
  AND RECORD_CREATE_TMS < DATEADD(DAY, 1, '{business_date}')
  AND DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp with date range optimization
TASK3_OUTBOUND_OTM_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
  AND direction = 'OUTBOUND'
"""

# Order Lines Archive count with date range optimization
ORDER_LINES_ARCHIVE_COUNT_OPTIMIZED_QUERY = """
SELECT COUNT(DISTINCT order_id) 
FROM order_lines_archive 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
"""

# Order Header Archive count with date range optimization
ORDER_LINES_HEADER_ARCHIVE_COUNT_OPTIMIZED_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE record_create_date >= '{business_date} 00:00:00.000'
  AND record_create_date < DATEADD(DAY, 1, '{business_date}')
  AND direction = 'OUTBOUND' 
  AND order_source <> 'MYTR'
"""

# Validation queries with date range optimization
OUTBOUND_BATCH_CONTROL_VALIDATION_OPTIMIZED_QUERY = """
SELECT status 
FROM ORDER_BATCH_CONTROL 
WHERE RECORD_CREATE_TMS >= '{business_date} 00:00:00.000'
  AND RECORD_CREATE_TMS < DATEADD(DAY, 1, '{business_date}')
  AND direction = 'OUTBOUND' 
  AND status <> 'Processed'  
ORDER BY record_create_tms DESC
"""

OUTBOUND_BULK_PLAN_STATUS_VALIDATION_OPTIMIZED_QUERY = """
SELECT status 
FROM order_bulk_plan_status 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
  AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
  AND status <> 'NOTIFIED' 
ORDER BY record_update_tms DESC
"""