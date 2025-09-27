-- =====================================================
-- ORDER AGGREGATION DATABASE SETUP SCRIPT (FIXED)
-- =====================================================
-- Connect to: tms-otm-order-aggregation-db
-- =====================================================
-- Creates tables and test data for Order Aggregation database
-- Run this script while connected to tms-otm-order-aggregation-db
-- Compatible with all Azure SQL Database versions
-- =====================================================

PRINT '=====================================================';
PRINT 'ORDER AGGREGATION DATABASE SETUP';
PRINT '=====================================================';

-- Check current database
PRINT 'Setting up database: ' + DB_NAME();

-- Drop tables if they exist (for clean setup) - reverse order due to FK constraints
IF OBJECT_ID('ORDER_LINES_HEADER_ARCHIVE', 'U') IS NOT NULL DROP TABLE ORDER_LINES_HEADER_ARCHIVE;
IF OBJECT_ID('order_lines_archive', 'U') IS NOT NULL DROP TABLE order_lines_archive;
IF OBJECT_ID('unclumped_order_lines_archive', 'U') IS NOT NULL DROP TABLE unclumped_order_lines_archive;
IF OBJECT_ID('ORDER_LINES', 'U') IS NOT NULL DROP TABLE ORDER_LINES;
IF OBJECT_ID('UNCLUMPED_ORDER_LINES', 'U') IS NOT NULL DROP TABLE UNCLUMPED_ORDER_LINES;

-- =====================================================
-- TABLE CREATION
-- =====================================================

-- Main processing tables (should be empty after successful processing)
CREATE TABLE UNCLUMPED_ORDER_LINES (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    line_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    product_code VARCHAR(50) NOT NULL,
    product_name VARCHAR(100),
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,
    record_create_tms DATETIME2 DEFAULT GETDATE()
);

CREATE TABLE ORDER_LINES (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    line_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    product_code VARCHAR(50) NOT NULL,
    product_name VARCHAR(100), -- Added missing column
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,
    aggregated_quantity INT,
    record_create_tms DATETIME2 DEFAULT GETDATE()
);

-- Archive tables (contain processed data)
CREATE TABLE unclumped_order_lines_archive (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    line_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    product_code VARCHAR(50) NOT NULL,
    product_name VARCHAR(100),
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,
    record_create_tms DATETIME2 DEFAULT GETDATE(),
    archived_date DATETIME2 DEFAULT GETDATE()
);

CREATE TABLE order_lines_archive (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    line_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    product_code VARCHAR(50) NOT NULL,
    product_name VARCHAR(100), -- Added missing column
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,
    aggregated_quantity INT,
    record_create_tms DATETIME2 DEFAULT GETDATE(),
    archived_date DATETIME2 DEFAULT GETDATE()
);

CREATE TABLE ORDER_LINES_HEADER_ARCHIVE (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    CUSTOMER_ID VARCHAR(50),
    ORDER_DATE DATE NOT NULL,
    TOTAL_LINES INT NOT NULL,
    ORDER_VALUE DECIMAL(15,2) NOT NULL,
    PROCESSING_STATUS VARCHAR(20) DEFAULT 'COMPLETED',
    record_create_tms DATETIME2 DEFAULT GETDATE(),
    archived_date DATETIME2 DEFAULT GETDATE()
);

PRINT 'Tables created successfully';

-- =====================================================
-- TEST DATA GENERATION (7 DAYS)
-- =====================================================

PRINT 'Generating test data for 7 days...';

-- Generate data for past 7 days
DECLARE @StartDate DATE = CAST(DATEADD(DAY, -6, GETDATE()) AS DATE);
DECLARE @CurrentDate DATE = @StartDate;
DECLARE @DayCounter INT = 0;

WHILE @DayCounter < 7
BEGIN
    DECLARE @DateStr VARCHAR(10) = CONVERT(VARCHAR(10), @CurrentDate, 112); -- YYYYMMDD format
    PRINT 'Generating data for: ' + CAST(@CurrentDate AS VARCHAR(10));
    
    -- Generate processed orders (simulate completed Task 3 processing)
    -- We'll create archive data to show successful processing
    
    -- Generate 150 orders per day with varying line counts
    DECLARE @OrderCounter INT = 1;
    DECLARE @TotalLinesForDay INT = 0;
    
    WHILE @OrderCounter <= 150
    BEGIN
        DECLARE @OrderCounterStr VARCHAR(3) = RIGHT('000' + CAST(@OrderCounter AS VARCHAR(3)), 3);
        DECLARE @OrderID VARCHAR(50) = 'AGG' + @DateStr + '_' + @OrderCounterStr;
        DECLARE @CustomerCounterStr VARCHAR(3) = RIGHT('000' + CAST((@OrderCounter % 25) + 1 AS VARCHAR(3)), 3);
        DECLARE @CustomerID VARCHAR(50) = 'CUST_' + @CustomerCounterStr;
        DECLARE @ProcessTime DATETIME2 = DATEADD(MINUTE, @OrderCounter * 5, DATEADD(HOUR, 10, @CurrentDate));
        
        -- Generate 3-8 order lines per order
        DECLARE @LineCount INT = (@OrderCounter % 6) + 3; -- 3-8 lines
        DECLARE @LineCounter INT = 1;
        DECLARE @OrderTotal DECIMAL(15,2) = 0;
        
        WHILE @LineCounter <= @LineCount
        BEGIN
            DECLARE @LineCounterStr VARCHAR(2) = RIGHT('00' + CAST(@LineCounter AS VARCHAR(2)), 2);
            DECLARE @LineID VARCHAR(50) = @OrderID + '_L' + @LineCounterStr;
            DECLARE @ProductCodeNum VARCHAR(3) = RIGHT('000' + CAST(((@OrderCounter + @LineCounter) % 100) + 1 AS VARCHAR(3)), 3);
            DECLARE @ProductCode VARCHAR(50) = 'PROD_' + @ProductCodeNum;
            DECLARE @Quantity INT = (@LineCounter % 5) + 1;
            DECLARE @UnitPrice DECIMAL(10,2) = ((@OrderCounter + @LineCounter) % 50 + 10) * 2.75;
            DECLARE @LineTotal DECIMAL(12,2) = @Quantity * @UnitPrice;
            DECLARE @AggregatedQty INT = @Quantity + (@LineCounter % 3); -- Simulate aggregation
            
            SET @OrderTotal = @OrderTotal + @LineTotal;
            
            -- Insert into unclumped archive (original data)
            INSERT INTO unclumped_order_lines_archive (
                line_id,
                order_id,
                product_code,
                product_name,
                quantity,
                unit_price,
                line_total,
                record_create_tms,
                archived_date
            ) VALUES (
                @LineID,
                @OrderID,
                @ProductCode,
                'Product Name for ' + @ProductCode,
                @Quantity,
                @UnitPrice,
                @LineTotal,
                @ProcessTime,
                DATEADD(MINUTE, 30, @ProcessTime)
            );
            
            -- Insert into order lines archive (aggregated data)
            INSERT INTO order_lines_archive (
                line_id,
                order_id,
                product_code,
                product_name, -- Added missing column
                quantity,
                unit_price,
                line_total,
                aggregated_quantity,
                record_create_tms,
                archived_date
            ) VALUES (
                @LineID,
                @OrderID,
                @ProductCode,
                'Product Name for ' + @ProductCode, -- Added missing value
                @Quantity,
                @UnitPrice,
                @LineTotal,
                @AggregatedQty,
                @ProcessTime,
                DATEADD(MINUTE, 45, @ProcessTime)
            );
            
            SET @LineCounter = @LineCounter + 1;
        END
        
        SET @TotalLinesForDay = @TotalLinesForDay + @LineCount;
        
        -- Insert order header archive
        INSERT INTO ORDER_LINES_HEADER_ARCHIVE (
            ORDER_ID,
            CUSTOMER_ID,
            ORDER_DATE,
            TOTAL_LINES,
            ORDER_VALUE,
            PROCESSING_STATUS,
            record_create_tms,
            archived_date
        ) VALUES (
            @OrderID,
            @CustomerID,
            @CurrentDate,
            @LineCount,
            @OrderTotal,
            'COMPLETED',
            @ProcessTime,
            DATEADD(MINUTE, 60, @ProcessTime)
        );
        
        SET @OrderCounter = @OrderCounter + 1;
    END
    
    PRINT 'Generated ' + CAST(@TotalLinesForDay AS VARCHAR(10)) + ' order lines for ' + CAST(@CurrentDate AS VARCHAR(10));
    
    SET @CurrentDate = DATEADD(DAY, 1, @CurrentDate);
    SET @DayCounter = @DayCounter + 1;
END

-- Simulate some unprocessed data for testing (small amount)
-- This represents data that would be in main tables before processing
DECLARE @TestOrderID VARCHAR(50) = 'TEST_UNPROCESSED_001';
DECLARE @TestTime DATETIME2 = DATEADD(HOUR, -2, GETDATE());

-- Add a few records to main tables (these should be processed by Task 3)
INSERT INTO UNCLUMPED_ORDER_LINES (
    line_id, order_id, product_code, product_name, quantity, unit_price, line_total, record_create_tms
) VALUES 
    (@TestOrderID + '_L01', @TestOrderID, 'TEST_PROD_001', 'Test Product 1', 5, 25.00, 125.00, @TestTime),
    (@TestOrderID + '_L02', @TestOrderID, 'TEST_PROD_002', 'Test Product 2', 3, 50.00, 150.00, @TestTime),
    (@TestOrderID + '_L03', @TestOrderID, 'TEST_PROD_003', 'Test Product 3', 2, 75.00, 150.00, @TestTime);

INSERT INTO ORDER_LINES (
    line_id, order_id, product_code, product_name, quantity, unit_price, line_total, aggregated_quantity, record_create_tms
) VALUES 
    (@TestOrderID + '_L01', @TestOrderID, 'TEST_PROD_001', 'Test Product 1', 5, 25.00, 125.00, 8, @TestTime),
    (@TestOrderID + '_L02', @TestOrderID, 'TEST_PROD_002', 'Test Product 2', 3, 50.00, 150.00, 5, @TestTime);

-- =====================================================
-- VERIFICATION
-- =====================================================

PRINT 'Data generation complete. Verification:';

DECLARE @TotalUnclumpedArchive INT, @TotalOrderArchive INT, @TotalHeaderArchive INT;
DECLARE @UnprocessedUnclumped INT, @UnprocessedOrders INT;

SELECT @TotalUnclumpedArchive = COUNT(*) FROM unclumped_order_lines_archive;
SELECT @TotalOrderArchive = COUNT(*) FROM order_lines_archive;
SELECT @TotalHeaderArchive = COUNT(*) FROM ORDER_LINES_HEADER_ARCHIVE;
SELECT @UnprocessedUnclumped = COUNT(*) FROM UNCLUMPED_ORDER_LINES;
SELECT @UnprocessedOrders = COUNT(*) FROM ORDER_LINES;

PRINT 'Archive Data:';
PRINT '  Unclumped Lines Archive: ' + CAST(@TotalUnclumpedArchive AS VARCHAR(10)) + ' (Expected: ~4200)';
PRINT '  Order Lines Archive: ' + CAST(@TotalOrderArchive AS VARCHAR(10)) + ' (Expected: ~4200)';
PRINT '  Header Archive: ' + CAST(@TotalHeaderArchive AS VARCHAR(10)) + ' (Expected: 1050)';

PRINT 'Unprocessed Data (for testing):';
PRINT '  Unclumped Order Lines: ' + CAST(@UnprocessedUnclumped AS VARCHAR(10)) + ' (Expected: 3)';
PRINT '  Order Lines: ' + CAST(@UnprocessedOrders AS VARCHAR(10)) + ' (Expected: 2)';

-- Verify today's data for Task 3 validation
DECLARE @Today DATE = CAST(GETDATE() AS DATE);
DECLARE @TodayUnclumpedArchive INT, @TodayOrderArchive INT, @TodayHeaders INT, @TodayHeaderLines INT;

SELECT @TodayUnclumpedArchive = COUNT(*) 
FROM unclumped_order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = @Today;

SELECT @TodayOrderArchive = COUNT(*) 
FROM order_lines_archive 
WHERE CONVERT(DATE, record_create_tms) = @Today;

SELECT @TodayHeaders = COUNT(*) 
FROM ORDER_LINES_HEADER_ARCHIVE 
WHERE CONVERT(DATE, ORDER_DATE) = @Today;

SELECT @TodayHeaderLines = ISNULL(SUM(TOTAL_LINES), 0)
FROM ORDER_LINES_HEADER_ARCHIVE 
WHERE CONVERT(DATE, ORDER_DATE) = @Today;

PRINT 'Today''s Archive Data:';
PRINT '  Unclumped Archive: ' + CAST(@TodayUnclumpedArchive AS VARCHAR(10));
PRINT '  Order Lines Archive: ' + CAST(@TodayOrderArchive AS VARCHAR(10));
PRINT '  Headers: ' + CAST(@TodayHeaders AS VARCHAR(10)) + ' (Expected: 150)';
PRINT '  Header Total Lines: ' + CAST(@TodayHeaderLines AS VARCHAR(10));
PRINT '  Archive Match: ' + CASE WHEN @TodayUnclumpedArchive = @TodayHeaderLines THEN 'YES' ELSE 'NO' END;

PRINT '';
PRINT 'Order Aggregation Database setup complete!';
PRINT 'Ready for Task 3 automation testing.';
PRINT '';
PRINT 'NOTE: Main processing tables have test data that should be';
PRINT '      processed and moved to archive by Task 3 automation.';