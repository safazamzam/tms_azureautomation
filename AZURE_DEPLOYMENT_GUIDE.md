# Running Your Automation System in Azure

## Overview
Your automation system with dynamic SQL queries can be deployed in Azure using several different approaches. Here's a comprehensive guide for each option.

## Azure Deployment Options

### Option 1: Azure Container Instances (ACI) - Recommended for Simple Deployment

#### **What is Azure Container Instances?**
- Serverless containers that run on-demand
- No need to manage virtual machines
- Pay only for what you use
- Perfect for scheduled tasks and automation

#### **Setup Steps:**

1. **Create a Dockerfile** (if not exists):
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    unixodbc \
    unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql18

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY .env.template .env

# Set environment variables
ENV PYTHONPATH=/app

# Run the scheduler by default
CMD ["python", "src/main.py", "scheduler"]
```

2. **Deploy to Azure Container Registry (ACR):**
```bash
# Create Azure Container Registry
az acr create --resource-group myResourceGroup --name myautomationacr --sku Basic

# Build and push image
az acr build --registry myautomationacr --image automation-system:v1 .
```

3. **Create Azure Container Instance:**
```bash
# Deploy container instance with environment variables
az container create \
    --resource-group myResourceGroup \
    --name automation-system \
    --image myautomationacr.azurecr.io/automation-system:v1 \
    --environment-variables \
        SQL_SERVER=your-azure-sql-server.database.windows.net \
        SQL_USERNAME=your-username \
        SQL_PASSWORD=your-password \
        NEWRELIC_ACCOUNT_ID=your-account-id \
        NEWRELIC_API_KEY=your-api-key \
        AZURE_STORAGE_CONNECTION_STRING="DefaultEndpointsProtocol=https;AccountName=..." \
    --restart-policy OnFailure \
    --cpu 1 \
    --memory 2
```

---

### Option 2: Azure Functions - Recommended for Event-Driven/Scheduled Tasks

#### **What are Azure Functions?**
- Serverless compute service
- Built-in scheduling with Timer triggers
- Automatic scaling
- Pay-per-execution model

#### **Setup Steps:**

1. **Create Azure Functions Project Structure:**
```
automation-functions/
├── host.json
├── requirements.txt
├── task1_timer/
│   ├── __init__.py
│   └── function.json
├── task2_timer/
│   ├── __init__.py
│   └── function.json
├── task3_timer/
│   ├── __init__.py
│   └── function.json
└── shared/
    └── src/ (your existing src folder)
```

2. **Task 1 Timer Function (`task1_timer/function.json`):**
```json
{
  "scriptFile": "__init__.py",
  "bindings": [
    {
      "name": "mytimer",
      "type": "timerTrigger",
      "direction": "in",
      "schedule": "0 0 4 * * *"
    }
  ]
}
```

3. **Task 1 Function Code (`task1_timer/__init__.py`):**
```python
import azure.functions as func
import logging
import sys
import os

# Add shared code to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from src.core.config import load_config
from src.tasks.task1_morning_data import Task1MorningDataCollector

def main(mytimer: func.TimerRequest) -> None:
    logging.info('Task 1 timer trigger function executed.')
    
    try:
        config = load_config()
        task1 = Task1MorningDataCollector(config)
        success = task1.run_task1()
        
        if success:
            logging.info("Task 1 completed successfully")
        else:
            logging.error("Task 1 failed")
            
    except Exception as e:
        logging.error(f"Task 1 error: {e}")
```

4. **Deploy to Azure:**
```bash
# Create Function App
az functionapp create \
    --resource-group myResourceGroup \
    --consumption-plan-location eastus \
    --runtime python \
    --runtime-version 3.9 \
    --functions-version 4 \
    --name automation-functions \
    --storage-account mystorageaccount

# Deploy code
func azure functionapp publish automation-functions
```

---

### Option 3: Azure App Service - Web App with Background Tasks

#### **What is Azure App Service?**
- Platform-as-a-Service for web applications
- Built-in scaling and load balancing
- Continuous deployment from Git
- Good for applications with web interfaces

#### **Setup Steps:**

1. **Create Web Interface (Optional):**
```python
# app.py - Flask web interface
from flask import Flask, render_template, jsonify
import sys
import os

sys.path.append('src')
from src.main import run_task

app = Flask(__name__)

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/run/<task>')
def run_task_endpoint(task):
    try:
        success = run_task(task)
        return jsonify({'status': 'success' if success else 'failed'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
```

2. **Deploy to App Service:**
```bash
# Create App Service plan
az appservice plan create \
    --name automation-plan \
    --resource-group myResourceGroup \
    --sku B1 \
    --is-linux

# Create web app
az webapp create \
    --resource-group myResourceGroup \
    --plan automation-plan \
    --name automation-webapp \
    --runtime "PYTHON|3.9"

# Deploy code
az webapp deployment source config-zip \
    --resource-group myResourceGroup \
    --name automation-webapp \
    --src automation.zip
```

---

### Option 4: Azure Kubernetes Service (AKS) - For Enterprise/Complex Deployments

#### **When to Use AKS:**
- Need high availability and scaling
- Complex multi-service architecture
- Enterprise-grade orchestration
- Advanced networking and security requirements

#### **Setup Steps:**

1. **Create Kubernetes Deployment (`k8s/deployment.yaml`):**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: automation-system
spec:
  replicas: 1
  selector:
    matchLabels:
      app: automation-system
  template:
    metadata:
      labels:
        app: automation-system
    spec:
      containers:
      - name: automation
        image: myautomationacr.azurecr.io/automation-system:v1
        env:
        - name: SQL_SERVER
          valueFrom:
            secretKeyRef:
              name: automation-secrets
              key: sql-server
        - name: SQL_USERNAME
          valueFrom:
            secretKeyRef:
              name: automation-secrets
              key: sql-username
        - name: SQL_PASSWORD
          valueFrom:
            secretKeyRef:
              name: automation-secrets
              key: sql-password
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
```

2. **Create Cron Job for Scheduling (`k8s/cronjob.yaml`):**
```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: automation-scheduler
spec:
  schedule: "0 */6 * * *"  # Every 6 hours
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: automation
            image: myautomationacr.azurecr.io/automation-system:v1
            command: ["python", "src/main.py", "scheduler"]
          restartPolicy: OnFailure
```

---

## Azure SQL Database Configuration

### 1. **Connection String for Azure SQL:**
```bash
# Environment variables for Azure SQL Database
SQL_SERVER=your-server.database.windows.net
SQL_DATABASE=your-database
SQL_USERNAME=your-username
SQL_PASSWORD=your-password
```

### 2. **Firewall Configuration:**
```bash
# Allow Azure services to access your SQL Database
az sql server firewall-rule create \
    --resource-group myResourceGroup \
    --server your-server \
    --name AllowAzureServices \
    --start-ip-address 0.0.0.0 \
    --end-ip-address 0.0.0.0
```

### 3. **Connection String Format:**
Your existing queries will work with this connection string format:
```python
connection_string = (
    f"DRIVER={{ODBC Driver 18 for SQL Server}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    f"Encrypt=yes;"
    f"TrustServerCertificate=no;"
    f"Connection Timeout=30;"
)
```

---

## Environment Configuration

### 1. **Azure Key Vault (Recommended for Production):**
```python
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

def get_secrets_from_keyvault():
    credential = DefaultAzureCredential()
    client = SecretClient(vault_url="https://your-vault.vault.azure.net/", credential=credential)
    
    return {
        'sql_password': client.get_secret("sql-password").value,
        'newrelic_api_key': client.get_secret("newrelic-api-key").value,
        'azure_storage_connection': client.get_secret("storage-connection").value
    }
```

### 2. **Environment Variables:**
```bash
# Core database settings
SQL_SERVER=your-azure-sql-server.database.windows.net
SQL_USERNAME=automation_user
SQL_PASSWORD=your-secure-password
SQL_DB_MYTR=mytr_database
SQL_DB_TRANSPORTATION=transportation_database
SQL_DB_ORDER_AGGREGATION=order_aggregation_database

# New Relic settings
NEWRELIC_ACCOUNT_ID=your-account-id
NEWRELIC_API_KEY=your-api-key

# Azure Storage
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...

# Business logic
BUSINESS_TIMEZONE=Asia/Kolkata
NEWRELIC_RETRY_INTERVAL=300
NEWRELIC_MAX_WAIT_TIME=0

# Webhook endpoint
WEBHOOK_URL=https://your-webhook-endpoint.com/automation
```

---

## Monitoring and Logging

### 1. **Azure Application Insights:**
```python
# Add to requirements.txt
opencensus-ext-azure==1.1.13

# Add to your code
from opencensus.ext.azure.log_exporter import AzureLogHandler
import logging

logger = logging.getLogger(__name__)
logger.addHandler(AzureLogHandler(connection_string='InstrumentationKey=your-key'))
```

### 2. **Azure Monitor Integration:**
```python
# Enhanced logging with Azure Monitor
import os
from opencensus.ext.azure.log_exporter import AzureLogHandler

def setup_azure_logging():
    instrumentation_key = os.getenv('APPLICATIONINSIGHTS_CONNECTION_STRING')
    if instrumentation_key:
        handler = AzureLogHandler(connection_string=instrumentation_key)
        logging.getLogger().addHandler(handler)
```

---

## Recommended Deployment Architecture

### **For Your Use Case - Azure Container Instances + Timer:**

1. **Container Instance for Each Task:**
```bash
# Task 1 - Morning data collection (8:30 AM IST)
az container create --name task1-container --schedule-expression "0 30 3 * * *"

# Task 2 - Inbound operations (10:30 AM IST) 
az container create --name task2-container --schedule-expression "0 30 5 * * *"

# Task 3 - Outbound operations (12:35 PM IST)
az container create --name task3-container --schedule-expression "0 35 7 * * *"
```

2. **Alternative: Single Container with Scheduler:**
```bash
# Single container running your scheduler
az container create \
    --name automation-scheduler \
    --image myautomationacr.azurecr.io/automation-system:v1 \
    --restart-policy Always \
    --command-line "python src/main.py scheduler"
```

---

## Cost Optimization

### **Container Instances:**
- **Cost**: ~$0.0012/vCPU-second + $0.000125/GB-second
- **Estimate**: ~$20-50/month for your workload

### **Azure Functions:**
- **Cost**: Pay-per-execution + compute time
- **Estimate**: ~$5-20/month for scheduled tasks

### **App Service:**
- **Cost**: Fixed monthly cost based on plan
- **Estimate**: ~$55+/month for Basic plan

---

## Next Steps

1. **Choose Deployment Option** based on your requirements:
   - **Simple/Cost-effective**: Azure Container Instances
   - **Event-driven**: Azure Functions
   - **Web interface needed**: App Service
   - **Enterprise/Complex**: AKS

2. **Set up Azure Resources:**
   - Azure SQL Database
   - Azure Container Registry (for Docker images)
   - Azure Storage Account (for blob operations)
   - Azure Key Vault (for secrets)

3. **Deploy and Test:**
   - Build and push Docker image
   - Deploy to chosen Azure service
   - Configure environment variables
   - Test each task execution

4. **Monitor and Scale:**
   - Set up Application Insights
   - Configure alerts and notifications
   - Monitor performance and costs

Would you like me to help you with any specific deployment option or create the deployment scripts for your preferred approach?