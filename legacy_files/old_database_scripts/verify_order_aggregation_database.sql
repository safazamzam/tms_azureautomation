-- =====================================================
-- ORDER AGGREGATION DATABASE VERIFICATION SCRIPT
-- =====================================================
-- Connect to: tms-otm-order-aggregation-db
-- =====================================================

PRINT '=====================================================';
PRINT 'ORDER AGGREGATION DATABASE VERIFICATION';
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
        WHEN TABLE_NAME IN ('UNCLUMPED_ORDER_LINES', 'ORDER_LINES', 'unclumped_order_lines_archive', 'order_lines_archive', 'ORDER_LINES_HEADER_ARCHIVE') 
        THEN 'REQUIRED' 
        ELSE 'OTHER' 
    END as STATUS
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

PRINT '';
PRINT '=====================================================';
PRINT 'TASK 3 ORDER AGGREGATION QUERIES';
PRINT '=====================================================';

-- Order Selector Count (Task 3 validation)
PRINT '1. Order Selector Count (should be > 0):';
DECLARE @OrderSelectorCount INT;
SELECT @OrderSelectorCount = COUNT(*)
FROM unclumped_order_lines_archive uol 
WHERE CONVERT(DATE, record_create_tms) = @TestDate;
PRINT '   Count: ' + CAST(@OrderSelectorCount AS VARCHAR(10));

-- Show sample order selector records
PRINT '   Sample Order Selector Records:';
SELECT TOP 5 
    line_id,
    order_id,
    product_code,
    quantity,
    record_create_tms
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = @TestDate
ORDER BY record_create_tms;

-- Main Tables Count (Task 3 validation - should be 0 for success)
PRINT '2. Main Processing Tables (should be 0 for successful processing):';
DECLARE @UnclumpedMainCount INT, @OrderLinesMainCount INT;
SELECT @UnclumpedMainCount = COUNT(*) FROM UNCLUMPED_ORDER_LINES;
SELECT @OrderLinesMainCount = COUNT(*) FROM ORDER_LINES;  
PRINT '   Unclumped Order Lines: ' + CAST(@UnclumpedMainCount AS VARCHAR(10));
PRINT '   Order Lines: ' + CAST(@OrderLinesMainCount AS VARCHAR(10));

-- Archive Count Matching (Task 3 validation)
PRINT '3. Archive Count Matching:';
DECLARE @ArchiveCount INT, @HeaderCount INT;
SELECT @ArchiveCount = COUNT(*) 
FROM order_lines_archive ol 
WHERE CONVERT(DATE, ol.record_create_tms) = @TestDate;
SELECT @HeaderCount = SUM(TOTAL_LINES) 
FROM ORDER_LINES_HEADER_ARCHIVE olh 
WHERE CONVERT(DATE, olh.ORDER_DATE) = @TestDate;
PRINT '   Archive Count: ' + CAST(@ArchiveCount AS VARCHAR(10));
PRINT '   Header Count: ' + CAST(@HeaderCount AS VARCHAR(10));
PRINT '   Match: ' + CASE WHEN @ArchiveCount = @HeaderCount THEN 'YES' ELSE 'NO' END;

-- Show archive details
PRINT '   Archive Details:';
SELECT 
    COUNT(*) as TOTAL_ARCHIVE_LINES,
    COUNT(DISTINCT order_id) as UNIQUE_ORDERS,
    SUM(quantity) as TOTAL_QUANTITY,
    AVG(unit_price) as AVG_UNIT_PRICE
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = @TestDate;

-- Show header archive details
PRINT '   Header Archive Details:';
SELECT 
    COUNT(*) as TOTAL_HEADERS,
    SUM(TOTAL_LINES) as SUM_OF_TOTAL_LINES,
    AVG(TOTAL_LINES) as AVG_LINES_PER_ORDER,
    SUM(ORDER_VALUE) as TOTAL_ORDER_VALUE
FROM ORDER_LINES_HEADER_ARCHIVE 
WHERE CONVERT(DATE, ORDER_DATE) = @TestDate;

-- Task 3 Timestamps
PRINT '4. Task 3 Timestamps:';

-- Order Selector Timestamp
DECLARE @OrderSelectorTimestamp DATETIME2;
SELECT @OrderSelectorTimestamp = MIN(record_create_tms)
FROM unclumped_order_lines_archive uol 
WHERE CONVERT(DATE, record_create_tms) = @TestDate;
PRINT '   Order Selector: ' + ISNULL(CAST(@OrderSelectorTimestamp AS VARCHAR(30)), 'NULL');

-- Aggregation Timestamp  
DECLARE @AggregationTimestamp DATETIME2;
SELECT @AggregationTimestamp = MAX(record_create_tms)
FROM order_lines_archive ol 
WHERE CONVERT(DATE, ol.record_create_tms) = @TestDate;
PRINT '   Aggregation: ' + ISNULL(CAST(@AggregationTimestamp AS VARCHAR(30)), 'NULL');

-- Processing time analysis
DECLARE @ProcessingTimeMinutes INT;
IF @OrderSelectorTimestamp IS NOT NULL AND @AggregationTimestamp IS NOT NULL
BEGIN
    SELECT @ProcessingTimeMinutes = DATEDIFF(MINUTE, @OrderSelectorTimestamp, @AggregationTimestamp);
    PRINT '   Processing Duration: ' + CAST(@ProcessingTimeMinutes AS VARCHAR(10)) + ' minutes';
END

-- Order processing flow validation
PRINT '5. Order Processing Flow Validation:';

-- Check for any unprocessed records in main tables
IF @UnclumpedMainCount > 0 OR @OrderLinesMainCount > 0
BEGIN
    PRINT '   WARNING: Found unprocessed records in main tables';
    
    -- Show sample unprocessed records if any
    IF @UnclumpedMainCount > 0
    BEGIN
        PRINT '   Sample Unclumped Records:';
        SELECT TOP 3 line_id, order_id, product_code, quantity, record_create_tms 
        FROM UNCLUMPED_ORDER_LINES;
    END
    
    IF @OrderLinesMainCount > 0
    BEGIN
        PRINT '   Sample Order Lines Records:';
        SELECT TOP 3 line_id, order_id, product_code, quantity, record_create_tms 
        FROM ORDER_LINES;
    END
END
ELSE
BEGIN
    PRINT '   SUCCESS: All records processed and archived';
END

PRINT '';
PRINT '=====================================================';
PRINT 'VALIDATION SUMMARY';
PRINT '=====================================================';

PRINT 'Task 3 Expected Values:';
PRINT '  - Order Selector Records: > 0 (records to process)';
PRINT '  - Main Tables Empty: YES (all processed)';
PRINT '  - Archive Counts Match: YES (data integrity)';
PRINT '';

PRINT 'Task 3 Actual Results:';
PRINT '  - Order Selector Records: ' + CAST(@OrderSelectorCount AS VARCHAR(10)) + ' (Expected: > 0)';
PRINT '  - Main Tables Empty: ' + CASE WHEN @UnclumpedMainCount = 0 AND @OrderLinesMainCount = 0 THEN 'YES' ELSE 'NO' END + ' (Expected: YES)';
PRINT '  - Archive Counts Match: ' + CASE WHEN @ArchiveCount = @HeaderCount THEN 'YES' ELSE 'NO' END + ' (Expected: YES)';
PRINT '';

PRINT 'Status: ' + CASE 
    WHEN @OrderSelectorCount > 0 AND @UnclumpedMainCount = 0 AND @OrderLinesMainCount = 0 AND @ArchiveCount = @HeaderCount
    THEN 'PASS - All validations successful'
    ELSE 'REVIEW - Some validations need attention'
END;

PRINT '';
PRINT 'Order Aggregation Database verification complete!';