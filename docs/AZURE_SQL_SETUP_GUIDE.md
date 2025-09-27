# Azure SQL Database Setup Guide

The original `automation_database_setup.sql` script was designed for SQL Server (on-premises) and won't work with Azure SQL Database due to:
- `USE` statement restrictions
- Database creation limitations  
- Permission requirements

## Fixed: Separate Database Scripts

I've created **4 individual scripts** that work with Azure SQL Database:

### 1. MyTR Database Setup
**File:** `setup_mytr_database.sql`
**Connect to:** `tms-otm-mytr-db`
**Creates:** 
- `DEALER_RETURN` table (85 records/day)
- `ORDER_HEADER` table (17 manual + 25 auto orders/day)

### 2. Transportation Database Setup  
**File:** `setup_transportation_database.sql`
**Connect to:** `tms-otm-trasportation-order-db`
**Creates:**
- `ORDER_BATCH_CONTROL` table (batch processing records)
- `order_bulk_plan_status` table (bulk plan status)

### 3. RPA Database Setup
**File:** `setup_rpa_database.sql`
**Connect to:** `tms-otm-rpa-db`
**Creates:**
- `RPA_ORDER_STATUS` table (452 orders/day with status distribution)
- `RPA_ORDER_DETAILS` table (order line items)

### 4. Order Aggregation Database Setup
**File:** `setup_order_aggregation_database.sql`  
**Connect to:** `tms-otm-order-aggregation-db`
**Creates:**
- Main processing tables: `UNCLUMPED_ORDER_LINES`, `ORDER_LINES`
- Archive tables: `unclumped_order_lines_archive`, `order_lines_archive`, `ORDER_LINES_HEADER_ARCHIVE`

## How to Run (Step by Step)

### Prerequisites
1. Azure SQL Server: `shift-handover-db.database.windows.net`
2. 4 databases already created:
   - `tms-otm-mytr-db`
   - `tms-otm-trasportation-order-db`
   - `tms-otm-rpa-db`  
   - `tms-otm-order-aggregation-db`
3. Valid SQL Server authentication credentials

### Execution Steps

#### Step 1: Setup MyTR Database
```sql
-- Connect to: tms-otm-mytr-db
-- Execute: setup_mytr_database.sql
-- Expected output: 595 dealer returns, 119 manual orders across 7 days
-- Today's data: 85 dealer returns, 17 manual orders
```

#### Step 2: Setup Transportation Database
```sql
-- Connect to: tms-otm-trasportation-order-db  
-- Execute: setup_transportation_database.sql
-- Expected output: 28 batch records, 14 bulk plan records across 7 days
-- Today's data: 102 inbound MyTR orders (85 + 17)
```

#### Step 3: Setup RPA Database
```sql
-- Connect to: tms-otm-rpa-db
-- Execute: setup_rpa_database.sql
-- Expected output: 3164 RPA orders across 7 days (452/day)
-- Status distribution: 90% sent, 5% pending, 3% processing, 2% error
```

#### Step 4: Setup Order Aggregation Database
```sql
-- Connect to: tms-otm-order-aggregation-db
-- Execute: setup_order_aggregation_database.sql
-- Expected output: ~4200 archive records, 150 order headers/day
-- Test data: 3 unprocessed records for Task 3 testing
```

## Connection Method

### Using SQL Server Management Studio (SSMS)
1. **Server:** `shift-handover-db.database.windows.net`
2. **Authentication:** SQL Server Authentication
3. **Database:** Select specific database (e.g., `tms-otm-mytr-db`)
4. **Execute:** Run the corresponding setup script

### Using Azure Data Studio
1. **Connection type:** Microsoft SQL Server
2. **Server:** `shift-handover-db.database.windows.net`
3. **Database:** Select specific database
4. **Authentication type:** SQL Login
5. **Execute:** Run the corresponding setup script

### Using sqlcmd (Command Line)
```powershell
# Example for MyTR database
sqlcmd -S shift-handover-db.database.windows.net -d tms-otm-mytr-db -U [username] -P [password] -i setup_mytr_database.sql
```

## Expected Results

### After All Scripts Complete:

#### Task 2 Validation Data (Daily):
- ✅ **Dealer Returns:** 85
- ✅ **Manual Orders:** 17  
- ✅ **Transportation Total:** 102 (85 + 17)
- ✅ **RPA Orders (sent):** ~407 (90% of 452)

#### Task 3 Processing Data:
- ✅ **Archive Records:** ~600 unclumped lines per day
- ✅ **Main Tables:** 5 test records for processing
- ✅ **Order Headers:** 150 per day
- ✅ **Data Integrity:** Archive counts match header totals

## Verification

After running all setup scripts, use the verification scripts:
1. `verify_mytr_database.sql` → Connect to `tms-otm-mytr-db`
2. `verify_transportation_database.sql` → Connect to `tms-otm-trasportation-order-db`  
3. `verify_rpa_database.sql` → Connect to `tms-otm-rpa-db`
4. `verify_order_aggregation_database.sql` → Connect to `tms-otm-order-aggregation-db`

## Testing Your Automation

After database setup:
```powershell
# Test individual scripts with real data
python task2_inbound.py     # Uses MyTR, Transportation, RPA data
python task3_outbound.py    # Uses Order Aggregation, Transportation data  
python main.py              # Full automation workflow
```

## Troubleshooting

### Common Issues:
1. **Permission Denied:** Ensure your user has `db_owner` or sufficient permissions on each database
2. **Connection Timeout:** Add connection timeout parameter: `;Connection Timeout=30`
3. **Database Not Found:** Verify database names match exactly (case-sensitive)
4. **Script Errors:** Run scripts one at a time, check each completion message

### Success Indicators:
- Each script prints "setup complete" message
- Verification scripts show expected counts
- No error messages during execution
- Automation scripts run without database connection errors

Your database environment is now ready for comprehensive automation testing!