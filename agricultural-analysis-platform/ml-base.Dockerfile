# ML Base Image with Pre-installed Libraries
# This image contains all common ML dependencies to speed up service builds

FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    curl \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip for better performance
RUN pip install --upgrade pip

# Install common ML libraries (this takes time but only runs once)
RUN pip install --no-cache-dir --timeout=600 --retries=10 \
    torch==2.0.1 \
    tensorflow==2.13.0 \
    scikit-learn==1.3.0 \
    numpy==1.24.3 \
    pandas==2.0.3 \
    scipy==1.11.0

# Install FastAPI and common web dependencies
RUN pip install --no-cache-dir \
    fastapi==0.104.1 \
    uvicorn[standard]==0.24.0 \
    pydantic==2.5.0 \
    pydantic-settings==2.1.0 \
    python-dotenv==1.0.0

# Install database and messaging dependencies
RUN pip install --no-cache-dir \
    sqlalchemy[asyncio]==2.0.23 \
    asyncpg==0.29.0 \
    aio-pika==9.3.1 \
    python-multipart==0.0.6

WORKDIR /app

# Default command (will be overridden by services)
CMD ["python", "--version"]
