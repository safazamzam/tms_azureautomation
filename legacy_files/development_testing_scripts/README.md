# Development Testing Scripts (Legacy)

This directory contains testing and demo scripts that were used during the development phase of the SQL query restructuring project.

## Moved Files (September 26, 2025)

### Testing Scripts
- `test_all_scripts.py` - Comprehensive testing suite (93.1% success rate)
- `test_individual_tasks.py` - Individual task testing framework
- `test_task1_individual.py` - Task 1 specific testing
- `test_task2_individual.py` - Task 2 specific testing  
- `test_task3_individual.py` - Task 3 specific testing
- `test_task_components.py` - Component-level testing

### Demo & Alternative Runners
- `demo_task_execution.py` - Task execution demonstration script
- `quick_task_runner.py` - Alternative command-line task runner

### Documentation
- `TASK_TESTING_RESULTS.md` - Development testing results and analysis

## Why These Were Moved

These files served their purpose during the development and testing phase but are no longer needed in the main project structure because:

1. **Production System**: The main system now uses `src/main.py` for task execution
2. **Professional Structure**: Testing utilities are now in the `tests/` directory  
3. **Redundancy**: Multiple runners created confusion - `src/main.py` is the standard
4. **Development Phase Complete**: SQL query restructuring and testing phase is finished

## Current Production Files

The production system now uses:
- `src/main.py` - Main task runner and scheduler
- `HOW_TO_RUN_TASKS.md` - Official task execution guide
- `tests/` directory - Formal testing structure
- `run.bat` and `run.ps1` - Simple batch/PowerShell wrappers

## Access These Files

If you need to reference these development scripts:
```bash
cd legacy_files/development_testing_scripts
ls -la
```

**Note**: These scripts may not work with the current src/ structure without path adjustments.