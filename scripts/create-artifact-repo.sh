#!/bin/bash

# Artifact Registry Repository Creation Script
# Usage: ./scripts/create-artifact-repo.sh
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

check_var "GCP_PROJECT_ID"
check_var "REPOSITORY"
check_var "REGION"

echo -e "${GREEN}Checking Artifact Registry Repository...${NC}"
echo "  Project ID: $GCP_PROJECT_ID"
echo "  Repository: $REPOSITORY"
echo "  Region:     $REGION"
echo ""

# Check if repository exists
if gcloud artifacts repositories describe "$REPOSITORY" \
    --project="$GCP_PROJECT_ID" \
    --location="$REGION" >/dev/null 2>&1; then
    echo -e "${YELLOW}Repository '$REPOSITORY' already exists in region '$REGION'.${NC}"
else
    echo -e "${YELLOW}Creating Artifact Registry repository '$REPOSITORY'...${NC}"
    gcloud artifacts repositories create "$REPOSITORY" \
        --project="$GCP_PROJECT_ID" \
        --repository-format=docker \
        --location="$REGION" \
        --description="Docker repository for $GCP_PROJECT_ID"
    
    echo -e "${GREEN}Repository '$REPOSITORY' created successfully!${NC}"
fi

echo -e "${GREEN}Artifact Registry setup complete!${NC}"
