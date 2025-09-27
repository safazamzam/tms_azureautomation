# Task 1 Enhanced Features: 15-Minute Timeout & Email Alerts

## 🚀 Overview

Task 1 has been enhanced with intelligent waiting logic and proactive email notifications to handle scenarios where RPA files are delayed or missing.

### ✨ New Features

1. **15-Minute Maximum Wait Time** - Task 1 will wait up to 15 minutes for files to appear
2. **Intelligent Retry Logic** - Checks for files every 60 seconds with detailed progress logging
3. **Email Notifications** - Sends alerts to team when files are not received within timeout
4. **Enhanced Monitoring** - Comprehensive logging of wait times, retry attempts, and file status
5. **Graceful Degradation** - Continues operation even when some files are missing

## 🔧 Configuration

### Environment Variables

Add these new environment variables to your `.env` file:

```bash
# Task 1 Timeout Settings
TASK1_MAX_WAIT_TIME=900                 # 15 minutes in seconds

# Email Configuration
EMAIL_ENABLED=true                      # Set to 'false' to disable email notifications
EMAIL_USERNAME=your-email@company.com   # SMTP authentication username
EMAIL_PASSWORD=your-app-password        # SMTP authentication password (use app password)
EMAIL_FROM=automation@company.com       # From address for notifications
TEAM_EMAIL=team@company.com             # Team email address for alerts
SMTP_SERVER=smtp.office365.com          # SMTP server (default: Office 365)
SMTP_PORT=587                           # SMTP port (default: 587)
```

### SMTP Configuration

**For Office 365/Outlook:**
- SMTP Server: `smtp.office365.com`
- Port: `587`
- Use App Password instead of regular password

**For Gmail:**
- SMTP Server: `smtp.gmail.com` 
- Port: `587`
- Use App Password with 2FA enabled

## 📊 How It Works

### Enhanced Workflow

```
1. Check New Relic Logs
   ↓
2. Get Business Date
   ↓ 
3. Start File Monitoring (15-minute timer starts)
   ├── Check Azure Blob Storage every 60 seconds
   ├── Log progress and file status
   └── Continue until files found OR timeout
   ↓
4. Handle Results:
   ├── Files Found → Send success payload
   ├── Partial Success → Send partial payload + log warning  
   └── Timeout → Send timeout email + RED status payload
   ↓
5. Send Final Payload to Endpoint
```

### File Monitoring Logic

```python
# Task 1 will check for these files:
- AB01TE.RPAOUT.txt (Prepaid file)  
- AB01TC.RPAOUT.txt (Regular file)

# Retry Logic:
- Check every 60 seconds
- Log detailed status for each file
- Stop when at least one file is found
- Timeout after 15 minutes if no files found
```

## 📧 Email Notifications

### Timeout Alert Email

**Subject:** `🚨 Task 1 Alert: Files Not Received - 2025-09-27`

**Content:**
```
Task 1 - Morning Data Collection Alert

⏰ TIMEOUT REACHED: Files were not received within the maximum wait time.

📅 Business Date: 2025-09-27
⏱️  Wait Time: 15 minutes
❌ Missing Files:
  • AB01TE.RPAOUT.txt (Prepaid)
  • AB01TC.RPAOUT.txt (Regular)

🔍 Next Steps:
1. Check the RPA job execution status
2. Verify Azure Blob Storage connectivity
3. Review New Relic logs for any errors
4. Investigate potential delays in file generation

📊 System Status: Task 1 will continue with available files and report status as RED.
```

### Success Notification Email

**Subject:** `✅ Task 1 Success: Files Processed - 2025-09-27`

**Content:**
```
Task 1 - Morning Data Collection Success

✅ FILES PROCESSED SUCCESSFULLY

📅 Business Date: 2025-09-27
📂 Prepaid File (AB01TE.RPAOUT.txt): 09:15 AM
📂 Regular File (AB01TC.RPAOUT.txt): 09:18 AM

📊 System Status: Task 1 completed successfully and payload sent.
```

## 📋 Enhanced Logging

### Sample Log Output

```
2025-09-27 09:30:00 [INFO] 🌅 TASK 1: MORNING DATA COLLECTION - ENHANCED
2025-09-27 09:30:00 [INFO] Scheduled to run at 09:30 IST daily
2025-09-27 09:30:00 [INFO] Maximum wait time: 15.0 minutes
2025-09-27 09:30:00 [INFO] Email notifications: Enabled

2025-09-27 09:30:01 [INFO] [STEP 1] Checking New Relic for job completion logs...
2025-09-27 09:30:02 [INFO] ✅ Job completion logs found - proceeding with file check

2025-09-27 09:30:03 [INFO] [DATE] Processing files for business date: 2025-09-27

2025-09-27 09:30:04 [INFO] [STEP 2] Waiting for files from Azure Blob Storage with timeout...
2025-09-27 09:30:04 [INFO] Looking for:
2025-09-27 09:30:04 [INFO]   • AB01TE.RPAOUT.txt in ia-tmsprod-rpa-blob-archive-prepaid
2025-09-27 09:30:04 [INFO]   • AB01TC.RPAOUT.txt in ia-tmsprod-rpa-blob-archive-regular

2025-09-27 09:30:05 [INFO] Starting file wait with 15.0 minute timeout, checking every 60 seconds
2025-09-27 09:30:06 [INFO] [RETRY 1] Checking for files... (Elapsed: 0.0 minutes)
2025-09-27 09:30:07 [INFO]   Prepaid File (AB01TE.RPAOUT.txt): ❌ Missing
2025-09-27 09:30:07 [INFO]   Regular File (AB01TC.RPAOUT.txt): ❌ Missing
2025-09-27 09:30:08 [INFO]    Waiting 60 seconds before next retry... (14.9 minutes remaining)

2025-09-27 09:31:08 [INFO] [RETRY 2] Checking for files... (Elapsed: 1.0 minutes)
2025-09-27 09:31:09 [INFO]   Prepaid File (AB01TE.RPAOUT.txt): ✅ Found
2025-09-27 09:31:09 [INFO]   Regular File (AB01TC.RPAOUT.txt): ❌ Missing
2025-09-27 09:31:10 [INFO]    Waiting 60 seconds before next retry... (13.9 minutes remaining)

2025-09-27 09:32:10 [INFO] [RETRY 3] Checking for files... (Elapsed: 2.0 minutes)
2025-09-27 09:32:11 [INFO]   Prepaid File (AB01TE.RPAOUT.txt): ✅ Found
2025-09-27 09:32:11 [INFO]   Regular File (AB01TC.RPAOUT.txt): ✅ Found
2025-09-27 09:32:12 [INFO] ✅ Both files found! Total wait time: 2.1 minutes

2025-09-27 09:32:13 [INFO] ✅ SUCCESS: Both files found within timeout period
2025-09-27 09:32:14 [INFO] 📧 Success notification email sent
2025-09-27 09:32:15 [INFO] [PAYLOAD] Task 1 payload constructed:
2025-09-27 09:32:15 [INFO]   Status: GREEN
2025-09-27 09:32:15 [INFO]   Prepaid timestamp: 09:31 AM
2025-09-27 09:32:15 [INFO]   Regular timestamp: 09:32 AM
2025-09-27 09:32:15 [INFO]   Business date: 2025-09-27
2025-09-27 09:32:16 [INFO] ✅ [SUCCESS] Task 1 completed successfully!
```

## 🎯 Payload Changes

### Enhanced Payload Structure

**Normal Success (Files Found):**
```json
{
  "task": "Task1",
  "status_color": "GREEN",
  "prepaid_timestamp": "09:31 AM",
  "regular_timestamp": "09:32 AM",
  "business_date": "2025-09-27"
}
```

**Timeout Scenario:**
```json
{
  "task": "Task1",
  "status_color": "RED",
  "prepaid_timestamp": "TIMEOUT",
  "regular_timestamp": "TIMEOUT",
  "business_date": "2025-09-27",
  "timeout_minutes": 15,
  "error_message": "Files not received within 15-minute timeout"
}
```

**Partial Success (Only One File):**
```json
{
  "task": "Task1", 
  "status_color": "GREEN",
  "prepaid_timestamp": "09:31 AM",
  "regular_timestamp": "N/A",
  "business_date": "2025-09-27"
}
```

## ⚙️ Configuration Options

### Customizing Wait Time

Change the maximum wait time by setting the environment variable:

```bash
# 10 minutes
TASK1_MAX_WAIT_TIME=600

# 30 minutes  
TASK1_MAX_WAIT_TIME=1800

# 5 minutes (for testing)
TASK1_MAX_WAIT_TIME=300
```

### Disabling Email Notifications

Set `EMAIL_ENABLED=false` to disable email notifications while keeping all other functionality.

### Retry Interval

The retry interval is currently fixed at 60 seconds. To modify this, you would need to update the code in the `wait_for_files_with_timeout` method.

## 🧪 Testing

### Local Testing

1. **Test Timeout Scenario:**
   ```bash
   # Set short timeout for testing
   export TASK1_MAX_WAIT_TIME=180  # 3 minutes
   
   # Run task when no files are present
   python src/main.py task1
   ```

2. **Test Email Functionality:**
   ```bash
   # Ensure email credentials are configured
   export EMAIL_ENABLED=true
   export EMAIL_USERNAME=your-email@company.com
   # ... other email settings
   
   python src/main.py task1
   ```

3. **Test Success Scenario:**
   - Ensure test files are present in Azure Blob Storage
   - Run task with normal timeout settings

## 🚨 Troubleshooting

### Email Issues

**Problem:** Emails not sending
**Solutions:**
1. Check SMTP credentials and server settings
2. Use App Password for Office 365/Gmail (not regular password)
3. Verify firewall allows outbound SMTP connections
4. Check `EMAIL_ENABLED=true` is set

**Problem:** Authentication errors
**Solutions:**
1. For Office 365: Use App Password with MFA enabled
2. For Gmail: Enable 2FA and create App Password
3. Check username format (might need full email address)

### Timeout Issues

**Problem:** Task timing out too quickly
**Solutions:**
1. Increase `TASK1_MAX_WAIT_TIME` value
2. Check Azure Blob Storage connectivity
3. Verify container names and permissions

**Problem:** Files found but marked as timeout
**Solutions:**
1. Check system clock synchronization
2. Verify Azure Blob Storage timestamps
3. Check timezone settings in configuration

## 📈 Monitoring & Metrics

### Key Metrics to Monitor

1. **Average Wait Time** - How long it typically takes for files to appear
2. **Timeout Rate** - Percentage of executions that timeout
3. **Email Delivery Rate** - Success rate of email notifications
4. **File Availability Patterns** - Which files are typically delayed

### Log Analysis

Use these log patterns to monitor Task 1 performance:

```bash
# Find timeout occurrences
grep "TIMEOUT REACHED" logs/automation.log

# Find average wait times
grep "Total wait time" logs/automation.log

# Find email sending issues
grep "Failed to send" logs/automation.log

# Find retry patterns
grep "\[RETRY" logs/automation.log
```

## 🔄 Backward Compatibility

The enhanced Task 1 maintains full backward compatibility:

- Existing configuration continues to work
- Default timeout of 15 minutes if not specified
- Email notifications are optional (disabled by default)
- Original payload format preserved for successful executions

## 📝 Summary

Task 1 now provides:

✅ **Intelligent Waiting** - 15-minute timeout with 60-second retry intervals  
✅ **Proactive Alerts** - Email notifications for timeout scenarios  
✅ **Enhanced Logging** - Detailed progress tracking and status updates  
✅ **Flexible Configuration** - Customizable timeout and email settings  
✅ **Graceful Handling** - Continues operation even with partial file availability  
✅ **Production Ready** - Comprehensive error handling and monitoring

The system now proactively monitors file availability and alerts the team when intervention may be needed, while providing detailed visibility into the waiting process.