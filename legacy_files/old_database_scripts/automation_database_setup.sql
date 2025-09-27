-- =====================================================
-- AUTOMATION TESTING DATABASE SETUP SCRIPT
-- =====================================================
-- Creates all required databases, tables, and test data
-- For Task 1, Task 2, and Task 3 automation scripts
-- Data covers 7 days for comprehensive testing
-- =====================================================

-- Note: Execute this script as a database administrator
-- This script creates 4 separate databases as required by the automation

USE master;
GO

-- =====================================================
-- DATABASE CREATION
-- =====================================================

-- Drop databases if they exist (for clean setup)
IF DB_ID('tms-otm-mytr-db') IS NOT NULL
    DROP DATABASE [tms-otm-mytr-db];
IF DB_ID('tms-otm-trasportation-order-db') IS NOT NULL
    DROP DATABASE [tms-otm-trasportation-order-db];
IF DB_ID('tms-otm-rpa-db') IS NOT NULL
    DROP DATABASE [tms-otm-rpa-db];
IF DB_ID('tms-otm-order-aggregation-db') IS NOT NULL
    DROP DATABASE [tms-otm-order-aggregation-db];
GO

-- Create databases
CREATE DATABASE [tms-otm-mytr-db];
CREATE DATABASE [tms-otm-trasportation-order-db];
CREATE DATABASE [tms-otm-rpa-db];
CREATE DATABASE [tms-otm-order-aggregation-db];
GO

PRINT 'Databases created successfully';

-- =====================================================
-- MYTR DATABASE SETUP
-- =====================================================

USE [tms-otm-mytr-db];
GO

-- DEALER_RETURN table
CREATE TABLE DEALER_RETURN (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    DEALER_CODE VARCHAR(50) NOT NULL,
    RETURN_DATE DATE NOT NULL,
    RETURN_AMOUNT DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'PROCESSED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- ORDER_HEADER table  
CREATE TABLE ORDER_HEADER (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_NUMBER VARCHAR(50) NOT NULL UNIQUE,
    ORDER_TYPE VARCHAR(20) NOT NULL,
    CUSTOMER_CODE VARCHAR(50),
    ORDER_DATE DATE NOT NULL,
    TOTAL_AMOUNT DECIMAL(12,2),
    STATUS VARCHAR(20) DEFAULT 'CREATED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

PRINT 'MyTR database tables created';

-- =====================================================
-- TRANSPORTATION DATABASE SETUP  
-- =====================================================

USE [tms-otm-trasportation-order-db];
GO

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

-- ORDER_BULK_PLAN_STATUS table
CREATE TABLE ORDER_BULK_PLAN_STATUS (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    PLAN_ID VARCHAR(50) NOT NULL,
    DIRECTION VARCHAR(20) NOT NULL, -- 'INBOUND' or 'OUTBOUND'
    STATUS VARCHAR(20) DEFAULT 'planned', -- 'planned' for INBOUND, 'NOTIFIED' for OUTBOUND
    PLAN_DATE DATE NOT NULL,
    ORDER_COUNT INT,
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

PRINT 'Transportation database tables created';

-- =====================================================
-- RPA DATABASE SETUP
-- =====================================================

USE [tms-otm-rpa-db];
GO

-- RPA_ORDER_STATUS table
CREATE TABLE RPA_ORDER_STATUS (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    RPA_BATCH_ID VARCHAR(50),
    STATUS VARCHAR(20) DEFAULT 'sent',
    PROCESS_DATE DATE NOT NULL,
    ERROR_MESSAGE VARCHAR(500),
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

PRINT 'RPA database tables created';

-- =====================================================
-- ORDER AGGREGATION DATABASE SETUP
-- =====================================================

USE [tms-otm-order-aggregation-db];
GO

-- UNCLUMPED_ORDER_LINES table (main processing table)
CREATE TABLE UNCLUMPED_ORDER_LINES (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    LINE_NUMBER INT NOT NULL,
    PRODUCT_CODE VARCHAR(50),
    QUANTITY INT,
    UNIT_PRICE DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'PROCESSING',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- UNCLUMPED_ORDER_LINES_ARCHIVE table (completed processing)
CREATE TABLE UNCLUMPED_ORDER_LINES_ARCHIVE (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    LINE_NUMBER INT NOT NULL,
    PRODUCT_CODE VARCHAR(50),
    QUANTITY INT,
    UNIT_PRICE DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'COMPLETED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE(),
    ARCHIVE_DATE DATE DEFAULT CAST(GETDATE() AS DATE)
);

-- ORDER_LINES table (main aggregation table)
CREATE TABLE ORDER_LINES (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    LINE_NUMBER INT NOT NULL,
    PRODUCT_CODE VARCHAR(50),
    QUANTITY INT,
    UNIT_PRICE DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'AGGREGATING',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

-- ORDER_LINES_ARCHIVE table (completed aggregation)
CREATE TABLE ORDER_LINES_ARCHIVE (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL,
    LINE_NUMBER INT NOT NULL,
    PRODUCT_CODE VARCHAR(50),
    QUANTITY INT,
    UNIT_PRICE DECIMAL(10,2),
    STATUS VARCHAR(20) DEFAULT 'AGGREGATED',
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE(),
    ARCHIVE_DATE DATE DEFAULT CAST(GETDATE() AS DATE)
);

-- ORDER_LINES_HEADER_ARCHIVE table (order summaries)
CREATE TABLE ORDER_LINES_HEADER_ARCHIVE (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    ORDER_ID VARCHAR(50) NOT NULL UNIQUE,
    TOTAL_LINES INT NOT NULL,
    TOTAL_QUANTITY INT,
    TOTAL_AMOUNT DECIMAL(12,2),
    STATUS VARCHAR(20) DEFAULT 'COMPLETED',
    ORDER_DATE DATE NOT NULL,
    RECORD_CREATE_TMS DATETIME2 DEFAULT GETDATE(),
    RECORD_UPDATE_TMS DATETIME2 DEFAULT GETDATE()
);

PRINT 'Order Aggregation database tables created';

-- =====================================================
-- DUMMY DATA GENERATION
-- =====================================================
-- Generate test data for the past 7 days

PRINT 'Starting dummy data generation...';

DECLARE @StartDate DATE = DATEADD(day, -7, CAST(GETDATE() AS DATE));
DECLARE @EndDate DATE = CAST(GETDATE() AS DATE);
DECLARE @CurrentDate DATE = @StartDate;

WHILE @CurrentDate <= @EndDate
BEGIN
    PRINT 'Generating data for: ' + CAST(@CurrentDate AS VARCHAR(10));
    
    -- =====================================================
    -- MYTR DATABASE DATA
    -- =====================================================
    USE [tms-otm-mytr-db];
    
    -- Insert Dealer Returns (85 per day as per test requirements)
    INSERT INTO DEALER_RETURN (DEALER_CODE, RETURN_DATE, RETURN_AMOUNT, STATUS, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    SELECT 
        'DLR' + RIGHT('000' + CAST(n AS VARCHAR(3)), 3),
        @CurrentDate,
        ROUND(RAND(CHECKSUM(NEWID())) * 10000 + 1000, 2),
        'PROCESSED',
        DATEADD(MINUTE, n * 5, CAST(@CurrentDate AS DATETIME) + CAST('08:00:00' AS TIME)),
        DATEADD(MINUTE, n * 5 + 30, CAST(@CurrentDate AS DATETIME) + CAST('08:00:00' AS TIME))
    FROM (
        SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) as n
        FROM sys.all_columns c1 CROSS JOIN sys.all_columns c2
    ) numbers
    WHERE n <= 85;
    
    -- Insert Manual Orders (17 per day as per test requirements)  
    INSERT INTO ORDER_HEADER (ORDER_NUMBER, ORDER_TYPE, CUSTOMER_CODE, ORDER_DATE, TOTAL_AMOUNT, STATUS, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    SELECT 
        'MAN' + FORMAT(@CurrentDate, 'yyyyMMdd') + RIGHT('000' + CAST(n AS VARCHAR(3)), 3),
        'MANUAL',
        'CUST' + RIGHT('000' + CAST(n AS VARCHAR(3)), 3),
        @CurrentDate,
        ROUND(RAND(CHECKSUM(NEWID())) * 50000 + 10000, 2),
        'PROCESSED',
        DATEADD(MINUTE, n * 15, CAST(@CurrentDate AS DATETIME) + CAST('09:00:00' AS TIME)),
        DATEADD(MINUTE, n * 15 + 45, CAST(@CurrentDate AS DATETIME) + CAST('09:00:00' AS TIME))
    FROM (
        SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) as n
        FROM sys.all_columns c1 CROSS JOIN sys.all_columns c2
    ) numbers
    WHERE n <= 17;
    
    -- =====================================================
    -- TRANSPORTATION DATABASE DATA
    -- =====================================================
    USE [tms-otm-trasportation-order-db];
    
    -- MyTR Batch Control Records
    INSERT INTO ORDER_BATCH_CONTROL (BATCH_ID, ORDER_COUNT, DIRECTION, RELEASE_TYPE, STATUS, BATCH_DATE, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    VALUES 
        ('MYTR_BATCH_' + FORMAT(@CurrentDate, 'yyyyMMdd') + '_001', 85, 'INBOUND', 'MYTR_DEALER_RETURNS', 'Processed', @CurrentDate, 
         CAST(@CurrentDate AS DATETIME) + CAST('09:15:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('09:30:00' AS TIME)),
        ('MYTR_BATCH_' + FORMAT(@CurrentDate, 'yyyyMMdd') + '_002', 17, 'INBOUND', 'MYTR_MANUAL_ORDERS', 'Processed', @CurrentDate,
         CAST(@CurrentDate AS DATETIME) + CAST('10:00:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('10:15:00' AS TIME));
    
    -- Inbound Transportation Batch Control
    INSERT INTO ORDER_BATCH_CONTROL (BATCH_ID, ORDER_COUNT, DIRECTION, RELEASE_TYPE, STATUS, BATCH_DATE, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    VALUES 
        ('TOS_INBOUND_' + FORMAT(@CurrentDate, 'yyyyMMdd'), 102, 'INBOUND', 'TRANSPORTATION_ORDERS', 'Processed', @CurrentDate,
         CAST(@CurrentDate AS DATETIME) + CAST('10:30:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('10:45:00' AS TIME));
    
    -- Outbound Transportation Batch Control  
    INSERT INTO ORDER_BATCH_CONTROL (BATCH_ID, ORDER_COUNT, DIRECTION, RELEASE_TYPE, STATUS, BATCH_DATE, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    VALUES 
        ('TOS_OUTBOUND_' + FORMAT(@CurrentDate, 'yyyyMMdd'), 98, 'OUTBOUND', 'OUTBOUND_SHIPMENTS', 'Processed', @CurrentDate,
         CAST(@CurrentDate AS DATETIME) + CAST('14:15:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('14:30:00' AS TIME));
    
    -- Inbound Bulk Plan Status
    INSERT INTO ORDER_BULK_PLAN_STATUS (PLAN_ID, DIRECTION, STATUS, PLAN_DATE, ORDER_COUNT, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    VALUES 
        ('INBOUND_PLAN_' + FORMAT(@CurrentDate, 'yyyyMMdd'), 'INBOUND', 'planned', @CurrentDate, 102,
         CAST(@CurrentDate AS DATETIME) + CAST('11:00:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('11:15:00' AS TIME));
    
    -- Outbound Bulk Plan Status
    INSERT INTO ORDER_BULK_PLAN_STATUS (PLAN_ID, DIRECTION, STATUS, PLAN_DATE, ORDER_COUNT, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    VALUES 
        ('OUTBOUND_PLAN_' + FORMAT(@CurrentDate, 'yyyyMMdd'), 'OUTBOUND', 'NOTIFIED', @CurrentDate, 98,
         CAST(@CurrentDate AS DATETIME) + CAST('15:00:00' AS TIME), CAST(@CurrentDate AS DATETIME) + CAST('15:30:00' AS TIME));
    
    -- =====================================================
    -- RPA DATABASE DATA
    -- =====================================================
    USE [tms-otm-rpa-db];
    
    -- RPA Order Status (452 per day as per test requirements)
    INSERT INTO RPA_ORDER_STATUS (ORDER_ID, RPA_BATCH_ID, STATUS, PROCESS_DATE, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    SELECT 
        'RPA' + FORMAT(@CurrentDate, 'yyyyMMdd') + RIGHT('0000' + CAST(n AS VARCHAR(4)), 4),
        'RPA_BATCH_' + FORMAT(@CurrentDate, 'yyyyMMdd'),
        'sent',
        @CurrentDate,
        DATEADD(SECOND, n * 30, CAST(@CurrentDate AS DATETIME) + CAST('08:30:00' AS TIME)),
        DATEADD(SECOND, n * 30 + 60, CAST(@CurrentDate AS DATETIME) + CAST('08:30:00' AS TIME))
    FROM (
        SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) as n
        FROM sys.all_columns c1 CROSS JOIN sys.all_columns c2
    ) numbers
    WHERE n <= 452;
    
    -- =====================================================
    -- ORDER AGGREGATION DATABASE DATA
    -- =====================================================
    USE [tms-otm-order-aggregation-db];
    
    -- Archive data (completed processing) - should be empty in main tables for successful Task 3
    -- Insert into ARCHIVE tables to represent completed processing
    
    -- Order Lines Archive (representing completed aggregation)
    INSERT INTO ORDER_LINES_ARCHIVE (ORDER_ID, LINE_NUMBER, PRODUCT_CODE, QUANTITY, UNIT_PRICE, STATUS, RECORD_CREATE_TMS, RECORD_UPDATE_TMS, ARCHIVE_DATE)
    SELECT 
        'ORD' + FORMAT(@CurrentDate, 'yyyyMMdd') + RIGHT('000' + CAST((n-1)/3 + 1 AS VARCHAR(3)), 3),
        ((n-1) % 3) + 1,
        'PROD' + RIGHT('000' + CAST(n AS VARCHAR(3)), 3),
        FLOOR(RAND(CHECKSUM(NEWID())) * 50) + 1,
        ROUND(RAND(CHECKSUM(NEWID())) * 1000 + 100, 2),
        'AGGREGATED',
        DATEADD(MINUTE, n * 2, CAST(@CurrentDate AS DATETIME) + CAST('11:30:00' AS TIME)),
        DATEADD(MINUTE, n * 2 + 30, CAST(@CurrentDate AS DATETIME) + CAST('11:30:00' AS TIME)),
        @CurrentDate
    FROM (
        SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) as n
        FROM sys.all_columns c1 CROSS JOIN sys.all_columns c2
    ) numbers
    WHERE n <= 300; -- 100 orders * 3 lines each
    
    -- Unclumped Order Lines Archive (representing completed order selector processing)
    INSERT INTO UNCLUMPED_ORDER_LINES_ARCHIVE (ORDER_ID, LINE_NUMBER, PRODUCT_CODE, QUANTITY, UNIT_PRICE, STATUS, RECORD_CREATE_TMS, RECORD_UPDATE_TMS, ARCHIVE_DATE)
    SELECT 
        ORDER_ID, LINE_NUMBER, PRODUCT_CODE, QUANTITY, UNIT_PRICE, 'COMPLETED',
        DATEADD(MINUTE, -60, RECORD_CREATE_TMS), 
        DATEADD(MINUTE, -30, RECORD_CREATE_TMS),
        @CurrentDate
    FROM ORDER_LINES_ARCHIVE
    WHERE ARCHIVE_DATE = @CurrentDate;
    
    -- Order Lines Header Archive (summary records)
    INSERT INTO ORDER_LINES_HEADER_ARCHIVE (ORDER_ID, TOTAL_LINES, TOTAL_QUANTITY, TOTAL_AMOUNT, STATUS, ORDER_DATE, RECORD_CREATE_TMS, RECORD_UPDATE_TMS)
    SELECT 
        ORDER_ID,
        COUNT(*) as TOTAL_LINES,
        SUM(QUANTITY) as TOTAL_QUANTITY,
        SUM(QUANTITY * UNIT_PRICE) as TOTAL_AMOUNT,
        'COMPLETED',
        @CurrentDate,
        MIN(RECORD_CREATE_TMS),
        MAX(RECORD_UPDATE_TMS)
    FROM ORDER_LINES_ARCHIVE
    WHERE ARCHIVE_DATE = @CurrentDate
    GROUP BY ORDER_ID;
    
    SET @CurrentDate = DATEADD(day, 1, @CurrentDate);
END;

-- =====================================================
-- DATA VALIDATION QUERIES
-- =====================================================

PRINT '';
PRINT 'Data Generation Complete! Summary:';
PRINT '====================================';

-- MyTR Database Summary
USE [tms-otm-mytr-db];
SELECT 
    'MyTR - Dealer Returns' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(RETURN_DATE) as MIN_DATE,
    MAX(RETURN_DATE) as MAX_DATE
FROM DEALER_RETURN
UNION ALL
SELECT 
    'MyTR - Order Headers' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(ORDER_DATE) as MIN_DATE,
    MAX(ORDER_DATE) as MAX_DATE  
FROM ORDER_HEADER;

-- Transportation Database Summary
USE [tms-otm-trasportation-order-db];
SELECT 
    'Transportation - Batch Control' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(BATCH_DATE) as MIN_DATE,
    MAX(BATCH_DATE) as MAX_DATE
FROM ORDER_BATCH_CONTROL
UNION ALL
SELECT 
    'Transportation - Bulk Plan Status' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT, 
    MIN(PLAN_DATE) as MIN_DATE,
    MAX(PLAN_DATE) as MAX_DATE
FROM ORDER_BULK_PLAN_STATUS;

-- RPA Database Summary
USE [tms-otm-rpa-db];
SELECT 
    'RPA - Order Status' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(PROCESS_DATE) as MIN_DATE,
    MAX(PROCESS_DATE) as MAX_DATE
FROM RPA_ORDER_STATUS;

-- Order Aggregation Database Summary  
USE [tms-otm-order-aggregation-db];
SELECT 
    'Order Aggregation - Lines Archive' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(ARCHIVE_DATE) as MIN_DATE,
    MAX(ARCHIVE_DATE) as MAX_DATE
FROM ORDER_LINES_ARCHIVE
UNION ALL
SELECT 
    'Order Aggregation - Unclumped Archive' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(ARCHIVE_DATE) as MIN_DATE, 
    MAX(ARCHIVE_DATE) as MAX_DATE
FROM UNCLUMPED_ORDER_LINES_ARCHIVE
UNION ALL
SELECT 
    'Order Aggregation - Header Archive' as TABLE_NAME,
    COUNT(*) as RECORD_COUNT,
    MIN(ORDER_DATE) as MIN_DATE,
    MAX(ORDER_DATE) as MAX_DATE
FROM ORDER_LINES_HEADER_ARCHIVE;

PRINT '';
PRINT 'Database setup complete!';
PRINT 'All tables created with 7 days of test data';
PRINT 'Daily counts: 85 Dealer Returns, 17 Manual Orders, 452 RPA Orders';
PRINT 'Ready for automation script testing!';

-- =====================================================
-- USER PERMISSIONS SETUP
-- =====================================================

PRINT '';
PRINT 'Setting up user permissions...';

USE master;

-- Grant access to all databases for shifthandoveradmin
IF NOT EXISTS (SELECT * FROM sys.server_principals WHERE name = 'shifthandoveradmin')
BEGIN
    PRINT 'User shifthandoveradmin not found. Please create the login first.';
END
ELSE
BEGIN
    USE [tms-otm-mytr-db];
    IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'shifthandoveradmin')
        CREATE USER [shifthandoveradmin] FOR LOGIN [shifthandoveradmin];
    ALTER ROLE db_datareader ADD MEMBER [shifthandoveradmin];
    ALTER ROLE db_datawriter ADD MEMBER [shifthandoveradmin];
    
    USE [tms-otm-trasportation-order-db];
    IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'shifthandoveradmin')
        CREATE USER [shifthandoveradmin] FOR LOGIN [shifthandoveradmin];
    ALTER ROLE db_datareader ADD MEMBER [shifthandoveradmin];
    ALTER ROLE db_datawriter ADD MEMBER [shifthandoveradmin];
    
    USE [tms-otm-rpa-db];
    IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'shifthandoveradmin')
        CREATE USER [shifthandoveradmin] FOR LOGIN [shifthandoveradmin];
    ALTER ROLE db_datareader ADD MEMBER [shifthandoveradmin];
    ALTER ROLE db_datawriter ADD MEMBER [shifthandoveradmin];
    
    USE [tms-otm-order-aggregation-db];
    IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'shifthandoveradmin')
        CREATE USER [shifthandoveradmin] FOR LOGIN [shifthandoveradmin];
    ALTER ROLE db_datareader ADD MEMBER [shifthandoveradmin];
    ALTER ROLE db_datawriter ADD MEMBER [shifthandoveradmin];
    
    PRINT 'Permissions granted to shifthandoveradmin for all databases';
END;

PRINT '';
PRINT '=====================================================';
PRINT 'SETUP COMPLETE!';
PRINT '=====================================================';
PRINT 'You can now run your automation scripts:';
PRINT '- python main.py (Task 1)';
PRINT '- python task2_inbound.py (Task 2)'; 
PRINT '- python task3_outbound.py (Task 3)';
PRINT '- python test_task1.py (Test Task 1)';
PRINT '- python test_task2_fixed.py (Test Task 2)';
PRINT '- python test_task3.py (Test Task 3)';
PRINT '=====================================================';

GO