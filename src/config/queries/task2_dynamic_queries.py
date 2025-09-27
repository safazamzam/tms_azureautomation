# Task 2: Dynamic Production SQL Queries for Azure MS SQL Database
# ================================================================
# Dynamic database queries for data collection and validation with business date parameter
# Compatible with Azure MS SQL Server database

# Data Collection Queries
# -----------------------

# MyTR Dealer Return count - Dynamic business date
MYTR_DEALER_RETURN_COUNT_QUERY = """
SELECT COUNT(*) 
FROM dealer_return 
WHERE CONVERT(DATE, plan_date) = '{business_date}' 
  AND deleted_flag <> 'Y'
"""

# MyTR Manual Orders count - Dynamic business date  
MYTR_MANUAL_ORDERS_COUNT_QUERY = """
SELECT COUNT(*) 
FROM manual_order 
WHERE CONVERT(DATE, plan_datetime) = '{business_date}' 
  AND bulk_plan = 'Y'
"""

# Transportation Total Orders count - Dynamic business date
TRANSPORTATION_TOTAL_ORDERS_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE CONVERT(DATE, record_create_date) = '{business_date}' 
  AND bulk_order_indicator = 'Y' 
  AND order_source = 'MYTR'
"""

# RPA Count for sent orders - Dynamic business date
RPA_SENT_ORDERS_COUNT_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE CONVERT(DATE, record_create_date) = '{business_date}' 
  AND bulk_order_indicator = 'Y' 
  AND order_source = 'RPA'
"""

# Validation Queries
# ------------------

# RPA Status Validation - check for non-sent/non-processing records with dynamic date
RPA_STATUS_VALIDATION_QUERY = """
SELECT DISTINCT RH.* 
FROM RPA_HEADER RH 
INNER JOIN RPA_DETAIL DT ON DT.RPA_HEADER_ID = RH.ID 
INNER JOIN LEADTIME_DEFAULT DEF ON DEF.ROUTE_REGION = DT.VENDOR_REGION 
    AND DEF.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) 
    AND DEF.DAY_OF_WEEK = DATENAME(WEEKDAY, '{business_date}') 
    AND DEF.E_PICKUP_OFFSET IS NOT NULL 
    AND DEF.E_PICKUP_OFFSET <> 0 
LEFT OUTER JOIN LEADTIME_OVERRIDE OVR ON OVR.PLAN_DATE = '{business_date}' 
    AND OVR.ROUTE_REGION = DT.VENDOR_REGION 
    AND OVR.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) 
LEFT OUTER JOIN RPA_INBOUND_TIME_WINDOW TW ON TW.VENDOR_NUMBER = DT.VENDOR_NUMBER 
    AND TW.POSTAL_CODE = RH.SUPPLIER_POSTAL_CODE 
WHERE LOWER(RH.STATUS) != 'sent' 
    AND RH.RUSH_INDICATOR <> '1' 
    AND COALESCE(RH.REVISED_SHIP_DATE, RH.DELIVERY_DUE_DATE) BETWEEN 
        COALESCE(
            CAST(DATEADD(DAY, OVR.E_PICKUP_OFFSET, OVR.PLAN_DATE) AS DATE), 
            CAST(DATEADD(DAY, DEF.E_PICKUP_OFFSET, '{business_date}') AS DATE)
        ) 
        AND 
        COALESCE(
            CAST(DATEADD(DAY, OVR.L_PICKUP_OFFSET, OVR.PLAN_DATE) AS DATE), 
            CAST(DATEADD(DAY, DEF.L_PICKUP_OFFSET, '{business_date}') AS DATE)
        ) 
    AND (
        (EXISTS (
            SELECT 1 FROM RPA_PARAMETER 
            WHERE PARAM_ID = 'OTM_NON_DOMESTIC_VENDOR_FILTER' AND VALUE = 'T'
        ) AND SUBSTRING(DT.VENDOR_REGION, 3, 2) BETWEEN 17 AND 46) 
        OR EXISTS (
            SELECT 1 FROM RPA_PARAMETER 
            WHERE PARAM_ID = 'OTM_NON_DOMESTIC_VENDOR_FILTER' AND VALUE = 'F'
        )
    ) 
    AND (
        ISNULL(RH.OVERRIDE_FREIGHT_TERM, RH.TERMS) <> 'PP' 
        OR (ISNULL(RH.OVERRIDE_FREIGHT_TERM, RH.TERMS) = 'PP' 
            AND EXISTS (
                SELECT 1 FROM RPA_PARAMETER 
                WHERE PARAM_ID = 'OTM_PREPAID_VENDOR_FILTER' AND VALUE <> 'T'
            )
        )
    ) 
    AND NOT EXISTS (
        SELECT 1 FROM JDA_DC_REGION ODR 
        WHERE ODR.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) 
            AND ODR.ROUTE_REGION LIKE '%' + DEF.ROUTE_REGION + '%'
    )
"""

# Batch Control Validation - check for non-processed inbound records with dynamic date
BATCH_CONTROL_VALIDATION_QUERY = """
SELECT status 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
    AND direction = 'INBOUND' 
    AND status != 'Processed'  
ORDER BY record_create_tms DESC
"""

# Bulk Plan Status Validation - check for non-planned inbound records with dynamic date
BULK_PLAN_STATUS_VALIDATION_QUERY = """
SELECT status 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
    AND direction = 'INBOUND' 
    AND status != 'planned' 
ORDER BY record_update_tms DESC
"""

# Data Collection for Timestamps
# ------------------------------

# MyTR Orders timestamp - Dynamic business date with proper Azure SQL formatting
MYTR_ORDERS_TIMESTAMP_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "MyTR Orders Completion"
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
    AND release_type LIKE '%MYTR%'
"""

# Transportation Order Service timestamp - Dynamic business date
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}' 
    AND direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp - Dynamic business date
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
    AND direction = 'INBOUND'
"""

# Additional Azure SQL Server Optimized Queries
# ==============================================

# Alternative timestamp queries with improved performance for Azure SQL
# Using proper date handling and indexing-friendly WHERE clauses

# MyTR Orders timestamp with date range for better performance
MYTR_ORDERS_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(RECORD_CREATE_TMS) AS "MyTR Orders Completion"
FROM ORDER_BATCH_CONTROL 
WHERE RECORD_CREATE_TMS >= '{business_date} 00:00:00.000'
    AND RECORD_CREATE_TMS < DATEADD(DAY, 1, '{business_date}')
    AND release_type LIKE '%MYTR%'
"""

# Transportation Order Service timestamp with date range optimization  
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(record_create_tms) AS "TOS Completion" 
FROM ORDER_BATCH_CONTROL 
WHERE RECORD_CREATE_TMS >= '{business_date} 00:00:00.000'
    AND RECORD_CREATE_TMS < DATEADD(DAY, 1, '{business_date}')
    AND direction = 'INBOUND'
"""

# Inbound OTM Bulk Plan timestamp with date range optimization
INBOUND_BULK_PLAN_TIMESTAMP_OPTIMIZED_QUERY = """
SELECT MAX(record_update_tms) AS "BulkPlan Completion" 
FROM order_bulk_plan_status 
WHERE record_create_tms >= '{business_date} 00:00:00.000'
    AND record_create_tms < DATEADD(DAY, 1, '{business_date}')
    AND direction = 'INBOUND'
"""

# Count queries with date range optimization for better Azure SQL performance
MYTR_DEALER_RETURN_COUNT_OPTIMIZED_QUERY = """
SELECT COUNT(*) 
FROM dealer_return 
WHERE plan_date >= '{business_date} 00:00:00.000'
    AND plan_date < DATEADD(DAY, 1, '{business_date}')
    AND deleted_flag <> 'Y'
"""

MYTR_MANUAL_ORDERS_COUNT_OPTIMIZED_QUERY = """
SELECT COUNT(*) 
FROM manual_order 
WHERE plan_datetime >= '{business_date} 00:00:00.000'
    AND plan_datetime < DATEADD(DAY, 1, '{business_date}')
    AND bulk_plan = 'Y'
"""

TRANSPORTATION_TOTAL_ORDERS_OPTIMIZED_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE record_create_date >= '{business_date} 00:00:00.000'
    AND record_create_date < DATEADD(DAY, 1, '{business_date}')
    AND bulk_order_indicator = 'Y' 
    AND order_source = 'MYTR'
"""

RPA_SENT_ORDERS_COUNT_OPTIMIZED_QUERY = """
SELECT COUNT(*) 
FROM order_header 
WHERE record_create_date >= '{business_date} 00:00:00.000'
    AND record_create_date < DATEADD(DAY, 1, '{business_date}')
    AND bulk_order_indicator = 'Y' 
    AND order_source = 'RPA'
"""