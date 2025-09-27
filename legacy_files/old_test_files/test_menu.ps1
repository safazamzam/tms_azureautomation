# PowerShell Testing Script for All Automation Tasks
# Run this from the automation directory

function Show-Menu {
    Clear-Host
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "    AUTOMATION TASKS - TESTING MENU" -ForegroundColor Yellow
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Choose your testing option:" -ForegroundColor White
    Write-Host ""
    Write-Host "1. Test Task 1 (New Relic + Azure Blobs)" -ForegroundColor Green
    Write-Host "2. Test Task 2 (Inbound Operations + SQL)" -ForegroundColor Green  
    Write-Host "3. Test Task 3 (New Relic Prerequisites + Outbound)" -ForegroundColor Green
    Write-Host "4. Test Production Scheduler" -ForegroundColor Yellow
    Write-Host "5. Test Individual Components" -ForegroundColor Blue
    Write-Host "6. Run All Tests Sequentially" -ForegroundColor Magenta
    Write-Host "7. View Testing Guide" -ForegroundColor White
    Write-Host "8. Exit" -ForegroundColor Red
    Write-Host ""
}

function Test-Task1 {
    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "Testing Task 1 (New Relic + Azure Blobs)" -ForegroundColor Yellow
    Write-Host "==========================================" -ForegroundColor Cyan
    python test_script.py
    Write-Host ""
    Write-Host "Task 1 test completed!" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Test-Task2 {
    Write-Host ""
    Write-Host "===============================================" -ForegroundColor Cyan
    Write-Host "Testing Task 2 (Inbound Operations + SQL)" -ForegroundColor Yellow
    Write-Host "===============================================" -ForegroundColor Cyan
    python test_task2.py
    Write-Host ""
    Write-Host "Task 2 test completed!" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Test-Task3 {
    Write-Host ""
    Write-Host "======================================================" -ForegroundColor Cyan
    Write-Host "Testing Task 3 (New Relic Prerequisites + Outbound)" -ForegroundColor Yellow
    Write-Host "======================================================" -ForegroundColor Cyan
    python test_task3.py
    Write-Host ""
    Write-Host "Task 3 test completed!" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Test-Scheduler {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host "Testing Production Scheduler" -ForegroundColor Yellow
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host "WARNING: This will run actual tasks based on current time!" -ForegroundColor Red
    $confirm = Read-Host "Continue? (y/N)"
    if ($confirm -eq 'y' -or $confirm -eq 'Y') {
        python scheduler.py
    } else {
        Write-Host "Scheduler test cancelled." -ForegroundColor Yellow
    }
    Write-Host ""
    Read-Host "Press Enter to continue"
}

function Test-Components {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host "Testing Individual Components" -ForegroundColor Yellow
    Write-Host "================================" -ForegroundColor Cyan
    python test_components.py
    Write-Host ""
    Write-Host "Component tests completed!" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Test-All {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host "Running All Tests Sequentially" -ForegroundColor Yellow
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "[1/3] Testing Task 1..." -ForegroundColor Blue
    python test_script.py
    Write-Host ""
    Write-Host "[2/3] Testing Task 2..." -ForegroundColor Blue
    python test_task2.py
    Write-Host ""
    Write-Host "[3/3] Testing Task 3..." -ForegroundColor Blue
    python test_task3.py
    Write-Host ""
    Write-Host "================================" -ForegroundColor Green
    Write-Host "All tests completed!" -ForegroundColor Green
    Write-Host "================================" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Show-TestingGuide {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host "Opening Testing Guide..." -ForegroundColor Yellow
    Write-Host "================================" -ForegroundColor Cyan
    if (Test-Path "TESTING_GUIDE.md") {
        notepad "TESTING_GUIDE.md"
    } else {
        Write-Host "Testing guide not found. Please check TESTING_GUIDE.md file." -ForegroundColor Red
    }
    Read-Host "Press Enter to continue"
}

# Main loop
do {
    Show-Menu
    $choice = Read-Host "Enter your choice (1-8)"
    
    switch ($choice) {
        1 { Test-Task1 }
        2 { Test-Task2 }
        3 { Test-Task3 }
        4 { Test-Scheduler }
        5 { Test-Components }
        6 { Test-All }
        7 { Show-TestingGuide }
        8 { 
            Write-Host ""
            Write-Host "Goodbye!" -ForegroundColor Green
            exit 
        }
        default { 
            Write-Host "Invalid choice. Please try again." -ForegroundColor Red
            Start-Sleep -Seconds 2
        }
    }
} while ($true)