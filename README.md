# TMS Azure Automation System

This Python automation system provides comprehensive monitoring and processing for New Relic logs, Azure Blob Storage, and database operations across multiple transportation management tasks.

## 🚀 Features

- **Task 1**: New Relic log monitoring with timeout logic and email notifications
- **Task 2**: Inbound RPA data processing with database validation and alerting
- **Task 3**: Outbound order processing with New Relic integration and bulk plan monitoring
- **Email Notifications**: HTML email alerts for timeouts and critical issues
- **Azure Integration**: Blob storage monitoring and file processing
- **Database Operations**: SQL Server connectivity for multiple TMS databases
- **Comprehensive Logging**: Detailed logging with rotation and monitoring

## 📁 Project Structure

```
automation/
├── src/                          # Source code
│   ├── core/                     # Core functionality
│   │   ├── config.py            # Configuration management
│   │   ├── database.py          # Database connections
│   │   └── utils.py             # Utility functions
│   ├── tasks/                    # Task implementations
│   │   ├── task1_monitoring.py  # New Relic monitoring
│   │   ├── task2_inbound.py     # Inbound RPA processing
│   │   └── task3_outbound.py    # Outbound order processing
│   └── integrations/            # External integrations
│       ├── newrelic.py          # New Relic GraphQL client
│       ├── azure_storage.py     # Azure Blob operations
│       └── email_service.py     # Email notification service
├── tests/                        # Test files
│   └── integration/             # Integration tests
├── docs/                         # Documentation
│   └── guides/                   # Implementation guides
├── deployment/                   # Deployment files
│   ├── Dockerfile              # Container configuration
│   ├── docker-compose.yml      # Multi-container setup
│   └── deploy-to-azure.*       # Azure deployment scripts
├── database/                     # Database schemas and scripts
├── logs/                        # Application logs
├── scripts/                     # Utility scripts
└── .env.template               # Environment configuration template
```

## 🔧 Requirements

- Python 3.7 or higher
- New Relic account with API access
- Azure Storage account with appropriate permissions
- Target endpoint for webhook delivery

## Installation

1. **Clone or download the script files:**
   ```bash
   # All files should be in the same directory:
   # - main.py (main automation script)
   # - config.py (configuration loader)
   # - test_components.py (component testing)
   # - requirements.txt (Python dependencies)
   # - .env.template (configuration template)
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   # Copy the template and fill in your values
   copy .env.template .env
   ```

   Edit the `.env` file with your actual credentials and settings.

## Configuration

### Environment Variables

Create a `.env` file in the same directory as the script with the following variables:

```bash
# New Relic Configuration
NEWRELIC_ACCOUNT_ID=your_newrelic_account_id
NEWRELIC_API_KEY=your_newrelic_api_key

# Azure Storage Configuration  
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=your_account;AccountKey=your_key;EndpointSuffix=core.windows.net
AZURE_PREPAID_CONTAINER=ia-tmsprod-rpa-blob-archive-prepaid
AZURE_REGULAR_CONTAINER=ia-tmsprod-rpa-blob-archive-regular

# Endpoint Configuration
ENDPOINT_URL=https://your-endpoint-url.com/api/webhook
# ENDPOINT_AUTH_HEADER=Bearer your_auth_token_here  # Optional: Uncomment if authentication is required

# Logging Configuration (optional)
LOG_LEVEL=INFO

# Business Time Configuration (optional)
BUSINESS_TIME_CUTOFF=09:30  # HH:MM format, local timezone
TIMEZONE=Asia/Kolkata       # Timezone for business time calculations
NEWRELIC_RETRY_INTERVAL=300 # Retry interval in seconds (default: 300 = 5 minutes)
NEWRELIC_MAX_WAIT_TIME=14400 # Maximum wait time in seconds (default: 4 hours, 0 = unlimited)
TIME_FORMAT=12              # Time format: 12 for 12-hour (11:34 PM), 24 for 24-hour (23:34)
```

### Configuration Details

#### New Relic
- **Account ID**: Your New Relic account identifier (numeric)
- **API Key**: New Relic API key with query permissions

#### Azure Storage
- **Connection String**: Complete Azure Storage account connection string
- **Prepaid Container**: Container name for prepaid files (default: `ia-tmsprod-rpa-blob-archive-prepaid`)
- **Regular Container**: Container name for regular files (default: `ia-tmsprod-rpa-blob-archive-regular`)

The script expects these containers to contain files with specific patterns (configurable via environment variables).

#### Endpoint
- **URL**: Target webhook URL for payload delivery
- **Auth Header**: Optional authorization header (e.g., Bearer token) - only needed if your endpoint requires authentication

#### Business Time Settings
- **Cutoff Time**: Time after which files are expected (default: 09:30)
- **Timezone**: Timezone for business time calculations (default: Asia/Kolkata)
- **Retry Interval**: How often to retry New Relic checks in seconds (default: 300 = 5 minutes)
- **Max Wait Time**: Maximum time to wait for logs in seconds (default: 0 = unlimited)
- **Time Format**: Format for file timestamps in payload (12 = "11:34 PM", 24 = "23:34")

## Usage

### Running the Main Script

```bash
python main.py
```

The script will:
1. **Check business time**: Verify current time is after configured cutoff (default 9:30 AM IST)
2. **Monitor New Relic logs**: Continuously check for job completion events with retry mechanism
   - Retries every 5 minutes (configurable) until logs are found
   - No retry limit by default (configurable)
   - Graceful interruption handling (Ctrl+C)
3. **Determine business date**: Calculate appropriate business date (handles weekends and early morning runs)
4. **Find files**: Look for business date files in Azure Blob Storage containers
5. **Extract timestamps**: Get file metadata timestamps from Azure
6. **Construct payload**: Build JSON with file information
7. **Send webhook**: Deliver payload to configured endpoint

### Testing Components

Before running the main script, test individual components:

```bash
python test_components.py
```

This will test:
- Configuration loading and validation
- New Relic API connectivity
- Azure Blob Storage access
- Endpoint configuration

### Log Files

The script generates detailed logs in:
- `automation.log` (file output)
- Console output (stdout)

## Script Logic

### 0. Business Time Check

**Time Validation:**
- Script only runs after configured cutoff time (default: 9:30 AM IST)
- Files are typically received after this time each business day
- Before cutoff time, script exits with informational message

**Business Date Calculation:**
- **After cutoff time**: Uses current date
- **Before cutoff time**: Uses previous business day
- **Weekend handling**: Automatically adjusts to Friday for Saturday/Sunday
- **Timezone aware**: Uses configured timezone (default: Asia/Kolkata)

### 1. Trigger Conditions (with Retry Logic)

**New Relic Log Monitoring:**
The script monitors these New Relic NRQL queries with automatic retry:

**Prepaid Job Query:**
```sql
SELECT level, message FROM Log 
WHERE allColumnSearch('jdaPrePaidRpaJob job completed', insensitive: true) 
AND level='INFO' SINCE 24 hours ago
```

**Regular Job Query:**
```sql
SELECT level, message FROM Log 
WHERE message LIKE '%jdaRegularRpaJob job completed%' 
SINCE 24 hours ago
```

**Retry Mechanism:**
- **Initial Check**: After business cutoff time (9:30 AM IST)
- **Retry Interval**: Every 5 minutes (configurable via `NEWRELIC_RETRY_INTERVAL`)
- **No Retry Limit**: Continues indefinitely until logs are found (configurable via `NEWRELIC_MAX_WAIT_TIME`)
- **Graceful Interruption**: Can be stopped with Ctrl+C
- **Error Handling**: Continues retrying even if individual API calls fail

The script triggers file processing when **either** query returns results.

### 2. File Check Logic

For the calculated business date (YYYY-MM-DD format), the script checks:

**Prepaid Container:** (configurable via `AZURE_PREPAID_CONTAINER`)
- Default: `ia-tmsprod-rpa-blob-archive-prepaid`
- File pattern: `YYYY-MM-DD*AB01TE.RPAOUT.txt`

**Regular Container:** (configurable via `AZURE_REGULAR_CONTAINER`)
- Default: `ia-tmsprod-rpa-blob-archive-regular`  
- File pattern: `YYYY-MM-DD*AB01TC.RPAOUT.txt`

### 3. Payload Construction

When both files are found, constructs this JSON payload with time-only format:

```json
{
  "task": "Task1",
  "RegularFile": "11:45 PM",
  "PrepaidFile": "11:45 PM"
}
```

**Time Format Options:**
- **12-hour format** (default): "11:34 PM", "09:15 AM" 
- **24-hour format**: "23:34", "09:15"

File timestamps are converted from UTC to IST (Asia/Kolkata timezone) before formatting.

### 4. Webhook Delivery

Sends the payload via HTTP POST to the configured endpoint with:
- Content-Type: application/json
- Optional Authorization header
- 30-second timeout

## Error Handling

The script handles these scenarios gracefully:

- **No trigger logs found**: Exits normally without further processing
- **Missing files**: Logs error and exits with failure code
- **API failures**: Logs errors with detailed messages
- **Network issues**: Retries not implemented (single attempt)
- **Configuration errors**: Validates all required settings on startup

## Exit Codes

- **0**: Success (payload sent successfully)
- **1**: Failure (configuration error, missing files, or send failure)

## Monitoring and Scheduling

### Windows Task Scheduler

To run the script automatically, create a scheduled task:

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at specific time)
4. Action: Start a program
5. Program: `python.exe`
6. Arguments: `C:\path\to\your\script\main.py`
7. Start in: `C:\path\to\your\script`

### Command Line Scheduling

```bash
# Run every hour using Windows
schtasks /create /tn "NewRelicMonitor" /tr "python C:\path\to\main.py" /sc hourly

# Or use PowerShell
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument "C:\path\to\main.py"
$trigger = New-ScheduledTaskTrigger -Daily -At "09:00AM"
Register-ScheduledTask -TaskName "NewRelicMonitor" -Action $action -Trigger $trigger
```

## Troubleshooting

### Common Issues

1. **"Missing required environment variables"**
   - Ensure `.env` file exists and contains all required variables
   - Check variable names match exactly (case-sensitive)

2. **"New Relic API error"**
   - Verify account ID is correct (numeric)
   - Check API key has query permissions
   - Test with New Relic's query builder first

3. **"Azure Blob Storage connection failed"**
   - Verify connection string format
   - Check storage account access permissions
   - Ensure containers exist with correct names

4. **"No file matching pattern found"**
   - Check if files exist for today's date
   - Verify file naming patterns match exactly
   - Check Azure Storage Explorer for actual file names

5. **"Failed to send payload"**
   - Test endpoint URL in browser or curl
   - Check network connectivity
   - Verify authorization headers if required

### Debug Mode

Enable debug logging:

```bash
# In .env file
LOG_LEVEL=DEBUG
```

This provides detailed information about:
- API requests and responses
- File search patterns and results
- Payload construction details

### Manual Testing

Test individual queries manually:

```python
# Test New Relic query
from main import NewRelicMonitor
from config import load_config

config = load_config()
monitor = NewRelicMonitor(config['newrelic']['account_id'], config['newrelic']['api_key'])
result = monitor.check_job_completion_logs()
print(f"Logs found: {result}")
```

## Security Considerations

- Store sensitive credentials in `.env` file, not in code
- Use least-privilege Azure Storage permissions
- Consider using Azure Key Vault for production deployments
- Regularly rotate API keys and access tokens
- Review endpoint security and authentication requirements

## Support

For issues or questions:
1. Check the log file (`automation.log`) for detailed error information
2. Run the component test script (`test_components.py`) to isolate issues
3. Verify all configuration values are correct
4. Test individual components manually using the Python REPL