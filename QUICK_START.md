# Quick Start Guide

## 🚀 Running Your TMS Automation System

### Windows Users
Use the convenient batch script:
```cmd
# From project root directory
scripts\run.bat help          # Show all available commands
scripts\run.bat task1         # Run Task 1 only
scripts\run.bat task2         # Run Task 2 only  
scripts\run.bat task3         # Run Task 3 only
scripts\run.bat all           # Run all tasks sequentially
scripts\run.bat scheduler     # Run complete scheduler (default)
```

### Direct Python Execution
```bash
# From project root directory
python src/main.py help       # Show help
python src/main.py task1      # Run specific task
python src/main.py scheduler  # Run scheduler
python src/main.py all        # Run all tasks
```

### Available Commands
- **task1**: Morning Data Collection (New Relic monitoring)
- **task2**: Inbound Operations Check (RPA data processing)
- **task3**: Outbound Operations Check (Order processing)
- **scheduler**: Complete automated scheduler (runs tasks at scheduled times)
- **all**: Run all tasks sequentially (for testing/manual execution)
- **help**: Display available commands

### Prerequisites
1. Python 3.7+ installed
2. Dependencies installed: `pip install -r requirements.txt`
3. Environment configured: Copy `.env.template` to `.env` and fill in credentials
4. Virtual environment activated (recommended)

### Logging
- All execution logs are saved in `logs/automation_YYYY-MM-DD.log`
- Console output shows real-time progress
- Log level can be configured in `.env` file

For detailed setup instructions, see `docs/guides/HOW_TO_RUN_TASKS.md`