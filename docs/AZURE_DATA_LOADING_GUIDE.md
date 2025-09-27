# Azure SQL Database Test Data Loading Guide

## Overview
This guide shows you how to load dummy test data into your Azure SQL databases for testing your automation scripts.

## Prerequisites
- Access to your Azure SQL Server
- SQL Server Management Studio (SSMS) or Azure Data Studio
- Your database connection details from config.json

## Option 1: Direct SQL Script Execution (Recommended)

### Step 1: Update the Test Date
1. Open `azure_sql_test_data.sql`
2. Update the first line: `DECLARE @business_date DATE = '2025-09-26';`
3. Change the date to today's date or your desired test date

### Step 2: Run in Each Database

#### A. Connect to MyTR Database
1. Connect to your Azure SQL Server
2. Select your MyTR database (`tms-otm-mytr-db` or equivalent)
3. Copy and execute **SECTION A** from the SQL script
4. Verify results show: 85 dealer returns, 17 manual orders

#### B. Connect to Transportation Database  
1. Switch to Transportation database (`tms-otm-transportation-order-db`)
2. Copy and execute **SECTION B** from the SQL script
3. Verify results show: 102 MYTR orders, 452 RPA orders, 150 outbound orders

#### C. Connect to RPA Database
1. Switch to RPA database (`tms-otm-rpa-db`)
2. Copy and execute **SECTION C** from the SQL script  
3. Verify results show: 10 records with "sent" status, 0 non-sent records

#### D. Connect to Order Aggregation Database
1. Switch to Order Aggregation database (`tms-otm-order-aggregation-db`)
2. Copy and execute **SECTION D** from the SQL script
3. Verify results show: Empty main tables, 150 archive records each

## Option 2: Python Automated Loading (If pyodbc works)

### Step 1: Install Dependencies
```bash
pip install pyodbc
```

### Step 2: Run the Loader
```bash
cd "c:\Users\SajidMohammad\OneDrive - EPAM\automation"
python load_azure_test_data.py
```

This will automatically:
- Connect to all 4 databases
- Create tables if they don't exist
- Load test data with proper counts
- Verify the data was loaded correctly

## Option 3: Azure Portal Query Editor

If you don't have SSMS, you can use Azure Portal:

1. Go to Azure Portal → SQL Databases
2. Select each database
3. Click "Query editor (preview)"
4. Log in with your credentials
5. Copy and paste the appropriate section for each database
6. Execute the queries

## Expected Test Results

After loading the data, your automation scripts should find:

### Task 2 Expected Results:
```
✅ MyTR Dealer Return count: 85
✅ MyTR Manual Orders count: 17  
✅ Transportation MyTR Total Orders count: 102
✅ RPA Orders count: 452
✅ RPA status validation: 0 non-sent records (passes)
✅ Batch control validation: All 'Processed' (passes)
✅ Bulk plan validation: All 'planned' for inbound (passes)
```

### Task 3 Expected Results:
```
✅ Order Selector validation: 150 archived records (passes)
✅ Aggregation Service validation: 0 main table records (passes)
✅ Archive count matching: 150 archive = 150 outbound headers (passes)
✅ Batch control validation: All 'Processed' for outbound (passes)
✅ Bulk plan validation: All 'NOTIFIED' for outbound (passes)
```

## Testing Your Scripts

Once data is loaded, test your automation:

### Test Task 2:
```bash
python test_task2.py
```

### Test Task 3:
```bash  
python test_task3.py
```

### Test All Tasks:
```bash
python test_all_tasks.py
```

## Troubleshooting

### Connection Issues:
- Verify your `config.json` has correct Azure SQL connection details
- Check firewall rules allow your IP address
- Ensure Azure SQL user has proper permissions

### Permission Issues:
- Your SQL user needs CREATE TABLE, INSERT, DELETE permissions
- For production, work with DBA to create tables first

### Data Verification:
Run these queries to verify data was loaded:

```sql
-- Check MyTR data
SELECT COUNT(*) as DealerReturns FROM dealer_return WHERE plan_date = '2025-09-26' AND deleted_flag <> 'Y';
SELECT COUNT(*) as ManualOrders FROM manual_order WHERE CONVERT(DATE, plan_datetime) = '2025-09-26' AND bulk_plan = 'Y';

-- Check Transportation data  
SELECT COUNT(*) as MytrOrders FROM order_header WHERE CONVERT(DATE, record_create_date) = '2025-09-26' AND order_source = 'MYTR';
SELECT COUNT(*) as RpaOrders FROM order_header WHERE CONVERT(DATE, record_create_date) = '2025-09-26' AND order_source = 'RPA';

-- Check RPA status
SELECT COUNT(*) as NonSentCount FROM RPA_HEADER WHERE LOWER(STATUS) != 'sent';

-- Check Order Aggregation
SELECT COUNT(*) as MainTables FROM unclumped_order_lines;
SELECT COUNT(*) as ArchiveRecords FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '2025-09-26';
```

## Clean Up Test Data

To remove test data after testing:

```sql
-- Clean up test data (replace date as needed)
DELETE FROM dealer_return WHERE plan_date = '2025-09-26';
DELETE FROM manual_order WHERE CONVERT(DATE, plan_datetime) = '2025-09-26';
DELETE FROM order_header WHERE CONVERT(DATE, record_create_date) = '2025-09-26';
DELETE FROM ORDER_BATCH_CONTROL WHERE CONVERT(DATE, RECORD_CREATE_TMS) = '2025-09-26';
DELETE FROM order_bulk_plan_status WHERE CONVERT(DATE, record_create_tms) = '2025-09-26';
DELETE FROM RPA_HEADER WHERE CONVERT(DATE, created_date) = '2025-09-26';
DELETE FROM unclumped_order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '2025-09-26';
DELETE FROM order_lines_archive WHERE CONVERT(DATE, record_create_tms) = '2025-09-26';
```

## Next Steps

1. Load the test data using your preferred method
2. Run your automation scripts with `python task2_inbound.py` and `python task3_outbound.py`
3. Check the logs to verify everything works correctly
4. Adjust any configuration as needed
5. Schedule the scripts for production use

Your automation system is now ready for testing with realistic data! 🎉