#!/bin/bash
# Azure Deployment Script for Automation System
# ===========================================
# This script deploys your automation system to Azure Container Instances

set -e  # Exit on any error

# Configuration
RESOURCE_GROUP="automation-rg"
LOCATION="East US"
ACR_NAME="automationacr$(date +%s)"  # Unique name
CONTAINER_NAME="automation-system"
IMAGE_TAG="v1"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Starting Azure Deployment for Automation System${NC}"
echo "=============================================="

# Step 1: Create Resource Group
echo -e "${YELLOW}📁 Creating Resource Group...${NC}"
az group create --name $RESOURCE_GROUP --location "$LOCATION"
echo -e "${GREEN}✅ Resource Group created${NC}"

# Step 2: Create Azure Container Registry
echo -e "${YELLOW}🐳 Creating Azure Container Registry...${NC}"
az acr create \
    --resource-group $RESOURCE_GROUP \
    --name $ACR_NAME \
    --sku Basic \
    --admin-enabled true
echo -e "${GREEN}✅ Container Registry created${NC}"

# Step 3: Build and Push Docker Image
echo -e "${YELLOW}🔨 Building Docker Image...${NC}"
az acr build \
    --registry $ACR_NAME \
    --image automation-system:$IMAGE_TAG \
    .
echo -e "${GREEN}✅ Docker Image built and pushed${NC}"

# Step 4: Get ACR login server
ACR_LOGIN_SERVER=$(az acr show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query loginServer --output tsv)

# Step 5: Get ACR credentials
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --query username --output tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --query passwords[0].value --output tsv)

# Step 6: Create Azure Container Instance
echo -e "${YELLOW}☁️ Creating Azure Container Instance...${NC}"
az container create \
    --resource-group $RESOURCE_GROUP \
    --name $CONTAINER_NAME \
    --image "$ACR_LOGIN_SERVER/automation-system:$IMAGE_TAG" \
    --registry-login-server $ACR_LOGIN_SERVER \
    --registry-username $ACR_USERNAME \
    --registry-password $ACR_PASSWORD \
    --restart-policy Always \
    --cpu 1 \
    --memory 2 \
    --environment-variables \
        SQL_SERVER=$SQL_SERVER \
        SQL_USERNAME=$SQL_USERNAME \
        SQL_PASSWORD=$SQL_PASSWORD \
        SQL_DB_MYTR=$SQL_DB_MYTR \
        SQL_DB_TRANSPORTATION=$SQL_DB_TRANSPORTATION \
        SQL_DB_ORDER_AGGREGATION=$SQL_DB_ORDER_AGGREGATION \
        NEWRELIC_ACCOUNT_ID=$NEWRELIC_ACCOUNT_ID \
        NEWRELIC_API_KEY=$NEWRELIC_API_KEY \
        AZURE_STORAGE_CONNECTION_STRING=$AZURE_STORAGE_CONNECTION_STRING \
        BUSINESS_TIMEZONE=$BUSINESS_TIMEZONE \
        WEBHOOK_URL=$WEBHOOK_URL \
    --command-line "python src/main.py scheduler"

echo -e "${GREEN}✅ Container Instance created${NC}"

# Step 7: Show deployment information
echo -e "${GREEN}🎉 Deployment Complete!${NC}"
echo "=============================================="
echo "Resource Group: $RESOURCE_GROUP"
echo "Container Registry: $ACR_LOGIN_SERVER"
echo "Container Instance: $CONTAINER_NAME"
echo ""
echo -e "${YELLOW}📋 Next Steps:${NC}"
echo "1. Check container logs: az container logs --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME"
echo "2. Monitor container: az container show --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME"
echo "3. View in Azure Portal: https://portal.azure.com"
echo ""
echo -e "${YELLOW}💡 Useful Commands:${NC}"
echo "- View logs: az container logs --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME --follow"
echo "- Restart container: az container restart --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME"
echo "- Delete deployment: az group delete --name $RESOURCE_GROUP --yes"