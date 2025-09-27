# Task 2: Inbound Data Processing SQL Queries
# ==========================================
# Database queries for data collection and validation

# Data Collection Queries
# ----------------------

# MyTR Dealer Return count
MYTR_DEALER_RETURN_COUNT_QUERY = """
select count(*) from dealer_return where plan_date = '2025-09-17' and deleted_flag <> 'Y'  
"""

# MyTR Manual Orders count
MYTR_MANUAL_ORDERS_COUNT_QUERY = """
select count(*) from manual_order where CONVERT(DATE,plan_datetime) like  '2025-09-17%' and bulk_plan = 'Y'
"""

# Transportation Total Orders count
TRANSPORTATION_TOTAL_ORDERS_QUERY = """
select Count(*) from order_header  where record_create_date like '2025-09-17%' and bulk_order_indicator = 'Y' and order_source = 'MYTR'
"""

# RPA Count for sent orders
RPA_SENT_ORDERS_COUNT_QUERY = """
select Count(*) from order_header  where record_create_date like '2025-09-17%' and bulk_order_indicator = 'Y' and order_source = 'RPA'
"""

# Validation Queries
# ------------------

# RPA Status Validation - check for non-sent/non-processing records
RPA_STATUS_VALIDATION_QUERY = """
SELECT DISTINCT RH.* FROM RPA_HEADER RH INNER JOIN RPA_DETAIL DT ON DT.RPA_HEADER_ID = RH.ID INNER JOIN LEADTIME_DEFAULT DEF ON DEF.ROUTE_REGION = DT.VENDOR_REGION AND DEF.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) AND DEF.DAY_OF_WEEK = DATENAME(WEEKDAY, COALESCE(NULL, GETDATE())) AND DEF.E_PICKUP_OFFSET IS NOT NULL AND DEF.E_PICKUP_OFFSET <> 0 LEFT OUTER JOIN LEADTIME_OVERRIDE OVR ON OVR.PLAN_DATE = COALESCE(NULL, GETDATE()) AND OVR.ROUTE_REGION = DT.VENDOR_REGION AND OVR.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) LEFT OUTER JOIN RPA_INBOUND_TIME_WINDOW TW ON TW.VENDOR_NUMBER = DT.VENDOR_NUMBER AND TW.POSTAL_CODE = RH.SUPPLIER_POSTAL_CODE WHERE LOWER(RH.STATUS) != 'sent' AND RH.RUSH_INDICATOR <> '1' AND COALESCE(RH.REVISED_SHIP_DATE, RH.DELIVERY_DUE_DATE) BETWEEN COALESCE(CAST(DATEADD(DAY, OVR.E_PICKUP_OFFSET, OVR.PLAN_DATE) AS DATE), CAST(DATEADD(DAY, DEF.E_PICKUP_OFFSET, COALESCE(NULL, GETDATE())) AS DATE)) AND COALESCE(CAST(DATEADD(DAY, OVR.L_PICKUP_OFFSET, OVR.PLAN_DATE) AS DATE), CAST(DATEADD(DAY, DEF.L_PICKUP_OFFSET, COALESCE(NULL, GETDATE())) AS DATE)) AND ((EXISTS (SELECT 1 FROM RPA_PARAMETER WHERE PARAM_ID = 'OTM_NON_DOMESTIC_VENDOR_FILTER' AND VALUE = 'T') AND SUBSTRING(DT.VENDOR_REGION, 3, 2) BETWEEN 17 AND 46) OR EXISTS (SELECT 1 FROM RPA_PARAMETER WHERE PARAM_ID = 'OTM_NON_DOMESTIC_VENDOR_FILTER' AND VALUE = 'F')) AND (ISNULL(RH.OVERRIDE_FREIGHT_TERM, RH.TERMS) <> 'PP' OR (ISNULL(RH.OVERRIDE_FREIGHT_TERM, RH.TERMS) = 'PP' AND EXISTS (SELECT 1 FROM RPA_PARAMETER WHERE PARAM_ID = 'OTM_PREPAID_VENDOR_FILTER' AND VALUE <> 'T'))) AND NOT EXISTS (SELECT 1 FROM JDA_DC_REGION ODR WHERE ODR.DC = ISNULL(RH.REDIRECT_DC, RH.DEST_DUNS_NUMBER) AND ODR.ROUTE_REGION LIKE '%' + DEF.ROUTE_REGION + '%')
"""

# Batch Control Validation - check for non-processed inbound records
BATCH_CONTROL_VALIDATION_QUERY = """
select status from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like  '2025-09-17%' and direction = 'INBOUND' and status!='Processed'  order by record_create_tms desc
"""

# Bulk Plan Status Validation - check for non-planned inbound records
BULK_PLAN_STATUS_VALIDATION_QUERY = """
select status from order_bulk_plan_status where record_create_tms like '2025-09-17%' and direction = 'INBOUND' and status!='planned' order by record_update_tms desc
"""

# Data Collection for Timestamps
# ------------------------------

# MyTR Orders timestamp
MYTR_ORDERS_TIMESTAMP_QUERY = """
select max(RECORD_CREATE_TMS) from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like '2025-09-17%' and release_type like '%MYTR%'"""

# Transportation Order Service timestamp
TRANSPORTATION_ORDER_SERVICE_TIMESTAMP_QUERY = """
select max(record_create_tms) as "TOS Completion" from ORDER_BATCH_CONTROL where RECORD_CREATE_TMS like  '2025-09-17%' and direction = 'INBOUND'"""

# Inbound OTM Bulk Plan timestamp
INBOUND_BULK_PLAN_TIMESTAMP_QUERY = """
select max(record_update_tms) as "BulkPlan Completion" from order_bulk_plan_status where record_create_tms like '2025-09-17%' and direction = 'INBOUND'
"""