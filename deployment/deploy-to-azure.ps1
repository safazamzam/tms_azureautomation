# Azure Deployment Script for Automation System (PowerShell)
# ==========================================================
# This script deploys your automation system to Azure Container Instances

param(
    [string]$ResourceGroup = "automation-rg",
    [string]$Location = "East US",
    [string]$ContainerName = "automation-system"
)

$ErrorActionPreference = "Stop"

# Configuration
$ACRName = "automationacr$(Get-Date -Format "yyyyMMddHHmmss")"
$ImageTag = "v1"

Write-Host "🚀 Starting Azure Deployment for Automation System" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

# Step 1: Login to Azure (if not already logged in)
Write-Host "🔐 Checking Azure Login..." -ForegroundColor Yellow
try {
    $context = az account show --output json | ConvertFrom-Json
    Write-Host "✅ Already logged in as: $($context.user.name)" -ForegroundColor Green
}
catch {
    Write-Host "❌ Not logged in. Please run 'az login' first." -ForegroundColor Red
    exit 1
}

# Step 2: Create Resource Group
Write-Host "📁 Creating Resource Group..." -ForegroundColor Yellow
az group create --name $ResourceGroup --location $Location
Write-Host "✅ Resource Group created" -ForegroundColor Green

# Step 3: Create Azure Container Registry
Write-Host "🐳 Creating Azure Container Registry..." -ForegroundColor Yellow
az acr create `
    --resource-group $ResourceGroup `
    --name $ACRName `
    --sku Basic `
    --admin-enabled true
Write-Host "✅ Container Registry created" -ForegroundColor Green

# Step 4: Build and Push Docker Image
Write-Host "🔨 Building Docker Image..." -ForegroundColor Yellow
az acr build `
    --registry $ACRName `
    --image "automation-system:$ImageTag" `
    .
Write-Host "✅ Docker Image built and pushed" -ForegroundColor Green

# Step 5: Get ACR details
$ACRLoginServer = az acr show --name $ACRName --resource-group $ResourceGroup --query loginServer --output tsv
$ACRUsername = az acr credential show --name $ACRName --query username --output tsv
$ACRPassword = az acr credential show --name $ACRName --query passwords[0].value --output tsv

# Step 6: Check for required environment variables
$RequiredEnvVars = @(
    "SQL_SERVER", "SQL_USERNAME", "SQL_PASSWORD", 
    "NEWRELIC_ACCOUNT_ID", "NEWRELIC_API_KEY", 
    "AZURE_STORAGE_CONNECTION_STRING"
)

Write-Host "🔍 Checking Environment Variables..." -ForegroundColor Yellow
foreach ($envVar in $RequiredEnvVars) {
    $envValue = [Environment]::GetEnvironmentVariable($envVar)
    if (-not $envValue) {
        Write-Host "❌ Environment variable $envVar is not set" -ForegroundColor Red
        Write-Host "Please set all required environment variables before running this script" -ForegroundColor Red
        exit 1
    }
}
Write-Host "✅ All required environment variables are set" -ForegroundColor Green

# Step 7: Create Azure Container Instance
Write-Host "☁️ Creating Azure Container Instance..." -ForegroundColor Yellow
az container create `
    --resource-group $ResourceGroup `
    --name $ContainerName `
    --image "$ACRLoginServer/automation-system:$ImageTag" `
    --registry-login-server $ACRLoginServer `
    --registry-username $ACRUsername `
    --registry-password $ACRPassword `
    --restart-policy Always `
    --cpu 1 `
    --memory 2 `
    --environment-variables `
        SQL_SERVER=$env:SQL_SERVER `
        SQL_USERNAME=$env:SQL_USERNAME `
        SQL_PASSWORD=$env:SQL_PASSWORD `
        SQL_DB_MYTR=$env:SQL_DB_MYTR `
        SQL_DB_TRANSPORTATION=$env:SQL_DB_TRANSPORTATION `
        SQL_DB_ORDER_AGGREGATION=$env:SQL_DB_ORDER_AGGREGATION `
        NEWRELIC_ACCOUNT_ID=$env:NEWRELIC_ACCOUNT_ID `
        NEWRELIC_API_KEY=$env:NEWRELIC_API_KEY `
        AZURE_STORAGE_CONNECTION_STRING=$env:AZURE_STORAGE_CONNECTION_STRING `
        BUSINESS_TIMEZONE=$env:BUSINESS_TIMEZONE `
        WEBHOOK_URL=$env:WEBHOOK_URL `
    --command-line "python src/main.py scheduler"

Write-Host "✅ Container Instance created" -ForegroundColor Green

# Step 8: Show deployment information
Write-Host "🎉 Deployment Complete!" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green
Write-Host "Resource Group: $ResourceGroup" -ForegroundColor White
Write-Host "Container Registry: $ACRLoginServer" -ForegroundColor White
Write-Host "Container Instance: $ContainerName" -ForegroundColor White
Write-Host ""

Write-Host "📋 Next Steps:" -ForegroundColor Yellow
Write-Host "1. Check container logs: az container logs --resource-group $ResourceGroup --name $ContainerName" -ForegroundColor White
Write-Host "2. Monitor container: az container show --resource-group $ResourceGroup --name $ContainerName" -ForegroundColor White
Write-Host "3. View in Azure Portal: https://portal.azure.com" -ForegroundColor White
Write-Host ""

Write-Host "💡 Useful Commands:" -ForegroundColor Yellow
Write-Host "- View logs: az container logs --resource-group $ResourceGroup --name $ContainerName --follow" -ForegroundColor White
Write-Host "- Restart container: az container restart --resource-group $ResourceGroup --name $ContainerName" -ForegroundColor White
Write-Host "- Delete deployment: az group delete --name $ResourceGroup --yes" -ForegroundColor White

Write-Host ""
Write-Host "🔗 Quick Access Commands:" -ForegroundColor Yellow
Write-Host "`$rg = '$ResourceGroup'; `$cn = '$ContainerName'" -ForegroundColor Cyan
Write-Host "az container logs --resource-group `$rg --name `$cn --follow" -ForegroundColor Cyan