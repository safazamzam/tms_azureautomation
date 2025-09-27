#!/usr/bin/env python3
"""
Project Setup Utility
======================
Sets up the entire project structure and dependencies.
"""

import os
import sys
import subprocess
from pathlib import Path


def create_project_structure():
    """Create the complete project directory structure."""
    print("📁 Creating project directory structure...")
    
    directories = [
        'src/core',
        'src/tasks', 
        'src/utils',
        'database/setup',
        'database/verification',
        'tests/unit',
        'tests/integration',
        'scripts',
        'docs',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"   ✅ {directory}")
    
    print("📁 Project structure created successfully!")


def install_dependencies():
    """Install required Python packages."""
    print("📦 Installing Python dependencies...")
    
    dependencies = [
        'requests',
        'azure-storage-blob',
        'python-dotenv',
        'pyodbc',
        'pytz',
        'schedule'
    ]
    
    for dep in dependencies:
        try:
            print(f"   Installing {dep}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep], 
                                stdout=subprocess.DEVNULL, 
                                stderr=subprocess.DEVNULL)
            print(f"   ✅ {dep}")
        except subprocess.CalledProcessError:
            print(f"   ❌ Failed to install {dep}")
            return False
    
    print("📦 Dependencies installed successfully!")
    return True


def create_environment_template():
    """Create .env.template file."""
    print("🔧 Creating environment template...")
    
    env_template = """# TMS-OTM Automation System Configuration
# Copy this file to .env and fill in your actual values

# New Relic Configuration
NEWRELIC_ACCOUNT_ID=your_account_id
NEWRELIC_API_KEY=your_api_key

# Azure Storage Configuration
AZURE_STORAGE_CONNECTION_STRING="DefaultEndpointsProtocol=https;AccountName=your_account;AccountKey=your_key;EndpointSuffix=core.windows.net"
AZURE_PREPAID_CONTAINER=your_prepaid_container
AZURE_REGULAR_CONTAINER=your_regular_container
AZURE_RPA_REGULAR_CONTAINER=your_rpa_container
AZURE_OTM_BULKPLAN_CONTAINER=your_bulkplan_container

# SQL Database Configuration
SQL_SERVER=your_server.database.windows.net
SQL_USERNAME=your_username
SQL_PASSWORD=your_password

# Database Names
DB_MYTR=tms-otm-mytr-db
DB_TRANSPORTATION=tms-otm-trasportation-order-db
DB_RPA=tms-otm-rpa-db
DB_ORDER_AGGREGATION=tms-otm-order-aggregation-db

# Endpoint Configuration
ENDPOINT_URL=https://your-endpoint-url.com/api/webhook
# ENDPOINT_AUTH_HEADER=Bearer your_auth_token  # Uncomment if authentication required

# Task Configuration
TASK1_CUTOFF_TIME=09:30
TASK2_CUTOFF_TIME=10:35
TASK3_CUTOFF_TIME=12:35

# Business Configuration
BUSINESS_TIME_CUTOFF=09:30
TIMEZONE=Asia/Kolkata
NEWRELIC_RETRY_INTERVAL=300
NEWRELIC_MAX_WAIT_TIME=14400
TIME_FORMAT=12

# Logging Configuration
LOG_LEVEL=INFO
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_template)
    
    print("   ✅ .env.template created")


def create_init_files():
    """Create __init__.py files for Python packages."""
    print("🐍 Creating Python package files...")
    
    init_files = [
        'src/__init__.py',
        'src/core/__init__.py',
        'src/tasks/__init__.py',
        'src/utils/__init__.py',
        'tests/__init__.py',
        'tests/unit/__init__.py',
        'tests/integration/__init__.py'
    ]
    
    for init_file in init_files:
        Path(init_file).touch()
        print(f"   ✅ {init_file}")


def create_batch_files():
    """Create Windows batch files for easy execution."""
    print("🖥️  Creating Windows batch files...")
    
    # Main run batch file
    run_bat = """@echo off
echo TMS-OTM Automation System
echo ========================

if "%1"=="" (
    echo Usage: run.bat [task1^|task2^|task3^|scheduler^|all^|help]
    echo.
    echo Commands:
    echo   task1     - Run Task 1 ^(Morning Data Collection^)
    echo   task2     - Run Task 2 ^(Inbound Operations Check^)
    echo   task3     - Run Task 3 ^(Outbound Operations Check^)
    echo   scheduler - Run the scheduler ^(default^)
    echo   all       - Run all tasks sequentially
    echo   help      - Show help message
    echo.
    goto end
)

python src/main.py %1

:end
"""
    
    with open('run.bat', 'w') as f:
        f.write(run_bat)
    
    # Database setup batch file
    setup_bat = """@echo off
echo Database Setup Utility
echo ======================
python scripts/setup_databases.py
pause
"""
    
    with open('setup_databases.bat', 'w') as f:
        f.write(setup_bat)
    
    print("   ✅ run.bat")
    print("   ✅ setup_databases.bat")


def main():
    """Main setup function."""
    print("🚀 TMS-OTM Automation System Setup")
    print("=" * 40)
    
    # Create project structure
    create_project_structure()
    print()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Dependency installation failed")
        return False
    print()
    
    # Create configuration template
    create_environment_template()
    print()
    
    # Create Python package files
    create_init_files()
    print()
    
    # Create batch files for Windows
    create_batch_files()
    print()
    
    print("🎉 Project setup completed successfully!")
    print()
    print("Next steps:")
    print("1. Copy .env.template to .env and configure your settings")
    print("2. Run: python scripts/setup_databases.py")
    print("3. Test with: python src/main.py task1")
    print()
    
    return True


if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)