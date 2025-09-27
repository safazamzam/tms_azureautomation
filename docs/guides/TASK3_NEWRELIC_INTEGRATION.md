# Task 3 New Relic Integration Guide

## Overview

Task 3 has been updated to include a **prerequisite New Relic check** before proceeding with database validations. This ensures that orderlines processing has completed before validating outbound operations.

## Updated Workflow

### Step 0: New Relic Orderlines Completion Check (NEW)
1. **Query New Relic Logs**: Task 3 now queries New Relic for orderlines completion
2. **Expected Message Pattern**: 
   - Log Level: `INFO`
   - Message contains: `receiveQueueMessage` AND `Total Orderlines in File`
   - Full expected pattern: `MethodName : receiveQueueMessage | Total Orderlines in File`
3. **Retry Logic**: 
   - Retries every **5 minutes** if orderlines completion not found
   - Continues retrying until expected message is found
   - Configurable max wait time (default: unlimited)

### Steps 1-6: Database Validations (Existing)
Only executed **after** New Relic confirmation:
- Order Selector validation
- Aggregation Service validation  
- Archive Count Match validation
- Outbound Batch Control validation
- Bulk Plan Status validation
- OTM Bulk Plan File validation

## Configuration

### Environment Variables
```bash
# New Relic settings
NEWRELIC_ACCOUNT_ID=your_account_id
NEWRELIC_API_KEY=your_api_key

# Retry settings  
NEWRELIC_RETRY_INTERVAL=300        # 5 minutes between retries
NEWRELIC_MAX_WAIT_TIME=0          # 0 = unlimited wait time
```

### New Relic Query
```sql
SELECT `level`, `message` 
FROM Log 
WHERE allColumnSearch('Total Orderlines in File', insensitive: true) 
  AND allColumnSearch('receiveQueueMessage', insensitive: true) 
  AND level='INFO' 
SINCE today
```

## Task 3 Execution Flow

```
12:35 PM IST - Task 3 Scheduled Start
│
├─ Check if after Task 3 cutoff time
├─ Get business date
│
├─ Step 0: NEW RELIC CHECK (PREREQUISITE)
│  ├─ Query New Relic logs for orderlines completion  
│  ├─ Look for pattern: "MethodName : receiveQueueMessage | Total Orderlines in File"
│  ├─ If NOT found:
│  │  ├─ Wait 5 minutes
│  │  └─ Retry (continues until found)
│  └─ If found: ✅ Proceed to database validations
│
├─ Step 1-6: DATABASE VALIDATIONS (Only after New Relic success)
│  ├─ Order Selector validation
│  ├─ Aggregation Service validation
│  ├─ Archive Count Match validation  
│  ├─ Outbound Batch Control validation
│  ├─ Bulk Plan Status validation
│  └─ OTM Bulk Plan File validation
│
├─ Collect all timestamps (Task 2 + Task 3)
├─ Construct payload with GREEN status
└─ Send to webhook endpoint
```

## Key Changes Made

### 1. Added NewRelicMonitor Class
- Copied from Task 1 for consistent New Relic API handling
- Includes GraphQL query execution for NRQL queries
- Error handling for API failures

### 2. Updated Task3OutboundChecker
- Added `newrelic_monitor` initialization
- Added `check_newrelic_orderlines_completion()` method with retry logic
- Updated `run_task3()` to check New Relic first

### 3. Query Configuration  
- Added `NEWRELIC_ORDERLINES_COMPLETION_QUERY` to `task3_queries.py`
- Integrated with existing query manager system

### 4. Enhanced Error Handling
- Graceful handling of New Relic API failures
- Detailed logging for troubleshooting
- Clear success/failure messaging

## Running Task 3

### Manual Execution
```bash
# Run Task 3 individually
python src/main.py task3

# Or using batch file
run.bat task3
```

### Scheduler Mode
```bash  
# Run scheduler (includes Task 3 at 12:35 PM IST)
python src/main.py scheduler
```

## Monitoring & Troubleshooting

### Success Indicators
```
[CHECK] Checking New Relic for 'Total Orderlines in File' completion...
[ATTEMPT 1] Checking New Relic logs...
[SUCCESS] ✅ Found 'Total Orderlines in File' completion message!
[OK] Expected pattern found: MethodName : receiveQueueMessage | Total Orderlines in File
[OK] New Relic orderlines completion confirmed! Proceeding with validations...
```

### Retry Indicators  
```
[WAIT] Orderlines completion not found. Waiting 5.0 minutes before retry...
[INFO] Elapsed time: 5.1 minutes
[ATTEMPT 2] Checking New Relic logs...
```

### Error Indicators
```
[ERROR] New Relic orderlines completion check failed - stopping Task 3
[TIMEOUT] ❌ Max wait time of 1800 seconds exceeded
```

## Benefits

1. **Ensures Proper Sequencing**: Database validations only run after orderlines processing completion
2. **Prevents False Negatives**: Avoids checking database before data is fully processed  
3. **Automatic Retry**: No manual intervention needed - waits for completion automatically
4. **Configurable**: Retry intervals and timeouts can be adjusted via environment variables
5. **Detailed Logging**: Clear visibility into New Relic check progress and results

## Testing

Use the provided test script to verify integration:
```bash
python test_task3_newrelic.py
```

Expected output shows successful New Relic monitor initialization and query retrieval.