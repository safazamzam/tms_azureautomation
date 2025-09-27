@echo off
REM Easy Testing Script for All Automation Tasks
REM Run this from the automation directory

echo.
echo ============================================
echo    AUTOMATION TASKS - TESTING MENU
echo ============================================
echo.
echo Choose your testing option:
echo.
echo 1. Test Task 1 (New Relic + Azure Blobs)
echo 2. Test Task 2 (Inbound Operations + SQL)
echo 3. Test Task 3 (New Relic Prerequisites + Outbound)
echo 4. Test Production Scheduler
echo 5. Test Individual Components
echo 6. Run All Tests Sequentially
echo 7. Exit
echo.

set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto task1
if "%choice%"=="2" goto task2
if "%choice%"=="3" goto task3
if "%choice%"=="4" goto scheduler
if "%choice%"=="5" goto components
if "%choice%"=="6" goto all_tests
if "%choice%"=="7" goto exit

echo Invalid choice. Please try again.
pause
goto menu

:task1
echo.
echo ==========================================
echo Testing Task 1 (New Relic + Azure Blobs)
echo ==========================================
python test_script.py
echo.
echo Task 1 test completed!
pause
goto menu

:task2
echo.
echo ===============================================
echo Testing Task 2 (Inbound Operations + SQL)
echo ===============================================
python test_task2.py
echo.
echo Task 2 test completed!
pause
goto menu

:task3
echo.
echo ======================================================
echo Testing Task 3 (New Relic Prerequisites + Outbound)
echo ======================================================
python test_task3.py
echo.
echo Task 3 test completed!
pause
goto menu

:scheduler
echo.
echo ================================
echo Testing Production Scheduler
echo ================================
echo WARNING: This will run actual tasks based on current time!
set /p confirm="Continue? (y/N): "
if /i "%confirm%"=="y" (
    python scheduler.py
) else (
    echo Scheduler test cancelled.
)
echo.
pause
goto menu

:components
echo.
echo ================================
echo Testing Individual Components
echo ================================
python test_components.py
echo.
echo Component tests completed!
pause
goto menu

:all_tests
echo.
echo ================================
echo Running All Tests Sequentially
echo ================================
echo.
echo [1/3] Testing Task 1...
python test_script.py
echo.
echo [2/3] Testing Task 2...
python test_task2.py
echo.
echo [3/3] Testing Task 3...
python test_task3.py
echo.
echo ================================
echo All tests completed!
echo ================================
pause
goto menu

:menu
cls
goto start

:exit
echo.
echo Goodbye!
exit

:start
goto menu