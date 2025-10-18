# PowerShell script to run HVSI-ENVI Analysis service locally

Write-Host "🚀 Starting HVSI-ENVI Analysis Service (Local)" -ForegroundColor Green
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
$hvsiModel = "hvsi-envi-service\trained_models\hvsi_model.h5"
$enviModel = "hvsi-envi-service\trained_models\envi_model.pth"

if (Test-Path $hvsiModel) {
    Write-Host "✓ HVSI model found: $hvsiModel" -ForegroundColor Green
} else {
    Write-Host "⚠ HVSI model not found: $hvsiModel" -ForegroundColor Yellow
}

if (Test-Path $enviModel) {
    Write-Host "✓ ENVI model found: $enviModel" -ForegroundColor Green
} else {
    Write-Host "⚠ ENVI model not found: $enviModel" -ForegroundColor Yellow
}

# Navigate to service directory
Set-Location "hvsi-envi-service"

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
Write-Host "`n🚀 Starting HVSI-ENVI Analysis Service on port 8003..." -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Service URL: http://localhost:8003" -ForegroundColor Cyan
Write-Host "Health Check: http://localhost:8003/health" -ForegroundColor Cyan
Write-Host "RabbitMQ UI: http://localhost:15672 (admin/admin123)" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Run with uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
