"""
Logging Configuration Module
============================
Centralized logging setup for the TMS-OTM automation system.
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from typing import Dict, Optional


def setup_logging(config: Dict, log_file: Optional[str] = None) -> None:
    """
    Setup centralized logging configuration.
    
    Args:
        config: Configuration dictionary
        log_file: Optional custom log file name
    """
    # Get project root directory
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    logs_dir = os.path.join(project_root, 'logs')
    
    # Create logs directory if it doesn't exist
    os.makedirs(logs_dir, exist_ok=True)
    
    # Determine log file name
    if not log_file:
        timestamp = datetime.now().strftime('%Y-%m-%d')
        log_file = f'automation_{timestamp}.log'
    
    log_path = os.path.join(logs_dir, log_file)
    
    # Get log level from config
    log_level = getattr(logging, config.get('logging', {}).get('level', 'INFO').upper())
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear any existing handlers
    root_logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_path,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Use simple formatter for console to avoid clutter
    if log_level <= logging.INFO:
        console_handler.setFormatter(simple_formatter)
    else:
        console_handler.setFormatter(detailed_formatter)
    
    # Configure console handler encoding for Windows
    if sys.platform.startswith('win'):
        console_handler.stream = sys.stdout
        # Force UTF-8 encoding to handle emojis
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    
    root_logger.addHandler(console_handler)
    
    # Suppress some noisy loggers
    logging.getLogger('azure.core.pipeline.policies.http_logging_policy').setLevel(logging.WARNING)
    logging.getLogger('azure.storage.blob').setLevel(logging.WARNING)
    logging.getLogger('urllib3.connectionpool').setLevel(logging.WARNING)
    
    logging.info(f"Logging initialized - Level: {logging.getLevelName(log_level)}")
    logging.info(f"Log file: {log_path}")


def get_task_logger(task_name: str) -> logging.Logger:
    """
    Get a logger instance for a specific task.
    
    Args:
        task_name: Name of the task (e.g., 'task1', 'task2', 'task3')
        
    Returns:
        Logger instance
    """
    return logging.getLogger(f"automation.{task_name}")


def get_component_logger(component_name: str) -> logging.Logger:
    """
    Get a logger instance for a specific component.
    
    Args:
        component_name: Name of the component (e.g., 'database', 'blob_storage', 'newrelic')
        
    Returns:
        Logger instance
    """
    return logging.getLogger(f"automation.{component_name}")


class SafeUnicodeFormatter(logging.Formatter):
    """
    Custom formatter that safely handles Unicode characters for Windows compatibility.
    """
    
    def format(self, record):
        """Format the record with safe Unicode handling"""
        # Replace problematic Unicode characters
        if hasattr(record, 'msg') and isinstance(record.msg, str):
            record.msg = record.msg.encode('ascii', 'replace').decode('ascii')
        
        # Format using parent class
        return super().format(record)