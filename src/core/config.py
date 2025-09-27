"""
Configuration loader for the automation script.
Supports both environment variables and .env file loading.
"""

import os
from typing import Dict
from dotenv import load_dotenv


def load_config() -> Dict:
    """
    Load configuration from environment variables or .env file.
    
    The .env file will be loaded automatically if it exists in the same directory.
    Environment variables take precedence over .env file values.
    
    Returns:
        Dictionary containing all configuration settings
        
    Raises:
        ValueError: If required configuration is missing
    """
    # Load .env file if it exists - look in project root
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    env_path = os.path.join(project_root, '.env')
    
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"Loaded configuration from {env_path}")
    
    config = {
        'newrelic': {
            'account_id': os.getenv('NEWRELIC_ACCOUNT_ID'),
            'api_key': os.getenv('NEWRELIC_API_KEY')
        },
        'azure': {
            'connection_string': os.getenv('AZURE_STORAGE_CONNECTION_STRING'),
            'prepaid_container': os.getenv('AZURE_PREPAID_CONTAINER', 'ia-tmsprod-rpa-blob-archive-prepaid'),
            'regular_container': os.getenv('AZURE_REGULAR_CONTAINER', 'ia-tmsprod-rpa-blob-archive-regular'),
            'rpa_regular_container': os.getenv('AZURE_RPA_REGULAR_CONTAINER', 'ia-tmsprod-rpa-blob-archive-regular'),
            'otm_bulkplan_container': os.getenv('AZURE_OTM_BULKPLAN_CONTAINER', 'ia-tmsprod-order-bulkplan-archive')
        },
        'sql': {
            'server': os.getenv('SQL_SERVER'),
            'username': os.getenv('SQL_USERNAME'),
            'password': os.getenv('SQL_PASSWORD'),
            'db_mytr': os.getenv('DB_MYTR', 'tms-otm-mytr-db'),
            'db_transportation': os.getenv('DB_TRANSPORTATION', 'tms-otm-trasportation-order-db'),
            'db_rpa': os.getenv('DB_RPA', 'tms-otm-rpa-db'),
            'db_order_aggregation': os.getenv('DB_ORDER_AGGREGATION', 'tms-otm-order-aggregation-db')
        },
        'endpoint': {
            'url': os.getenv('ENDPOINT_URL'),
            'headers': {
                'Content-Type': 'application/json'
            }
        },
        'task1': {
            'cutoff_time': os.getenv('TASK1_CUTOFF_TIME', '09:30'),
            'max_wait_time': int(os.getenv('TASK1_MAX_WAIT_TIME', '900'))  # 15 minutes in seconds
        },
        'task2': {
            'cutoff_time': os.getenv('TASK2_CUTOFF_TIME', '10:35'),
            'max_wait_time': int(os.getenv('TASK2_MAX_WAIT_TIME', '900'))  # 15 minutes in seconds
        },
        'task3': {
            'cutoff_time': os.getenv('TASK3_CUTOFF_TIME', '12:35'),
            'newrelic_max_wait_time': int(os.getenv('TASK3_NEWRELIC_MAX_WAIT_TIME', '900')),  # 15 minutes
            'batch_control_max_wait_time': int(os.getenv('TASK3_BATCH_CONTROL_MAX_WAIT_TIME', '900')),  # 15 minutes
            'bulk_plan_max_wait_time': int(os.getenv('TASK3_BULK_PLAN_MAX_WAIT_TIME', '1200'))  # 20 minutes
        },
        'logging': {
            'level': os.getenv('LOG_LEVEL', 'INFO')
        },
        'business': {
            'cutoff_time': os.getenv('BUSINESS_TIME_CUTOFF', '09:30'),
            'timezone': os.getenv('TIMEZONE', 'Asia/Kolkata'),
            'newrelic_retry_interval': int(os.getenv('NEWRELIC_RETRY_INTERVAL', '300')),
            'newrelic_max_wait_time': int(os.getenv('NEWRELIC_MAX_WAIT_TIME', '0')),  # 0 = unlimited
            'time_format': int(os.getenv('TIME_FORMAT', '12'))  # 12 or 24 hour format
        },
        'email': {
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.office365.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'username': os.getenv('EMAIL_USERNAME'),
            'password': os.getenv('EMAIL_PASSWORD'),
            'from_email': os.getenv('EMAIL_FROM'),
            'team_email': os.getenv('TEAM_EMAIL'),
            'enabled': os.getenv('EMAIL_ENABLED', 'false').lower() == 'true'
        }
    }
    
    # Add authorization header if provided
    auth_header = os.getenv('ENDPOINT_AUTH_HEADER')
    if auth_header:
        config['endpoint']['headers']['Authorization'] = auth_header
        print(f"Authorization header configured for endpoint")
    else:
        print(f"No authentication header configured - using endpoint without authentication")
    
    # Validate required configuration
    required_vars = [
        ('NEWRELIC_ACCOUNT_ID', config['newrelic']['account_id']),
        ('NEWRELIC_API_KEY', config['newrelic']['api_key']),
        ('AZURE_STORAGE_CONNECTION_STRING', config['azure']['connection_string']),
        ('ENDPOINT_URL', config['endpoint']['url'])
    ]
    
    missing_vars = [var_name for var_name, value in required_vars if not value]
    
    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            f"Please set these variables or create a .env file based on .env.template"
        )
    
    return config


def validate_config(config: Dict) -> bool:
    """
    Validate that all required configuration is present and properly formatted.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if configuration is valid
        
    Raises:
        ValueError: If configuration is invalid
    """
    # Validate New Relic account ID (should be numeric)
    try:
        int(config['newrelic']['account_id'])
    except ValueError:
        raise ValueError("NEWRELIC_ACCOUNT_ID must be a numeric value")
    
    # Validate Azure connection string format
    azure_conn = config['azure']['connection_string']
    required_azure_keys = ['DefaultEndpointsProtocol', 'AccountName', 'AccountKey']
    
    for key in required_azure_keys:
        if key not in azure_conn:
            raise ValueError(f"Azure connection string missing required component: {key}")
    
    # Validate endpoint URL format
    endpoint_url = config['endpoint']['url']
    if not (endpoint_url.startswith('http://') or endpoint_url.startswith('https://')):
        raise ValueError("ENDPOINT_URL must start with http:// or https://")
    
    return True