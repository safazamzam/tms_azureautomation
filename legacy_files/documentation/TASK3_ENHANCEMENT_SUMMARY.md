# Task 3 Enhancement Summary: New Relic Prerequisite Integration

## Overview
Enhanced Task 3 to include New Relic monitoring as a prerequisite step before executing outbound operations validation. Task 3 now waits for specific New Relic log data before proceeding with database validations.

## New Workflow

### Previous Flow
```
Task 3 (12:35 PM IST) → 
  Step 1-6: SQL validations → 
  Payload construction → 
  Webhook delivery
```

### Enhanced Flow
```
Task 3 (12:35 PM IST) → 
  Step 0: New Relic prerequisite check → 
  Step 1-6: SQL validations → 
  Payload construction → 
  Webhook delivery
```

## New Relic Integration Details

### Query Configuration
- **NRQL Query**: `SELECT level,message FROM Log WHERE allColumnSearch('Total Orderlines in File', insensitive: true) AND allColumnSearch('receiveQueueMessage', insensitive: true) and level='INFO' SINCE 24 hours ago`
- **Purpose**: Check for "Total Orderlines in File" completion messages
- **Timeout**: 300 seconds (5 minutes)
- **Retry Logic**: Every 30 seconds with exponential backoff

### Prerequisites
- New Relic API Key configured in environment variables
- GraphQL endpoint access to New Relic's API
- Proper NRQL query permissions

## Code Changes

### 1. Enhanced Task3OutboundChecker Class
```python
def __init__(self, config):
    # ... existing initialization ...
    
    # Initialize New Relic monitor
    self.newrelic_monitor = NewRelicMonitor(
        config['newrelic']['api_key'],
        config['newrelic']['account_id']
    )

def check_newrelic_orderlines_completion(self) -> bool:
    """Check New Relic for 'Total Orderlines in File' completion with retries."""
    # Custom NRQL query with retry logic
    # Returns True when orderlines completion is confirmed
```

### 2. Updated Task 3 Execution Flow
```python
def run_task3(self) -> bool:
    # Step 0: Check New Relic for orderlines completion (PREREQUISITE)
    if not self.check_newrelic_orderlines_completion():
        logging.error("❌ New Relic orderlines completion check failed - stopping Task 3")
        return False
    
    # Proceed with existing validations only after New Relic confirmation
    # ... rest of validation steps ...
```

## Benefits

1. **Data Dependency Management**: Ensures outbound validation only occurs after required data processing is complete
2. **Reliability**: Prevents false negatives from running validations before data is ready
3. **Monitoring Integration**: Leverages existing New Relic infrastructure for process coordination
4. **Error Prevention**: Stops execution early if prerequisite data is not available

## Testing

- **Test Script Updated**: `test_task3.py` includes mock New Relic prerequisite check
- **Validation**: Successfully tested complete flow with prerequisite step
- **Mock Functionality**: Test environment bypasses actual New Relic calls with mock responses

## Configuration Requirements

### Environment Variables
```bash
# New Relic Configuration (already exists for Task 1)
NEWRELIC_API_KEY=your_api_key_here
NEWRELIC_ACCOUNT_ID=your_account_id_here
```

### Query Customization
The NRQL query can be customized by modifying the `check_newrelic_orderlines_completion()` method in `task3_outbound.py`.

## Impact on Existing Functionality

- **No Breaking Changes**: Existing Task 1 and Task 2 functionality remains unchanged
- **Backward Compatible**: Task 3 maintains all existing validation logic
- **Enhanced Reliability**: Added prerequisite check improves overall system reliability
- **Consistent Architecture**: Uses same New Relic integration as Task 1

## Future Enhancements

1. **Configurable NRQL**: Make the New Relic query configurable via environment variables
2. **Alternative Prerequisites**: Support multiple prerequisite sources beyond New Relic
3. **Enhanced Monitoring**: Add metrics for prerequisite wait times
4. **Timeout Configuration**: Make timeout values configurable per environment

## Files Modified

1. `task3_outbound.py` - Added New Relic integration and prerequisite check
2. `test_task3.py` - Updated test with mock New Relic functionality  
3. `scheduler.py` - Updated documentation to reflect new prerequisite step
4. `TASK3_ENHANCEMENT_SUMMARY.md` - This documentation file

---

**Status**: ✅ Complete and Tested
**Version**: Enhanced Task 3 with New Relic Prerequisites
**Date**: September 26, 2025