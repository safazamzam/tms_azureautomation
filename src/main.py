#!/usr/bin/env python3
"""
Main Application Entry Point
=============================
TMS-OTM Automation System

This is the main entry point for the TMS-OTM automation system.
It provides options to run individual tasks or the complete scheduler.

Author: Automation Team
Version: 1.0.0
Created: September 2025
"""

import sys
import os
import logging
from datetime import datetime
from typing import Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.core.scheduler import TaskScheduler
from src.tasks.task1_morning_data import Task1MorningDataCollector
from src.tasks.task2_inbound import Task2InboundChecker
from src.tasks.task3_outbound import Task3OutboundChecker
from src.core.config import load_config
from src.utils.logging_config import setup_logging

class AutomationApp:
    """Main application class for TMS-OTM automation system"""
    
    def __init__(self):
        """Initialize the automation application"""
        self.config = load_config()
        setup_logging(self.config)
        self.logger = logging.getLogger(__name__)
        
    def run_task1(self) -> bool:
        """Run Task 1 - Morning Data Collection"""
        self.logger.info("=" * 60)
        self.logger.info("🌅 RUNNING TASK 1 - MORNING DATA COLLECTION")
        self.logger.info("=" * 60)
        
        try:
            task1 = Task1MorningDataCollector(self.config)
            return task1.run_task1()
        except Exception as e:
            self.logger.error(f"Task 1 failed with error: {e}")
            return False
    
    def run_task2(self) -> bool:
        """Run Task 2 - Inbound Operations Check"""
        self.logger.info("=" * 60)
        self.logger.info("📥 RUNNING TASK 2 - INBOUND OPERATIONS CHECK")
        self.logger.info("=" * 60)
        
        try:
            task2 = Task2InboundChecker(self.config)
            return task2.run_task2()
        except Exception as e:
            self.logger.error(f"Task 2 failed with error: {e}")
            return False
    
    def run_task3(self) -> bool:
        """Run Task 3 - Outbound Operations Check"""
        self.logger.info("=" * 60)
        self.logger.info("📤 RUNNING TASK 3 - OUTBOUND OPERATIONS CHECK")
        self.logger.info("=" * 60)
        
        try:
            task3 = Task3OutboundChecker(self.config)
            return task3.run_task3()
        except Exception as e:
            self.logger.error(f"Task 3 failed with error: {e}")
            return False
    
    def run_scheduler(self) -> None:
        """Run the complete scheduler"""
        self.logger.info("=" * 60)
        self.logger.info("🕐 STARTING TMS-OTM AUTOMATION SCHEDULER")
        self.logger.info("=" * 60)
        
        try:
            scheduler = TaskScheduler(self.config)
            scheduler.start()
        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler failed with error: {e}")
    
    def run_all_tasks(self) -> None:
        """Run all tasks sequentially for testing"""
        self.logger.info("=" * 60)
        self.logger.info("🚀 RUNNING ALL TASKS SEQUENTIALLY")
        self.logger.info("=" * 60)
        
        results = {
            'task1': self.run_task1(),
            'task2': self.run_task2(),
            'task3': self.run_task3()
        }
        
        self.logger.info("=" * 60)
        self.logger.info("📊 EXECUTION SUMMARY")
        self.logger.info("=" * 60)
        
        for task, success in results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            self.logger.info(f"{task.upper()}: {status}")

def print_usage():
    """Print usage information"""
    print("""
🔧 TMS-OTM Automation System
============================

Usage: python src/main.py [command]

Commands:
    task1      - Run Task 1 (Morning Data Collection)
    task2      - Run Task 2 (Inbound Operations Check)
    task3      - Run Task 3 (Outbound Operations Check)
    scheduler  - Run the complete scheduler (default)
    all        - Run all tasks sequentially
    help       - Show this help message

Examples:
    python src/main.py task1
    python src/main.py scheduler
    python src/main.py all
    """)

def main():
    """Main entry point"""
    try:
        app = AutomationApp()
        
        # Get command from command line arguments
        command = sys.argv[1].lower() if len(sys.argv) > 1 else 'scheduler'
        
        if command == 'task1':
            app.run_task1()
        elif command == 'task2':
            app.run_task2()
        elif command == 'task3':
            app.run_task3()
        elif command == 'all':
            app.run_all_tasks()
        elif command == 'scheduler':
            app.run_scheduler()
        elif command in ['help', '--help', '-h']:
            print_usage()
        else:
            print(f"Unknown command: {command}")
            print_usage()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Application failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()