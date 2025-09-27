# Local Setup Guide - Python Virtual Environment

Follow these steps to run the automation script in your local environment using Python virtual environment.

## 📋 Prerequisites

- Python 3.7 or higher installed on your system
- PowerShell or Command Prompt access
- Your credentials already configured in `.env.template`

## 🚀 Step-by-Step Setup

### Step 1: Open PowerShell in Your Project Directory
```powershell
# Navigate to your automation project directory
cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"

# Verify you're in the right directory
ls
```

### Step 2: Create Python Virtual Environment
```powershell
# Create a virtual environment named 'venv'
python -m venv venv

# Verify virtual environment was created
ls venv
```

### Step 3: Activate Virtual Environment
```powershell
# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# You should see (venv) at the beginning of your prompt
# (venv) PS C:\Users\SajidMohammad\OneDrive - EPAM\automation>
```

**Note**: If you get an execution policy error, run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 4: Install Required Dependencies
```powershell
# Install all required packages
pip install -r requirements.txt

# Verify installations
pip list
```

### Step 5: Create Your .env File
```powershell
# Copy the template to create your actual .env file
Copy-Item .env.template .env

# Your .env file is already configured with your credentials!
```

### Step 6: Test the Setup
```powershell
# Run the component tests first
python test_components.py
```

This will test:
- ✅ Configuration loading
- ✅ Business time logic
- ✅ New Relic API connection
- ✅ Azure Blob Storage connection
- ✅ Endpoint configuration

### Step 7: Run the Demo (Optional)
```powershell
# See how the retry mechanism works
python demo_retry.py
```

### Step 8: Run the Main Script
```powershell
# Run the actual automation script
python main.py
```

## 🔧 Alternative: Use the PowerShell Runner

I've created enhanced PowerShell scripts for easier management:

### First-time Setup:
```powershell
# This will create venv, install packages, and copy .env template
.\run.ps1 -Setup
```

### Run Tests:
```powershell
# Test all components
.\run.ps1 -Test
```

### Run Main Script:
```powershell
# Run the automation
.\run.ps1
```

## 📊 What Happens When You Run

Based on your configuration:

1. **Business Time Check**: Script will check if current time is after 9:30 AM IST
2. **New Relic Monitoring**: Will continuously check for job completion logs every 5 minutes
3. **File Search**: Will look for files in your `ho-logs-files` container
4. **Webhook Delivery**: Will send payload to your Teams webhook URL

## 🛠️ Troubleshooting

### Virtual Environment Issues:
```powershell
# If activation fails, try:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use Command Prompt instead:
venv\Scripts\activate.bat
```

### Dependency Issues:
```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Then install requirements
pip install -r requirements.txt
```

### Configuration Issues:
```powershell
# Test your configuration
python test_components.py
```

## 🔄 Daily Usage

Once set up, your daily workflow is:

```powershell
# 1. Navigate to project directory
cd "C:\Users\SajidMohammad\OneDrive - EPAM\automation"

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Run the script
python main.py

# 4. Deactivate when done (optional)
deactivate
```

## 📈 Monitoring the Script

The script will:
- ✅ Show detailed logs in console
- ✅ Save logs to `automation.log` file
- ✅ Retry every 5 minutes until New Relic logs are found
- ✅ Send payload to your Teams webhook when files are found

## 🛑 Stopping the Script

- **Graceful Stop**: Press `Ctrl+C`
- **Force Stop**: Press `Ctrl+C` twice

The script handles interruptions gracefully and will show the time it ran and attempts made.

## 📝 Files Overview

Your project structure:
```
automation/
├── venv/                    # Virtual environment (created by you)
├── main.py                  # Main automation script
├── config.py               # Configuration loader
├── test_components.py      # Test script
├── demo_retry.py           # Demo script
├── requirements.txt        # Dependencies
├── .env                    # Your actual config (created from template)
├── .env.template          # Template with your settings
├── automation.log         # Log file (created when script runs)
└── run.ps1                # PowerShell runner
```

Ready to run your automation script locally! 🚀