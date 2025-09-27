-- =====================================================
-- RPA DATABASE VERIFICATION SCRIPT
-- =====================================================
-- Connect to: tms-otm-rpa-db
-- =====================================================

PRINT '=====================================================';
PRINT 'RPA DATABASE VERIFICATION';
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
        WHEN TABLE_NAME IN ('RPA_ORDER_STATUS', 'RPA_ORDER_DETAILS') 
        THEN 'REQUIRED' 
        ELSE 'OTHER' 
    END as STATUS
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

PRINT '';
PRINT '=====================================================';
PRINT 'TASK 2 RPA QUERIES';
PRINT '=====================================================';

-- RPA Orders Count (Task 2 validation)  
PRINT '1. RPA Orders Count:';
DECLARE @RPACount INT;
SELECT @RPACount = COUNT(*)
FROM RPA_ORDER_STATUS ros
WHERE CONVERT(DATE, ros.PROCESS_DATE) = @TestDate
AND ros.STATUS = 'sent';
PRINT '   Count: ' + CAST(@RPACount AS VARCHAR(10));

-- Show RPA order status breakdown
PRINT '   RPA Status Breakdown:';
SELECT 
    STATUS,
    COUNT(*) as COUNT
FROM RPA_ORDER_STATUS
WHERE CONVERT(DATE, PROCESS_DATE) = @TestDate
GROUP BY STATUS
ORDER BY STATUS;

-- Show sample RPA orders
PRINT '   Sample Sent RPA Orders:';
SELECT TOP 5 
    ros.ORDER_ID,
    ros.PROCESS_DATE,
    ros.STATUS,
    rod.PRODUCT_CODE,
    rod.QUANTITY,
    rod.UNIT_PRICE
FROM RPA_ORDER_STATUS ros
JOIN RPA_ORDER_DETAILS rod ON ros.ORDER_ID = rod.ORDER_ID
WHERE CONVERT(DATE, ros.PROCESS_DATE) = @TestDate
AND ros.STATUS = 'sent'
ORDER BY ros.PROCESS_DATE;

-- RPA processing statistics
PRINT '2. RPA Processing Statistics:';
DECLARE @TotalRPAOrders INT, @PendingRPAOrders INT, @ErrorRPAOrders INT;

SELECT @TotalRPAOrders = COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = @TestDate;

SELECT @PendingRPAOrders = COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = @TestDate 
AND STATUS = 'pending';

SELECT @ErrorRPAOrders = COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = @TestDate 
AND STATUS = 'error';

PRINT '   Total Orders: ' + CAST(@TotalRPAOrders AS VARCHAR(10));
PRINT '   Sent Orders: ' + CAST(@RPACount AS VARCHAR(10));
PRINT '   Pending Orders: ' + CAST(@PendingRPAOrders AS VARCHAR(10));
PRINT '   Error Orders: ' + CAST(@ErrorRPAOrders AS VARCHAR(10));

-- RPA order details summary
PRINT '3. RPA Order Details Summary:';
SELECT 
    COUNT(*) as TOTAL_LINE_ITEMS,
    SUM(QUANTITY) as TOTAL_QUANTITY,
    AVG(UNIT_PRICE) as AVG_UNIT_PRICE,
    SUM(QUANTITY * UNIT_PRICE) as TOTAL_VALUE
FROM RPA_ORDER_DETAILS rod
JOIN RPA_ORDER_STATUS ros ON rod.ORDER_ID = ros.ORDER_ID
WHERE CONVERT(DATE, ros.PROCESS_DATE) = @TestDate
AND ros.STATUS = 'sent';

PRINT '';
PRINT '=====================================================';
PRINT 'VALIDATION SUMMARY';
PRINT '=====================================================';

PRINT 'Expected Daily Counts:';
PRINT '  - RPA Orders (sent status): 452';
PRINT '';

PRINT 'Actual Results:';
PRINT '  - RPA Orders (sent status): ' + CAST(@RPACount AS VARCHAR(10)) + ' (Expected: 452)';
PRINT '  - Total RPA Orders: ' + CAST(@TotalRPAOrders AS VARCHAR(10));
PRINT '  - Pending Orders: ' + CAST(@PendingRPAOrders AS VARCHAR(10));
PRINT '  - Error Orders: ' + CAST(@ErrorRPAOrders AS VARCHAR(10));
PRINT '';

PRINT 'Status: ' + CASE 
    WHEN @RPACount = 452 
    THEN 'PASS - RPA count matches expected value'
    ELSE 'REVIEW - RPA count differs from expected value'
END;

PRINT '';
PRINT 'RPA Database verification complete!';