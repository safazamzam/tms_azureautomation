# Task 2: Inbound Data Processing SQL Queries
# ==========================================
# Database queries for data collection and validation

# Data Collection Queries
# ----------------------

# MyTR Dealer Return count
MYTR_DEALER_RETURN_COUNT_QUERY = """
SELECT COUNT(*) FROM DEALER_RETURN 
WHERE CONVERT(DATE, RETURN_DATE) = '{business_date}'
"""

# MyTR Manual Orders count
MYTR_MANUAL_ORDERS_COUNT_QUERY = """
SELECT COUNT(*) FROM ORDER_HEADER 
WHERE CONVERT(DATE, ORDER_DATE) = '{business_date}' 
AND ORDER_TYPE = 'MANUAL'
"""

# Transportation Total Orders count
TRANSPORTATION_TOTAL_ORDERS_QUERY = """
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND STATUS = 'Processed'
"""

# RPA Count for sent orders
RPA_SENT_ORDERS_COUNT_QUERY = """
SELECT COUNT(*) FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = '{business_date}' 
AND STATUS = 'sent'
"""

# Validation Queries
# ------------------

# RPA Status Validation - check for non-sent/non-processing records
RPA_STATUS_VALIDATION_QUERY = """
SELECT COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = '{business_date}' 
AND STATUS NOT IN ('sent', 'processing')
"""

# Batch Control Validation - check for non-processed inbound records
BATCH_CONTROL_VALIDATION_QUERY = """
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND DIRECTION = 'INBOUND' 
AND STATUS != 'Processed'
"""

# Bulk Plan Status Validation - check for non-planned inbound records
BULK_PLAN_STATUS_VALIDATION_QUERY = """
SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'INBOUND' 
AND status != 'planned'
"""

# Data Collection for Timestamps
# ------------------------------

# MyTR Orders timestamp
MYTR_ORDERS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND release_type LIKE '%MYTR%'
"""

# Transportation Order Service timestamp
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
AND direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'INBOUND'
"""