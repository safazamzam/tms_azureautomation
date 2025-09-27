#!/usr/bin/env python3
"""
SQL Dummy Data Generator for Automation Testing
Generates comprehensive test data for all SQL tables used in the automation tasks.
"""

import sqlite3
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
import json


class DummyDataGenerator:
    """Generates dummy data for testing SQL queries in automation tasks."""
    
    def __init__(self, db_path: str = "dummy_automation_test.db"):
        """Initialize the dummy data generator."""
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.cursor = self.connection.cursor()
        self.setup_database()
        
    def setup_database(self):
        """Create all necessary tables with proper schema."""
        print("🏗️  Setting up database schema...")
        
        # MyTR Database Tables
        self.create_dealer_return_table()
        self.create_manual_order_table()
        
        # Transportation Database Tables  
        self.create_order_header_table()
        self.create_order_batch_control_table()
        self.create_order_bulk_plan_status_table()
        
        # RPA Database Tables
        self.create_rpa_status_table()
        
        # Order Aggregation Database Tables
        self.create_unclumped_order_lines_table()
        self.create_unclumped_order_lines_archive_table()
        self.create_order_lines_table()
        self.create_order_lines_archive_table()
        
        print("✅ Database schema created successfully!")
        
    def create_dealer_return_table(self):
        """Create dealer_return table (MyTR database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS dealer_return (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_date DATE NOT NULL,
            dealer_id VARCHAR(50),
            return_amount DECIMAL(10,2),
            deleted_flag CHAR(1) DEFAULT 'N',
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_manual_order_table(self):
        """Create manual_order table (MyTR database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS manual_order (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100),
            plan_datetime TIMESTAMP NOT NULL,
            bulk_plan CHAR(1) DEFAULT 'N',
            order_amount DECIMAL(10,2),
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_order_header_table(self):
        """Create order_header table (Transportation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_header (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100) UNIQUE,
            record_create_date TIMESTAMP NOT NULL,
            bulk_order_indicator CHAR(1) DEFAULT 'N',
            order_source VARCHAR(50),
            direction VARCHAR(20),
            status VARCHAR(50),
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_order_batch_control_table(self):
        """Create ORDER_BATCH_CONTROL table (Transportation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS ORDER_BATCH_CONTROL (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id VARCHAR(100),
            RECORD_CREATE_TMS TIMESTAMP NOT NULL,
            direction VARCHAR(20),
            status VARCHAR(50),
            release_type VARCHAR(100),
            batch_size INTEGER,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_order_bulk_plan_status_table(self):
        """Create order_bulk_plan_status table (Transportation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_bulk_plan_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id VARCHAR(100),
            record_create_tms TIMESTAMP NOT NULL,
            record_update_tms TIMESTAMP,
            direction VARCHAR(20),
            status VARCHAR(50),
            plan_type VARCHAR(50),
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_rpa_status_table(self):
        """Create rpa_status_table (RPA database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS rpa_status_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            process_id VARCHAR(100),
            record_date TIMESTAMP NOT NULL,
            status VARCHAR(50),
            message TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_unclumped_order_lines_table(self):
        """Create unclumped_order_lines table (Order Aggregation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS unclumped_order_lines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100),
            source_order_id VARCHAR(100),
            level INTEGER,
            line_amount DECIMAL(10,2),
            record_create_tms TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_unclumped_order_lines_archive_table(self):
        """Create unclumped_order_lines_archive table (Order Aggregation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS unclumped_order_lines_archive (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100),
            source_order_id VARCHAR(100),
            level INTEGER,
            line_amount DECIMAL(10,2),
            record_create_tms TIMESTAMP NOT NULL,
            archived_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_order_lines_table(self):
        """Create order_lines table (Order Aggregation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_lines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100),
            line_id VARCHAR(100),
            quantity INTEGER,
            price DECIMAL(10,2),
            record_create_tms TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def create_order_lines_archive_table(self):
        """Create order_lines_archive table (Order Aggregation database)."""
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_lines_archive (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id VARCHAR(100),
            line_id VARCHAR(100),
            quantity INTEGER,
            price DECIMAL(10,2),
            record_create_tms TIMESTAMP NOT NULL,
            archived_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
    def generate_test_data(self, business_date: str = "2025-09-26"):
        """Generate comprehensive test data for the given business date."""
        print(f"📊 Generating test data for business date: {business_date}")
        
        # Clear existing data
        self.clear_all_data()
        
        # Generate data for each table
        self.generate_dealer_return_data(business_date)
        self.generate_manual_order_data(business_date)
        self.generate_order_header_data(business_date)
        self.generate_order_batch_control_data(business_date)
        self.generate_order_bulk_plan_status_data(business_date)
        self.generate_rpa_status_data(business_date)
        self.generate_order_aggregation_data(business_date)
        
        # Commit all changes
        self.connection.commit()
        print("✅ Test data generation completed!")
        
    def clear_all_data(self):
        """Clear all existing data from tables."""
        tables = [
            'dealer_return', 'manual_order', 'order_header', 
            'ORDER_BATCH_CONTROL', 'order_bulk_plan_status',
            'rpa_status_table', 'unclumped_order_lines',
            'unclumped_order_lines_archive', 'order_lines', 'order_lines_archive'
        ]
        
        for table in tables:
            self.cursor.execute(f"DELETE FROM {table}")
            
    def generate_dealer_return_data(self, business_date: str):
        """Generate dealer_return test data."""
        print("  📋 Generating dealer_return data...")
        
        # Generate valid dealer returns (85 records as per test data)
        for i in range(85):
            self.cursor.execute("""
            INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag)
            VALUES (?, ?, ?, 'N')
            """, (
                business_date,
                f"DEALER_{str(i+1).zfill(4)}",
                round(random.uniform(100.0, 5000.0), 2)
            ))
            
        # Generate some deleted records (should be excluded)
        for i in range(10):
            self.cursor.execute("""
            INSERT INTO dealer_return (plan_date, dealer_id, return_amount, deleted_flag)
            VALUES (?, ?, ?, 'Y')
            """, (
                business_date,
                f"DEALER_DEL_{str(i+1).zfill(4)}",
                round(random.uniform(100.0, 5000.0), 2)
            ))
            
    def generate_manual_order_data(self, business_date: str):
        """Generate manual_order test data."""
        print("  📋 Generating manual_order data...")
        
        # Generate valid manual orders (17 records as per test data)
        for i in range(17):
            plan_datetime = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount)
            VALUES (?, ?, 'Y', ?)
            """, (
                f"MAN_ORDER_{str(i+1).zfill(4)}",
                plan_datetime,
                round(random.uniform(200.0, 3000.0), 2)
            ))
            
        # Generate some non-bulk orders (should be excluded)
        for i in range(5):
            plan_datetime = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO manual_order (order_id, plan_datetime, bulk_plan, order_amount)
            VALUES (?, ?, 'N', ?)
            """, (
                f"MAN_ORDER_NOBULK_{str(i+1).zfill(4)}",
                plan_datetime,
                round(random.uniform(200.0, 3000.0), 2)
            ))
            
    def generate_order_header_data(self, business_date: str):
        """Generate order_header test data."""
        print("  📋 Generating order_header data...")
        
        # MYTR Orders (should match dealer_return + manual_order = 102)
        for i in range(102):
            record_date = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
            VALUES (?, ?, 'Y', 'MYTR', ?, 'ACTIVE')
            """, (
                f"MYTR_ORDER_{str(i+1).zfill(4)}",
                record_date,
                random.choice(['INBOUND', 'OUTBOUND'])
            ))
            
        # RPA Orders (452 records as per test data)
        for i in range(452):
            record_date = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
            VALUES (?, ?, 'Y', 'RPA', ?, 'ACTIVE')
            """, (
                f"RPA_ORDER_{str(i+1).zfill(5)}",
                record_date,
                random.choice(['INBOUND', 'OUTBOUND'])
            ))
            
        # Outbound orders for Task 3 validation (excluding MYTR)
        for i in range(150):
            record_date = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO order_header (order_id, record_create_date, bulk_order_indicator, order_source, direction, status)
            VALUES (?, ?, 'Y', 'RPA', 'OUTBOUND', 'PROCESSED')
            """, (
                f"OUTBOUND_ORDER_{str(i+1).zfill(4)}",
                record_date
            ))
            
    def generate_order_batch_control_data(self, business_date: str):
        """Generate ORDER_BATCH_CONTROL test data."""
        print("  📋 Generating ORDER_BATCH_CONTROL data...")
        
        # Inbound batches - all 'Processed' for successful validation
        for i in range(5):
            create_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO ORDER_BATCH_CONTROL (batch_id, RECORD_CREATE_TMS, direction, status, release_type, batch_size)
            VALUES (?, ?, 'INBOUND', 'Processed', ?, ?)
            """, (
                f"INBOUND_BATCH_{str(i+1).zfill(3)}",
                create_time,
                f"MYTR_RELEASE_{i+1}",
                random.randint(10, 50)
            ))
            
        # Outbound batches - all 'Processed' for successful validation
        for i in range(3):
            create_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO ORDER_BATCH_CONTROL (batch_id, RECORD_CREATE_TMS, direction, status, release_type, batch_size)
            VALUES (?, ?, 'OUTBOUND', 'Processed', ?, ?)
            """, (
                f"OUTBOUND_BATCH_{str(i+1).zfill(3)}",
                create_time,
                f"OUTBOUND_RELEASE_{i+1}",
                random.randint(15, 40)
            ))
            
        # Add some test records for failure scenarios (commented out for successful tests)
        # self.cursor.execute("""
        # INSERT INTO ORDER_BATCH_CONTROL (batch_id, RECORD_CREATE_TMS, direction, status, release_type, batch_size)
        # VALUES ('FAILED_BATCH', ?, 'INBOUND', 'Failed', 'MYTR_FAILED', 0)
        # """, (f"{business_date} 10:00:00",))
            
    def generate_order_bulk_plan_status_data(self, business_date: str):
        """Generate order_bulk_plan_status test data."""
        print("  📋 Generating order_bulk_plan_status data...")
        
        # Inbound bulk plans - all 'planned' for successful validation
        for i in range(3):
            create_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            update_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO order_bulk_plan_status (plan_id, record_create_tms, record_update_tms, direction, status, plan_type)
            VALUES (?, ?, ?, 'INBOUND', 'planned', 'BULK_PLAN')
            """, (
                f"INBOUND_PLAN_{str(i+1).zfill(3)}",
                create_time,
                update_time
            ))
            
        # Outbound bulk plans - all 'NOTIFIED' for Task 3 validation
        for i in range(2):
            create_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            update_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO order_bulk_plan_status (plan_id, record_create_tms, record_update_tms, direction, status, plan_type)
            VALUES (?, ?, ?, 'OUTBOUND', 'NOTIFIED', 'BULK_PLAN')
            """, (
                f"OUTBOUND_PLAN_{str(i+1).zfill(3)}",
                create_time,
                update_time
            ))
            
    def generate_rpa_status_data(self, business_date: str):
        """Generate rpa_status_table test data."""
        print("  📋 Generating rpa_status_table data...")
        
        # All RPA processes with 'sent' status for successful validation
        for i in range(10):
            record_date = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            self.cursor.execute("""
            INSERT INTO rpa_status_table (process_id, record_date, status, message)
            VALUES (?, ?, 'sent', ?)
            """, (
                f"RPA_PROCESS_{str(i+1).zfill(3)}",
                record_date,
                f"Process {i+1} completed successfully"
            ))
            
        # Add some test records for failure scenarios (commented out for successful tests)
        # self.cursor.execute("""
        # INSERT INTO rpa_status_table (process_id, record_date, status, message)
        # VALUES ('RPA_FAILED', ?, 'failed', 'Process failed')
        # """, (f"{business_date} 15:00:00",))
            
    def generate_order_aggregation_data(self, business_date: str):
        """Generate order aggregation test data."""
        print("  📋 Generating order aggregation data...")
        
        # For successful Task 3 validation:
        # - unclumped_order_lines should be empty (0 records)
        # - order_lines should be empty (0 records)
        # - unclumped_order_lines_archive should have processed records (150)
        # - order_lines_archive should match order_header outbound count (150)
        
        # Archive tables should have processed data
        for i in range(150):
            create_time = f"{business_date} {random.randint(8, 18):02d}:{random.randint(0, 59):02d}:00"
            
            # unclumped_order_lines_archive
            self.cursor.execute("""
            INSERT INTO unclumped_order_lines_archive (order_id, source_order_id, level, line_amount, record_create_tms)
            VALUES (?, ?, ?, ?, ?)
            """, (
                f"ARCHIVED_ORDER_{str(i+1).zfill(4)}",
                f"SOURCE_ORDER_{str(i+1).zfill(4)}",
                random.randint(1, 5),
                round(random.uniform(50.0, 1000.0), 2),
                create_time
            ))
            
            # order_lines_archive (should match order_header outbound count)
            self.cursor.execute("""
            INSERT INTO order_lines_archive (order_id, line_id, quantity, price, record_create_tms)
            VALUES (?, ?, ?, ?, ?)
            """, (
                f"ARCHIVED_ORDER_{str(i+1).zfill(4)}",
                f"LINE_{str(i+1).zfill(4)}",
                random.randint(1, 10),
                round(random.uniform(25.0, 500.0), 2),
                create_time
            ))
            
        # Main tables should be empty for successful Task 3 validation
        # (No inserts into unclumped_order_lines and order_lines)
        
    def run_test_queries(self, business_date: str = "2025-09-26"):
        """Run all the SQL queries from the automation tasks to test results."""
        print(f"\n🧪 Running test queries for business date: {business_date}")
        
        test_results = {}
        
        # Task 2 Queries
        print("\n📋 TASK 2 QUERIES:")
        
        # MyTR Dealer Return count
        query = f"SELECT count(*) FROM dealer_return WHERE plan_date = '{business_date}' AND deleted_flag <> 'Y'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['mytr_dealer_return_count'] = result
        print(f"  MyTR Dealer Return count: {result}")
        
        # MyTR Manual Orders count
        query = f"SELECT count(*) FROM manual_order WHERE DATE(plan_datetime) = '{business_date}' AND bulk_plan = 'Y'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['mytr_manual_orders_count'] = result
        print(f"  MyTR Manual Orders count: {result}")
        
        # Transportation Total Orders count (MYTR)
        query = f"SELECT Count(*) FROM order_header WHERE DATE(record_create_date) = '{business_date}' AND bulk_order_indicator = 'Y' AND order_source = 'MYTR'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['transportation_mytr_total'] = result
        print(f"  Transportation MyTR Total count: {result}")
        
        # RPA Count
        query = f"SELECT Count(*) FROM order_header WHERE DATE(record_create_date) = '{business_date}' AND bulk_order_indicator = 'Y' AND order_source = 'RPA'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['rpa_count'] = result
        print(f"  RPA Orders count: {result}")
        
        # RPA Status validation (should be 0 for all 'sent')
        query = f"SELECT count(*) FROM rpa_status_table WHERE DATE(record_date) = '{business_date}' AND status != 'sent'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['rpa_non_sent_count'] = result
        print(f"  RPA Non-sent count: {result} (should be 0)")
        
        # Batch Control validation (should be 0 for all 'Processed')
        query = f"SELECT count(*) FROM ORDER_BATCH_CONTROL WHERE DATE(RECORD_CREATE_TMS) = '{business_date}' AND direction = 'INBOUND' AND status != 'Processed'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['batch_control_non_processed'] = result
        print(f"  Batch Control Non-processed count: {result} (should be 0)")
        
        # Bulk Plan validation (should be 0 for all 'planned')
        query = f"SELECT count(*) FROM order_bulk_plan_status WHERE DATE(record_create_tms) = '{business_date}' AND direction = 'INBOUND' AND status != 'planned'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['bulk_plan_non_planned'] = result
        print(f"  Bulk Plan Non-planned count: {result} (should be 0)")
        
        print("\n📋 TASK 3 QUERIES:")
        
        # Order Selector validation
        query = f"""
        SELECT count(*) FROM (
            SELECT DISTINCT source_order_id, level 
            FROM unclumped_order_lines_archive 
            WHERE DATE(record_create_tms) = '{business_date}'
        )
        """
        result = self.cursor.execute(query).fetchone()[0]
        test_results['order_selector_archive_count'] = result
        print(f"  Order Selector archive count: {result}")
        
        # Aggregation Service validation
        result1 = self.cursor.execute("SELECT count(*) FROM unclumped_order_lines").fetchone()[0]
        result2 = self.cursor.execute("SELECT count(*) FROM order_lines").fetchone()[0]
        test_results['unclumped_order_lines'] = result1
        test_results['order_lines'] = result2
        print(f"  Unclumped order lines: {result1} (should be 0)")
        print(f"  Order lines: {result2} (should be 0)")
        
        # Archive count matching
        query1 = f"SELECT count(DISTINCT order_id) FROM order_lines_archive WHERE DATE(record_create_tms) = '{business_date}'"
        result1 = self.cursor.execute(query1).fetchone()[0]
        query2 = f"SELECT count(*) FROM order_header WHERE DATE(record_create_date) = '{business_date}' AND direction = 'OUTBOUND' AND order_source != 'MYTR'"
        result2 = self.cursor.execute(query2).fetchone()[0]
        test_results['archive_order_lines_count'] = result1
        test_results['outbound_order_header_count'] = result2
        print(f"  Archive order lines count: {result1}")
        print(f"  Outbound order header count: {result2}")
        print(f"  Archive count match: {'✅ PASS' if result1 == result2 else '❌ FAIL'}")
        
        # Outbound Batch Control validation
        query = f"SELECT count(*) FROM ORDER_BATCH_CONTROL WHERE DATE(RECORD_CREATE_TMS) = '{business_date}' AND direction = 'OUTBOUND' AND status != 'Processed'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['outbound_batch_non_processed'] = result
        print(f"  Outbound Batch Non-processed count: {result} (should be 0)")
        
        # Outbound Bulk Plan validation
        query = f"SELECT count(*) FROM order_bulk_plan_status WHERE DATE(record_create_tms) = '{business_date}' AND status != 'NOTIFIED'"
        result = self.cursor.execute(query).fetchone()[0]
        test_results['bulk_plan_non_notified'] = result
        print(f"  Bulk Plan Non-notified count: {result} (should be 0)")
        
        return test_results
    
    def export_test_data(self, filename: str = "test_data_results.json"):
        """Export test results to JSON file."""
        business_date = "2025-09-26"
        test_results = self.run_test_queries(business_date)
        
        # Add validation results
        test_results['validations'] = {
            'task2_count_validation': test_results['mytr_dealer_return_count'] + test_results['mytr_manual_orders_count'] == test_results['transportation_mytr_total'],
            'task2_rpa_validation': test_results['rpa_non_sent_count'] == 0,
            'task2_batch_validation': test_results['batch_control_non_processed'] == 0,
            'task2_bulk_plan_validation': test_results['bulk_plan_non_planned'] == 0,
            'task3_aggregation_validation': test_results['unclumped_order_lines'] == 0 and test_results['order_lines'] == 0,
            'task3_archive_validation': test_results['archive_order_lines_count'] == test_results['outbound_order_header_count'],
            'task3_outbound_batch_validation': test_results['outbound_batch_non_processed'] == 0,
            'task3_bulk_plan_validation': test_results['bulk_plan_non_notified'] == 0
        }
        
        with open(filename, 'w') as f:
            json.dump(test_results, f, indent=2)
            
        print(f"\n📄 Test results exported to: {filename}")
        
    def close(self):
        """Close database connection."""
        self.connection.close()


def main():
    """Main function to generate dummy data and run tests."""
    print("🎯 SQL Dummy Data Generator for Automation Testing")
    print("=" * 60)
    
    # Initialize generator
    generator = DummyDataGenerator()
    
    try:
        # Generate test data
        business_date = "2025-09-26"  # Use current test date
        generator.generate_test_data(business_date)
        
        # Run test queries and show results
        test_results = generator.run_test_queries(business_date)
        
        # Export results
        generator.export_test_data()
        
        print("\n" + "=" * 60)
        print("🎉 Dummy data generation and testing completed successfully!")
        print(f"📂 Database created at: {generator.db_path}")
        print("📄 Test results exported to: test_data_results.json")
        print("\n💡 You can now use this database to test your SQL queries!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        generator.close()


if __name__ == "__main__":
    main()