#!/usr/bin/env python3
"""
Combined Automation Script for Task 1, Task 2, and Task 3
Determines which task to run based on current time.

Task 1 (09:30 AM IST): New Relic monitoring + Azure blob processing
Task 2 (10:35 AM IST): Inbound operations checking + SQL validation
Task 3 (12:35 PM IST): New Relic prerequisite + Outbound operations checking + SQL validation
"""

import sys
import logging
from datetime import datetime
import pytz
from config import load_config, validate_config
from main import AutomationScript
from task2_inbound import Task2InboundChecker
from task3_outbound import Task3OutboundChecker


class CombinedTaskScheduler:
    """Scheduler that determines which task to run based on current time."""
    
    def __init__(self, config):
        self.config = config
        self.timezone = pytz.timezone(config['business']['timezone'])
    
    def get_current_time_ist(self):
        """Get current time in IST."""
        return datetime.now(self.timezone)
    
    def should_run_task1(self) -> bool:
        """Check if Task 1 should run (09:30 AM IST or later)."""
        current_time = self.get_current_time_ist()
        task1_cutoff = self.config.get('task1', {}).get('cutoff_time', '09:30')
        cutoff_hour, cutoff_minute = map(int, task1_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def should_run_task2(self) -> bool:
        """Check if Task 2 should run (10:35 AM IST or later)."""
        current_time = self.get_current_time_ist()
        task2_cutoff = self.config.get('task2', {}).get('cutoff_time', '10:35')
        cutoff_hour, cutoff_minute = map(int, task2_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def should_run_task3(self) -> bool:
        """Check if Task 3 should run (12:35 PM IST or later)."""
        current_time = self.get_current_time_ist()
        task3_cutoff = self.config.get('task3', {}).get('cutoff_time', '12:35')
        cutoff_hour, cutoff_minute = map(int, task3_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def determine_task(self) -> str:
        """Determine which task should run based on current time."""
        current_time = self.get_current_time_ist()
        current_time_str = current_time.strftime('%H:%M')
        
        task1_cutoff = self.config.get('task1', {}).get('cutoff_time', '09:30')
        task2_cutoff = self.config.get('task2', {}).get('cutoff_time', '10:35')
        task3_cutoff = self.config.get('task3', {}).get('cutoff_time', '12:35')
        
        logging.info(f"Current time (IST): {current_time_str}")
        logging.info(f"Task 1 cutoff: {task1_cutoff}")
        logging.info(f"Task 2 cutoff: {task2_cutoff}")
        logging.info(f"Task 3 cutoff: {task3_cutoff}")
        
        if self.should_run_task3():
            return 'task3'
        elif self.should_run_task2():
            return 'task2'
        elif self.should_run_task1():
            return 'task1'
        else:
            return 'none'
    
    def run_scheduled_task(self) -> bool:
        """Run the appropriate task based on schedule."""
        task_to_run = self.determine_task()
        
        if task_to_run == 'task1':
            logging.info("🚀 Running Task 1: New Relic + Azure Blob Processing")
            task1_script = AutomationScript(self.config)
            return task1_script.run()
            
        elif task_to_run == 'task2':
            logging.info("🚀 Running Task 2: Inbound Operations Check")
            task2_checker = Task2InboundChecker(self.config)
            return task2_checker.run_task2()
            
        elif task_to_run == 'task3':
            logging.info("🚀 Running Task 3: Outbound Operations Check")
            task3_checker = Task3OutboundChecker(self.config)
            return task3_checker.run_task3()
            
        else:
            current_time = self.get_current_time_ist()
            logging.info(f"⏰ No tasks scheduled to run at {current_time.strftime('%H:%M')} IST")
            logging.info("Tasks schedule:")
            logging.info(f"  Task 1: {self.config.get('task1', {}).get('cutoff_time', '09:30')} IST onwards")
            logging.info(f"  Task 2: {self.config.get('task2', {}).get('cutoff_time', '10:35')} IST onwards")
            logging.info(f"  Task 3: {self.config.get('task3', {}).get('cutoff_time', '12:35')} IST onwards")
            return True


def main():
    """Main entry point for combined task scheduling."""
    print("🤖 AUTOMATED TASK SCHEDULER")
    print("=" * 50)
    print("Task 1 (09:30 AM IST): New Relic + Blob Processing")
    print("Task 2 (10:35 AM IST): Inbound Operations Check")
    print("Task 3 (12:35 PM IST): New Relic Prerequisite + Outbound Operations Check")
    print()
    
    try:
        config = load_config()
        validate_config(config)
        
        scheduler = CombinedTaskScheduler(config)
        success = scheduler.run_scheduled_task()
        
        if success:
            print("\n🎉 Scheduled task completed successfully!")
        else:
            print("\n❌ Scheduled task completed with issues")
        
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Task interrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()