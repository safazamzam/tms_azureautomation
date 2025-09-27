-- =====================================================
-- COMPLETE FIX: MyTR DATABASE SETUP SCRIPT
-- =====================================================
-- Connect to: tms-otm-mytr-db
-- =====================================================
-- Creates tables and test data for MyTR database
-- Run this script while connected to tms-otm-mytr-db
-- FIXED: All date/time calculation issues resolved
-- =====================================================

PRINT '=====================================================';
PRINT 'MyTR DATABASE SETUP';
PRINT '=====================================================';

-- Check current database
PRINT 'Setting up database: ' + DB_NAME();

-- Drop tables if they exist (for clean setup)
IF OBJECT_ID('DEALER_RETURN', 'U') IS NOT NULL DROP TABLE DEALER_RETURN;
IF OBJECT_ID('ORDER_HEADER', 'U') IS NOT NULL DROP TABLE ORDER_HEADER;

-- =====================================================
-- TABLE CREATION
-- =====================================================

-- DEALER_RETURN table
CREATE TABLE DEALER_RETURN (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    RETURN_ID VARCHAR(50) NOT NULL,
    DEALER_ID VARCHAR(50) NOT NULL,
    PRODUCT_ID VARCHAR(50) NOT NULL,
    QUANTITY INT NOT NULL,
    RETURN_DATE DATETIME2 NOT NULL,
    RETURN_AMOUNT DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'PROCESSED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- ORDER_HEADER table  
CREATE TABLE ORDER_HEADER (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    ORDER_TYPE VARCHAR(20) NOT NULL,
    CUSTOMER_ID VARCHAR(50),
    ORDER_DATE DATETIME2 NOT NULL,
    TOTAL_AMOUNT DECIMAL(12,2),
    STATUS VARCHAR(20) DEFAULT 'CREATED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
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
    -- Calculate the date for this iteration
    DECLARE @ProcessDate DATE = CAST(DATEADD(DAY, -6 + @DayCounter, GETDATE()) AS DATE);
    DECLARE @ProcessDateTime DATETIME2 = CAST(@ProcessDate AS DATETIME2);
    DECLARE @DateStr VARCHAR(10) = CONVERT(VARCHAR(10), @ProcessDate, 112); -- YYYYMMDD format
    
    PRINT 'Generating data for: ' + CAST(@ProcessDate AS VARCHAR(10));
    
    -- Generate 85 dealer returns per day
    DECLARE @ReturnCounter INT = 1;
    WHILE @ReturnCounter <= 85
    BEGIN
        DECLARE @ReturnCounterStr VARCHAR(3) = RIGHT('000' + CAST(@ReturnCounter AS VARCHAR(3)), 3);
        DECLARE @ReturnTime DATETIME2 = DATEADD(MINUTE, @ReturnCounter * 15, @ProcessDateTime); -- Spread throughout day
        
        INSERT INTO DEALER_RETURN (
            RETURN_ID,
            DEALER_ID, 
            PRODUCT_ID,
            QUANTITY,
            RETURN_DATE,
            RETURN_AMOUNT,
            STATUS
        ) VALUES (
            'RET' + @DateStr + '_' + @ReturnCounterStr,
            'DEALER_' + RIGHT('000' + CAST((@ReturnCounter % 20) + 1 AS VARCHAR(3)), 3),
            'PROD_' + RIGHT('000' + CAST((@ReturnCounter % 50) + 1 AS VARCHAR(3)), 3),
            (@ReturnCounter % 10) + 1,
            @ReturnTime,
            ((@ReturnCounter % 100) + 10) * 25.50,
            'PROCESSED'
        );
        SET @ReturnCounter = @ReturnCounter + 1;
    END
    
    -- Generate 17 manual orders per day
    DECLARE @OrderCounter INT = 1;
    WHILE @OrderCounter <= 17
    BEGIN
        DECLARE @OrderCounterStr VARCHAR(3) = RIGHT('000' + CAST(@OrderCounter AS VARCHAR(3)), 3);
        DECLARE @OrderTime DATETIME2 = DATEADD(MINUTE, @OrderCounter * 30 + 100, @ProcessDateTime); -- Different times from returns
        
        INSERT INTO ORDER_HEADER (
            ORDER_ID,
            ORDER_TYPE,
            CUSTOMER_ID,
            ORDER_DATE,
            TOTAL_AMOUNT,
            STATUS
        ) VALUES (
            'MAN' + @DateStr + '_' + @OrderCounterStr,
            'MANUAL',
            'CUST_' + RIGHT('000' + CAST((@OrderCounter % 10) + 1 AS VARCHAR(3)), 3),
            @OrderTime,
            ((@OrderCounter % 1000) + 100) * 12.75,
            'CREATED'
        );
        SET @OrderCounter = @OrderCounter + 1;
    END
    
    -- Generate 25 automatic orders per day (for variety)
    SET @OrderCounter = 1;
    WHILE @OrderCounter <= 25
    BEGIN
        DECLARE @AutoOrderCounterStr VARCHAR(3) = RIGHT('000' + CAST(@OrderCounter AS VARCHAR(3)), 3);
        DECLARE @AutoOrderTime DATETIME2 = DATEADD(MINUTE, @OrderCounter * 20 + 200, @ProcessDateTime);
        
        INSERT INTO ORDER_HEADER (
            ORDER_ID,
            ORDER_TYPE,
            CUSTOMER_ID,
            ORDER_DATE,
            TOTAL_AMOUNT,
            STATUS
        ) VALUES (
            'AUTO' + @DateStr + '_' + @AutoOrderCounterStr,
            'AUTOMATIC',
            'CUST_' + RIGHT('000' + CAST((@OrderCounter % 15) + 1 AS VARCHAR(3)), 3),
            @AutoOrderTime,
            ((@OrderCounter % 500) + 50) * 18.25,
            'PROCESSED'
        );
        SET @OrderCounter = @OrderCounter + 1;
    END
    
    SET @DayCounter = @DayCounter + 1;
END

-- =====================================================
-- VERIFICATION
-- =====================================================

PRINT 'Data generation complete. Verification:';

DECLARE @TotalReturns INT, @TotalManualOrders INT, @TotalAutoOrders INT;
SELECT @TotalReturns = COUNT(*) FROM DEALER_RETURN;
SELECT @TotalManualOrders = COUNT(*) FROM ORDER_HEADER WHERE ORDER_TYPE = 'MANUAL';
SELECT @TotalAutoOrders = COUNT(*) FROM ORDER_HEADER WHERE ORDER_TYPE = 'AUTOMATIC';

PRINT 'Total Dealer Returns: ' + CAST(@TotalReturns AS VARCHAR(10)) + ' (Expected: 595)';
PRINT 'Total Manual Orders: ' + CAST(@TotalManualOrders AS VARCHAR(10)) + ' (Expected: 119)';
PRINT 'Total Automatic Orders: ' + CAST(@TotalAutoOrders AS VARCHAR(10)) + ' (Expected: 175)';

-- Show today's data
DECLARE @Today DATE = CAST(GETDATE() AS DATE);
DECLARE @TodayReturns INT, @TodayManual INT;
SELECT @TodayReturns = COUNT(*) FROM DEALER_RETURN WHERE CONVERT(DATE, RETURN_DATE) = @Today;
SELECT @TodayManual = COUNT(*) FROM ORDER_HEADER WHERE CONVERT(DATE, ORDER_DATE) = @Today AND ORDER_TYPE = 'MANUAL';

PRINT 'Today''s Dealer Returns: ' + CAST(@TodayReturns AS VARCHAR(10)) + ' (Expected: 85)';
PRINT 'Today''s Manual Orders: ' + CAST(@TodayManual AS VARCHAR(10)) + ' (Expected: 17)';

PRINT '';
PRINT 'MyTR Database setup complete!';
PRINT 'Ready for Task 2 automation testing.';