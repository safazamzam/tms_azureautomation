-- =====================================================
-- TRANSPORTATION DATABASE SETUP SCRIPT (FIXED)
-- =====================================================
-- Connect to: tms-otm-trasportation-order-db
-- =====================================================
-- Creates tables and test data for Transportation database
-- Run this script while connected to tms-otm-trasportation-order-db
-- Compatible with all Azure SQL Database versions
-- =====================================================

PRINT '=====================================================';
PRINT 'TRANSPORTATION DATABASE SETUP';
PRINT '=====================================================';

-- Check current database
PRINT 'Setting up database: ' + DB_NAME();

-- Drop tables if they exist (for clean setup)
IF OBJECT_ID('ORDER_BATCH_CONTROL', 'U') IS NOT NULL DROP TABLE ORDER_BATCH_CONTROL;
IF OBJECT_ID('order_bulk_plan_status', 'U') IS NOT NULL DROP TABLE order_bulk_plan_status;

-- =====================================================
-- TABLE CREATION
-- =====================================================

-- ORDER_BATCH_CONTROL table
CREATE TABLE ORDER_BATCH_CONTROL (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    BATCH_ID VARCHAR(50) NOT NULL,
    ORDER_COUNT INT NOT NULL,
    DIRECTION VARCHAR(20) NOT NULL, -- 'INBOUND' or 'OUTBOUND'
    RELEASE_TYPE VARCHAR(50),
    STATUS VARCHAR(20) DEFAULT 'Processed',
    BATCH_DATE DATE NOT NULL,
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- order_bulk_plan_status table
CREATE TABLE order_bulk_plan_status (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    plan_id VARCHAR(50) NOT NULL,
    direction VARCHAR(20) NOT NULL, -- 'INBOUND' or 'OUTBOUND'
    status VARCHAR(20) DEFAULT 'planned', -- 'planned' for INBOUND, 'NOTIFIED' for OUTBOUND
    plan_date DATE NOT NULL,
    order_count INT,
    record_create_tms DATETIME2 DEFAULT GETDATE(),
    record_update_tms DATETIME2 DEFAULT GETDATE()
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
    DECLARE @CurrentDateTime DATETIME2 = CAST(@CurrentDate AS DATETIME2); -- Convert to DATETIME2 for time calculations
    PRINT 'Generating data for: ' + CAST(@CurrentDate AS VARCHAR(10));
    
    -- Generate INBOUND batches (MyTR related - matching MyTR data)
    -- Dealer returns batch (85 orders)
    INSERT INTO ORDER_BATCH_CONTROL (
        BATCH_ID,
        ORDER_COUNT,
        DIRECTION,
        RELEASE_TYPE,
        STATUS,
        BATCH_DATE,
        RECORD_CREATE_TMS,
        RECORD_UPDATE_TMS
    ) VALUES (
        'BATCH_DEALER_' + @DateStr,
        85, -- Matches dealer returns from MyTR
        'INBOUND',
        'DEALER_MYTR_RETURNS',
        'Processed',
        @CurrentDate,
        DATEADD(HOUR, 8, @CurrentDateTime), -- 8 AM processing
        DATEADD(HOUR, 8, DATEADD(MINUTE, 15, @CurrentDateTime))
    );
    
    -- Manual orders batch (17 orders)
    INSERT INTO ORDER_BATCH_CONTROL (
        BATCH_ID,
        ORDER_COUNT,
        DIRECTION,
        RELEASE_TYPE,
        STATUS,
        BATCH_DATE,
        RECORD_CREATE_TMS,
        RECORD_UPDATE_TMS
    ) VALUES (
        'BATCH_MANUAL_' + @DateStr,
        17, -- Matches manual orders from MyTR
        'INBOUND',
        'MANUAL_MYTR_ORDERS',
        'Processed',
        @CurrentDate,
        DATEADD(HOUR, 9, @CurrentDateTime), -- 9 AM processing
        DATEADD(HOUR, 9, DATEADD(MINUTE, 10, @CurrentDateTime))
    );
    
    -- Generate OUTBOUND batches (processed orders)
    INSERT INTO ORDER_BATCH_CONTROL (
        BATCH_ID,
        ORDER_COUNT,
        DIRECTION,
        RELEASE_TYPE,
        STATUS,
        BATCH_DATE,
        RECORD_CREATE_TMS,
        RECORD_UPDATE_TMS
    ) VALUES (
        'BATCH_OUT_' + @DateStr + '_1',
        250, -- Outbound processed orders
        'OUTBOUND',
        'PROCESSED_ORDERS',
        'Processed',
        @CurrentDate,
        DATEADD(HOUR, 14, @CurrentDate), -- 2 PM processing
        DATEADD(HOUR, 14, DATEADD(MINUTE, 30, @CurrentDate))
    );
    
    INSERT INTO ORDER_BATCH_CONTROL (
        BATCH_ID,
        ORDER_COUNT,
        DIRECTION,
        RELEASE_TYPE,
        STATUS,
        BATCH_DATE,
        RECORD_CREATE_TMS,
        RECORD_UPDATE_TMS
    ) VALUES (
        'BATCH_OUT_' + @DateStr + '_2',
        180,
        'OUTBOUND',
        'SHIPPED_ORDERS',
        'Processed',
        @CurrentDate,
        DATEADD(HOUR, 16, @CurrentDate), -- 4 PM processing
        DATEADD(HOUR, 16, DATEADD(MINUTE, 25, @CurrentDate))
    );
    
    -- Generate INBOUND bulk plan status
    INSERT INTO order_bulk_plan_status (
        plan_id,
        direction,
        status,
        plan_date,
        order_count,
        record_create_tms,
        record_update_tms
    ) VALUES (
        'PLAN_IN_' + @DateStr,
        'INBOUND',
        'planned',
        @CurrentDate,
        102, -- 85 dealer returns + 17 manual orders
        DATEADD(HOUR, 7, @CurrentDate), -- 7 AM planning
        DATEADD(HOUR, 10, @CurrentDate) -- Updated after processing
    );
    
    -- Generate OUTBOUND bulk plan status  
    INSERT INTO order_bulk_plan_status (
        plan_id,
        direction,
        status,
        plan_date,
        order_count,
        record_create_tms,
        record_update_tms
    ) VALUES (
        'PLAN_OUT_' + @DateStr,
        'OUTBOUND',
        'NOTIFIED',
        @CurrentDate,
        430, -- Total outbound orders
        DATEADD(HOUR, 13, @CurrentDate), -- 1 PM planning
        DATEADD(HOUR, 17, @CurrentDate) -- Notified after processing
    );
    
    SET @CurrentDate = DATEADD(DAY, 1, @CurrentDate);
    SET @DayCounter = @DayCounter + 1;
END

-- =====================================================
-- VERIFICATION
-- =====================================================

PRINT 'Data generation complete. Verification:';

DECLARE @TotalBatches INT, @InboundBatches INT, @OutboundBatches INT;
DECLARE @TotalPlans INT, @InboundPlans INT, @OutboundPlans INT;

SELECT @TotalBatches = COUNT(*) FROM ORDER_BATCH_CONTROL;
SELECT @InboundBatches = COUNT(*) FROM ORDER_BATCH_CONTROL WHERE DIRECTION = 'INBOUND';
SELECT @OutboundBatches = COUNT(*) FROM ORDER_BATCH_CONTROL WHERE DIRECTION = 'OUTBOUND';

SELECT @TotalPlans = COUNT(*) FROM order_bulk_plan_status;
SELECT @InboundPlans = COUNT(*) FROM order_bulk_plan_status WHERE direction = 'INBOUND';
SELECT @OutboundPlans = COUNT(*) FROM order_bulk_plan_status WHERE direction = 'OUTBOUND';

PRINT 'Total Batch Control Records: ' + CAST(@TotalBatches AS VARCHAR(10)) + ' (Expected: 28)';
PRINT 'Inbound Batches: ' + CAST(@InboundBatches AS VARCHAR(10)) + ' (Expected: 14)';
PRINT 'Outbound Batches: ' + CAST(@OutboundBatches AS VARCHAR(10)) + ' (Expected: 14)';
PRINT 'Total Bulk Plan Records: ' + CAST(@TotalPlans AS VARCHAR(10)) + ' (Expected: 14)';
PRINT 'Inbound Plans: ' + CAST(@InboundPlans AS VARCHAR(10)) + ' (Expected: 7)';
PRINT 'Outbound Plans: ' + CAST(@OutboundPlans AS VARCHAR(10)) + ' (Expected: 7)';

-- Show today's data for Task 2 validation
DECLARE @Today DATE = CAST(GETDATE() AS DATE);
DECLARE @TodayInboundTotal INT;
SELECT @TodayInboundTotal = SUM(ORDER_COUNT) 
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = @Today 
AND DIRECTION = 'INBOUND'
AND RELEASE_TYPE LIKE '%MYTR%';

PRINT 'Today''s Inbound MyTR Total: ' + CAST(ISNULL(@TodayInboundTotal, 0) AS VARCHAR(10)) + ' (Expected: 102)';

PRINT '';
PRINT 'Transportation Database setup complete!';
PRINT 'Ready for Task 2 and Task 3 automation testing.';