# Complete Testing Guide for All Automation Tasks

## 🎯 **Overview**
This guide shows you all the ways to test your automation tasks. You have multiple testing options depending on your needs.

## 📁 **Available Test Scripts**

### Individual Task Testing

1. **Task 1 Test (New Relic + Azure Blobs)**
   ```powershell
   python test_script.py
   ```
   - Tests New Relic monitoring
   - Tests Azure blob storage file processing
   - Tests webhook payload delivery
   - Uses mock data and bypasses time restrictions

2. **Task 2 Test (Inbound Operations + SQL)**
   ```powershell
   python test_task2.py
   ```
   - Tests inbound operations checking
   - Tests SQL database validation (with mocked data)
   - Tests RPA timestamp collection
   - Tests Task 2 payload construction and delivery

3. **Task 3 Test (New Relic Prerequisites + Outbound Operations)**
   ```powershell
   python test_task3.py
   ```
   - Tests New Relic prerequisite checking (Step 0)
   - Tests outbound operations validation
   - Tests SQL database checks (with mocked data)
   - Tests Task 3 payload construction and delivery

### Combined Testing

4. **Scheduler Test (Time-based Task Selection)**
   ```powershell
   python scheduler.py
   ```
   - Tests the main scheduler that determines which task to run
   - Runs actual tasks based on current time
   - Production-ready with real API calls

5. **All Components Test**
   ```powershell
   python test_components.py
   ```
   - Tests individual components (New Relic, Azure, SQL, etc.)
   - Good for debugging specific components

## 🔧 **Testing Scenarios**

### Scenario 1: Quick Component Validation
**Use when:** You want to verify individual components work
```powershell
python test_components.py
```

### Scenario 2: Individual Task Testing
**Use when:** You want to test a specific task in isolation
```powershell
# Test Task 1
python test_script.py

# Test Task 2  
python test_task2.py

# Test Task 3
python test_task3.py
```

### Scenario 3: Time-based Scheduling Test
**Use when:** You want to test the scheduler and actual task execution
```powershell
python scheduler.py
```

### Scenario 4: Manual Testing Steps

#### Test Task 1 Manually:
1. Run `python test_script.py`
2. Verify New Relic connection
3. Check Azure blob file detection
4. Confirm webhook payload delivery
5. Review log output for any errors

#### Test Task 2 Manually:
1. Run `python test_task2.py`
2. Verify SQL count validations (mocked)
3. Check RPA timestamp collection
4. Confirm Task 2 payload structure
5. Test webhook delivery

#### Test Task 3 Manually:
1. Run `python test_task3.py`
2. Verify New Relic prerequisite check (Step 0)
3. Check all 6 validation steps
4. Verify timestamp collection
5. Test complete payload delivery

## 📊 **What Each Test Covers**

### Task 1 Test Coverage:
- ✅ New Relic GraphQL API connectivity
- ✅ NRQL query execution for job completion
- ✅ Azure Blob Storage container access
- ✅ File pattern matching (AB01TE/AB01TC)
- ✅ Timestamp extraction from blob metadata
- ✅ Payload construction (RegularFile, PrepaidFile)
- ✅ Webhook delivery to Teams endpoint
- ✅ Error handling and retry mechanisms

### Task 2 Test Coverage:
- ✅ SQL database connectivity (mocked)
- ✅ Count validation logic
- ✅ RPA status checking
- ✅ Batch control validation
- ✅ Bulk plan status verification
- ✅ Timestamp collection from multiple sources
- ✅ Task 2 payload structure
- ✅ Webhook delivery with authentication

### Task 3 Test Coverage:
- ✅ New Relic prerequisite checking (NEW!)
- ✅ "Total Orderlines in File" log monitoring
- ✅ Outbound operations validation (6 steps)
- ✅ SQL database validations (mocked)
- ✅ Archive count matching
- ✅ OTM bulk plan file verification
- ✅ Complete Task 3 payload with all timestamps
- ✅ Webhook delivery after all validations pass

## ⚙️ **Configuration Testing**

### Environment Variables Check:
```powershell
# Verify your .env file has all required variables
python -c "from config import load_config; print('Config loaded successfully' if load_config() else 'Config failed')"
```

### Database Connection Test:
```powershell
# Test SQL connections (if using real databases)
python test_components.py
```

### New Relic API Test:
```powershell
# Test New Relic connectivity
python -c "from main import NewRelicMonitor; from config import load_config; config = load_config(); nr = NewRelicMonitor(config['newrelic']['api_key'], config['newrelic']['account_id']); print('New Relic connected!' if nr else 'Connection failed')"
```

## 🎭 **Mock vs Real Testing**

### Mock Testing (Default):
- Uses simulated data for SQL queries
- Uses mock timestamps for missing blob files
- Safe for development and CI/CD
- No external dependencies required
- Fast execution

### Real Testing:
- Connects to actual SQL databases
- Queries real Azure blob storage
- Makes actual New Relic API calls
- Requires proper credentials
- May have rate limits

## 📝 **Test Output Examples**

### Successful Task 1 Test:
```
🧪 STARTING TEST MODE - Business time check bypassed!
Step 1: Checking New Relic logs for job completion
✅ New Relic job completion logs found!
Step 2: Checking Azure Blob Storage for files
✅ Files found: AB01TE.RPAOUT.txt, AB01TC.RPAOUT.txt
Step 3: Constructing test payload
Step 4: Sending payload
✅ Test payload sent successfully!
```

### Successful Task 3 Test:
```
🧪 TESTING TASK 3 - Outbound Operations Check
🔍 Step 0: Checking New Relic for 'Total Orderlines in File' completion...
✅ New Relic orderlines completion confirmed! Proceeding with validations...
📋 Step 1-6: All validation steps...
✅ All Task 3 validations passed! Collecting timestamps...
📤 Task 3 payload sent successfully!
```

## 🔍 **Troubleshooting Common Issues**

### Issue 1: Unicode Encoding Errors
**Solution:** The emoji characters might cause display issues on Windows. The tests still work, just ignore the logging display errors.

### Issue 2: Azure Container Not Found
**Solution:** This is expected in test mode. The scripts fall back to mock data automatically.

### Issue 3: New Relic API Rate Limits
**Solution:** Test scripts respect rate limits and include proper retry mechanisms.

### Issue 4: SQL Connection Failures
**Solution:** Test scripts use mocked SQL data by default to avoid database dependencies.

## 🚀 **Recommended Testing Workflow**

### For Development:
1. Test individual components: `python test_components.py`
2. Test each task individually: `python test_script.py`, `python test_task2.py`, `python test_task3.py`
3. Test scheduler: `python scheduler.py`
4. Deploy and monitor

### For Production Validation:
1. Run scheduler at appropriate times
2. Monitor log files for errors
3. Verify webhook deliveries in Teams
4. Check New Relic dashboards
5. Validate database entries

### For Debugging:
1. Enable debug logging in `.env`: `LOG_LEVEL=DEBUG`
2. Run individual test scripts
3. Check specific log files: `test_automation.log`, `test_task2.log`, `test_task3.log`
4. Use mock data to isolate issues

---

**✅ Quick Test Commands:**
```powershell
# Test all tasks individually
python test_script.py    # Task 1
python test_task2.py     # Task 2  
python test_task3.py     # Task 3

# Test production scheduler
python scheduler.py

# Test individual components
python test_components.py
```

All test scripts are designed to work with mock data and bypass time restrictions, making them safe to run anytime for validation and debugging!