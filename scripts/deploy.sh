#!/bin/bash

# FastAPI Cloud Run Deployment Script (via Cloud Build)
# Usage: ./scripts/deploy.sh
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
# Export variables from .env, ignoring comments
export $(grep -v '^#' .env | xargs)

# Function to check required variables
check_var() {
    if [ -z "${!1}" ]; then
        echo -e "${RED}Error: Variable $1 is not set in .env${NC}"
        exit 1
    fi
}

# Validate required variables
check_var "GCP_PROJECT_ID"
check_var "SERVICE_NAME"
check_var "REPOSITORY"
check_var "REGION"
check_var "ARTIFACT_REGISTRY"

echo -e "${GREEN}Starting deployment via Cloud Build...${NC}"
echo "Project ID: $GCP_PROJECT_ID"
echo "Service Name: $SERVICE_NAME"
echo "Repository: $REPOSITORY"
echo "Region: $REGION"
echo ""

# Set GCP Project
echo -e "${YELLOW}Setting GCP Project...${NC}"
gcloud config set project $GCP_PROJECT_ID

# Enable required APIs (Optional but good for first run)
echo -e "${YELLOW}Enabling required GCP APIs...${NC}"
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Submit Cloud Build
echo -e "${YELLOW}Submitting build to Cloud Build...${NC}"
gcloud builds submit --config cloudbuild.yaml \
    --substitutions=_SERVICE_NAME=$SERVICE_NAME,_REGION=$REGION,_ENV=${ENV:-production},_MEMORY=${MEMORY:-512Mi},_CPU=${CPU:-1},_MAX_INSTANCES=${MAX_INSTANCES:-10},_MIN_INSTANCES=${MIN_INSTANCES:-0},_CONCURRENCY=${CONCURRENCY:-80},_TIMEOUT=${TIMEOUT:-60},_ARTIFACT_REGISTRY=$ARTIFACT_REGISTRY,_REPOSITORY=$REPOSITORY \
    .

# Get Service URL
echo ""
echo -e "${GREEN}Deployment Complete!${NC}"
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format='value(status.url)' 2>/dev/null || echo "URL not available yet")

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Service URL: ${NC}$SERVICE_URL"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Test Endpoints:"
echo "  - Root: $SERVICE_URL/"
echo "  - Health Check: $SERVICE_URL/health"
echo "  - API Docs: $SERVICE_URL/docs"
echo ""
