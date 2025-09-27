-- =====================================================
-- MyTR DATABASE VERIFICATION SCRIPT
-- =====================================================
-- Connect to: tms-otm-mytr-db
-- =====================================================

PRINT '=====================================================';
PRINT 'MyTR DATABASE VERIFICATION';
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
        WHEN TABLE_NAME IN ('DEALER_RETURN', 'ORDER_HEADER') 
        THEN 'REQUIRED' 
        ELSE 'OTHER' 
    END as STATUS
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

PRINT '';
PRINT '=====================================================';
PRINT 'TASK 2 MyTR QUERIES';
PRINT '=====================================================';

-- MyTR Dealer Returns Count (Task 2 validation)
PRINT '1. MyTR Dealer Returns Count:';
DECLARE @DealerReturnCount INT;
SELECT @DealerReturnCount = COUNT(*)
FROM DEALER_RETURN 
WHERE CONVERT(DATE, RETURN_DATE) = @TestDate;
PRINT '   Count: ' + CAST(@DealerReturnCount AS VARCHAR(10));

-- Show sample dealer returns
PRINT '   Sample Records:';
SELECT TOP 5 
    RETURN_ID,
    RETURN_DATE,
    DEALER_ID,
    PRODUCT_ID,
    QUANTITY
FROM DEALER_RETURN 
WHERE CONVERT(DATE, RETURN_DATE) = @TestDate
ORDER BY RETURN_DATE;

-- MyTR Manual Orders Count (Task 2 validation)
PRINT '2. MyTR Manual Orders Count:';
DECLARE @ManualOrderCount INT;
SELECT @ManualOrderCount = COUNT(*) 
FROM ORDER_HEADER 
WHERE CONVERT(DATE, ORDER_DATE) = @TestDate 
AND ORDER_TYPE = 'MANUAL';
PRINT '   Count: ' + CAST(@ManualOrderCount AS VARCHAR(10));

-- Show sample manual orders
PRINT '   Sample Records:';
SELECT TOP 5 
    ORDER_ID,
    ORDER_DATE,
    ORDER_TYPE,
    CUSTOMER_ID,
    TOTAL_AMOUNT
FROM ORDER_HEADER 
WHERE CONVERT(DATE, ORDER_DATE) = @TestDate 
AND ORDER_TYPE = 'MANUAL'
ORDER BY ORDER_DATE;

-- All order types count
PRINT '3. All Order Types Count:';
SELECT 
    ORDER_TYPE,
    COUNT(*) as COUNT
FROM ORDER_HEADER 
WHERE CONVERT(DATE, ORDER_DATE) = @TestDate
GROUP BY ORDER_TYPE
ORDER BY ORDER_TYPE;

PRINT '';
PRINT '=====================================================';
PRINT 'VALIDATION SUMMARY';
PRINT '=====================================================';

PRINT 'Expected Daily Counts:';
PRINT '  - Dealer Returns: 85';
PRINT '  - Manual Orders: 17';
PRINT '';

PRINT 'Actual Results:';
PRINT '  - Dealer Returns: ' + CAST(@DealerReturnCount AS VARCHAR(10)) + ' (Expected: 85)';
PRINT '  - Manual Orders: ' + CAST(@ManualOrderCount AS VARCHAR(10)) + ' (Expected: 17)';
PRINT '';

PRINT 'Status: ' + CASE 
    WHEN @DealerReturnCount = 85 AND @ManualOrderCount = 17 
    THEN 'PASS - All counts match expected values'
    ELSE 'REVIEW - Counts differ from expected values'
END;

PRINT '';
PRINT 'MyTR Database verification complete!';