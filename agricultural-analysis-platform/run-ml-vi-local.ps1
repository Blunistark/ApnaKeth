# PowerShell script to run ML-VI Analysis service locally
# Prerequisites: Docker services running, Python venv activated

Write-Host "🚀 Starting ML-VI Analysis Service (Local)" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan

# Check if Docker services are running
Write-Host "`n📋 Checking Docker services..." -ForegroundColor Yellow
$dockerServices = docker ps --filter "name=temporal-db" --filter "name=analyzed-db" --filter "name=rabbitmq" --format "{{.Names}}"

if ($dockerServices -notcontains "temporal-db") {
    Write-Host "❌ temporal-db is not running!" -ForegroundColor Red
    Write-Host "Please start Docker services first: docker compose -f docker-compose.local.yml up -d" -ForegroundColor Yellow
    exit 1
}

if ($dockerServices -notcontains "analyzed-db") {
    Write-Host "❌ analyzed-db is not running!" -ForegroundColor Red
    exit 1
}

if ($dockerServices -notcontains "rabbitmq") {
    Write-Host "❌ rabbitmq is not running!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ All required Docker services are running" -ForegroundColor Green

# Load environment variables
Write-Host "`n📋 Loading environment variables..." -ForegroundColor Yellow
if (Test-Path ".env.local") {
    Get-Content ".env.local" | ForEach-Object {
        if ($_ -match "^\s*([^#][^=]+)=(.*)$") {
            $key = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
            Write-Host "  Set: $key" -ForegroundColor Gray
        }
    }
    Write-Host "✓ Environment variables loaded" -ForegroundColor Green
} else {
    Write-Host "❌ .env.local file not found!" -ForegroundColor Red
    exit 1
}

# Check if model file exists
Write-Host "`n📋 Checking ML model..." -ForegroundColor Yellow
$modelPath = "ml-vi-service\trained_models\ml_vi_model.pkl"
if (Test-Path $modelPath) {
    Write-Host "✓ Model found: $modelPath" -ForegroundColor Green
} else {
    Write-Host "⚠ Model not found: $modelPath" -ForegroundColor Yellow
    Write-Host "  The service will attempt to create a placeholder model" -ForegroundColor Gray
}

# Navigate to service directory
Set-Location "ml-vi-service"

# Install dependencies if needed
Write-Host "`n📋 Checking dependencies..." -ForegroundColor Yellow
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".venv\Scripts\Activate.ps1"

Write-Host "Installing/updating dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt

# Start the service
Write-Host "`n🚀 Starting ML-VI Analysis Service on port 8002..." -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Service URL: http://localhost:8002" -ForegroundColor Cyan
Write-Host "Health Check: http://localhost:8002/health" -ForegroundColor Cyan
Write-Host "RabbitMQ UI: http://localhost:15672 (admin/admin123)" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Run with uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
