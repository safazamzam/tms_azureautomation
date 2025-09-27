-- =====================================================
-- COMPLETE FIX: RPA DATABASE SETUP SCRIPT
-- =====================================================
-- Connect to: tms-otm-rpa-db
-- =====================================================
-- Creates tables and test data for RPA database
-- Run this script while connected to tms-otm-rpa-db
-- FIXED: All date/time calculation issues resolved
-- =====================================================

PRINT '=====================================================';
PRINT 'RPA DATABASE SETUP';
PRINT '=====================================================';

-- Check current database
PRINT 'Setting up database: ' + DB_NAME();

-- Drop tables if they exist (for clean setup)
IF OBJECT_ID('RPA_ORDER_DETAILS', 'U') IS NOT NULL DROP TABLE RPA_ORDER_DETAILS;
IF OBJECT_ID('RPA_ORDER_STATUS', 'U') IS NOT NULL DROP TABLE RPA_ORDER_STATUS;

-- =====================================================
-- TABLE CREATION
-- =====================================================

-- RPA_ORDER_STATUS table (main table)
CREATE TABLE RPA_ORDER_STATUS (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL UNIQUE, -- Added UNIQUE constraint
    STATUS VARCHAR(20) NOT NULL, -- 'sent', 'pending', 'error', 'processing'
    PROCESS_DATE DATETIME2 NOT NULL,
    ERROR_MESSAGE VARCHAR(500),
    RETRY_COUNT INT DEFAULT 0,
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- RPA_ORDER_DETAILS table (order line items)
CREATE TABLE RPA_ORDER_DETAILS (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    LINE_NUMBER INT NOT NULL,
    PRODUCT_CODE VARCHAR(50) NOT NULL,
    PRODUCT_NAME VARCHAR(100),
    QUANTITY INT NOT NULL,
    UNIT_PRICE DECIMAL(10,2) NOT NULL,
    TOTAL_PRICE DECIMAL(12,2) NOT NULL,
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (ORDER_ID) REFERENCES RPA_ORDER_STATUS(ORDER_ID)
);

PRINT 'Tables created successfully';

-- =====================================================
-- TEST DATA GENERATION (7 DAYS)
-- =====================================================

PRINT 'Generating test data for 7 days...';

-- Generate data for past 7 days
DECLARE @DayCounter INT = 0;

WHILE @DayCounter < 7
BEGIN
    -- Calculate dates for this iteration
    DECLARE @ProcessDate DATE = CAST(DATEADD(DAY, -6 + @DayCounter, GETDATE()) AS DATE);
    DECLARE @ProcessDateTime DATETIME2 = CAST(@ProcessDate AS DATETIME2);
    DECLARE @DateStr VARCHAR(10) = CONVERT(VARCHAR(10), @ProcessDate, 112); -- YYYYMMDD format
    
    PRINT 'Generating data for: ' + CAST(@ProcessDate AS VARCHAR(10));
    
    -- Generate 452 RPA orders per day (as per requirement)
    DECLARE @OrderCounter INT = 1;
    WHILE @OrderCounter <= 452
    BEGIN
        DECLARE @OrderCounterStr VARCHAR(3) = RIGHT('000' + CAST(@OrderCounter AS VARCHAR(3)), 3);
        DECLARE @OrderID VARCHAR(50) = 'RPA' + @DateStr + '_' + @OrderCounterStr;
        DECLARE @ProcessTime DATETIME2 = DATEADD(MINUTE, (@OrderCounter % 1440), @ProcessDateTime); -- Spread across 24 hours
        
        -- Determine status (90% sent, 5% pending, 3% processing, 2% error)
        DECLARE @Status VARCHAR(20);
        DECLARE @ErrorMsg VARCHAR(500) = NULL;
        DECLARE @RetryCount INT = 0;
        
        IF @OrderCounter % 50 = 0 -- 2% error
        BEGIN
            SET @Status = 'error';
            SET @ErrorMsg = 'Connection timeout to external system';
            SET @RetryCount = (@OrderCounter % 3) + 1;
        END
        ELSE IF @OrderCounter % 33 = 0 -- 3% processing
        BEGIN
            SET @Status = 'processing';
        END
        ELSE IF @OrderCounter % 20 = 0 -- 5% pending
        BEGIN
            SET @Status = 'pending';
        END
        ELSE -- 90% sent
        BEGIN
            SET @Status = 'sent';
        END
        
        -- Insert RPA order status
        INSERT INTO RPA_ORDER_STATUS (
            ORDER_ID,
            STATUS,
            PROCESS_DATE,
            ERROR_MESSAGE,
            RETRY_COUNT,
            RECORD_CREATE_TMS,
            RECORD_UPDATE_TMS
        ) VALUES (
            @OrderID,
            @Status,
            @ProcessTime,
            @ErrorMsg,
            @RetryCount,
            @ProcessTime,
            CASE WHEN @Status IN ('sent', 'error') THEN DATEADD(MINUTE, 5, @ProcessTime) ELSE @ProcessTime END
        );
        
        -- Generate 2-5 order line items per order
        DECLARE @LineCount INT = (@OrderCounter % 4) + 2; -- 2-5 lines
        DECLARE @LineCounter INT = 1;
        
        WHILE @LineCounter <= @LineCount
        BEGIN
            DECLARE @ProductCodeNum VARCHAR(3) = RIGHT('000' + CAST(((@OrderCounter * @LineCounter) % 200) + 1 AS VARCHAR(3)), 3);
            DECLARE @ProductCode VARCHAR(50) = 'RPA_PROD_' + @ProductCodeNum;
            DECLARE @Quantity INT = (@LineCounter % 10) + 1;
            DECLARE @UnitPrice DECIMAL(10,2) = ((@OrderCounter + @LineCounter) % 100 + 10) * 1.25;
            DECLARE @TotalPrice DECIMAL(12,2) = @Quantity * @UnitPrice;
            
            INSERT INTO RPA_ORDER_DETAILS (
                ORDER_ID,
                LINE_NUMBER,
                PRODUCT_CODE,
                PRODUCT_NAME,
                QUANTITY,
                UNIT_PRICE,
                TOTAL_PRICE,
                RECORD_CREATE_TMS
            ) VALUES (
                @OrderID,
                @LineCounter,
                @ProductCode,
                'Product Name for ' + @ProductCode,
                @Quantity,
                @UnitPrice,
                @TotalPrice,
                @ProcessTime
            );
            
            SET @LineCounter = @LineCounter + 1;
        END
        
        SET @OrderCounter = @OrderCounter + 1;
    END
    
    SET @DayCounter = @DayCounter + 1;
END

-- =====================================================
-- VERIFICATION
-- =====================================================

PRINT 'Data generation complete. Verification:';

DECLARE @TotalOrders INT, @SentOrders INT, @PendingOrders INT, @ProcessingOrders INT, @ErrorOrders INT;
DECLARE @TotalOrderLines INT;

SELECT @TotalOrders = COUNT(*) FROM RPA_ORDER_STATUS;
SELECT @SentOrders = COUNT(*) FROM RPA_ORDER_STATUS WHERE STATUS = 'sent';
SELECT @PendingOrders = COUNT(*) FROM RPA_ORDER_STATUS WHERE STATUS = 'pending';
SELECT @ProcessingOrders = COUNT(*) FROM RPA_ORDER_STATUS WHERE STATUS = 'processing';
SELECT @ErrorOrders = COUNT(*) FROM RPA_ORDER_STATUS WHERE STATUS = 'error';
SELECT @TotalOrderLines = COUNT(*) FROM RPA_ORDER_DETAILS;

PRINT 'Total RPA Orders: ' + CAST(@TotalOrders AS VARCHAR(10)) + ' (Expected: 3164)';
PRINT 'Sent Orders: ' + CAST(@SentOrders AS VARCHAR(10)) + ' (~90% of total)';
PRINT 'Pending Orders: ' + CAST(@PendingOrders AS VARCHAR(10)) + ' (~5% of total)';
PRINT 'Processing Orders: ' + CAST(@ProcessingOrders AS VARCHAR(10)) + ' (~3% of total)';
PRINT 'Error Orders: ' + CAST(@ErrorOrders AS VARCHAR(10)) + ' (~2% of total)';
PRINT 'Total Order Line Items: ' + CAST(@TotalOrderLines AS VARCHAR(10));

-- Show today's data for Task 2 validation
DECLARE @Today DATE = CAST(GETDATE() AS DATE);
DECLARE @TodaySentOrders INT, @TodayTotalOrders INT;

SELECT @TodaySentOrders = COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = @Today 
AND STATUS = 'sent';

SELECT @TodayTotalOrders = COUNT(*) 
FROM RPA_ORDER_STATUS 
WHERE CONVERT(DATE, PROCESS_DATE) = @Today;

PRINT 'Today''s Sent RPA Orders: ' + CAST(@TodaySentOrders AS VARCHAR(10)) + ' (Expected: 452 * 90% ≈ 407)';
PRINT 'Today''s Total RPA Orders: ' + CAST(@TodayTotalOrders AS VARCHAR(10)) + ' (Expected: 452)';

-- Status breakdown for today (only if there are orders today)
IF @TodayTotalOrders > 0
BEGIN
    PRINT 'Today''s Status Breakdown:';
    SELECT 
        STATUS,
        COUNT(*) as COUNT,
        CAST(COUNT(*) * 100.0 / @TodayTotalOrders AS DECIMAL(5,2)) as PERCENTAGE
    FROM RPA_ORDER_STATUS 
    WHERE CONVERT(DATE, PROCESS_DATE) = @Today
    GROUP BY STATUS
    ORDER BY STATUS;
END

PRINT '';
PRINT 'RPA Database setup complete!';
PRINT 'Ready for Task 2 automation testing.';