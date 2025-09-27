# Quick Start: Deploy to Azure

## Prerequisites

1. **Azure CLI installed**: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli
2. **Docker installed**: https://docs.docker.com/get-docker/
3. **Azure subscription with permissions** to create resources

## Step-by-Step Deployment

### 1. Login to Azure
```powershell
az login
az account set --subscription "your-subscription-id"
```

### 2. Set Environment Variables
```powershell
# Edit and run the environment setup script
.\setup-azure-env.ps1
```

**Required Variables:**
- `SQL_SERVER` - Your Azure SQL Server hostname
- `SQL_USERNAME` / `SQL_PASSWORD` - Database credentials  
- `NEWRELIC_ACCOUNT_ID` / `NEWRELIC_API_KEY` - New Relic credentials
- `AZURE_STORAGE_CONNECTION_STRING` - Azure Storage connection string

### 3. Test Locally (Optional but Recommended)
```powershell
# Build and test locally
docker build -t automation-system .
docker run --env-file .env automation-system python src/main.py task1

# Or use Docker Compose
docker-compose up
```

### 4. Deploy to Azure
```powershell
# Run the deployment script
.\deploy-to-azure.ps1
```

This will:
- Create Azure Resource Group
- Create Azure Container Registry
- Build and push your Docker image
- Deploy to Azure Container Instances
- Set up all environment variables

### 5. Monitor Your Deployment
```powershell
# View logs
az container logs --resource-group automation-rg --name automation-system --follow

# Check status
az container show --resource-group automation-rg --name automation-system --query "containers[0].instanceView.currentState"

# Restart if needed
az container restart --resource-group automation-rg --name automation-system
```

## Alternative: Manual Azure Portal Deployment

1. **Create Container Registry** in Azure Portal
2. **Build and push image**:
   ```bash
   az acr build --registry yourregistry --image automation-system:v1 .
   ```
3. **Create Container Instance** in Azure Portal
4. **Set environment variables** in Container Instance configuration
5. **Set restart policy** to "Always" for continuous running

## Scheduling Options

### Option 1: Built-in Scheduler (Default)
Your application runs continuously with built-in scheduling:
- Task 1: 8:30 AM IST daily
- Task 2: 10:30 AM IST daily  
- Task 3: 12:35 PM IST daily

### Option 2: Azure Logic Apps
Create Logic Apps to trigger specific tasks:
```json
{
  "trigger": {
    "recurrence": {
      "frequency": "Day",
      "interval": 1,
      "schedule": {
        "hours": [3],
        "minutes": [30]
      },
      "timeZone": "India Standard Time"
    }
  },
  "actions": {
    "run_task1": {
      "type": "Http",
      "inputs": {
        "method": "POST",
        "uri": "https://your-container-endpoint/run/task1"
      }
    }
  }
}
```

### Option 3: Azure Functions Timer Triggers
Deploy individual functions for each task with cron expressions:
- Task 1: `0 30 3 * * *` (8:30 AM IST = 3:30 AM UTC)
- Task 2: `0 30 5 * * *` (10:30 AM IST = 5:30 AM UTC)  
- Task 3: `0 35 7 * * *` (12:35 PM IST = 7:35 AM UTC)

## Cost Estimates

### Azure Container Instances
- **Compute**: ~$0.0012/vCPU-second + $0.000125/GB-second
- **Estimated Monthly**: $20-50 for continuous running
- **Cost Optimization**: Use "OnFailure" restart policy if running only during business hours

### Azure Container Registry
- **Basic SKU**: $5/month + $0.167/GB storage
- **Estimated**: $5-10/month for your image size

### Azure SQL Database
- **Basic Tier**: $4.99/month (if using dedicated database)
- **Standard S0**: $14.67/month
- **Use existing**: $0 additional cost

### Total Estimated Cost: $25-75/month

## Troubleshooting

### Common Issues

1. **Container keeps restarting**:
   ```powershell
   az container logs --resource-group automation-rg --name automation-system
   ```
   Check for missing environment variables or database connection issues.

2. **Cannot connect to SQL Server**:
   - Verify firewall rules allow Azure services
   - Check connection string format
   - Test credentials manually

3. **New Relic API errors**:
   - Verify account ID and API key
   - Check API permissions

4. **Time zone issues**:
   - Ensure `BUSINESS_TIMEZONE=Asia/Kolkata` is set
   - Verify task cutoff times are correct

### Useful Commands

```powershell
# View all container instances
az container list --output table

# Get container IP (if needed)
az container show --resource-group automation-rg --name automation-system --query "ipAddress.ip"

# Scale resources (restart with different specs)
az container delete --resource-group automation-rg --name automation-system --yes
# Then recreate with new CPU/memory settings

# Clean up everything
az group delete --name automation-rg --yes
```

## Security Best Practices

1. **Use Azure Key Vault** for storing secrets:
   ```powershell
   # Store secrets in Key Vault
   az keyvault secret set --vault-name your-vault --name sql-password --value your-password
   
   # Reference in container deployment
   --environment-variables SQL_PASSWORD@Microsoft.KeyVault(SecretUri=https://your-vault.vault.azure.net/secrets/sql-password/)
   ```

2. **Enable Container Instance logging** to Azure Monitor

3. **Use managed identities** instead of connection strings where possible

4. **Regularly rotate credentials** and API keys

## Next Steps

1. **Set up monitoring** with Application Insights
2. **Configure alerts** for failures or performance issues
3. **Implement backup strategy** for your data
4. **Consider high availability** with multiple regions if critical
5. **Set up CI/CD pipeline** for automated deployments

Your automation system is now ready to run in Azure! 🚀