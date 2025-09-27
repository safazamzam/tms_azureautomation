# Database Verification Guide

Since Azure SQL Database doesn't support the `USE` statement to switch between databases, you need to run separate verification scripts for each database.

## How to Run Verification Scripts

### 1. Connect to Each Database Separately

You'll need to run these scripts by connecting to each database individually:

#### MyTR Database
- **Connect to:** `tms-otm-mytr-db`
- **Run script:** `verify_mytr_database.sql`
- **Validates:** Dealer returns (85), Manual orders (17)

#### Transportation Database  
- **Connect to:** `tms-otm-trasportation-order-db`
- **Run script:** `verify_transportation_database.sql`
- **Validates:** Transportation totals (102), Batch control, Bulk plan status

#### RPA Database
- **Connect to:** `tms-otm-rpa-db`
- **Run script:** `verify_rpa_database.sql`
- **Validates:** RPA orders (452), Order status breakdown

#### Order Aggregation Database
- **Connect to:** `tms-otm-order-aggregation-db`
- **Run script:** `verify_order_aggregation_database.sql`
- **Validates:** Order processing flow, Archive integrity, Processing timestamps

## Expected Results Summary

### Task 2 Validation (Inbound Processing)
- **Dealer Returns:** 85 per day
- **Manual Orders:** 17 per day  
- **Transportation Total:** 102 per day (85 + 17)
- **RPA Orders:** 452 per day

### Task 3 Validation (Outbound Processing)
- **Order Selector Records:** > 0 (should have records to process)
- **Main Tables Empty:** YES (all records processed and archived)
- **Archive Counts Match:** YES (data integrity maintained)
- **Outbound Batches:** > 0 (processed and notified)

## Running Order

1. **First:** Run `automation_database_setup.sql` (if not already done)
2. **Then:** Run verification scripts for each database:
   - `verify_mytr_database.sql`
   - `verify_transportation_database.sql`
   - `verify_rpa_database.sql`
   - `verify_order_aggregation_database.sql`

## Sample Connection Strings

If using Azure SQL Database, your connection strings should be:

```
Server: shift-handover-db.database.windows.net
Database: tms-otm-mytr-db (or respective database name)
Authentication: SQL Server Authentication
Username: [your username]
Password: [your password]
```

## Quick Test Commands

After database setup, test your automation scripts:

```powershell
# Test with enhanced SQL logging
python task2_inbound.py

# Test outbound processing  
python task3_outbound.py

# Test complete workflow
python main.py
```

## Troubleshooting

### If verification shows unexpected counts:
1. Check if `automation_database_setup.sql` completed successfully
2. Verify you're connected to the correct database
3. Check if test data was generated for the correct date
4. Review any error messages in the script output

### If timestamps are NULL:
- This indicates no data for the current date
- Check if test data exists: `SELECT COUNT(*) FROM [table] WHERE CONVERT(DATE, [date_column]) = CAST(GETDATE() AS DATE)`

### If main tables are not empty (Task 3):
- This indicates processing is incomplete
- Check for errors in the order aggregation process
- Review the order processing workflow

## Understanding the Output

Each script provides:
- **Table existence check:** Confirms required tables are present
- **Data counts:** Shows actual vs expected record counts
- **Sample records:** Displays sample data for verification
- **Timestamps:** Shows processing times for debugging
- **Status summary:** Overall PASS/REVIEW status

The scripts are designed to mirror exactly what your automation scripts query, so successful verification means your automation will work correctly!