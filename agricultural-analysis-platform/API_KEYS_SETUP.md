# API Keys Setup Guide

This guide will help you obtain valid API keys for all the external services used in the Agricultural Analysis Platform.

## Current Status

Based on the error logs:
- ❌ **OpenWeather API Key**: Invalid (401 Unauthorized)
- ⚠️ **Sentinel Hub API Key**: Authentication works, but request format needs verification
- ❌ **FAO Soil API**: Endpoint doesn't exist (404)

---

## 1. OpenWeather API (REQUIRED)

### Get Your Free API Key

1. **Sign up**: Go to https://openweathermap.org/api
2. **Create Account**: Click "Sign Up" (top right)
3. **Verify Email**: Check your email and verify your account
4. **Get API Key**: 
   - Go to https://home.openweathermap.org/api_keys
   - Copy your default API key OR generate a new one
   - **Important**: New keys take 1-2 hours to activate!

### Plans Available
- **Free Tier**: 
  - 1,000 calls/day
  - 60 calls/minute
  - Current weather, 5-day forecast
  - **Historical data requires paid plan!**
  
- **Startup Plan** ($40/month):
  - Historical weather data (needed for this project)
  - 100,000 calls/day

### Update Your Configuration

```bash
# In your .env file or config.py
OPENWEATHER_API_KEY=your_actual_api_key_here
```

### Test Your Key

```bash
# Test current weather (works with free tier)
curl "https://api.openweathermap.org/data/2.5/weather?lat=37.7749&lon=-122.4194&appid=YOUR_API_KEY"

# Test historical data (requires paid plan)
curl "https://api.openweathermap.org/data/2.5/onecall/timemachine?lat=37.7749&lon=-122.4194&dt=1729123200&appid=YOUR_API_KEY"
```

---

## 2. Sentinel Hub API (REQUIRED)

### Get Your Free Trial

1. **Sign up**: Go to https://www.sentinel-hub.com/
2. **Create Account**: Click "Try it for FREE"
3. **Dashboard**: Go to https://apps.sentinel-hub.com/dashboard/
4. **Create OAuth Client**:
   - Click "User Settings" → "OAuth clients"
   - Click "New OAuth Client"
   - Name it (e.g., "Agricultural Analysis App")
   - Copy the **Client ID** and **Client Secret**

### Plans Available
- **Trial**: 
  - 30 days free
  - 5,000 processing units
  - Full API access
  
- **Basic Plan** (€20/month):
  - 30,000 processing units
  - Suitable for development

### Update Your Configuration

```bash
# Format: client_id:client_secret
SENTINEL_API_KEY=your_client_id:your_client_secret
```

### Test Your Key

```python
# Run the test script
python test_sentinel_auth.py
```

---

## 3. Soil Data API (Alternative Solutions)

**Problem**: The FAO soil API endpoint used in the code doesn't exist.

### Option A: Use SoilGrids API (RECOMMENDED)

**SoilGrids** is a free, open-source global soil information system by ISRIC.

- **API Docs**: https://rest.isric.org/soilgrids/v2.0/docs
- **No API Key Required**: Free and open!
- **Coverage**: Global soil properties at 250m resolution

**Example Request:**
```bash
curl "https://rest.isric.org/soilgrids/v2.0/properties/query?lon=-122.4194&lat=37.7749&property=phh2o&property=nitrogen&property=clay&depth=0-5cm&value=mean"
```

**To integrate:**
1. Update `soil_service.py` to use SoilGrids API
2. No API key needed
3. Parse the response format (different from current implementation)

### Option B: Use Local Soil Database

- Download soil data for your region
- Store in PostgreSQL with PostGIS
- Query locally (no API calls needed)

### Option C: Wait for FAO API

- FAO may have a different endpoint or service
- Check http://www.fao.org/soils-portal/data-hub/en/
- May require registration or partnership

---

## 4. Update Your Configuration File

### Option 1: Edit config.py directly

```python
# data-ingestion-service/app/config.py
class Settings(BaseSettings):
    # ... other settings ...
    
    SENTINEL_API_KEY: str = "your_client_id:your_client_secret"
    OPENWEATHER_API_KEY: str = "your_actual_openweather_key"
    FAO_API_KEY: str = "not_required"  # If using SoilGrids
```

### Option 2: Create .env file (RECOMMENDED)

```bash
# Create .env in project root
touch .env

# Add your keys
echo "SENTINEL_API_KEY=your_client_id:your_client_secret" >> .env
echo "OPENWEATHER_API_KEY=your_actual_key" >> .env
echo "FAO_API_KEY=not_required" >> .env
```

---

## 5. Restart Your Services

After updating API keys:

```powershell
# Stop all services
docker-compose down

# Or if running locally:
# Press Ctrl+C in each terminal window

# Restart
.\run-ml-services.ps1

# Or with Docker:
docker-compose up --build
```

---

## Verification Steps

### 1. Check API Keys Are Loaded
```bash
# Look for these lines in startup logs:
# Sentinel API Key: Set ✓
# OpenWeather API Key: Set ✓
# FAO API Key: Set ✓
```

### 2. Test Data Ingestion
```bash
# Send test request
curl -X POST "http://localhost:8001/ingest/your-land-id?use_real_apis=true"
```

### 3. Monitor Logs
- ✅ **Success**: No 401/404 errors, data saved to database
- ❌ **Failure**: HTTP errors with clear messages about what to fix

---

## Cost Estimates (Monthly)

| Service | Free Tier | Development | Production |
|---------|-----------|-------------|------------|
| OpenWeather | Limited | $40 (Startup) | $180+ (Developer) |
| Sentinel Hub | 30-day trial | €20 (Basic) | €120+ (Professional) |
| SoilGrids | ✅ Free | ✅ Free | ✅ Free |
| **Total** | **$0** | **~$65/month** | **~$300+/month** |

---

## Next Steps

1. ✅ **Get OpenWeather API Key** (required for weather data)
   - Sign up at https://openweathermap.org/api
   - Consider Startup plan for historical data

2. ✅ **Verify Sentinel Hub Credentials** (required for NDVI)
   - Your current credentials authenticate successfully
   - The date format issue is now fixed in the code

3. ✅ **Switch to SoilGrids API** (recommended for soil data)
   - Free and reliable
   - I can update the code if you'd like

4. 🔄 **Update configuration** with valid keys

5. 🔄 **Test each API** individually

6. 🔄 **Run full data ingestion** test

---

## Need Help?

If you encounter issues:

1. Check API service status pages
2. Verify API keys are correctly formatted
3. Ensure network connectivity
4. Check API rate limits
5. Review service-specific logs

**Remember**: Services fail loudly now (no silent fallbacks), so you'll see exactly what's wrong!
