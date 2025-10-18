# Use pre-built ML base image with common libraries
FROM agri-ml-base:latest

# Set the working directory
WORKDIR /app

# Copy requirements and install dependencies (base image has most, this installs extras)
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout=300 --retries=5 -r requirements.txt

# Copy the application code
COPY app /app

# Copy the trained model
COPY trained_models /app/trained_models

# Expose the application port
EXPOSE 8002

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8002/health')" || exit 1

# Command to run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]