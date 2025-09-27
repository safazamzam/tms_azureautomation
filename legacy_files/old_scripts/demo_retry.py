#!/usr/bin/env python3
"""
Quick demonstration of the New Relic retry mechanism.
This script shows how the retry logic works without requiring actual New Relic data.
"""

import logging
import time
from datetime import datetime
from config import load_config


class MockNewRelicMonitor:
    """Mock New Relic monitor for demonstration."""
    
    def __init__(self):
        self.call_count = 0
    
    def check_job_completion_logs(self) -> bool:
        """Mock job completion check - succeeds after 3 attempts."""
        self.call_count += 1
        
        # Simulate finding logs after 3 attempts (for demo)
        if self.call_count >= 3:
            logging.info("🎯 Mock: Job completion logs found!")
            return True
        else:
            logging.info(f"🔍 Mock: No logs found (attempt {self.call_count})")
            return False


def demo_retry_mechanism():
    """Demonstrate the retry mechanism with mock data."""
    print("🚀 New Relic Retry Mechanism Demo")
    print("=" * 50)
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Load config
    try:
        config = load_config()
        retry_interval = config['business']['newrelic_retry_interval']
        max_wait_time = config['business']['newrelic_max_wait_time']
    except:
        # Use defaults if config fails
        retry_interval = 10  # Shorter for demo
        max_wait_time = 0
    
    print(f"📋 Configuration:")
    print(f"   Retry Interval: {retry_interval}s")
    print(f"   Max Wait Time: {max_wait_time}s ({'unlimited' if max_wait_time == 0 else 'limited'})")
    print(f"   This demo will succeed after 3 attempts")
    print()
    
    # Mock components
    nr_monitor = MockNewRelicMonitor()
    start_time = datetime.now()
    attempt = 1
    
    print("🔄 Starting retry loop...")
    print()
    
    while True:
        logging.info(f"Attempt #{attempt}: Checking New Relic logs")
        
        # Check for logs
        if nr_monitor.check_job_completion_logs():
            elapsed_time = (datetime.now() - start_time).total_seconds()
            logging.info(f"✅ Success after {elapsed_time:.0f}s ({attempt} attempts)")
            break
        
        # Calculate elapsed time
        elapsed_time = (datetime.now() - start_time).total_seconds()
        
        # Check max wait time
        if max_wait_time > 0 and elapsed_time >= max_wait_time:
            logging.error(f"❌ Max wait time exceeded")
            break
        
        # Show status
        logging.info(f"⏳ No logs found. Elapsed: {elapsed_time:.0f}s")
        
        # For demo, use shorter interval
        demo_interval = min(retry_interval, 10)
        next_retry = datetime.now()
        next_retry = next_retry.replace(second=next_retry.second + demo_interval)
        logging.info(f"⏰ Next retry at: {next_retry.strftime('%H:%M:%S')} (in {demo_interval}s)")
        
        # Wait
        try:
            time.sleep(demo_interval)
        except KeyboardInterrupt:
            logging.info("🛑 Demo interrupted by user")
            break
        
        attempt += 1
    
    print()
    print("🏁 Demo completed!")
    print("In the actual script, this process continues until real New Relic logs are found.")


if __name__ == "__main__":
    demo_retry_mechanism()