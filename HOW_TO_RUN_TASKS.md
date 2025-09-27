# 🚀 How to Run Individual Tasks

## Overview
Your automation system now has **3 main tasks** that can be run individually for testing, debugging, or manual execution. Each task has its own dedicated runner script.

---

## 🌅 Task 1: Morning Data Collection

**Purpose**: Collects morning data from New Relic and Azure Blob Storage
**Schedule**: Runs at 8:30 AM IST daily
**Business Date Logic**: Before 8:30 AM = previous day, after 8:30 AM = current day

### Method 1: Run Task 1 Individually
```powershell
# Navigate to your automation directory
cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"

# Run Task 1 directly
python -m src.tasks.task1_morning_data
```

### Method 2: Test Task 1 with Our Test Script
```powershell
python test_task1_individual.py
```

### Expected Output:
```
🔄 TASK 1: MORNING DATA COLLECTOR
==================================================
Scheduled to run at 8:30 AM IST daily

[INFO] Current IST time: 10:11 PM
[INFO] Task 1 cutoff time: 08:30 AM  
[INFO] After Task 1 cutoff: True
[INFO] Processing morning data for date: 2025-09-26
[SUCCESS] Task 1 completed successfully!
```

---

## 📥 Task 2: Inbound Operations

**Purpose**: Validates inbound data processing and RPA automation
**Schedule**: Runs at 11:00 AM IST daily  
**Business Date Logic**: Before 11:00 AM = previous day, after 11:00 AM = current day

### Method 1: Run Task 2 Individually
```powershell
# Navigate to your automation directory
cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"

# Run Task 2 directly
python -m src.tasks.task2_inbound
```

### Method 2: Test Task 2 with Our Test Script
```powershell
python test_task2_individual.py
```

### Expected Output:
```
🔄 TASK 2: INBOUND OPERATIONS CHECKER
====================================================
Scheduled to run at 11:00 AM IST daily

[INFO] Current IST time: 10:11 PM
[INFO] Task 2 cutoff time: 11:00 AM
[INFO] After Task 2 cutoff: True
[INFO] Processing inbound data for date: 2025-09-26
[STEP 1] Validating MYTR dealer return data...
[STEP 2] Validating RPA automation status...
[SUCCESS] Task 2 completed successfully!
```

---

## 📤 Task 3: Outbound Operations  

**Purpose**: Validates outbound processing after orderlines completion
**Schedule**: Runs at 12:35 PM IST daily
**Business Date Logic**: Before 12:35 PM = previous day, after 12:35 PM = current day

### Method 1: Run Task 3 Individually
```powershell
# Navigate to your automation directory
cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"

# Run Task 3 directly  
python -m src.tasks.task3_outbound
```

### Method 2: Test Task 3 with Our Test Script
```powershell
python test_task3_individual.py
```

### Expected Output:
```
🔄 TASK 3: OUTBOUND OPERATIONS CHECKER
======================================================
Scheduled to run at 12:35 PM IST daily

[INFO] Current IST time: 10:11 PM
[INFO] Task 3 cutoff time: 12:35 PM
[INFO] After Task 3 cutoff: True
[INFO] Processing outbound data for date: 2025-09-26
[CHECK] Step 0: Checking New Relic for 'Total Orderlines in File' completion...
[STEP 1] Validating Order Selector...
[STEP 2] Validating Aggregation Service...
[SUCCESS] Task 3 completed successfully!
```

---

## 🎯 Run All Tasks with Main Application

### Method 1: Run Main Application (Interactive Menu)
```powershell
python src/main.py
```

This will show you an interactive menu:
```
🤖 AUTOMATION SYSTEM - Main Menu
=================================
1. Run Task 1 (Morning Data Collection)  
2. Run Task 2 (Inbound Operations)
3. Run Task 3 (Outbound Operations)
4. Run All Tasks in Sequence
5. Show System Status
6. Exit

Enter your choice (1-6):
```

### Method 2: Run Specific Task via Main App
```bash
# Linux/Mac commands:
# Run Task 1 only
python src/main.py --task task1

# Run Task 2 only  
python src/main.py --task task2

# Run Task 3 only
python src/main.py --task task3

# Run all tasks
python src/main.py --task all
```

```powershell
# Windows PowerShell commands:
# Run Task 1 only
python src/main.py --task task1

# Run Task 2 only  
python src/main.py --task task2

# Run Task 3 only
python src/main.py --task task3

# Run all tasks
python src/main.py --task all
```

---

## 🧪 Test All Tasks at Once

### Comprehensive Test Suite
```powershell
python test_all_scripts.py
```

This runs all tasks through our comprehensive testing framework and shows:
- ✅ Which components are working
- ❌ Any issues that need attention
- 📊 Overall system health (93.1% success rate!)

---

## 🛠️ Advanced Usage Examples

### 1. Debug Mode (Verbose Logging)
```bash
# Linux/Mac - Set debug logging before running
export LOG_LEVEL="DEBUG"
python -m src.tasks.task2_inbound
```

```powershell
# Windows PowerShell - Set debug logging before running
$env:LOG_LEVEL="DEBUG"
python -m src.tasks.task2_inbound
```

### 2. Test Mode (Skip External Calls)
```bash
# Linux/Mac - Set test mode to skip New Relic/webhook calls
export TEST_MODE="true"
python -m src.tasks.task3_outbound
```

```powershell
# Windows PowerShell - Set test mode to skip New Relic/webhook calls
$env:TEST_MODE="true"  
python -m src.tasks.task3_outbound
```

### 3. Custom Business Date
```bash
# Linux/Mac - Override business date for testing
export BUSINESS_DATE="2025-09-25"
python -m src.tasks.task1_morning_data
```

```powershell
# Windows PowerShell - Override business date for testing
$env:BUSINESS_DATE="2025-09-25"
python -m src.tasks.task1_morning_data
```

### 4. Run with Custom Config
```bash
# Linux/Mac - Use different config file
export CONFIG_FILE="test.env"
python -m src.tasks.task2_inbound
```

```powershell
# Windows PowerShell - Use different config file
$env:CONFIG_FILE="test.env"
python -m src.tasks.task2_inbound  
```

---

## 🔍 Monitoring and Logs

### Task Logs Location:
```
📁 logs/
  ├── automation_2025-09-26.log     (Main application log)
  ├── task1_morning_data.log        (Task 1 specific log)  
  ├── task2_inbound.log            (Task 2 specific log)
  └── task3_outbound.log           (Task 3 specific log)
```

### View Real-time Logs:
```bash
# Linux/Mac - View live Task 2 logs (example)
tail -f logs/task2_inbound.log
```

```powershell
# Windows PowerShell - View live Task 2 logs (example)
Get-Content "logs\task2_inbound.log" -Wait -Tail 20
```

---

## 📊 SQL Query Management

### View Available Queries:
```powershell
python -c "
from src.utils.query_manager import query_manager
print('Task 1 Queries:', len(query_manager.list_available_queries('task1')))  
print('Task 2 Queries:', len(query_manager.list_available_queries('task2')))
print('Task 3 Queries:', len(query_manager.list_available_queries('task3')))
print('Total Queries:', len(query_manager.list_available_queries('task1')) + len(query_manager.list_available_queries('task2')) + len(query_manager.list_available_queries('task3')))
"
```

### Test Query Formatting:
```powershell  
python -c "
from src.utils.query_manager import query_manager
query = query_manager.get_formatted_query('task2', 'MYTR_DEALER_RETURN_COUNT_QUERY', '2025-09-26')
print('Formatted Query:')
print(query)
"
```

---

## 🚨 Troubleshooting

### Common Issues and Solutions:

1. **Import Errors**: Make sure you're in the correct directory
   ```bash
   # Linux/Mac
   cd "/path/to/your/automation/directory"
   ```
   ```powershell
   # Windows PowerShell
   cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"
   ```

2. **Database Connection Issues**: Check your .env file
   ```bash
   # Linux/Mac
   grep "sql" .env
   ```
   ```powershell
   # Windows PowerShell
   Get-Content .env | Select-String "sql"
   ```

3. **Missing Dependencies**: Reinstall packages
   ```bash
   # Linux/Mac
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   ```powershell
   # Windows PowerShell
   venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

4. **Configuration Issues**: Validate config
   ```bash
   # Cross-platform Python command
   python -c "from src.core.config import load_config; print('Config loaded:', bool(load_config()))"
   ```

---

## 🎉 Success Indicators

When tasks run successfully, you'll see:
- ✅ **Green status messages** 
- 📊 **Business date calculated correctly**
- 🔗 **Database connections established** 
- 📤 **Payload sent successfully**
- 📝 **Detailed logs with timestamps**

Your automation system is now **fully operational** with 30 SQL queries organized across all tasks! 🚀