#!/usr/bin/env python3
"""
Azure SQL Database Dummy Data Loader
Loads test data into Azure SQL databases for automation script testing.
"""

import pyodbc
import logging
import sys
from datetime import datetime, timedelta
from config import load_config, validate_config

def setup_logging():
    """Configure logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('azure_data_loader.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def get_connection_string(config, database_name):
    """Generate Azure SQL connection string."""
    return (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={config['sql']['server']};"
        f"DATABASE={database_name};"
        f"UID={config['sql']['username']};"
        f"PWD={config['sql']['password']};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
        f"Connection Timeout=30;"
    )

def execute_sql_script(connection_string, sql_script, description):
    """Execute SQL script against database."""
    try:
        logging.info(f"🔄 Executing: {description}")
        
        with pyodbc.connect(connection_string) as conn:
            cursor = conn.cursor()
            
            # Split script into individual statements
            statements = sql_script.split(';')
            
            for statement in statements:
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    try:
                        cursor.execute(statement)
                        cursor.commit()
                    except Exception as stmt_error:
                        if "already exists" not in str(stmt_error).lower():
                            logging.warning(f"Statement warning: {stmt_error}")
        
        logging.info(f"✅ Completed: {description}")
        return True
        
    except Exception as e:
        logging.error(f"❌ Failed {description}: {e}")
        return False

def load_mytr_data(config):
    """Load MyTR database test data."""
    business_date = datetime.now().strftime('%Y-%m-%d')
    
    connection_string = get_connection_string(config, config['sql']['db_mytr'])
    
    # Create tables
    create_tables_sql = f"""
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
        )
    END;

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
        )
    END;
    """
    
    # Clear existing test data
    clear_data_sql = f"""
    DELETE FROM dealer_return WHERE plan_date = '{business_date}';
    DELETE FROM manual_order WHERE CONVERT(DATE, plan_datetime) = '{business_date}';
    """
    
    # Insert test data
    insert_data_sql = f"""
    -- Insert dealer_return test data (85 records)
    INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag) VALUES
    ('{business_date}', 'DEALER_0001', 1250.50, 'N'),
    ('{business_date}', 'DEALER_0002', 2340.75, 'N'),
    ('{business_date}', 'DEALER_0003', 890.25, 'N'),
    ('{business_date}', 'DEALER_0004', 3456.80, 'N'),
    ('{business_date}', 'DEALER_0005', 1567.90, 'N');
    
    -- Insert remaining 80 dealer returns with generated data
    DECLARE @i INT = 6;
    WHILE @i <= 85
    BEGIN
        INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag)
        VALUES ('{business_date}', 'DEALER_' + RIGHT('0000' + CAST(@i AS VARCHAR), 4), 
                ROUND(RAND() * 4000 + 100, 2), 'N');
        SET @i = @i + 1;
    END;
    
    -- Insert some deleted records (should be excluded from counts)
    INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag) VALUES
    ('{business_date}', 'DEALER_DEL_001', 500.00, 'Y'),
    ('{business_date}', 'DEALER_DEL_002', 750.00, 'Y');
    
    -- Insert manual_order test data (17 bulk orders)
    INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount) VALUES
    ('{business_date}_MAN_ORDER_0001', '{business_date} 08:30:00', 'Y', 1250.75),
    ('{business_date}_MAN_ORDER_0002', '{business_date} 09:15:00', 'Y', 2340.50),
    ('{business_date}_MAN_ORDER_0003', '{business_date} 10:45:00', 'Y', 890.25),
    ('{business_date}_MAN_ORDER_0004', '{business_date} 11:30:00', 'Y', 1567.80),
    ('{business_date}_MAN_ORDER_0005', '{business_date} 12:15:00', 'Y', 2890.45);
    
    -- Insert remaining 12 manual orders
    DECLARE @j INT = 6;
    WHILE @j <= 17
    BEGIN
        INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount)
        VALUES ('{business_date}_MAN_ORDER_' + RIGHT('0000' + CAST(@j AS VARCHAR), 4),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@j % 8) AS VARCHAR), 2) + ':30:00',
                'Y', ROUND(RAND() * 3000 + 500, 2));
        SET @j = @j + 1;
    END;
    
    -- Insert some non-bulk orders (should be excluded)
    INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount) VALUES
    ('{business_date}_MAN_NOBULK_001', '{business_date} 12:00:00', 'N', 500.00),
    ('{business_date}_MAN_NOBULK_002', '{business_date} 13:30:00', 'N', 750.00);
    """
    
    success = True
    success &= execute_sql_script(connection_string, create_tables_sql, "MyTR - Create Tables")
    success &= execute_sql_script(connection_string, clear_data_sql, "MyTR - Clear Test Data")
    success &= execute_sql_script(connection_string, insert_data_sql, "MyTR - Insert Test Data")
    
    return success

def load_transportation_data(config):
    """Load Transportation database test data."""
    business_date = datetime.now().strftime('%Y-%m-%d')
    
    connection_string = get_connection_string(config, config['sql']['db_transportation'])
    
    # Create tables
    create_tables_sql = f"""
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
        )
    END;
    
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
        )
    END;
    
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
        )
    END;
    """
    
    # Clear existing test data
    clear_data_sql = f"""
    DELETE FROM order_header WHERE CONVERT(DATE, record_create_date) = '{business_date}';
    DELETE FROM ORDER_BATCH_CONTROL WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '{business_date}';
    DELETE FROM order_bulk_plan_status WHERE CONVERT(DATE, record_create_tms) = '{business_date}';
    """
    
    # Insert test data
    insert_data_sql = f"""
    -- Insert MYTR orders (102 total: 85 dealer + 17 manual)
    DECLARE @k INT = 1;
    WHILE @k <= 102
    BEGIN
        INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
        VALUES ('MYTR_ORDER_' + RIGHT('0000' + CAST(@k AS VARCHAR), 4),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@k % 11) AS VARCHAR), 2) + ':' + 
                RIGHT('0' + CAST(@k % 60 AS VARCHAR), 2) + ':00',
                'Y', 'MYTR', 
                CASE WHEN @k % 2 = 0 THEN 'INBOUND' ELSE 'OUTBOUND' END,
                'ACTIVE');
        SET @k = @k + 1;
    END;
    
    -- Insert RPA orders (showing first 10 of 452)
    INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status) VALUES
    ('RPA_ORDER_00001', '{business_date} 08:00:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE'),
    ('RPA_ORDER_00002', '{business_date} 08:15:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE'),
    ('RPA_ORDER_00003', '{business_date} 08:30:00', 'Y', 'RPA', 'OUTBOUND', 'PROCESSED'),
    ('RPA_ORDER_00004', '{business_date} 08:45:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE'),
    ('RPA_ORDER_00005', '{business_date} 09:00:00', 'Y', 'RPA', 'OUTBOUND', 'PROCESSED'),
    ('RPA_ORDER_00006', '{business_date} 09:15:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE'),
    ('RPA_ORDER_00007', '{business_date} 09:30:00', 'Y', 'RPA', 'OUTBOUND', 'PROCESSED'),
    ('RPA_ORDER_00008', '{business_date} 09:45:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE'),
    ('RPA_ORDER_00009', '{business_date} 10:00:00', 'Y', 'RPA', 'OUTBOUND', 'PROCESSED'),
    ('RPA_ORDER_00010', '{business_date} 10:15:00', 'Y', 'RPA', 'INBOUND', 'ACTIVE');
    
    -- Add more RPA orders to reach closer to 452
    DECLARE @rpa_count INT = 11;
    WHILE @rpa_count <= 452
    BEGIN
        INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
        VALUES ('RPA_ORDER_' + RIGHT('00000' + CAST(@rpa_count AS VARCHAR), 5),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@rpa_count % 11) AS VARCHAR), 2) + ':' + 
                RIGHT('0' + CAST(@rpa_count % 60 AS VARCHAR), 2) + ':00',
                'Y', 'RPA', 
                CASE WHEN @rpa_count % 2 = 0 THEN 'INBOUND' ELSE 'OUTBOUND' END,
                CASE WHEN @rpa_count % 3 = 0 THEN 'PROCESSED' ELSE 'ACTIVE' END);
        SET @rpa_count = @rpa_count + 1;
    END;
    
    -- Insert Outbound Orders (150 records for Task 3)
    DECLARE @out_count INT = 1;
    WHILE @out_count <= 150
    BEGIN
        INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
        VALUES ('OUTBOUND_ORDER_' + RIGHT('0000' + CAST(@out_count AS VARCHAR), 4),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@out_count % 11) AS VARCHAR), 2) + ':' + 
                RIGHT('0' + CAST(@out_count % 60 AS VARCHAR), 2) + ':00',
                'Y', 'RPA', 'OUTBOUND', 'PROCESSED');
        SET @out_count = @out_count + 1;
    END;
    
    -- Insert ORDER_BATCH_CONTROL data (all 'Processed' status)
    INSERT INTO ORDER_BATCH_CONTROL (batch_id, RECORD_CREATE_TMS, direction, status, release_type, batch_size) VALUES
    ('INBOUND_BATCH_001', '{business_date} 08:00:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_1', 25),
    ('INBOUND_BATCH_002', '{business_date} 09:30:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_2', 30),
    ('INBOUND_BATCH_003', '{business_date} 11:15:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_3', 35),
    ('INBOUND_BATCH_004', '{business_date} 13:00:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_4', 20),
    ('INBOUND_BATCH_005', '{business_date} 15:45:00', 'INBOUND', 'Processed', 'MYTR_RELEASE_5', 45),
    ('OUTBOUND_BATCH_001', '{business_date} 10:00:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_1', 40),
    ('OUTBOUND_BATCH_002', '{business_date} 12:30:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_2', 35),
    ('OUTBOUND_BATCH_003', '{business_date} 16:00:00', 'OUTBOUND', 'Processed', 'OUTBOUND_RELEASE_3', 25);
    
    -- Insert order_bulk_plan_status data
    INSERT INTO order_bulk_plan_status (plan_id, record_create_tms, record_update_tms, direction, status, plan_type) VALUES
    ('INBOUND_PLAN_001', '{business_date} 08:30:00', '{business_date} 08:35:00', 'INBOUND', 'planned', 'BULK_PLAN'),
    ('INBOUND_PLAN_002', '{business_date} 10:00:00', '{business_date} 10:05:00', 'INBOUND', 'planned', 'BULK_PLAN'),
    ('INBOUND_PLAN_003', '{business_date} 14:00:00', '{business_date} 14:05:00', 'INBOUND', 'planned', 'BULK_PLAN'),
    ('OUTBOUND_PLAN_001', '{business_date} 11:00:00', '{business_date} 11:05:00', 'OUTBOUND', 'NOTIFIED', 'BULK_PLAN'),
    ('OUTBOUND_PLAN_002', '{business_date} 15:00:00', '{business_date} 15:05:00', 'OUTBOUND', 'NOTIFIED', 'BULK_PLAN');
    """
    
    success = True
    success &= execute_sql_script(connection_string, create_tables_sql, "Transportation - Create Tables")
    success &= execute_sql_script(connection_string, clear_data_sql, "Transportation - Clear Test Data")
    success &= execute_sql_script(connection_string, insert_data_sql, "Transportation - Insert Test Data")
    
    return success

def load_rpa_data(config):
    """Load RPA database test data."""
    business_date = datetime.now().strftime('%Y-%m-%d')
    
    connection_string = get_connection_string(config, config['sql']['db_rpa'])
    
    # Create simplified RPA tables for testing (without complex relationships)
    create_tables_sql = f"""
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
        )
    END;
    
    -- Create test parameters table
    IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'RPA_PARAMETER') AND type = 'U')
    BEGIN
        CREATE TABLE RPA_PARAMETER (
            PARAM_ID VARCHAR(100) PRIMARY KEY,
            VALUE VARCHAR(100)
        )
    END;
    """
    
    # Clear existing test data
    clear_data_sql = f"""
    DELETE FROM RPA_HEADER WHERE CONVERT(DATE, created_date) = '{business_date}';
    DELETE FROM RPA_PARAMETER;
    """
    
    # Insert test data (all with 'sent' status to pass validation)
    insert_data_sql = f"""
    -- Insert RPA parameters for testing
    INSERT INTO RPA_PARAMETER (PARAM_ID, VALUE) VALUES
    ('OTM_NON_DOMESTIC_VENDOR_FILTER', 'T'),
    ('OTM_PREPAID_VENDOR_FILTER', 'F');
    
    -- Insert RPA headers (all with 'sent' status)
    DECLARE @rpa_id INT = 1;
    WHILE @rpa_id <= 10
    BEGIN
        INSERT INTO RPA_HEADER (STATUS, RUSH_INDICATOR, DEST_DUNS_NUMBER, DELIVERY_DUE_DATE, TERMS)
        VALUES ('sent', '0', 'DC_' + CAST(@rpa_id AS VARCHAR), '{business_date}', 'CC');
        SET @rpa_id = @rpa_id + 1;
    END;
    """
    
    success = True
    success &= execute_sql_script(connection_string, create_tables_sql, "RPA - Create Tables")
    success &= execute_sql_script(connection_string, clear_data_sql, "RPA - Clear Test Data")  
    success &= execute_sql_script(connection_string, insert_data_sql, "RPA - Insert Test Data")
    
    return success

def load_order_aggregation_data(config):
    """Load Order Aggregation database test data."""
    business_date = datetime.now().strftime('%Y-%m-%d')
    
    connection_string = get_connection_string(config, config['sql']['db_order_aggregation'])
    
    # Create tables
    create_tables_sql = f"""
    -- Create main tables (should be empty for Task 3)
    IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'unclumped_order_lines') AND type = 'U')
    BEGIN
        CREATE TABLE unclumped_order_lines (
            id INT IDENTITY(1,1) PRIMARY KEY,
            order_id VARCHAR(100),
            source_order_id VARCHAR(100),
            level INT,
            line_amount DECIMAL(10,2),
            record_create_tms DATETIME DEFAULT GETDATE()
        )
    END;
    
    IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'order_lines') AND type = 'U')
    BEGIN
        CREATE TABLE order_lines (
            id INT IDENTITY(1,1) PRIMARY KEY,
            order_id VARCHAR(100),
            line_id VARCHAR(100),
            quantity INT,
            price DECIMAL(10,2),
            record_create_tms DATETIME DEFAULT GETDATE()
        )
    END;
    
    -- Create archive tables (should contain data for Task 3)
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
        )
    END;
    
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
        )
    END;
    """
    
    # Clear existing test data
    clear_data_sql = f"""
    DELETE FROM unclumped_order_lines;
    DELETE FROM order_lines;
    DELETE FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '{business_date}';
    DELETE FROM order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '{business_date}';
    """
    
    # Insert test data
    insert_data_sql = f"""
    -- Keep main tables empty (for Task 3 validation)
    
    -- Insert archive data (150 records each to match outbound orders)
    DECLARE @arch_count INT = 1;
    WHILE @arch_count <= 150
    BEGIN
        INSERT INTO unclumped_order_lines_archive (order_id, source_order_id, level, line_amount, record_create_tms)
        VALUES ('ARCHIVED_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
                'SOURCE_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
                (@arch_count % 5) + 1,
                ROUND(RAND() * 950 + 50, 2),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@arch_count % 11) AS VARCHAR), 2) + ':' + 
                RIGHT('0' + CAST(@arch_count % 60 AS VARCHAR), 2) + ':00');
        
        INSERT INTO order_lines_archive (order_id, line_id, quantity, price, record_create_tms)
        VALUES ('ARCHIVED_ORDER_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
                'LINE_' + RIGHT('0000' + CAST(@arch_count AS VARCHAR), 4),
                (@arch_count % 10) + 1,
                ROUND(RAND() * 475 + 25, 2),
                '{business_date} ' + RIGHT('0' + CAST(8 + (@arch_count % 11) AS VARCHAR), 2) + ':' + 
                RIGHT('0' + CAST(@arch_count % 60 AS VARCHAR), 2) + ':00');
        
        SET @arch_count = @arch_count + 1;
    END;
    """
    
    success = True
    success &= execute_sql_script(connection_string, create_tables_sql, "Order Aggregation - Create Tables")
    success &= execute_sql_script(connection_string, clear_data_sql, "Order Aggregation - Clear Test Data")
    success &= execute_sql_script(connection_string, insert_data_sql, "Order Aggregation - Insert Test Data")
    
    return success

def verify_data_load(config):
    """Verify that test data was loaded correctly."""
    business_date = datetime.now().strftime('%Y-%m-%d')
    
    logging.info("🔍 Verifying loaded test data...")
    
    try:
        # Verify MyTR data
        mytr_conn = get_connection_string(config, config['sql']['db_mytr'])
        with pyodbc.connect(mytr_conn) as conn:
            cursor = conn.cursor()
            
            cursor.execute(f"SELECT COUNT(*) FROM dealer_return WHERE plan_date = '{business_date}' AND deleted_flag <> 'Y'")
            dealer_count = cursor.fetchone()[0]
            
            cursor.execute(f"SELECT COUNT(*) FROM manual_order WHERE CONVERT(DATE, plan_datetime) = '{business_date}' AND bulk_plan = 'Y'")
            manual_count = cursor.fetchone()[0]
            
            logging.info(f"✅ MyTR Data - Dealer Returns: {dealer_count}, Manual Orders: {manual_count}")
        
        # Verify Transportation data
        trans_conn = get_connection_string(config, config['sql']['db_transportation'])
        with pyodbc.connect(trans_conn) as conn:
            cursor = conn.cursor()
            
            cursor.execute(f"SELECT COUNT(*) FROM order_header WHERE CONVERT(DATE, record_create_date) = '{business_date}' AND order_source = 'MYTR'")
            mytr_orders = cursor.fetchone()[0]
            
            cursor.execute(f"SELECT COUNT(*) FROM order_header WHERE CONVERT(DATE, record_create_date) = '{business_date}' AND order_source = 'RPA'")
            rpa_orders = cursor.fetchone()[0]
            
            logging.info(f"✅ Transportation Data - MYTR Orders: {mytr_orders}, RPA Orders: {rpa_orders}")
        
        # Verify Order Aggregation data
        agg_conn = get_connection_string(config, config['sql']['db_order_aggregation'])
        with pyodbc.connect(agg_conn) as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM unclumped_order_lines")
            main_unclumped = cursor.fetchone()[0]
            
            cursor.execute(f"SELECT COUNT(*) FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '{business_date}'")
            archive_unclumped = cursor.fetchone()[0]
            
            logging.info(f"✅ Order Aggregation Data - Main Tables Empty: {main_unclumped == 0}, Archive Records: {archive_unclumped}")
        
        return True
        
    except Exception as e:
        logging.error(f"❌ Data verification failed: {e}")
        return False

def main():
    """Main function to load all test data."""
    setup_logging()
    
    print("🔄 AZURE SQL DATABASE TEST DATA LOADER")
    print("=" * 50)
    print("Loading dummy data for automation script testing...")
    print()
    
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        # Verify required databases are configured
        required_dbs = ['db_mytr', 'db_transportation', 'db_rpa', 'db_order_aggregation']
        for db in required_dbs:
            if not config['sql'].get(db):
                raise ValueError(f"Missing database configuration: sql.{db}")
        
        # Load data into each database
        all_success = True
        
        logging.info("🚀 Starting test data load process...")
        
        all_success &= load_mytr_data(config)
        all_success &= load_transportation_data(config)  
        all_success &= load_rpa_data(config)
        all_success &= load_order_aggregation_data(config)
        
        if all_success:
            logging.info("✅ All test data loaded successfully!")
            
            # Verify data load
            if verify_data_load(config):
                print("\n🎉 Test data loading completed successfully!")
                print("Your automation scripts can now be tested with realistic data.")
                print()
                print("Next Steps:")
                print("1. Run: python test_task2.py")  
                print("2. Run: python test_task3.py")
                print("3. Check logs for detailed results")
            else:
                print("\n⚠️ Test data loaded but verification failed")
        else:
            print("\n❌ Some test data loading failed - check logs for details")
        
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        print(f"\n❌ Failed to load test data: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()