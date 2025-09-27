# PowerShell Automation Script Runner
# Enhanced version with better error handling and virtual environment support

param(
    [switch]$Test,
    [switch]$Setup,
    [string]$LogLevel = "INFO"
)

# Function to write colored output
function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    else {
        $input | Write-Output
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

# Set script directory as working directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-ColorOutput Yellow "=== New Relic Log Monitor and Azure Blob File Processor ==="
Write-Output ""

# Check Python installation
try {
    $pythonVersion = python --version 2>&1
    Write-ColorOutput Green "✓ Python found: $pythonVersion"
}
catch {
    Write-ColorOutput Red "✗ Python not found. Please install Python 3.7 or higher."
    exit 1
}

# Setup mode: create virtual environment and install dependencies
if ($Setup) {
    Write-ColorOutput Yellow "Setting up environment..."
    
    # Create virtual environment if it doesn't exist
    if (-not (Test-Path "venv")) {
        Write-Output "Creating virtual environment..."
        python -m venv venv
    }
    
    # Activate virtual environment
    Write-Output "Activating virtual environment..."
    & "venv\Scripts\Activate.ps1"
    
    # Install dependencies
    Write-Output "Installing dependencies..."
    pip install -r requirements.txt
    
    # Copy environment template if .env doesn't exist
    if (-not (Test-Path ".env")) {
        if (Test-Path ".env.template") {
            Copy-Item ".env.template" ".env"
            Write-ColorOutput Yellow "⚠ Created .env file from template. Please edit it with your credentials."
        }
    }
    
    Write-ColorOutput Green "✓ Setup completed!"
    Write-Output "Next steps:"
    Write-Output "1. Edit the .env file with your credentials"
    Write-Output "2. Run: .\run.ps1 -Test (to test components)"
    Write-Output "3. Run: .\run.ps1 (to execute the automation)"
    exit 0
}

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Output "Activating virtual environment..."
    & "venv\Scripts\Activate.ps1"
}

# Check if dependencies are installed
try {
    python -c "import requests, azure.storage.blob, dotenv" 2>$null
    Write-ColorOutput Green "✓ Dependencies are installed"
}
catch {
    Write-ColorOutput Yellow "Installing required packages..."
    pip install -r requirements.txt
}

# Set log level environment variable
$env:LOG_LEVEL = $LogLevel

# Test mode: run component tests
if ($Test) {
    Write-ColorOutput Yellow "Running component tests..."
    python test_components.py
    exit $LASTEXITCODE
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-ColorOutput Red "✗ .env file not found!"
    Write-Output "Please create a .env file based on .env.template"
    Write-Output "You can run: .\run.ps1 -Setup to automatically create it"
    exit 1
}

# Run the main script
Write-ColorOutput Yellow "Running automation script..."
Write-Output ""

$startTime = Get-Date
python main.py
$exitCode = $LASTEXITCODE
$endTime = Get-Date
$duration = $endTime - $startTime

Write-Output ""
Write-Output "Execution completed in $($duration.TotalSeconds) seconds"

if ($exitCode -eq 0) {
    Write-ColorOutput Green "✓ Script completed successfully!"
}
else {
    Write-ColorOutput Red "✗ Script completed with errors (exit code: $exitCode)"
    Write-Output "Check automation.log for detailed error information"
}

# Show log file location
if (Test-Path "automation.log") {
    Write-Output ""
    Write-Output "Log file: $(Resolve-Path 'automation.log')"
}

exit $exitCode