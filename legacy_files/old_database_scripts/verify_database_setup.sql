-- =====================================================
-- AUTOMATION DATABASE VERIFICATION SCRIPT
-- =====================================================
-- Use this script to verify your database setup
-- and test the queries used by your automation scripts
-- =====================================================

USE master;
GO

PRINT '=====================================================';
PRINT 'AUTOMATION DATABASE VERIFICATION';
PRINT '=====================================================';
PRINT '';

-- Check if databases exist
PRINT 'Checking database existence...';
SELECT 
    name as DATABASE_NAME,
    create_date as CREATED_DATE,
    CASE 
        WHEN name IN ('tms-otm-mytr-db', 'tms-otm-trasportation-order-db', 'tms-otm-rpa-db', 'tms-otm-order-aggregation-db') 
        THEN 'REQUIRED' 
        ELSE 'OTHER' 
    END as STATUS
FROM sys.databases 
WHERE name LIKE 'tms-otm%'
ORDER BY name;

PRINT '';
PRINT '=====================================================';
PRINT 'TESTING AUTOMATION SCRIPT QUERIES';
PRINT '=====================================================';

DECLARE @TestDate DATE = CAST(GETDATE() AS DATE);
PRINT 'Using test date: ' + CAST(@TestDate AS VARCHAR(10));
PRINT '';

-- =====================================================
-- TASK 2 QUERIES TESTING
-- =====================================================

PRINT '--- TASK 2 QUERIES ---';
PRINT '';

-- MyTR Dealer Returns Count (Task 2 validation)
USE [tms-otm-mytr-db];
PRINT '1. MyTR Dealer Returns Count:';
DECLARE @DealerReturnCount INT;
SELECT @DealerReturnCount = COUNT(*)
FROM DEALER_RETURN 
WHERE CONVERT(DATE, RETURN_DATE) = @TestDate;
PRINT '   Count: ' + CAST(@DealerReturnCount AS VARCHAR(10));

-- MyTR Manual Orders Count (Task 2 validation)
PRINT '2. MyTR Manual Orders Count:';
DECLARE @ManualOrderCount INT;
SELECT @ManualOrderCount = COUNT(*) 
FROM ORDER_HEADER 
WHERE CONVERT(DATE, ORDER_DATE) = @TestDate 
AND ORDER_TYPE = 'MANUAL';
PRINT '   Count: ' + CAST(@ManualOrderCount AS VARCHAR(10));

-- Transportation Total Count (Task 2 validation)
USE [tms-otm-trasportation-order-db];
PRINT '3. Transportation Total Count:';
DECLARE @TransportationCount INT;
SELECT @TransportationCount = SUM(ORDER_COUNT) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = @TestDate 
AND DIRECTION = 'INBOUND'
AND RELEASE_TYPE LIKE '%MYTR%';
PRINT '   Count: ' + CAST(@TransportationCount AS VARCHAR(10));

-- RPA Orders Count (Task 2 validation)  
USE [tms-otm-rpa-db];
PRINT '4. RPA Orders Count:';
DECLARE @RPACount INT;
SELECT @RPACount = COUNT(*)
FROM RPA_ORDER_STATUS ros
WHERE CONVERT(DATE, ros.PROCESS_DATE) = @TestDate
AND ros.STATUS = 'sent';
PRINT '   Count: ' + CAST(@RPACount AS VARCHAR(10));

-- MyTR Orders Timestamp (Task 2 payload)
USE [tms-otm-trasportation-order-db];
PRINT '5. MyTR Orders Timestamp:';
DECLARE @MyTRTimestamp DATETIME2;
SELECT @MyTRTimestamp = MAX(RECORD_CREATE_TMS) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND release_type LIKE '%MYTR%';
PRINT '   Timestamp: ' + ISNULL(CAST(@MyTRTimestamp AS VARCHAR(30)), 'NULL');

-- Transportation Order Service Timestamp (Task 2 payload)
PRINT '6. Transportation Order Service Timestamp:';
DECLARE @TOSTimestamp DATETIME2;
SELECT @TOSTimestamp = MAX(record_create_tms)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND direction = 'INBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@TOSTimestamp AS VARCHAR(30)), 'NULL');

-- Inbound OTM Bulk Plan Timestamp (Task 2 payload)
PRINT '7. Inbound OTM Bulk Plan Timestamp:';
DECLARE @InboundBulkTimestamp DATETIME2;
SELECT @InboundBulkTimestamp = MAX(record_update_tms)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'INBOUND';
PRINT '   Timestamp: ' + ISNULL(CAST(@InboundBulkTimestamp AS VARCHAR(30)), 'NULL');

PRINT '';
PRINT '--- TASK 3 QUERIES ---';
PRINT '';

-- Order Selector Count (Task 3 validation)
USE [tms-otm-order-aggregation-db];
PRINT '8. Order Selector Count (should be > 0):';
DECLARE @OrderSelectorCount INT;
SELECT @OrderSelectorCount = COUNT(*)
FROM unclumped_order_lines_archive uol 
WHERE CONVERT(DATE, record_create_tms) = @TestDate;
PRINT '   Count: ' + CAST(@OrderSelectorCount AS VARCHAR(10));

-- Main Tables Count (Task 3 validation - should be 0 for success)
PRINT '9. Main Processing Tables (should be 0 for successful processing):';
DECLARE @UnclumpedMainCount INT, @OrderLinesMainCount INT;
SELECT @UnclumpedMainCount = COUNT(*) FROM UNCLUMPED_ORDER_LINES;
SELECT @OrderLinesMainCount = COUNT(*) FROM ORDER_LINES;  
PRINT '   Unclumped Order Lines: ' + CAST(@UnclumpedMainCount AS VARCHAR(10));
PRINT '   Order Lines: ' + CAST(@OrderLinesMainCount AS VARCHAR(10));

-- Archive Count Matching (Task 3 validation)
PRINT '10. Archive Count Matching:';
DECLARE @ArchiveCount INT, @HeaderCount INT;
SELECT @ArchiveCount = COUNT(*) 
FROM order_lines_archive ol 
WHERE CONVERT(DATE, ol.record_create_tms) = @TestDate;
SELECT @HeaderCount = SUM(TOTAL_LINES) 
FROM ORDER_LINES_HEADER_ARCHIVE olh 
WHERE CONVERT(DATE, olh.ORDER_DATE) = @TestDate;
PRINT '    Archive Count: ' + CAST(@ArchiveCount AS VARCHAR(10));
PRINT '    Header Count: ' + CAST(@HeaderCount AS VARCHAR(10));
PRINT '    Match: ' + CASE WHEN @ArchiveCount = @HeaderCount THEN 'YES' ELSE 'NO' END;

-- Outbound Batch Control (Task 3 validation)
USE [tms-otm-trasportation-order-db];
PRINT '11. Outbound Batch Control Status:';
DECLARE @OutboundProcessedCount INT;
SELECT @OutboundProcessedCount = COUNT(*)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND DIRECTION = 'OUTBOUND' 
AND STATUS = 'Processed';
PRINT '    Processed Count: ' + CAST(@OutboundProcessedCount AS VARCHAR(10));

-- Outbound Bulk Plan Status (Task 3 validation)  
PRINT '12. Outbound Bulk Plan Status:';
DECLARE @OutboundNotifiedCount INT;
SELECT @OutboundNotifiedCount = COUNT(*)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'OUTBOUND' 
AND status = 'NOTIFIED';
PRINT '    Notified Count: ' + CAST(@OutboundNotifiedCount AS VARCHAR(10));

-- Task 3 Timestamps
USE [tms-otm-order-aggregation-db];
PRINT '13. Task 3 Timestamps:';

-- Order Selector Timestamp
DECLARE @OrderSelectorTimestamp DATETIME2;
SELECT @OrderSelectorTimestamp = MIN(record_create_tms)
FROM unclumped_order_lines_archive uol 
WHERE CONVERT(DATE, record_create_tms) = @TestDate;
PRINT '    Order Selector: ' + ISNULL(CAST(@OrderSelectorTimestamp AS VARCHAR(30)), 'NULL');

-- Aggregation Timestamp  
DECLARE @AggregationTimestamp DATETIME2;
SELECT @AggregationTimestamp = MAX(record_create_tms)
FROM order_lines_archive ol 
WHERE CONVERT(DATE, ol.record_create_tms) = @TestDate;
PRINT '    Aggregation: ' + ISNULL(CAST(@AggregationTimestamp AS VARCHAR(30)), 'NULL');

-- Outbound TOS Timestamp
USE [tms-otm-trasportation-order-db];
DECLARE @OutboundTOSTimestamp DATETIME2;
SELECT @OutboundTOSTimestamp = MAX(RECORD_CREATE_TMS)
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @TestDate 
AND DIRECTION = 'OUTBOUND';
PRINT '    Outbound TOS: ' + ISNULL(CAST(@OutboundTOSTimestamp AS VARCHAR(30)), 'NULL');

-- Outbound OTM Timestamp
DECLARE @OutboundOTMTimestamp DATETIME2;
SELECT @OutboundOTMTimestamp = MAX(record_update_tms)
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = @TestDate 
AND direction = 'OUTBOUND';
PRINT '    Outbound OTM: ' + ISNULL(CAST(@OutboundOTMTimestamp AS VARCHAR(30)), 'NULL');

PRINT '';
PRINT '=====================================================';
PRINT 'VALIDATION SUMMARY';
PRINT '=====================================================';

-- Validation Summary
PRINT 'Expected Daily Counts:';
PRINT '  - Dealer Returns: 85';
PRINT '  - Manual Orders: 17'; 
PRINT '  - Transportation Total: 102 (85 + 17)';
PRINT '  - RPA Orders: 452';
PRINT '';

PRINT 'Task 2 Validation Results:';
PRINT '  - Dealer Returns: ' + CAST(@DealerReturnCount AS VARCHAR(10)) + ' (Expected: 85)';
PRINT '  - Manual Orders: ' + CAST(@ManualOrderCount AS VARCHAR(10)) + ' (Expected: 17)';
PRINT '  - Transportation Total: ' + CAST(@TransportationCount AS VARCHAR(10)) + ' (Expected: 102)';
PRINT '  - RPA Orders: ' + CAST(@RPACount AS VARCHAR(10)) + ' (Expected: 452)';
PRINT '';

PRINT 'Task 3 Validation Results:';
PRINT '  - Order Selector Records: ' + CAST(@OrderSelectorCount AS VARCHAR(10)) + ' (Expected: > 0)';
PRINT '  - Main Tables Empty: ' + CASE WHEN @UnclumpedMainCount = 0 AND @OrderLinesMainCount = 0 THEN 'YES' ELSE 'NO' END + ' (Expected: YES)';
PRINT '  - Archive Counts Match: ' + CASE WHEN @ArchiveCount = @HeaderCount THEN 'YES' ELSE 'NO' END + ' (Expected: YES)';
PRINT '  - Outbound Processed: ' + CAST(@OutboundProcessedCount AS VARCHAR(10)) + ' (Expected: > 0)';
PRINT '  - Outbound Notified: ' + CAST(@OutboundNotifiedCount AS VARCHAR(10)) + ' (Expected: > 0)';

PRINT '';
PRINT '=====================================================';
PRINT 'READY FOR AUTOMATION TESTING!';
PRINT '=====================================================';
PRINT '';
PRINT 'You can now run:';
PRINT '  python test_sql_logging.py  - Test SQL query logging';
PRINT '  python task2_inbound.py     - Run Task 2 with real data';
PRINT '  python task3_outbound.py    - Run Task 3 with real data';
PRINT '';

GO