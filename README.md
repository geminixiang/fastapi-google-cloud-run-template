# FastAPI Production Template for GCP Cloud Run

This is a FastAPI production environment template optimized for GCP Cloud Run, featuring complete **Cloud Logging** and **Cloud Trace** integration.

## 📋 Prerequisites

### Local Development
- Python 3.14+
- [uv](https://github.com/astral-sh/uv)

### Project Structure

```bash
src/
├── api/
│   └── routers/
│       ├── base.py
│       └── users.py
├── core/
│   ├── config.py
│   ├── exceptions.py
│   └── logging.py
├── db/
│   └── session.py
├── models/
│   └── user.py
├── schemas/
│   ├── common.py
│   └── user.py
├── tests/
│   ├── conftest.py
│   ├── test_base_endpoints.py
│   └── test_users.py
└── main.py
```


### GCP Deployment
- Google Cloud Platform Account
- [gcloud CLI](https://cloud.google.com/sdk/docs/install)
- Enabled GCP Services:
  - Cloud Run
  - Cloud Build
  - Artifact Registry
  - Cloud Logging
  - Cloud Trace

## 🚀 Quick Start

### Initialization

Run the following scripts to setup your GCP environment:

1. **Set Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env file to set your GCP_PROJECT_ID, REPOSITORY, etc.
   ```

2. **Create Artifact Registry Repository**
   ```bash
   ./scripts/create-artifact-repo.sh
   ```

3. **Create Service Account**
   ```bash
   ./scripts/service-account.sh
   ```

### Local Development

1. **Install Dependencies**
   ```bash
   # Install dependencies using uv
   uv sync
   ```

2. **Run Development Server**
   ```bash
   # Development mode
   ENV=development uv run python main.py
   ```
> Open browser to http://localhost:8080/docs

### Local Docker Testing

```bash
# Build image
docker build -t fastapi-app:latest .
```

## ☁️ Deploy to GCP Cloud Run

### Method 1: Local Manual Deployment

```bash
./scripts/deploy.sh
```

### Method 2: Using Cloud Build (Automated CI/CD)

1. **Create Cloud Build Trigger**
   ```bash
   gcloud builds triggers create github \
     --repo-name=YOUR_REPO_NAME \
     --repo-owner=YOUR_GITHUB_USERNAME \
     --branch-pattern="^main$" \
     --build-config=cloudbuild.yaml
   ```

2. **Push Code to Auto-Deploy**
   ```bash
   git add .
   git commit -m "Initial deployment"
   git push origin main
   ```


## 📊 Monitoring & Logging

### Cloud Logging

After deployment, all logs are automatically sent to Cloud Logging:

1. Go to [Cloud Logging Console](https://console.cloud.google.com/logs)
2. Filter logs using the following query:
   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="fastapi-app"
   ```

### Cloud Trace

View request traces:

1. Go to [Cloud Trace Console](https://console.cloud.google.com/traces)
2. Select your service to view request latency and trace details


## 🧪 Testing

Run local tests (if test files exist):

```bash
# Install development dependencies
uv sync --dev

# Run tests (requires creating tests first)
uv run pytest
```

## 📈 Performance Optimization

### Cloud Run Configuration Recommendations

- **Memory**: 512Mi (Suitable for most applications)
- **CPU**: 1 (Standard configuration)
- **Max Instances**: Adjust based on traffic, recommended 10-100
- **Min Instances**: 0 (Cost optimization) or 1 (Reduce cold starts)
- **Concurrency**: 80 (Default, adjust based on application)

## 📚 Related Resources

- [FastAPI Official Docs](https://fastapi.tiangolo.com/)
- [Cloud Run Official Docs](https://cloud.google.com/run/docs)
- [Cloud Logging Official Docs](https://cloud.google.com/logging/docs)
- [Cloud Trace Official Docs](https://cloud.google.com/trace/docs)
- [uv Documentation](https://github.com/astral-sh/uv)

## 📝 License

MIT License

## 🤝 Contribution

Issues and Pull Requests are welcome!

---

⭐ If this project helps you, please give it a star!
