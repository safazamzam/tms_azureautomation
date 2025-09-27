# Azure Environment Variables Setup
# =================================
# Set these environment variables before running the deployment script

# REQUIRED: Azure Credentials (run 'az login' first)

# REQUIRED: Database Configuration
# ================================
$env:SQL_SERVER = "your-azure-sql-server.database.windows.net"
$env:SQL_USERNAME = "your-sql-username" 
$env:SQL_PASSWORD = "your-sql-password"
$env:SQL_DB_MYTR = "mytr_database"
$env:SQL_DB_TRANSPORTATION = "transportation_database" 
$env:SQL_DB_ORDER_AGGREGATION = "order_aggregation_database"

# REQUIRED: New Relic Configuration
# =================================
$env:NEWRELIC_ACCOUNT_ID = "your-newrelic-account-id"
$env:NEWRELIC_API_KEY = "your-newrelic-api-key"

# REQUIRED: Azure Storage Configuration
# ====================================
$env:AZURE_STORAGE_CONNECTION_STRING = "DefaultEndpointsProtocol=https;AccountName=yourstorageaccount;AccountKey=your-storage-key;EndpointSuffix=core.windows.net"

# OPTIONAL: Business Configuration
# ================================
$env:BUSINESS_TIMEZONE = "Asia/Kolkata"
$env:TIME_FORMAT = "12"

# OPTIONAL: Task Timing Configuration
# ===================================
$env:TASK1_CUTOFF_TIME = "08:30"  # 8:30 AM IST
$env:TASK2_CUTOFF_TIME = "10:30"  # 10:30 AM IST
$env:TASK3_CUTOFF_TIME = "12:35"  # 12:35 PM IST

# OPTIONAL: New Relic Retry Configuration
# ======================================
$env:NEWRELIC_RETRY_INTERVAL = "300"  # 5 minutes
$env:NEWRELIC_MAX_WAIT_TIME = "0"     # 0 = unlimited

# OPTIONAL: Webhook Configuration
# ==============================
$env:WEBHOOK_URL = "https://your-webhook-endpoint.com/automation"
$env:WEBHOOK_HEADERS = '{"Content-Type": "application/json", "Authorization": "Bearer your-token"}'

# OPTIONAL: Logging Configuration
# ==============================
$env:LOG_LEVEL = "INFO"

Write-Host "Environment variables set successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "To verify, run:" -ForegroundColor Yellow
Write-Host "Get-ChildItem Env: | Where-Object {`$_.Name -match 'SQL_|NEWRELIC_|AZURE_'}" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Review and update the values above" -ForegroundColor White
Write-Host "2. Run this script: . .\setup-azure-env.ps1" -ForegroundColor White
Write-Host "3. Deploy to Azure: .\deploy-to-azure.ps1" -ForegroundColor White