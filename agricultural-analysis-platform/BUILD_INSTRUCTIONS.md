# Build Instructions for Agricultural Analysis Platform

## ML Base Image Strategy

This project uses a **custom ML base image** (`agri-ml-base:latest`) to speed up builds by pre-installing all heavy ML libraries once.

### What's in the Base Image?

The base image (`ml-base.Dockerfile`) includes:
- Python 3.11 slim
- System dependencies (gcc, g++, git, curl)
- ML Libraries:
  - PyTorch 2.0.1
  - TensorFlow 2.13.0
  - scikit-learn 1.3.0
  - NumPy 1.24.3
  - Pandas 2.0.3
- API Framework:
  - FastAPI 0.104.1
  - Uvicorn 0.24.0
  - Pydantic 2.5.0
  - SQLAlchemy 2.0.23

### Build Process

#### Step 1: Build the ML Base Image (One-Time Setup)

**This takes 30-60 minutes but only needs to be done once:**

```bash
docker build -f ml-base.Dockerfile -t agri-ml-base:latest .
```

**Progress indicators:**
- Downloading PyTorch (~900 MB)
- Downloading TensorFlow (~500 MB)
- Installing all dependencies

**Wait for:** `Successfully tagged agri-ml-base:latest`

#### Step 2: Build Individual Services

Once the base image is built, individual ML services build in **seconds** instead of hours:

```bash
# Backend API (fast, Node.js)
docker compose build backend-api

# Data ingestion service
docker compose build data-ingestion

# ML services (now very fast!)
docker compose build ml-vi-analysis
docker compose build hvsi-envi-analysis
docker compose build weather-soil-analysis
```

Or build all services at once:

```bash
docker compose build --parallel
```

#### Step 3: Start All Services

```bash
docker compose up -d
```

### Rebuilding After Code Changes

**ML service code changes:**
```bash
# Fast rebuild (doesn't reinstall ML libraries)
docker compose build ml-vi-analysis
docker compose restart ml-vi-analysis
```

**If you update requirements.txt:**
```bash
# If adding NEW packages not in base image
docker compose build --no-cache ml-vi-analysis
```

**If you update ML libraries (torch, tensorflow, etc.):**
```bash
# Rebuild base image first
docker build -f ml-base.Dockerfile -t agri-ml-base:latest .

# Then rebuild all ML services
docker compose build ml-vi-analysis hvsi-envi-analysis weather-soil-analysis
```

### Updating the Base Image

When you need to update ML library versions:

1. Edit `ml-base.Dockerfile` with new versions
2. Rebuild base image: `docker build -f ml-base.Dockerfile -t agri-ml-base:latest .`
3. Rebuild all ML services: `docker compose build ml-vi-analysis hvsi-envi-analysis weather-soil-analysis`

### Troubleshooting

**"Error: image agri-ml-base:latest not found"**
- You haven't built the base image yet
- Run: `docker build -f ml-base.Dockerfile -t agri-ml-base:latest .`

**"Base image build times out"**
- Large ML libraries downloading
- Ensure stable internet connection
- Increase timeout: Already set to 600s in Dockerfile
- Try again - Docker caches successful steps

**"ML service won't start"**
- Check logs: `docker compose logs ml-vi-analysis`
- Verify trained model files exist in `trained_models/` directory
- Ensure health check endpoint works

### Time Savings

**Without Base Image:**
- Each ML service build: 30-60 minutes
- Total for 3 ML services: 90-180 minutes

**With Base Image:**
- Base image (one-time): 30-60 minutes
- Each ML service build: 10-30 seconds
- Total for 3 ML services: ~1 minute

**After code changes:**
- Without base: 30-60 minutes per service
- With base: 10-30 seconds per service

### Advanced: Multi-Architecture Support

For ARM-based systems (Apple Silicon, Raspberry Pi):

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -f ml-base.Dockerfile \
  -t agri-ml-base:latest \
  --push .
```

### Cleanup

Remove old images to free space:

```bash
# Remove unused images
docker image prune -a

# Remove specific old base image
docker rmi agri-ml-base:old-version
```
