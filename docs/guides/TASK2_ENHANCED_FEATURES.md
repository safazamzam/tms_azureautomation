# Task 2 Enhanced Features: Database Status Monitoring & Email Alerts

## 🚀 Overview

Task 2 has been enhanced with intelligent database status monitoring and proactive email notifications for handling scenarios where Batch Control Status or Bulk Plan Status records persist in non-processed/non-planned states.

### ✨ New Features

1. **15-Minute Maximum Wait Time** - Task 2 will monitor database status conditions for up to 15 minutes
2. **Batch Control Status Monitoring** - Waits for all ORDER_BATCH_CONTROL records to reach 'Processed' status  
3. **Bulk Plan Status Monitoring** - Waits for all order_bulk_plan_status records to reach 'planned' status
4. **Email Notifications** - Sends specific alerts when status conditions persist beyond timeout
5. **Enhanced Monitoring** - Comprehensive logging of retry attempts and status progression
6. **Graceful Degradation** - Continues operation and reports RED status when conditions not met

## 🔧 Configuration

### Environment Variables

Add these new environment variables to your `.env` file:

```bash
# Task 2 Timeout Settings
TASK2_MAX_WAIT_TIME=900                 # 15 minutes in seconds

# Email Configuration (shared with Task 1)
EMAIL_ENABLED=true                      # Set to 'false' to disable email notifications
EMAIL_USERNAME=your-email@company.com   # SMTP authentication username
EMAIL_PASSWORD=your-app-password        # SMTP authentication password (use app password)
EMAIL_FROM=automation@company.com       # From address for notifications
TEAM_EMAIL=team@company.com             # Team email address for alerts
SMTP_SERVER=smtp.office365.com          # SMTP server (default: Office 365)
SMTP_PORT=587                           # SMTP port (default: 587)
```

## 📊 How It Works

### Enhanced Workflow

```
1. Execute Standard Task 2 Validations
   ├── Count Validation (MyTR + Transportation)
   ├── RPA Status Validation
   └── Continue to Enhanced Validations
   ↓
2. Batch Control Status Monitor (15-minute timer)
   ├── Query: ORDER_BATCH_CONTROL WHERE STATUS != 'Processed'
   ├── Check every 60 seconds
   ├── Log progress and record counts
   └── Continue until count = 0 OR timeout
   ↓
3. Bulk Plan Status Monitor (15-minute timer)  
   ├── Query: order_bulk_plan_status WHERE status != 'planned'
   ├── Check every 60 seconds
   ├── Log progress and record counts
   └── Continue until count = 0 OR timeout
   ↓
4. Handle Results:
   ├── All Clear → Send GREEN status payload
   ├── Batch Issues → Send batch control alert email + RED payload
   ├── Bulk Plan Issues → Send bulk plan alert email + RED payload
   └── Both Issues → Send combined alert email + RED payload
   ↓
5. Send Final Payload to Endpoint
```

### Database Monitoring Logic

```sql
-- Batch Control Status Query
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND DIRECTION = 'INBOUND' 
AND STATUS != 'Processed'

-- Bulk Plan Status Query  
SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'INBOUND' 
AND status != 'planned'

-- Success Condition: Both queries return 0
```

## 📧 Email Notifications

### Batch Control Status Alert

**Subject:** `🚨 Task 2 Alert: Batch Control Status Issue - 2025-09-27`

**Content:**
```
Task 2 - Inbound Operations Alert

⚠️  BATCH CONTROL STATUS ISSUE: Non-processed records detected after timeout period.

📅 Business Date: 2025-09-27
⏱️  Wait Time: 15 minutes
❌ Non-Processed Records: 3

📊 Details:
• Table: ORDER_BATCH_CONTROL
• Expected Status: 'Processed'
• Issue: Found 3 records with status != 'Processed'
• Direction: INBOUND records only

🔍 Next Steps:
1. Check the batch processing job status
2. Review ORDER_BATCH_CONTROL table for failed batches
3. Investigate any processing delays or errors
4. Verify database connectivity and query execution

📊 System Status: Task 2 will report status as RED due to this validation failure.
```

### Bulk Plan Status Alert

**Subject:** `🚨 Task 2 Alert: Bulk Plan Status Issue - 2025-09-27`

**Content:**
```
Task 2 - Inbound Operations Alert

⚠️  BULK PLAN STATUS ISSUE: Non-planned records detected after timeout period.

📅 Business Date: 2025-09-27
⏱️  Wait Time: 15 minutes
❌ Non-Planned Records: 5

📊 Details:
• Table: order_bulk_plan_status
• Expected Status: 'planned'
• Issue: Found 5 records with status != 'planned'
• Direction: INBOUND records only

🔍 Next Steps:
1. Check the bulk plan generation job status
2. Review order_bulk_plan_status table for failed plans
3. Investigate any planning delays or errors
4. Verify OTM bulk plan service connectivity

📊 System Status: Task 2 will report status as RED due to this validation failure.
```

### Combined Alert (Both Issues)

**Subject:** `🚨 Task 2 Alert: Multiple Status Issues - 2025-09-27`

**Content:**
```
Task 2 - Inbound Operations Alert

⚠️  MULTIPLE STATUS ISSUES: Both Batch Control and Bulk Plan status issues detected.

📅 Business Date: 2025-09-27
⏱️  Wait Time: 15 minutes

❌ Issues Found:
• Batch Control (ORDER_BATCH_CONTROL): 3 non-'Processed' records
• Bulk Plan (order_bulk_plan_status): 5 non-'planned' records

🔍 Immediate Actions Required:
1. Check batch processing job status
2. Check bulk plan generation job status  
3. Review both tables for failed records
4. Investigate system-wide processing delays

📊 System Status: Task 2 will report status as RED due to multiple validation failures.
```

## 📋 Enhanced Logging

### Sample Log Output

```
2025-09-27 10:35:00 [INFO] 🔄 TASK 2: INBOUND OPERATIONS CHECK - ENHANCED
2025-09-27 10:35:00 [INFO] Maximum wait time: 15.0 minutes
2025-09-27 10:35:00 [INFO] Email notifications: Enabled

2025-09-27 10:35:01 [INFO] [DATE] Processing inbound data for date: 2025-09-27
2025-09-27 10:35:02 [INFO] [DATA] Collecting data counts from databases...
2025-09-27 10:35:03 [INFO] MyTR Dealer Return count: 150
2025-09-27 10:35:04 [INFO] MyTR Manual Orders count: 25
2025-09-27 10:35:05 [INFO] Transportation MyTR Total Orders count: 175

2025-09-27 10:35:06 [INFO] [STEP] Validation Step 3 - Batch Control Status (with 15-min timeout):
2025-09-27 10:35:06 [INFO] Starting batch control validation with 15.0 minute timeout

2025-09-27 10:35:07 [INFO] [RETRY 1] Checking batch control status... (Elapsed: 0.0 minutes)
2025-09-27 10:35:08 [WARNING] ⚠️  Found 5 non-'Processed' batch control records
2025-09-27 10:35:09 [INFO]    Waiting 60 seconds before next retry... (15.0 minutes remaining)

2025-09-27 10:36:09 [INFO] [RETRY 2] Checking batch control status... (Elapsed: 1.0 minutes)
2025-09-27 10:36:10 [WARNING] ⚠️  Found 2 non-'Processed' batch control records
2025-09-27 10:36:11 [INFO]    Waiting 60 seconds before next retry... (14.0 minutes remaining)

2025-09-27 10:37:11 [INFO] [RETRY 3] Checking batch control status... (Elapsed: 2.0 minutes)
2025-09-27 10:37:12 [INFO] ✅ Batch control validation passed! All records are 'Processed' (after 2.1 minutes)

2025-09-27 10:37:13 [INFO] [STEP] Validation Step 4 - Bulk Plan Status (with 15-min timeout):
2025-09-27 10:37:13 [INFO] Starting bulk plan validation with 15.0 minute timeout

2025-09-27 10:37:14 [INFO] [RETRY 1] Checking bulk plan status... (Elapsed: 0.0 minutes)
2025-09-27 10:37:15 [INFO] ✅ Bulk plan status validation passed! All records are 'planned' (after 0.1 minutes)

2025-09-27 10:37:16 [INFO] [OK] All validations passed! Collecting payload data...
2025-09-27 10:37:20 [INFO] [SEND] Task 2 payload constructed:
{
  "task": "Task2",
  "status_color": "GREEN",
  "mytr_orders_count": 150,
  "rpa_count": 175,
  "RPA_Inbound_Orders_timestamp": "10:15 AM",
  "MyTR_Orders_timestamp": "10:32 AM",
  "Transportation_Order_Service_timestamp": "10:35 AM",
  "Inbound_OTM_Bulk_Plan_Run_timestamp": "10:37 AM"
}
2025-09-27 10:37:21 [INFO] [OK] Task 2 completed successfully!
```

## 🎯 Payload Changes

### Enhanced Payload Structure

**Success Scenario (All Conditions Met):**
```json
{
  "task": "Task2",
  "status_color": "GREEN",
  "mytr_orders_count": 150,
  "rpa_count": 175,
  "RPA_Inbound_Orders_timestamp": "10:15 AM",
  "MyTR_Orders_timestamp": "10:32 AM",
  "Transportation_Order_Service_timestamp": "10:35 AM",
  "Inbound_OTM_Bulk_Plan_Run_timestamp": "10:37 AM"
}
```

**Failure Scenario (Status Issues Persist):**
```json
{
  "task": "Task2",
  "status_color": "RED",
  "validation_errors": [
    "Batch Control Status: Non-processed records found",
    "Bulk Plan Status: Non-planned records found"
  ],
  "mytr_orders_count": 150,
  "rpa_count": 175,
  "RPA_Inbound_Orders_timestamp": "10:15 AM",
  "MyTR_Orders_timestamp": "10:32 AM",
  "Transportation_Order_Service_timestamp": "10:35 AM",
  "Inbound_OTM_Bulk_Plan_Run_timestamp": "10:37 AM"
}
```

## ⚙️ Configuration Options

### Customizing Wait Time

Change the maximum wait time by setting the environment variable:

```bash
# 10 minutes
TASK2_MAX_WAIT_TIME=600

# 30 minutes  
TASK2_MAX_WAIT_TIME=1800

# 5 minutes (for testing)
TASK2_MAX_WAIT_TIME=300
```

### Retry Interval

The retry interval is currently fixed at 60 seconds. To modify this, you would need to update the code in the timeout validation methods.

## 🧪 Testing

### Local Testing

1. **Test Normal Flow:**
   ```bash
   # Run with normal timeout
   python src/main.py task2
   ```

2. **Test Timeout Scenarios:**
   ```bash
   # Set short timeout for testing
   export TASK2_MAX_WAIT_TIME=180  # 3 minutes
   
   # Run when database has non-processed/non-planned records
   python src/main.py task2
   ```

3. **Test Email Functionality:**
   ```bash
   # Ensure email credentials are configured
   export EMAIL_ENABLED=true
   export TEAM_EMAIL=your-team@company.com
   
   python src/main.py task2
   ```

## 🚨 Troubleshooting

### Database Issues

**Problem:** Timeout occurring too frequently
**Solutions:**
1. Increase `TASK2_MAX_WAIT_TIME` value
2. Check batch processing job performance
3. Verify database connectivity and performance
4. Review ORDER_BATCH_CONTROL and order_bulk_plan_status table indexes

**Problem:** False positives in status checking
**Solutions:**
1. Verify query date filtering is correct
2. Check INBOUND direction filtering
3. Review business date calculation logic
4. Confirm timezone settings match data timestamps

### Email Issues

**Problem:** Emails not sending for status alerts
**Solutions:**
1. Check SMTP credentials and server settings
2. Verify `EMAIL_ENABLED=true` is set
3. Test email connectivity manually
4. Check firewall rules for outbound SMTP

## 📈 Monitoring & Metrics

### Key Metrics to Monitor

1. **Batch Processing Time** - How long it takes for records to reach 'Processed' status
2. **Bulk Planning Time** - How long it takes for records to reach 'planned' status  
3. **Timeout Rate** - Percentage of executions that timeout
4. **Email Delivery Rate** - Success rate of alert notifications
5. **Status Condition Patterns** - Which conditions typically cause delays

### Log Analysis

Use these log patterns to monitor Task 2 performance:

```bash
# Find timeout occurrences
grep "Timeout reached" logs/task2_inbound.log

# Find validation timing
grep "validation passed" logs/task2_inbound.log

# Find status issues
grep "Non-processed records" logs/task2_inbound.log
grep "Non-planned records" logs/task2_inbound.log

# Find email sending results
grep "alert email sent" logs/task2_inbound.log
```

## 🔍 Database Queries for Manual Investigation

### Check Batch Control Status

```sql
-- View current batch control status
SELECT 
    BATCH_DATE,
    STATUS,
    COUNT(*) as record_count
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '2025-09-27'
AND DIRECTION = 'INBOUND'
GROUP BY BATCH_DATE, STATUS
ORDER BY STATUS;

-- Find specific non-processed records
SELECT 
    BATCH_ID,
    BATCH_DATE, 
    STATUS,
    RECORD_CREATE_TMS,
    RECORD_UPDATE_TMS
FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '2025-09-27'
AND DIRECTION = 'INBOUND' 
AND STATUS != 'Processed'
ORDER BY RECORD_CREATE_TMS;
```

### Check Bulk Plan Status

```sql
-- View current bulk plan status
SELECT 
    DATE(record_create_tms) as plan_date,
    status,
    COUNT(*) as record_count
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '2025-09-27'
AND direction = 'INBOUND'
GROUP BY DATE(record_create_tms), status
ORDER BY status;

-- Find specific non-planned records
SELECT 
    plan_id,
    record_create_tms,
    status,
    record_update_tms
FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '2025-09-27'
AND direction = 'INBOUND' 
AND status != 'planned'
ORDER BY record_create_tms;
```

## 🔄 Backward Compatibility

The enhanced Task 2 maintains full backward compatibility:

- Existing validations continue to work unchanged
- Default timeout of 15 minutes if not specified
- Email notifications are optional (disabled by default)
- Original payload format preserved for successful executions
- Legacy validation methods available for direct use

## 📝 Summary

Task 2 now provides:

✅ **Intelligent Status Monitoring** - 15-minute timeout for batch control and bulk plan status conditions  
✅ **Proactive Database Alerts** - Email notifications for persistent status issues  
✅ **Enhanced Logging** - Detailed progress tracking of status condition monitoring  
✅ **Flexible Configuration** - Customizable timeout and email settings  
✅ **Graceful Handling** - Continues operation with RED status when conditions not met  
✅ **Production Ready** - Comprehensive error handling and status monitoring

The system now proactively monitors critical database status conditions and alerts the team when processing delays occur, providing detailed visibility into inbound operation health.

## 🔗 Related Documentation

- `TASK1_ENHANCED_FEATURES.md` - Task 1 file monitoring enhancements
- `AZURE_DEPLOYMENT_GUIDE.md` - Azure deployment instructions
- `.env.template` - Complete configuration reference