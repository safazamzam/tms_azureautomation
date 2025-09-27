-- =====================================================
-- TRANSPORTATION DATABASE VERIFICATION SCRIPT
-- =====================================================
-- Connect to: tms-otm-trasportation-order-db
-- =====================================================

PRINT '=====================================================';
PRINT 'TRANSPORTATION DATABASE VERIFICATION';
PRINT '=====================================================';
PRINT '';

DECLARE @TestDate DATE = CAST(GETDATE() AS DATE);
PRINT 'Using test date: ' + CAST(@TestDate AS VARCHAR(10));
PRINT '';

-- Check current database
PRINT 'Current database: ' + DB_NAME();
PRINT '';

-- Check if required tables exist
PRINT 'Checking table existence...';
SELECT 
    TABLE_NAME,
    TABLE_TYPE,
    CASE 
        WHEN TABLE_NAME IN ('ORDER_BATCH_CONTROL', 'order_bulk_plan_status') 
        THEN 'REQUIRED' 
        ELSE 'OTHER' 
    END as STATUS
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

PRINT '';
PRINT '=====================================================';
PRINT 'TASK 2 TRANSPORTATION QUERIES';
PRINT '=====================================================';

-- Transportation Total Count (Task 2 validation)
PRINT '1. Transportation Total Count (Inbound MyTR):';
DECLARE @TransportationCount INT;
SELECT @TransportationCount = SUM(ORDER_COUNT) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = @TestDate 
AND DIRECTION = 'INBOUND'
AND RELEASE_TYPE LIKE '%MYTR%';
PRINT '   Count: ' + CAST(@TransportationCount AS VARCHAR(10));

-- Show inbound batch details
PRINT '   Inbound MyTR Batches:';
SELECT 
    BATCH_ID,
    BATCH_DATE,
    DIRECTION,
    RELEASE_TYPE,
    ORDER_COUNT,
    STATUS
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = @TestDate 
AND DIRECTION = 'INBOUND'
AND RELEASE_TYPE LIKE '%MYTR%'
ORDER BY BATCH_DATE;

-- MyTR Orders Timestamp (Task 2 payload)
PRINT '2. MyTR Orders Timestamp:';
DECLARE @MyTRTimestamp DATETIME2;
SELECT @MyTRTimestamp = MAX(RECORD_CREATE_TMS) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND release_type LIKE '%MYTR%';
PRINT '   Timestamp: ' + ISNULL(CAST(@MyTRTimestamp AS VARCHAR(30)), 'NULL');

-- Transportation Order Service Timestamp (Task 2 payload)
PRINT '3. Transportation Order Service Timestamp:';
DECLARE @TOSTimestamp DATETIME2;
SELECT @TOSTimestamp = MAX(record_create_tms)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND direction = 'INBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@TOSTimestamp AS VARCHAR(30)), 'NULL');

-- Inbound OTM Bulk Plan Timestamp (Task 2 payload)
PRINT '4. Inbound OTM Bulk Plan Timestamp:';
DECLARE @InboundBulkTimestamp DATETIME2;
SELECT @InboundBulkTimestamp = MAX(record_update_tms)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'INBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@InboundBulkTimestamp AS VARCHAR(30)), 'NULL');

-- Show inbound bulk plan status
PRINT '   Inbound Bulk Plan Records:';
SELECT TOP 5
    plan_id,
    direction,
    status,
    record_create_tms,
    record_update_tms
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'INBOUND'
ORDER BY record_create_tms;

PRINT '';
PRINT '=====================================================';
PRINT 'TASK 3 TRANSPORTATION QUERIES';
PRINT '=====================================================';

-- Outbound Batch Control (Task 3 validation)
PRINT '5. Outbound Batch Control Status:';
DECLARE @OutboundProcessedCount INT;
SELECT @OutboundProcessedCount = COUNT(*)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND DIRECTION = 'OUTBOUND' 
AND STATUS = 'Processed';
PRINT '   Processed Count: ' + CAST(@OutboundProcessedCount AS VARCHAR(10));

-- Show outbound batches
PRINT '   Outbound Batches:';
SELECT 
    BATCH_ID,
    BATCH_DATE,
    DIRECTION,
    RELEASE_TYPE,
    ORDER_COUNT,
    STATUS
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = @TestDate 
AND DIRECTION = 'OUTBOUND'
ORDER BY BATCH_DATE;

-- Outbound Bulk Plan Status (Task 3 validation)  
PRINT '6. Outbound Bulk Plan Status:';
DECLARE @OutboundNotifiedCount INT;
SELECT @OutboundNotifiedCount = COUNT(*)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'OUTBOUND' 
AND status = 'NOTIFIED';
PRINT '   Notified Count: ' + CAST(@OutboundNotifiedCount AS VARCHAR(10));

-- Outbound TOS Timestamp
PRINT '7. Outbound TOS Timestamp:';
DECLARE @OutboundTOSTimestamp DATETIME2;
SELECT @OutboundTOSTimestamp = MAX(RECORD_CREATE_TMS)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND DIRECTION = 'OUTBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@OutboundTOSTimestamp AS VARCHAR(30)), 'NULL');

-- Outbound OTM Timestamp
PRINT '8. Outbound OTM Timestamp:';
DECLARE @OutboundOTMTimestamp DATETIME2;
SELECT @OutboundOTMTimestamp = MAX(record_update_tms)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'OUTBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@OutboundOTMTimestamp AS VARCHAR(30)), 'NULL');

PRINT '';
PRINT '=====================================================';
PRINT 'VALIDATION SUMMARY';
PRINT '=====================================================';

PRINT 'Task 2 Expected Values:';
PRINT '  - Transportation Total: 102 (85 dealer returns + 17 manual orders)';
PRINT '';

PRINT 'Task 2 Actual Results:';
PRINT '  - Transportation Total: ' + CAST(@TransportationCount AS VARCHAR(10)) + ' (Expected: 102)';
PRINT '';

PRINT 'Task 3 Expected Values:';
PRINT '  - Outbound Processed: > 0';
PRINT '  - Outbound Notified: > 0';
PRINT '';

PRINT 'Task 3 Actual Results:';
PRINT '  - Outbound Processed: ' + CAST(@OutboundProcessedCount AS VARCHAR(10)) + ' (Expected: > 0)';
PRINT '  - Outbound Notified: ' + CAST(@OutboundNotifiedCount AS VARCHAR(10)) + ' (Expected: > 0)';
PRINT '';

PRINT 'Status: ' + CASE 
    WHEN @TransportationCount = 102 AND @OutboundProcessedCount > 0 AND @OutboundNotifiedCount > 0
    THEN 'PASS - All validations successful'
    ELSE 'REVIEW - Some validations need attention'
END;

PRINT '';
PRINT 'Transportation Database verification complete!';