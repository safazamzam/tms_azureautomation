# TMS-OTM Automation System

A comprehensive automation system for monitoring and validating TMS-OTM operations across multiple tasks and databases.

## 🏗️ Architecture Overview

```
automation/
├── src/                          # Source code
│   ├── main.py                   # Main application entry point
│   ├── core/                     # Core modules
│   │   ├── config.py             # Configuration management
│   │   ├── database.py           # Database utilities
│   │   ├── blob_storage.py       # Azure Blob Storage utilities
│   │   └── scheduler.py          # Task scheduling
│   ├── tasks/                    # Task implementations
│   │   ├── task1_morning_data.py # Task 1: Morning Data Collection
│   │   ├── task2_inbound.py      # Task 2: Inbound Operations Check
│   │   └── task3_outbound.py     # Task 3: Outbound Operations Check
│   └── utils/                    # Utility modules
│       ├── logging_config.py     # Logging configuration
│       └── payload.py            # Payload utilities
├── database/                     # Database scripts
│   ├── setup/                    # Database setup scripts
│   └── verification/             # Database verification scripts
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests
│   └── integration/              # Integration tests
├── scripts/                      # Utility scripts
├── docs/                         # Documentation
└── logs/                         # Log files
```

## 🚀 Quick Start

### 1. Configuration Setup

Copy the environment template and configure your settings:

```bash
cp .env.template .env
```

Edit `.env` with your actual configuration values:
- New Relic API credentials
- Azure Storage connection strings
- SQL Server connection details
- Endpoint URLs

### 2. Database Setup

Run the database setup script to create all required databases and test data:

```bash
python scripts/setup_databases.py
```

### 3. Run Individual Tasks

```bash
# Task 1 - Morning Data Collection (09:30 AM IST)
python src/main.py task1

# Task 2 - Inbound Operations Check (10:35 AM IST)
python src/main.py task2

# Task 3 - Outbound Operations Check (12:35 PM IST)
python src/main.py task3
```

### 4. Run Scheduler

For automated execution:

```bash
python src/main.py scheduler
```

### 5. Run All Tasks (Testing)

```bash
python src/main.py all
```

## 📋 Task Details

### Task 1: Morning Data Collection
- **Schedule**: 09:30 AM IST daily
- **Purpose**: Monitors New Relic logs and processes Azure blob files
- **Output**: Payload with prepaid/regular file timestamps

### Task 2: Inbound Operations Check
- **Schedule**: 10:35 AM IST daily
- **Purpose**: Validates inbound operations across databases
- **Validations**:
  - RPA order status verification
  - MyTR dealer return validation
  - Transportation order count validation

### Task 3: Outbound Operations Check
- **Schedule**: 12:35 PM IST daily
- **Purpose**: Validates outbound operations and processing chain
- **Validations**:
  - New Relic orderlines completion check
  - Order selector validation
  - Aggregation service validation
  - Archive count matching
  - Batch control validation
  - Bulk plan status validation
  - OTM bulk plan file validation

## 🗄️ Database Schema

The system uses 4 Azure SQL databases:

1. **tms-otm-mytr-db**: MyTR dealer returns and order data
2. **tms-otm-transportation-order-db**: Transportation orders and batch control
3. **tms-otm-rpa-db**: RPA order processing status
4. **tms-otm-order-aggregation-db**: Order aggregation and processing

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `NEWRELIC_ACCOUNT_ID` | New Relic account ID | Yes |
| `NEWRELIC_API_KEY` | New Relic API key | Yes |
| `AZURE_STORAGE_CONNECTION_STRING` | Azure Storage connection | Yes |
| `ENDPOINT_URL` | Webhook endpoint URL | Yes |
| `SQL_SERVER` | SQL Server hostname | Yes |
| `SQL_USERNAME` | SQL Server username | Yes |
| `SQL_PASSWORD` | SQL Server password | Yes |

### Task Schedule Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `TASK1_CUTOFF_TIME` | 09:30 | Task 1 execution time |
| `TASK2_CUTOFF_TIME` | 10:35 | Task 2 execution time |
| `TASK3_CUTOFF_TIME` | 12:35 | Task 3 execution time |

## 🧪 Testing

### Run Integration Tests

```bash
python -m pytest tests/integration/ -v
```

### Run Unit Tests

```bash
python -m pytest tests/unit/ -v
```

### Manual Testing

Test individual components:

```bash
# Test database connections
python tests/integration/test_db_connection.py

# Test Task 2
python tests/integration/test_task2.py

# Test Task 3
python tests/integration/test_task3.py
```

## 📊 Monitoring and Logs

### Log Files

Logs are stored in the `logs/` directory:
- `automation_YYYY-MM-DD.log` - Main application logs
- `database_setup.log` - Database setup logs
- `task1.log`, `task2.log`, `task3.log` - Task-specific logs

### Log Levels

- `INFO` - General information and task progress
- `WARNING` - Non-critical issues
- `ERROR` - Error conditions
- `DEBUG` - Detailed debugging information

## 🛠️ Development

### Adding New Tasks

1. Create task module in `src/tasks/`
2. Implement task class with `run_taskX()` method
3. Add task to scheduler in `src/core/scheduler.py`
4. Update main application in `src/main.py`

### Database Changes

1. Update setup scripts in `database/setup/`
2. Create verification scripts in `database/verification/`
3. Run `python scripts/setup_databases.py` to apply changes

## 🔐 Security Considerations

- Store sensitive configuration in `.env` file (never commit to repository)
- Use Azure Key Vault for production credentials
- Implement proper SQL injection protection (parameterized queries)
- Use HTTPS endpoints for webhook communications
- Rotate API keys and passwords regularly

## 📈 Performance

### Database Optimization

- Indexes on frequently queried columns
- Connection pooling for multiple queries
- Query timeout configuration
- Proper error handling and retry logic

### Azure Blob Storage

- Use appropriate container access policies
- Implement blob caching for repeated access
- Monitor storage costs and usage

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check SQL Server credentials
   - Verify firewall settings
   - Test network connectivity

2. **Azure Blob Access Denied**
   - Verify connection string
   - Check container permissions
   - Validate storage account access

3. **New Relic API Errors**
   - Verify API key and account ID
   - Check API rate limits
   - Validate NRQL query syntax

4. **Task Schedule Issues**
   - Check timezone configuration
   - Verify cutoff times
   - Review scheduler logs

### Debug Mode

Enable debug logging by setting `LOG_LEVEL=DEBUG` in `.env`:

```bash
LOG_LEVEL=DEBUG
```

## 🤝 Contributing

1. Follow existing code structure and patterns
2. Add appropriate logging and error handling
3. Include unit tests for new functionality
4. Update documentation for changes
5. Test thoroughly before deployment

## 📄 License

Internal automation system - EPAM Systems