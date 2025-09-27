#!/usr/bin/env python3
"""
Task Scheduler Module
=====================
Combined scheduler for Task 1, Task 2, and Task 3 automation.
Determines which task to run based on current time and schedules.

Task 1 (09:30 AM IST): Morning Data Collection
Task 2 (10:35 AM IST): Inbound Operations Check  
Task 3 (12:35 PM IST): Outbound Operations Check
"""

import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Optional
import pytz
import schedule


class TaskScheduler:
    """Scheduler that manages automated task execution based on time."""
    
    def __init__(self, config: Dict):
        """Initialize the task scheduler"""
        self.config = config
        self.timezone = pytz.timezone(config['business']['timezone'])
        self.logger = logging.getLogger(__name__)
        
        # Import task classes
        from ..tasks.task1_morning_data import Task1MorningDataCollector
        from ..tasks.task2_inbound import Task2InboundChecker
        from ..tasks.task3_outbound import Task3OutboundChecker
        
        self.task1_class = Task1MorningDataCollector
        self.task2_class = Task2InboundChecker
        self.task3_class = Task3OutboundChecker
    
    def get_current_time_ist(self) -> datetime:
        """Get current time in configured timezone."""
        return datetime.now(self.timezone)
    
    def should_run_task1(self) -> bool:
        """Check if Task 1 should run based on cutoff time."""
        current_time = self.get_current_time_ist()
        task1_cutoff = self.config.get('task1', {}).get('cutoff_time', '09:30')
        cutoff_hour, cutoff_minute = map(int, task1_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def should_run_task2(self) -> bool:
        """Check if Task 2 should run based on cutoff time."""
        current_time = self.get_current_time_ist()
        task2_cutoff = self.config.get('task2', {}).get('cutoff_time', '10:35')
        cutoff_hour, cutoff_minute = map(int, task2_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def should_run_task3(self) -> bool:
        """Check if Task 3 should run based on cutoff time."""
        current_time = self.get_current_time_ist()
        task3_cutoff = self.config.get('task3', {}).get('cutoff_time', '12:35')
        cutoff_hour, cutoff_minute = map(int, task3_cutoff.split(':'))
        
        return (current_time.hour > cutoff_hour or 
                (current_time.hour == cutoff_hour and current_time.minute >= cutoff_minute))
    
    def determine_task(self) -> Optional[str]:
        """Determine which task should run based on current time."""
        current_time = self.get_current_time_ist()
        current_time_str = current_time.strftime('%H:%M')
        
        task1_cutoff = self.config.get('task1', {}).get('cutoff_time', '09:30')
        task2_cutoff = self.config.get('task2', {}).get('cutoff_time', '10:35')
        task3_cutoff = self.config.get('task3', {}).get('cutoff_time', '12:35')
        
        self.logger.info(f"Current time ({self.config['business']['timezone']}): {current_time_str}")
        self.logger.info(f"Task 1 cutoff: {task1_cutoff}")
        self.logger.info(f"Task 2 cutoff: {task2_cutoff}")
        self.logger.info(f"Task 3 cutoff: {task3_cutoff}")
        
        if self.should_run_task3():
            return 'task3'
        elif self.should_run_task2():
            return 'task2'
        elif self.should_run_task1():
            return 'task1'
        else:
            return None
    
    def run_task1(self) -> bool:
        """Execute Task 1"""
        try:
            self.logger.info("🌅 Executing Task 1: Morning Data Collection")
            task1 = self.task1_class(self.config)
            return task1.run_task1()
        except Exception as e:
            self.logger.error(f"Task 1 failed: {e}")
            return False
    
    def run_task2(self) -> bool:
        """Execute Task 2"""
        try:
            self.logger.info("📥 Executing Task 2: Inbound Operations Check")
            task2 = self.task2_class(self.config)
            return task2.run_task2()
        except Exception as e:
            self.logger.error(f"Task 2 failed: {e}")
            return False
    
    def run_task3(self) -> bool:
        """Execute Task 3"""
        try:
            self.logger.info("📤 Executing Task 3: Outbound Operations Check")
            task3 = self.task3_class(self.config)
            return task3.run_task3()
        except Exception as e:
            self.logger.error(f"Task 3 failed: {e}")
            return False
    
    def run_scheduled_task(self) -> bool:
        """Run the appropriate task based on schedule."""
        task_to_run = self.determine_task()
        
        if task_to_run == 'task1':
            return self.run_task1()
        elif task_to_run == 'task2':
            return self.run_task2()
        elif task_to_run == 'task3':
            return self.run_task3()
        else:
            current_time = self.get_current_time_ist()
            self.logger.info(f"⏰ No tasks scheduled to run at {current_time.strftime('%H:%M')}")
            self.logger.info("📋 Tasks schedule:")
            self.logger.info(f"  Task 1: {self.config.get('task1', {}).get('cutoff_time', '09:30')} onwards")
            self.logger.info(f"  Task 2: {self.config.get('task2', {}).get('cutoff_time', '10:35')} onwards")
            self.logger.info(f"  Task 3: {self.config.get('task3', {}).get('cutoff_time', '12:35')} onwards")
            return True
    
    def setup_scheduled_jobs(self) -> None:
        """Setup scheduled jobs using the schedule library"""
        task1_time = self.config.get('task1', {}).get('cutoff_time', '09:30')
        task2_time = self.config.get('task2', {}).get('cutoff_time', '10:35')
        task3_time = self.config.get('task3', {}).get('cutoff_time', '12:35')
        
        # Schedule daily tasks
        schedule.every().day.at(task1_time).do(self.run_task1)
        schedule.every().day.at(task2_time).do(self.run_task2)
        schedule.every().day.at(task3_time).do(self.run_task3)
        
        self.logger.info("📅 Scheduled jobs configured:")
        self.logger.info(f"  Task 1: Daily at {task1_time}")
        self.logger.info(f"  Task 2: Daily at {task2_time}")
        self.logger.info(f"  Task 3: Daily at {task3_time}")
    
    def start(self, run_pending: bool = True) -> None:
        """
        Start the scheduler
        
        Args:
            run_pending: If True, runs any pending tasks immediately based on current time
        """
        self.logger.info("🚀 Starting TMS-OTM Task Scheduler")
        
        if run_pending:
            # Check and run any pending tasks based on current time
            self.logger.info("🔍 Checking for pending tasks...")
            self.run_scheduled_task()
        
        # Setup scheduled jobs for continuous operation
        self.setup_scheduled_jobs()
        
        self.logger.info("⏰ Scheduler running... Press Ctrl+C to stop")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            self.logger.info("🛑 Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"❌ Scheduler error: {e}")
            raise