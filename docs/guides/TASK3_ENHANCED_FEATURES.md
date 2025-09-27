# Task 3 Enhanced Features - Documentation

## Overview

Task 3 has been enhanced with timeout-based monitoring and email notification capabilities for three critical validation steps:

1. **New Relic Orderlines Completion Check** (15-minute timeout)
2. **Outbound Batch Control Status Validation** (15-minute timeout)  
3. **Bulk Plan Status Validation** (20-minute timeout)

## Enhanced Features

### 🕐 Timeout Logic

Each critical validation step now includes intelligent timeout monitoring:

- **Retry Interval**: 60 seconds (checks every minute)
- **Progress Tracking**: Real-time elapsed time and remaining time display
- **Email Alerts**: Automatic notifications when timeouts are reached

### 📧 Email Notifications

The system sends detailed HTML email alerts for:
- New Relic orderlines completion timeouts
- Outbound batch control validation timeouts
- Bulk plan status validation timeouts
- Combined alerts for multiple timeout issues

### 🔄 Validation Flow

```
Task 3 Enhanced Flow:
┌─────────────────────────────────────┐
│ Step 0: New Relic Orderlines Check  │
│ Timeout: 15 minutes                 │ ⚠️ BLOCKER - Stops task if timeout
└─────────────────────────────────────┘
                   │
                   ✅ Success
                   ▼
┌─────────────────────────────────────┐
│ Steps 1-3: Standard Validations    │
│ • Order Selector                    │
│ • Aggregation Service               │
│ • Archive Count Match               │
└─────────────────────────────────────┘
                   │
                   ✅ Continue
                   ▼
┌─────────────────────────────────────┐
│ Step 4: Outbound Batch Control     │
│ Timeout: 15 minutes                 │ ⚠️ WARNING - Sends alert, continues
└─────────────────────────────────────┘
                   │
                   ✅ Continue
                   ▼
┌─────────────────────────────────────┐
│ Step 5: Bulk Plan Status            │
│ Timeout: 20 minutes                 │ ⚠️ WARNING - Sends alert, continues
└─────────────────────────────────────┘
                   │
                   ✅ Continue
                   ▼
┌─────────────────────────────────────┐
│ Step 6: OTM Bulk Plan File          │
│ Standard validation                 │
└─────────────────────────────────────┘
```

## Configuration

### Environment Variables (.env)

```bash
# Task 3 Timeout Configuration
TASK3_CUTOFF_TIME=12:35                         # Task execution time
TASK3_NEWRELIC_MAX_WAIT_TIME=900               # New Relic timeout (15 minutes)
TASK3_BATCH_CONTROL_MAX_WAIT_TIME=900          # Batch control timeout (15 minutes)
TASK3_BULK_PLAN_MAX_WAIT_TIME=1200             # Bulk plan timeout (20 minutes)

# Email Configuration
EMAIL_ENABLED=true                              # Enable/disable notifications
EMAIL_USERNAME=your-email@company.com          # SMTP username
EMAIL_PASSWORD=your-app-password               # SMTP password
EMAIL_FROM=automation@company.com              # From address
TEAM_EMAIL=team@company.com                    # Alert recipient
SMTP_SERVER=smtp.office365.com                 # SMTP server
SMTP_PORT=587                                   # SMTP port
```

### Configuration Structure (config.py)

```python
'task3': {
    'cutoff_time': '12:35',
    'newrelic_max_wait_time': 900,      # 15 minutes in seconds
    'batch_control_max_wait_time': 900, # 15 minutes in seconds
    'bulk_plan_max_wait_time': 1200     # 20 minutes in seconds
}
```

## Validation Details

### 1. New Relic Orderlines Completion Check

**Purpose**: Verify that orderlines processing is complete before proceeding
**Timeout**: 15 minutes
**Behavior**: BLOCKS task execution if timeout reached

**Query Pattern**: 
```sql
NEWRELIC_ORDERLINES_COMPLETION_QUERY = """
SELECT `level`, `message` 
FROM Log 
WHERE allColumnSearch('Total Orderlines in File', insensitive: true) 
  AND allColumnSearch('receiveQueueMessage', insensitive: true) 
  AND level='INFO' 
SINCE today
"""
```

**Success Condition**: Find log message containing:
- `receiveQueueMessage` AND
- `Total Orderlines in File` AND  
- `level='INFO'`

### 2. Outbound Batch Control Validation

**Purpose**: Ensure all outbound batch records are processed
**Timeout**: 15 minutes
**Behavior**: CONTINUES with warning if timeout reached

**Query**: 
```sql
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '{business_date}' 
AND DIRECTION = 'OUTBOUND' 
AND STATUS != 'Processed'
```

**Success Condition**: Query returns 0 records

### 3. Bulk Plan Status Validation

**Purpose**: Ensure all outbound bulk plan records are notified
**Timeout**: 20 minutes
**Behavior**: CONTINUES with warning if timeout reached

**Query**: 
```sql
SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '{business_date}' 
AND direction = 'OUTBOUND' 
AND status != 'NOTIFIED'
```

**Success Condition**: Query returns 0 records

## Email Alert Templates

### New Relic Timeout Alert

```
🚨 Task 3 Alert: New Relic Orderlines Completion Timeout (2025-09-27)

Issue Details:
• New Relic NRQL query for 'Total Orderlines in File' completion message has not returned expected results
• The system waited for 15 minutes without finding the completion message
• Expected pattern: 'receiveQueueMessage' AND 'Total Orderlines in File' with level='INFO'

Impact:
• Task 3 outbound processing has been halted
• Subsequent validation steps will not execute
• Manual intervention required to verify orderlines processing completion

Recommended Actions:
1. Check New Relic logs manually for orderlines processing completion
2. Verify if orderlines processing is actually complete
3. If complete, restart Task 3 or continue with manual validation
4. If not complete, investigate orderlines processing issues
```

### Batch Control Timeout Alert

```
🚨 Task 3 Alert: Outbound Batch Control Timeout (2025-09-27)

Issue Details:
• Outbound batch control records are still showing status other than 'Processed'
• The system waited for 15 minutes for all records to reach 'Processed' status
• Found 5 records that are not in 'Processed' status

Database Query:
SELECT COUNT(*) FROM ORDER_BATCH_CONTROL 
WHERE CONVERT(DATE, BATCH_DATE) = '2025-09-27' 
AND DIRECTION = 'OUTBOUND' 
AND STATUS != 'Processed'

Impact:
• Outbound batch processing may not be complete
• Data integrity issues possible
• Downstream processes may be affected
```

### Bulk Plan Timeout Alert

```
🚨 Task 3 Alert: Bulk Plan Status Timeout (2025-09-27)

Issue Details:
• Outbound bulk plan records are still showing status other than 'NOTIFIED'
• The system waited for 20 minutes for all records to reach 'NOTIFIED' status
• Found 3 records that are not in 'NOTIFIED' status

Database Query:
SELECT COUNT(*) FROM order_bulk_plan_status 
WHERE CONVERT(DATE, record_create_tms) = '2025-09-27' 
AND direction = 'OUTBOUND' 
AND status != 'NOTIFIED'

Impact:
• Bulk plan processing may not be complete
• OTM bulk plan notifications may not have been sent
• Downstream bulk plan processes may be affected
```

## Logging

Enhanced logging provides detailed tracking:

```
🔄 TASK 3: OUTBOUND OPERATIONS CHECK - ENHANCED
======================================================================
New Relic orderlines timeout: 15.0 minutes
Batch control timeout: 15.0 minutes
Bulk plan status timeout: 20.0 minutes
Email notifications: Enabled

[CHECK] 🔍 New Relic Orderlines Completion Check with Timeout
======================================================================
Maximum wait time: 15.0 minutes
Retry interval: 60 seconds

[ATTEMPT 1] Elapsed: 0.0min - Checking New Relic logs...
[WAIT] Orderlines completion not found. Waiting 60 seconds...
[INFO] Time remaining: 15.0 minutes

[ATTEMPT 2] Elapsed: 1.0min - Checking New Relic logs...
[SUCCESS] ✅ Found 'Total Orderlines in File' completion message!
```

## Error Handling

The system handles various error scenarios:

- **Network failures**: Retry with timeout tracking
- **Database connection issues**: Send email alerts with error indicators
- **Configuration errors**: Graceful fallback to default values
- **Email delivery failures**: Log errors but continue processing

## Testing

To test the enhanced Task 3 features:

1. **Test New Relic timeout**: Set short timeout and verify email alert
2. **Test batch control timeout**: Verify database query and alert mechanism
3. **Test bulk plan timeout**: Confirm 20-minute timeout behavior
4. **Test combined alerts**: Trigger multiple timeouts simultaneously

## Production Deployment

1. Update environment variables in production `.env` file
2. Configure SMTP settings for email notifications
3. Test with disabled email notifications first
4. Enable email notifications after verification
5. Monitor logs for timeout behavior
6. Adjust timeout values based on production patterns

## Monitoring

Key metrics to monitor:
- Average time for New Relic orderlines completion
- Frequency of batch control validation timeouts
- Bulk plan status processing duration
- Email alert frequency and accuracy

## Troubleshooting

### Common Issues

**"New Relic timeout too frequent"**
- Increase `TASK3_NEWRELIC_MAX_WAIT_TIME` 
- Check orderlines processing performance

**"Batch control never completes"**
- Review ORDER_BATCH_CONTROL table processing
- Check for stuck records or processing issues

**"Bulk plan status timeout every day"**
- Increase `TASK3_BULK_PLAN_MAX_WAIT_TIME` to 30 minutes (1800 seconds)
- Investigate OTM bulk plan notification process

**"Email alerts not received"**
- Verify SMTP configuration
- Check email credentials and server settings
- Review email logs for delivery issues

## Support

For issues with Task 3 enhanced features:
1. Check logs in `task3_outbound.log`
2. Verify configuration settings
3. Test email connectivity
4. Review database query performance
5. Contact operations team for processing delays