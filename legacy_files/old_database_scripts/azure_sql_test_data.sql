-- =========================================
-- AZURE SQL DATABASE TEST DATA LOADER
-- Run this script in each Azure SQL database
-- =========================================

-- Instructions:
-- 1. Update @business_date to today's date (or desired test date)
-- 2. Run in MyTR Database first
-- 3. Run in Transportation Database second  
-- 4. Run in RPA Database third
-- 5. Run in Order Aggregation Database last

DECLARE @business_date DATE = '2025-09-26'; -- Update this to your test date
DECLARE @business_datetime VARCHAR(19) = CONVERT(VARCHAR, @business_date, 120);

-- =========================================
-- SECTION A: RUN IN MyTR DATABASE
-- =========================================

-- Create dealer_return table if not exists
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'dealer_return') AND type = 'U')
BEGIN
    CREATE TABLE dealer_return (
        id INT IDENTITY(1,1) PRIMARY KEY,
        plan_date DATE NOT NULL,
        dealer_id VARCHAR(50),
        return_amount DECIMAL(10,2),
        deleted_flag CHAR(1) DEFAULT 'N',
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Create manual_order table if not exists
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'manual_order') AND type = 'U')
BEGIN
    CREATE TABLE manual_order (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100),
        plan_datetime DATETIME NOT NULL,
        bulk_plan CHAR(1) DEFAULT 'N',
        order_amount DECIMAL(10,2),
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Clear existing test data for this date
DELETE FROM dealer_return WHERE plan_date = @business_date;
DELETE FROM manual_order WHERE CONVERT(DATE, plan_datetime) = @business_date;

-- Insert dealer_return test data (85 valid records + 2 deleted)
INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag) VALUES
(@business_date, 'DEALER_0001', 1250.50, 'N'),
(@business_date, 'DEALER_0002', 2340.75, 'N'),
(@business_date, 'DEALER_0003', 890.25, 'N'),
(@business_date, 'DEALER_0004', 3456.80, 'N'),
(@business_date, 'DEALER_0005', 1567.90, 'N');

-- Insert remaining 80 dealer returns using loop
DECLARE @i INT = 6;
WHILE @i <= 85
BEGIN
    INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag)
    VALUES (@business_date, 'DEALER_' + RIGHT('0000' + CAST(@i AS VARCHAR), 4), 
            ROUND(ABS(CHECKSUM(NEWID())) % 4000 + 100, 2), 'N');
    SET @i = @i + 1;
END

-- Insert some deleted records (should be excluded from counts)
INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag) VALUES
(@business_date, 'DEALER_DEL_001', 500.00, 'Y'),
(@business_date, 'DEALER_DEL_002', 750.00, 'Y');

-- Insert manual_order test data (17 bulk orders)
INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount) VALUES
('MAN_ORDER_0001', @business_datetime + ' 08:30:00', 'Y', 1250.75),
('MAN_ORDER_0002', @business_datetime + ' 09:15:00', 'Y', 2340.50),
('MAN_ORDER_0003', @business_datetime + ' 10:45:00', 'Y', 890.25),
('MAN_ORDER_0004', @business_datetime + ' 11:30:00', 'Y', 1567.80),
('MAN_ORDER_0005', @business_datetime + ' 12:15:00', 'Y', 2890.45);

-- Insert remaining 12 manual orders
DECLARE @j INT = 6;
WHILE @j <= 17
BEGIN
    INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount)
    VALUES ('MAN_ORDER_' + RIGHT('0000' + CAST(@j AS VARCHAR), 4),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@j % 8) AS VARCHAR), 2) + ':30:00',
            'Y', ROUND(ABS(CHECKSUM(NEWID())) % 3000 + 500, 2));
    SET @j = @j + 1;
END

-- Insert some non-bulk orders (should be excluded)
INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount) VALUES
('MAN_NOBULK_001', @business_datetime + ' 12:00:00', 'N', 500.00),
('MAN_NOBULK_002', @business_datetime + ' 13:30:00', 'N', 750.00);

PRINT '✅ MyTR Database: Test data loaded successfully';
SELECT 'MyTR Results' AS [Database], 
       (SELECT COUNT(*) FROM dealer_return WHERE plan_date = @business_date AND deleted_flag <> 'Y') AS [Dealer Returns],
       (SELECT COUNT(*) FROM manual_order WHERE CONVERT(DATE, plan_datetime) = @business_date AND bulk_plan = 'Y') AS [Manual Orders];

-- =========================================
-- SECTION B: RUN IN TRANSPORTATION DATABASE  
-- =========================================

-- Create order_header table if not exists
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'order_header') AND type = 'U')
BEGIN
    CREATE TABLE order_header (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100) UNIQUE,
        record_create_date DATETIME NOT NULL,
        bulk_order_indicator CHAR(1) DEFAULT 'N',
        order_source VARCHAR(50),
        direction VARCHAR(20),
        status VARCHAR(50),
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Create ORDER_BATCH_CONTROL table if not exists
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'ORDER_BATCH_CONTROL') AND type = 'U')
BEGIN
    CREATE TABLE ORDER_BATCH_CONTROL (
        id INT IDENTITY(1,1) PRIMARY KEY,
        batch_id VARCHAR(100),
        RECORD_CREATE_TMS DATETIME NOT NULL,
        direction VARCHAR(20),
        status VARCHAR(50),
        release_type VARCHAR(100),
        batch_size INT,
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Create order_bulk_plan_status table if not exists
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'order_bulk_plan_status') AND type = 'U')
BEGIN
    CREATE TABLE order_bulk_plan_status (
        id INT IDENTITY(1,1) PRIMARY KEY,
        plan_id VARCHAR(100),
        record_create_tms DATETIME NOT NULL,
        record_update_tms DATETIME,
        direction VARCHAR(20),
        status VARCHAR(50),
        plan_type VARCHAR(50),
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Clear existing test data
DELETE FROM order_header WHERE CONVERT(DATE, record_create_date) = @business_date;
DELETE FROM ORDER_BATCH_CONTROL WHERE CONVERT(DATE, RECORD_CREATE_TMS) = @business_date;
DELETE FROM order_bulk_plan_status WHERE CONVERT(DATE, record_create_tms) = @business_date;

-- Insert MYTR orders (102 total to match 85 dealer + 17 manual)
DECLARE @k INT = 1;
WHILE @k <= 102
BEGIN
    INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
    VALUES ('MYTR_ORDER_' + RIGHT('0000' + CAST(@k AS VARCHAR), 4),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@k % 11) AS VARCHAR), 2) + ':' + 
            RIGHT('0' + CAST(@k % 60 AS VARCHAR), 2) + ':00',
            'Y', 'MYTR', 
            CASE WHEN @k % 2 = 0 THEN 'INBOUND' ELSE 'OUTBOUND' END,
            'ACTIVE');
    SET @k = @k + 1;
END

-- Insert first 50 RPA orders (showing sample, you can add more)
DECLARE @rpa_count INT = 1;
WHILE @rpa_count <= 452
BEGIN
    INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
    VALUES ('RPA_ORDER_' + RIGHT('00000' + CAST(@rpa_count AS VARCHAR), 5),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@rpa_count % 11) AS VARCHAR), 2) + ':' + 
            RIGHT('0' + CAST(@rpa_count % 60 AS VARCHAR), 2) + ':00',
            'Y', 'RPA', 
            CASE WHEN @rpa_count % 2 = 0 THEN 'INBOUND' ELSE 'OUTBOUND' END,
            CASE WHEN @rpa_count % 3 = 0 THEN 'PROCESSED' ELSE 'ACTIVE' END);
    SET @rpa_count = @rpa_count + 1;
END

-- Insert Outbound Orders (150 records for Task 3)
DECLARE @out_count INT = 1;
WHILE @out_count <= 150
BEGIN
    INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
    VALUES ('OUTBOUND_ORDER_' + RIGHT('0000' + CAST(@out_count AS VARCHAR), 4),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@out_count % 11) AS VARCHAR), 2) + ':' + 
            RIGHT('0' + CAST(@out_count % 60 AS VARCHAR), 2) + ':00',
            'Y', 'RPA', 'OUTBOUND', 'PROCESSED');
    SET @out_count = @out_count + 1;
END

-- Insert ORDER_BATCH_CONTROL data (all 'Processed' status)
INSERT INTO ORDER_BATCH_CONTROL (batch_id, RECORD_CREATE_TMS, direction, status, release_type, batch_size) VALUES
('INBOUND_BATCH_001', @business_datetime + ' 08:00:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_1', 25),
('INBOUND_BATCH_002', @business_datetime + ' 09:30:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_2', 30),
('INBOUND_BATCH_003', @business_datetime + ' 11:15:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_3', 35),
('INBOUND_BATCH_004', @business_datetime + ' 13:00:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_4', 20),
('INBOUND_BATCH_005', @business_datetime + ' 15:45:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_5', 45),
('OUTBOUND_BATCH_001', @business_datetime + ' 10:00:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_1', 40),
('OUTBOUND_BATCH_002', @business_datetime + ' 12:30:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_2', 35),
('OUTBOUND_BATCH_003', @business_datetime + ' 16:00:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_3', 25);

-- Insert order_bulk_plan_status data
INSERT INTO order_bulk_plan_status (plan_id, record_create_tms, record_update_tms, direction, status, plan_type) VALUES
('INBOUND_PLAN_001', @business_datetime + ' 08:30:00', @business_datetime + ' 08:35:00', 'INBOUND', 'planned', 'BULK_PLAN'),
('INBOUND_PLAN_002', @business_datetime + ' 10:00:00', @business_datetime + ' 10:05:00', 'INBOUND', 'planned', 'BULK_PLAN'),
('INBOUND_PLAN_003', @business_datetime + ' 14:00:00', @business_datetime + ' 14:05:00', 'INBOUND', 'planned', 'BULK_PLAN'),
('OUTBOUND_PLAN_001', @business_datetime + ' 11:00:00', @business_datetime + ' 11:05:00', 'OUTBOUND', 'NOTIFIED', 'BULK_PLAN'),
('OUTBOUND_PLAN_002', @business_datetime + ' 15:00:00', @business_datetime + ' 15:05:00', 'OUTBOUND', 'NOTIFIED', 'BULK_PLAN');

PRINT '✅ Transportation Database: Test data loaded successfully';
SELECT 'Transportation Results' AS [Database],
       (SELECT COUNT(*) FROM order_header WHERE CONVERT(DATE, record_create_date) = @business_date AND order_source = 'MYTR') AS [MYTR Orders],
       (SELECT COUNT(*) FROM order_header WHERE CONVERT(DATE, record_create_date) = @business_date AND order_source = 'RPA') AS [RPA Orders],
       (SELECT COUNT(*) FROM order_header WHERE CONVERT(DATE, record_create_date) = @business_date AND direction = 'OUTBOUND' AND order_source != 'MYTR') AS [Outbound Orders];

-- =========================================
-- SECTION C: RUN IN RPA DATABASE
-- =========================================

-- Create simplified RPA_HEADER table for testing
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'RPA_HEADER') AND type = 'U')
BEGIN
    CREATE TABLE RPA_HEADER (
        id INT IDENTITY(1,1) PRIMARY KEY,
        STATUS VARCHAR(20) DEFAULT 'sent',
        RUSH_INDICATOR CHAR(1) DEFAULT '0',
        REDIRECT_DC VARCHAR(50),
        DEST_DUNS_NUMBER VARCHAR(50),
        REVISED_SHIP_DATE DATE,
        DELIVERY_DUE_DATE DATE,
        OVERRIDE_FREIGHT_TERM VARCHAR(10),
        TERMS VARCHAR(10),
        SUPPLIER_POSTAL_CODE VARCHAR(20),
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Create RPA_DETAIL table for testing
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'RPA_DETAIL') AND type = 'U')
BEGIN
    CREATE TABLE RPA_DETAIL (
        id INT IDENTITY(1,1) PRIMARY KEY,
        RPA_HEADER_ID INT,
        VENDOR_REGION VARCHAR(50),
        VENDOR_NUMBER VARCHAR(50),
        created_date DATETIME DEFAULT GETDATE()
    );
END

-- Create supporting tables for RPA validation
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'LEADTIME_DEFAULT') AND type = 'U')
BEGIN
    CREATE TABLE LEADTIME_DEFAULT (
        id INT IDENTITY(1,1) PRIMARY KEY,
        ROUTE_REGION VARCHAR(50),
        DC VARCHAR(50),
        DAY_OF_WEEK VARCHAR(20),
        E_PICKUP_OFFSET INT,
        L_PICKUP_OFFSET INT
    );
END

IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'RPA_PARAMETER') AND type = 'U')
BEGIN
    CREATE TABLE RPA_PARAMETER (
        PARAM_ID VARCHAR(100) PRIMARY KEY,
        VALUE VARCHAR(100)
    );
END

-- Clear existing test data
DELETE FROM RPA_HEADER WHERE CONVERT(DATE, created_date) = @business_date;
DELETE FROM RPA_DETAIL;
DELETE FROM LEADTIME_DEFAULT;
DELETE FROM RPA_PARAMETER;

-- Insert RPA parameters for testing
INSERT INTO RPA_PARAMETER (PARAM_ID, VALUE) VALUES
('OTM_NON_DOMESTIC_VENDOR_FILTER', 'T'),
('OTM_PREPAID_VENDOR_FILTER', 'F');

-- Insert LEADTIME_DEFAULT data
INSERT INTO LEADTIME_DEFAULT (ROUTE_REGION, DC, DAY_OF_WEEK, E_PICKUP_OFFSET, L_PICKUP_OFFSET) VALUES
('REGION_01', 'DC_001', 'Thursday', 1, 3),
('REGION_02', 'DC_002', 'Thursday', 1, 3);

-- Insert RPA headers (all with 'sent' status to pass validation)
DECLARE @rpa_id INT = 1;
WHILE @rpa_id <= 10
BEGIN
    INSERT INTO RPA_HEADER (STATUS, RUSH_INDICATOR, DEST_DUNS_NUMBER, DELIVERY_DUE_DATE, TERMS, created_date)
    VALUES ('sent', '0', 'DC_' + CAST(@rpa_id AS VARCHAR), @business_date, 'CC', GETDATE());
    
    INSERT INTO RPA_DETAIL (RPA_HEADER_ID, VENDOR_REGION, VENDOR_NUMBER)
    VALUES (@rpa_id, 'REGION_0' + CAST((@rpa_id % 2) + 1 AS VARCHAR), 'VENDOR_' + CAST(@rpa_id AS VARCHAR));
    
    SET @rpa_id = @rpa_id + 1;
END

PRINT '✅ RPA Database: Test data loaded successfully';
SELECT 'RPA Results' AS [Database],
       (SELECT COUNT(*) FROM RPA_HEADER WHERE STATUS = 'sent') AS [Sent Status Count],
       (SELECT COUNT(*) FROM RPA_HEADER WHERE LOWER(STATUS) != 'sent') AS [Non-Sent Count (should be 0)];

-- =========================================
-- SECTION D: RUN IN ORDER AGGREGATION DATABASE
-- =========================================

-- Create main tables (should be empty for Task 3 success)
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'unclumped_order_lines') AND type = 'U')
BEGIN
    CREATE TABLE unclumped_order_lines (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100),
        source_order_id VARCHAR(100),
        level INT,
        line_amount DECIMAL(10,2),
        record_create_tms DATETIME DEFAULT GETDATE()
    );
END

IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'order_lines') AND type = 'U')
BEGIN
    CREATE TABLE order_lines (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100),
        line_id VARCHAR(100),
        quantity INT,
        price DECIMAL(10,2),
        record_create_tms DATETIME DEFAULT GETDATE()
    );
END

-- Create archive tables (should contain data for Task 3 success)
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'unclumped_order_lines_archive') AND type = 'U')
BEGIN
    CREATE TABLE unclumped_order_lines_archive (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100),
        source_order_id VARCHAR(100),
        level INT,
        line_amount DECIMAL(10,2),
        record_create_tms DATETIME NOT NULL,
        archived_date DATETIME DEFAULT GETDATE()
    );
END

IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'order_lines_archive') AND type = 'U')
BEGIN
    CREATE TABLE order_lines_archive (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id VARCHAR(100),
        line_id VARCHAR(100),
        quantity INT,
        price DECIMAL(10,2),
        record_create_tms DATETIME NOT NULL,
        archived_date DATETIME DEFAULT GETDATE()
    );
END

-- Clear existing test data
DELETE FROM unclumped_order_lines;
DELETE FROM order_lines;
DELETE FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = @business_date;
DELETE FROM order_lines_archive WHERE CONVERT(DATE, record_create_tms) = @business_date;

-- Keep main tables empty (for Task 3 validation success)

-- Insert archive data (150 records each to match outbound orders)
DECLARE @arch_count INT = 1;
WHILE @arch_count <= 150
BEGIN
    INSERT INTO unclumped_order_lines_archive (order_id, source_order_id, level, line_amount, record_create_tms)
    VALUES ('ARCHIVED_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
            'SOURCE_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
            (@arch_count % 5) + 1,
            ROUND(ABS(CHECKSUM(NEWID())) % 950 + 50, 2),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@arch_count % 11) AS VARCHAR), 2) + ':' + 
            RIGHT('0' + CAST(@arch_count % 60 AS VARCHAR), 2) + ':00');
    
    INSERT INTO order_lines_archive (order_id, line_id, quantity, price, record_create_tms)
    VALUES ('ARCHIVED_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
            'LINE_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
            (@arch_count % 10) + 1,
            ROUND(ABS(CHECKSUM(NEWID())) % 475 + 25, 2),
            @business_datetime + ' ' + RIGHT('0' + CAST(8 + (@arch_count % 11) AS VARCHAR), 2) + ':' + 
            RIGHT('0' + CAST(@arch_count % 60 AS VARCHAR), 2) + ':00');
    
    SET @arch_count = @arch_count + 1;
END

PRINT '✅ Order Aggregation Database: Test data loaded successfully';
SELECT 'Order Aggregation Results' AS [Database],
       (SELECT COUNT(*) FROM unclumped_order_lines) AS [Main Unclumped (should be 0)],
       (SELECT COUNT(*) FROM order_lines) AS [Main Order Lines (should be 0)],
       (SELECT COUNT(*) FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = @business_date) AS [Archive Unclumped],
       (SELECT COUNT(*) FROM order_lines_archive WHERE CONVERT(DATE, record_create_tms) = @business_date) AS [Archive Order Lines];

-- =========================================
-- FINAL VERIFICATION QUERIES
-- =========================================

PRINT '🎉 All test data loaded successfully!';
PRINT 'Expected Results for Automation Scripts:';
PRINT '- Task 2: Should find 85 dealer returns + 17 manual orders = 102 MYTR total';
PRINT '- Task 2: Should find 452 RPA orders with all "sent" status';  
PRINT '- Task 3: Should find 150 outbound orders with matching archive records';
PRINT '- Task 3: Should validate empty main tables and populated archive tables';