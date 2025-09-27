# Task 3: Outbound Data Processing SQL Queries
# =============================================
# Database queries for validation and data collection

# New Relic Query - Orderlines Completion Check
# ---------------------------------------------

# Check New Relic logs for orderlines processing completion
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

# Check unclumped_order_lines_archive count
ORDER_SELECTOR_VALIDATION_QUERY = """
SELECT COUNT(*) 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Task 3 Timestamps Collection Queries
# ------------------------------------

# Order Selector timestamp query
TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY = """
SELECT MIN(record_create_tms) AS "Order selector completion" 
FROM unclumped_order_lines_archive uol 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Aggregation Service timestamp query  
TASK3_AGGREGATION_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "Aggregation Service completion" 
FROM order_lines_archive ol 
WHERE CONVERT(DATE, ol.record_create_tms) = '{business_date}'
"""

# Outbound Transportation timestamp query
TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp query
TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'OUTBOUND'
"""

# Step 2: Aggregation Service Validation
# --------------------------------------

# Check UNCLUMPED_ORDER_LINES table (should be 0)
UNCLUMPED_ORDER_LINES_COUNT_QUERY = """
SELECT COUNT(*) FROM UNCLUMPED_ORDER_LINES
"""

# Check ORDER_LINES table (should be 0)
ORDER_LINES_COUNT_QUERY = """
SELECT COUNT(*) FROM ORDER_LINES
"""

# Step 3: Archive Count Matching Validation
# -----------------------------------------

# Get order_lines_archive count (distinct order IDs)
ORDER_LINES_ARCHIVE_COUNT_QUERY = """
SELECT COUNT(DISTINCT order_id) 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Get ORDER_LINES_HEADER_ARCHIVE count
ORDER_LINES_HEADER_ARCHIVE_COUNT_QUERY = """
SELECT COUNT(*) 
FROM ORDER_LINES_HEADER_ARCHIVE 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Step 4: Outbound Batch Control Validation
# -----------------------------------------

# Check for non-processed outbound batch records
OUTBOUND_BATCH_CONTROL_VALIDATION_QUERY = """
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND DIRECTION = 'OUTBOUND' 
AND STATUS != 'Processed'
"""

# Step 5: Bulk Plan Status Validation
# -----------------------------------

# Check for non-notified outbound bulk plan records
OUTBOUND_BULK_PLAN_STATUS_VALIDATION_QUERY = """
SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'OUTBOUND' 
AND status != 'NOTIFIED'
"""

# Data Collection for Timestamps
# ------------------------------

# MyTR Orders timestamp (reused from Task 2)
MYTR_ORDERS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND release_type LIKE '%MYTR%'
"""

# Transportation Order Service timestamp (reused from Task 2)
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp (reused from Task 2)
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'INBOUND'
"""

# Order Selector Service timestamp
ORDER_SELECTOR_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "Order Selector Completion" 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Aggregation Service timestamp
AGGREGATION_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "Aggregation Completion" 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}'
"""

# Transportation Order Service Outbound timestamp
TRANSPORTATION_ORDER_SERVICE_OUTBOUND_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Outbound Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND direction = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp
OUTBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "Outbound BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'OUTBOUND'
"""