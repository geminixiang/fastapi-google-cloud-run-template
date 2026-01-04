#!/bin/bash

# Service Account Creation Script
# Usage: ./scripts/service-account.sh
# Configuration is strictly loaded from .env file

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Strict check for .env file
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found.${NC}"
    echo "Please create a .env file from .env.example and configure your settings."
    exit 1
fi

echo -e "${GREEN}Loading configuration from .env...${NC}"
export $(grep -v '^#' .env | xargs)

# Function to check required variables
check_var() {
    if [ -z "${!1}" ]; then
        echo -e "${RED}Error: Variable $1 is required.${NC}"
        echo "Set it in .env file."
        exit 1
    fi
}

check_var "SERVICE_NAME"
check_var "GCP_PROJECT_ID"

PROJECT_ID=$GCP_PROJECT_ID

echo -e "${GREEN}Creating Service Account for:${NC}"
echo "  Service Name: $SERVICE_NAME"
echo "  Project ID:   $PROJECT_ID"
echo ""

# 1. Create service account
if gcloud iam service-accounts describe "$SERVICE_NAME@$PROJECT_ID.iam.gserviceaccount.com" --project="$PROJECT_ID" >/dev/null 2>&1; then
    echo -e "${YELLOW}Service account $SERVICE_NAME already exists.${NC}"
else
    echo -e "${YELLOW}Creating service account...${NC}"
    gcloud iam service-accounts create "$SERVICE_NAME" \
        --display-name="$SERVICE_NAME" \
        --project="$PROJECT_ID"
    
    echo "⏳ Waiting for 10 seconds to ensure Service Account is fully created..."
    sleep 10
fi

# 2. Grant Secret Manager Secret Accessor role
echo -e "${YELLOW}Granting Secret Manager Secret Accessor role...${NC}"
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:$SERVICE_NAME@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"

echo -e "${GREEN}Service account setup complete!${NC}"
