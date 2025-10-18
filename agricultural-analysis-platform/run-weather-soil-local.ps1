# PowerShell script to run Weather-Soil Analysis service locally

Write-Host "🚀 Starting Weather-Soil Analysis Service (Local)" -ForegroundColor Green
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

# Check model files
Write-Host "`n📋 Checking ML models..." -ForegroundColor Yellow
$bilstmModel = "weather-soil-service\trained_models\bilstm_model.pth"
$fcnnModel = "weather-soil-service\trained_models\fcnn_model.pth"

if (Test-Path $bilstmModel) {
    Write-Host "✓ BiLSTM model found: $bilstmModel" -ForegroundColor Green
} else {
    Write-Host "⚠ BiLSTM model not found: $bilstmModel" -ForegroundColor Yellow
}

if (Test-Path $fcnnModel) {
    Write-Host "✓ FCNN model found: $fcnnModel" -ForegroundColor Green
} else {
    Write-Host "⚠ FCNN model not found: $fcnnModel" -ForegroundColor Yellow
}

# Navigate to service directory
Set-Location "weather-soil-service"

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
Write-Host "`n🚀 Starting Weather-Soil Analysis Service on port 8004..." -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Service URL: http://localhost:8004" -ForegroundColor Cyan
Write-Host "Health Check: http://localhost:8004/health" -ForegroundColor Cyan
Write-Host "RabbitMQ UI: http://localhost:15672 (admin/admin123)" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Run with uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload
