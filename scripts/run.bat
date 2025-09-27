@echo off
echo TMS-OTM Automation System
echo ========================

if "%1"=="" (
    echo Usage: run.bat [task1^|task2^|task3^|scheduler^|all^|help]
    echo.
    echo Commands:
    echo   task1     - Run Task 1 ^(Morning Data Collection^)
    echo   task2     - Run Task 2 ^(Inbound Operations Check^)
    echo   task3     - Run Task 3 ^(Outbound Operations Check^)
    echo   scheduler - Run the scheduler ^(default^)
    echo   all       - Run all tasks sequentially
    echo   help      - Show help message
    echo.
    goto end
)

python src/main.py %1

:end

REM Check exit code
if errorlevel 1 (
    echo.
    echo Script completed with errors. Check automation.log for details.
) else (
    echo.
    echo Script completed successfully.
)

echo.
pause