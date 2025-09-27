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
select count(*) from (select distinct source_order_id,level from unclumped_order_lines_archive where record_create_tms > '2025-09-17') as count
"""

# Task 3 Timestamps Collection Queries
# ------------------------------------

# Order Selector timestamp query
TASK3_ORDER_SELECTOR_TIMESTAMP_QUERY = """
select min(record_create_tms) as "Order selecter completion" from unclumped_order_lines_archive uol where record_create_tms like '2025-09-17%'
"""

# Aggregation Service timestamp query  
TASK3_AGGREGATION_TIMESTAMP_QUERY = """
select max(record_create_tms) as "Aggregation Service completion" from order_lines_archive ol where ol. record_create_tms like '2025-09-17%'
"""

# Outbound Transportation timestamp query
TASK3_OUTBOUND_TOS_TIMESTAMP_QUERY = """
select max(RECORD_CREATE_TMS) from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like '2025-09-17%' and DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp query
TASK3_OUTBOUND_OTM_TIMESTAMP_QUERY = """
select max(record_update_tms) as "BulkPlan Completion" from order_bulk_plan_status where record_create_tms like '2025-09-17%' and direction = 'OUTBOUND'
"""

# Step 2: Aggregation Service Validation
# --------------------------------------

# Check UNCLUMPED_ORDER_LINES table (should be 0)
UNCLUMPED_ORDER_LINES_COUNT_QUERY = """
select count(*) from  unclumped_order_lines
"""

# Check ORDER_LINES table (should be 0)
ORDER_LINES_COUNT_QUERY = """
select count(*) from order_lines
"""

# Step 3: Archive Count Matching Validation
# -----------------------------------------

# Get order_lines_archive count (distinct order IDs)
ORDER_LINES_ARCHIVE_COUNT_QUERY = """
select count(distinct order_id) from order_lines_archive where record_create_tms like '2025-09-17%'
"""

# Get ORDER_LINES_HEADER_ARCHIVE count
ORDER_LINES_HEADER_ARCHIVE_COUNT_QUERY = """
select count(*) from order_header where record_create_date like '2025-09-17%' and direction = 'OUTBOUND' and not order_source = 'MYTR'
"""

# Step 4: Outbound Batch Control Validation
# -----------------------------------------

# Check for non-processed outbound batch records
OUTBOUND_BATCH_CONTROL_VALIDATION_QUERY = """
select status from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like  '2025-09-17%' and direction = 'OUTBOUND' and status!='Processed' order by record_create_tms desc
"""

# Step 5: Bulk Plan Status Validation
# -----------------------------------

# Check for non-notified outbound bulk plan records
OUTBOUND_BULK_PLAN_STATUS_VALIDATION_QUERY = """
select status from order_bulk_plan_status where record_create_tms like '2025-09-17%' and status!='NOTIFIED' order by record_update_tms desc
"""

# Data Collection for Timestamps
# ------------------------------

# MyTR Orders timestamp (reused from Task 2)
MYTR_ORDERS_TIMESTAMP_QUERY = """
select max(RECORD_CREATE_TMS) from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like '2025-09-17%' and release_type like '%MYTR%'"""


# Transportation Order Service timestamp (reused from Task 2)
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
select max(record_create_tms) as "TOS Completion" from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like  '2025-09-17%' and direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp (reused from Task 2)
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
select max(record_update_tms) as "BulkPlan Completion" from order_bulk_plan_status where record_create_tms like '2025-09-17%' and direction = 'INBOUND'
"""

# Order Selector Service timestamp
ORDER_SELECTOR_SERVICE_TIMESTAMP_QUERY = """
select min(record_create_tms) as "Order selector completion" from unclumped_order_lines_archive uol where record_create_tms like '2025-09-17%'
"""

# Aggregation Service timestamp
AGGREGATION_SERVICE_TIMESTAMP_QUERY = """
select max(record_create_tms) as "Aggregation Service completion" from order_lines_archive ol where ol. record_create_tms like '2025-09-17%'
"""

# Transportation Order Service Outbound timestamp
TRANSPORTATION_ORDER_SERVICE_OUTBOUND_TIMESTAMP_QUERY = """
select max(RECORD_CREATE_TMS) from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like '2025-09-17%' and DIRECTION = 'OUTBOUND'
"""

# Outbound OTM Bulk Plan timestamp
OUTBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
select max(record_update_tms) as "BulkPlan Completion" from order_bulk_plan_status where record_create_tms like '2025-09-17%' and direction = 'OUTBOUND'
"""