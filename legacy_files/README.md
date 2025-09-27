# Legacy Files Archive

This directory contains all the old/legacy files that were moved during the project restructuring to maintain a clean, professional project structure.

## Directory Structure

```
legacy_files/
├── backup_files/           # All .backup and .safe_backup files
├── old_task_files/         # Original task files and old main.py, config.py, scheduler.py
├── old_test_files/         # Individual test scripts and temporary test files
├── old_scripts/            # Utility scripts, demo scripts, fix scripts, debug scripts
├── old_database_scripts/   # Database setup, verification, and test data SQL files  
└── old_logs/              # Individual log files (main logs/ directory preserved)
```

## What Was Moved

### Old Task Files
- `task2_inbound.py` - Original Task 2 implementation
- `task3_outbound.py` - Original Task 3 implementation  
- `main.py` - Original main entry point
- `config.py` - Original configuration file
- `scheduler.py` - Original scheduler implementation

### Backup Files
- All `*.backup` and `*.safe_backup` files
- These were created during development iterations

### Test Files
- `test_all_tasks.py` - Combined task testing
- `test_basic_auth.py` - Authentication testing
- `test_components.py` - Component testing
- `test_db_connection.py` - Database connection testing
- `test_script.py` - General test script
- `test_sql_logging.py` - SQL logging tests
- `test_task1.py`, `test_task2.py`, `test_task3.py` - Individual task tests
- `test_menu.bat`, `test_menu.ps1` - Test menu scripts
- `test_query_structure.py` - Temporary query structure test

### Utility Scripts
- `check_aggregation_counts.py` - Database count verification
- `clear_main_tables.py` - Table cleanup utility
- `create_otm_bulkplan_file.py` - OTM bulk plan file creator
- `create_test_rpa_blob.py` - RPA blob test creator  
- `debug_blob_search.py` - Blob storage debugging
- `demo_*.py` - Various demonstration scripts
- `fix_*.py` - Data fixing and correction scripts
- `generate_dummy_data.py` - Test data generation
- `load_azure_test_data.py` - Azure test data loader
- `show_task2_sql.py` - SQL query display utility

### Database Scripts
- `automation_database_setup.sql` - Main database setup
- `setup_*_database*.sql` - Individual database setup scripts
- `verify_*_database.sql` - Database verification scripts
- `azure_sql_test_data.sql` - Azure SQL test data
- `dummy_data.sql` - Dummy data for testing
- `verify_database_setup.sql` - Database setup verification

### Log Files
- Individual `.log` files generated during development
- The main `logs/` directory structure is preserved

## Current Project Structure (Kept)

The following files and directories remain in the main project for the new professional structure:

### Core Project Files
- `.env`, `.env.template` - Environment configuration
- `README.md` - Project documentation
- `requirements.txt` - Python dependencies
- `run.bat`, `run.ps1` - Execution scripts
- `PROJECT_STRUCTURE.md` - Project structure documentation

### New Professional Structure
- `src/` - New modular source code structure
  - `src/main.py` - New professional entry point
  - `src/core/` - Core modules (config, database, etc.)
  - `src/tasks/` - Modularized task implementations
  - `src/utils/` - Utility modules
  - `src/config/queries/` - SQL query configurations
- `database/` - Database setup and verification
- `docs/` - Documentation
- `scripts/` - Utility scripts
- `tests/` - New organized test structure
- `logs/` - Logging directory (structure preserved)
- `venv/` - Python virtual environment

### Documentation Files
- `AZURE_*.md`, `DATABASE_*.md` - Setup and configuration guides
- `TESTING_GUIDE.md`, `LOCAL_SETUP.md` - Development guides
- `SQL_QUERIES_RESTRUCTURING_*.md` - Query restructuring documentation

## Recovery

If you need any of these legacy files:
1. They are safely stored in this `legacy_files/` directory
2. All files maintain their original names and content
3. You can copy them back to the main directory if needed
4. The file organization makes it easy to find what you need

## Cleanup Date
Files moved on: September 26, 2025