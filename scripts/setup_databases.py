#!/usr/bin/env python3
"""
Database Setup Utility Script
==============================
Utility script to create test data in all databases for automation system testing.
"""

import os
import sys
import logging
import subprocess
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.config import load_config
from src.utils.logging_config import setup_logging


def run_sql_script(script_path: str, database_name: str, config: dict) -> bool:
    """
    Execute a SQL script against a specific database.
    
    Args:
        script_path: Path to the SQL script file
        database_name: Target database name
        config: Configuration dictionary
        
    Returns:
        True if successful, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    if not os.path.exists(script_path):
        logger.error(f"❌ SQL script not found: {script_path}")
        return False
    
    try:
        server = config['sql']['server']
        username = config['sql']['username']
        password = config['sql']['password']
        
        # Build sqlcmd command
        cmd = [
            'sqlcmd',
            '-S', server,
            '-d', database_name,
            '-U', username,
            '-P', password,
            '-i', script_path,
            '-o', f'logs/setup_{database_name.replace("-", "_")}.log'
        ]
        
        logger.info(f"🔧 Executing SQL script: {os.path.basename(script_path)} on {database_name}")
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ SQL script executed successfully on {database_name}")
            return True
        else:
            logger.error(f"❌ SQL script failed on {database_name}: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error executing SQL script: {e}")
        return False


def setup_all_databases(config: dict) -> bool:
    """
    Setup all databases with test data.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if all setups successful, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    # Database setup scripts mapping
    scripts = {
        config['sql']['db_mytr']: 'database/setup/setup_mytr_database_final.sql',
        config['sql']['db_transportation']: 'database/setup/setup_transportation_database_final.sql',
        config['sql']['db_rpa']: 'database/setup/setup_rpa_database_final.sql',
        config['sql']['db_order_aggregation']: 'database/setup/setup_order_aggregation_database_final.sql'
    }
    
    logger.info("🚀 Starting database setup process...")
    logger.info(f"📋 Setting up {len(scripts)} databases with test data")
    
    success_count = 0
    for database, script_path in scripts.items():
        script_full_path = os.path.join(project_root, script_path)
        
        if run_sql_script(script_full_path, database, config):
            success_count += 1
        else:
            logger.error(f"❌ Failed to setup database: {database}")
    
    if success_count == len(scripts):
        logger.info("🎉 All databases setup completed successfully!")
        return True
    else:
        logger.error(f"❌ Database setup completed with errors. {success_count}/{len(scripts)} successful")
        return False


def verify_setup(config: dict) -> bool:
    """
    Verify database setup by running verification scripts.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if verification successful, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    # Verification scripts mapping
    scripts = {
        config['sql']['db_mytr']: 'database/verification/verify_mytr_database.sql',
        config['sql']['db_transportation']: 'database/verification/verify_transportation_database.sql',
        config['sql']['db_rpa']: 'database/verification/verify_rpa_database.sql',
        config['sql']['db_order_aggregation']: 'database/verification/verify_order_aggregation_database.sql'
    }
    
    logger.info("🔍 Starting database verification process...")
    
    success_count = 0
    for database, script_path in scripts.items():
        script_full_path = os.path.join(project_root, script_path)
        
        if os.path.exists(script_full_path):
            if run_sql_script(script_full_path, database, config):
                success_count += 1
        else:
            logger.warning(f"⚠️  Verification script not found: {script_path}")
            success_count += 1  # Don't fail if verification script missing
    
    if success_count == len(scripts):
        logger.info("✅ Database verification completed successfully!")
        return True
    else:
        logger.error(f"❌ Database verification completed with errors")
        return False


def main():
    """Main entry point for database setup utility."""
    print("🗄️  DATABASE SETUP UTILITY")
    print("=" * 50)
    
    try:
        # Load configuration and setup logging
        config = load_config()
        setup_logging(config, 'database_setup.log')
        logger = logging.getLogger(__name__)
        
        # Create logs directory
        os.makedirs('logs', exist_ok=True)
        
        # Setup databases
        setup_success = setup_all_databases(config)
        
        if setup_success:
            # Verify setup
            verify_success = verify_setup(config)
            
            if verify_success:
                logger.info("🎉 Database setup and verification completed successfully!")
                print("\n✅ Database setup completed successfully!")
                print("📋 All databases are ready for automation testing")
                return True
            else:
                logger.warning("⚠️  Database setup completed but verification had issues")
                print("\n⚠️  Setup completed but verification had issues")
                return False
        else:
            logger.error("❌ Database setup failed")
            print("\n❌ Database setup failed - check logs for details")
            return False
            
    except Exception as e:
        print(f"❌ Database setup utility failed: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)