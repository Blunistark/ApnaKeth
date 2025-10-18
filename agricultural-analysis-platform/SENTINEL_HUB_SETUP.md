# Sentinel Hub API Setup Guide

## Overview
The data ingestion service uses Sentinel Hub's Process API to fetch real satellite imagery (Sentinel-2) and calculate NDVI (Normalized Difference Vegetation Index) for agricultural land analysis.

## Authentication Method
Sentinel Hub uses **OAuth2 client credentials flow** for authentication:
- Client ID + Client Secret → Access Token
- Access tokens are valid for 1 hour
- Our service automatically handles token refresh

## Step-by-Step Setup

### 1. Create Sentinel Hub Account
1. Go to [Sentinel Hub](https://www.sentinel-hub.com/)
2. Click "Sign Up" or "Start Free Trial"
3. Complete the registration process
4. Verify your email address

### 2. Create OAuth Client
1. Log in to [Sentinel Hub Dashboard](https://apps.sentinel-hub.com/dashboard)
2. Navigate to **User Settings** (top right profile icon)
3. Click on **OAuth clients** tab
4. Click **+ Create new OAuth client**
5. Fill in the details:
   - **Name**: Agricultural Analysis Platform (or any descriptive name)
   - **Grant Type**: Select **Client Credentials**
   - **Redirect URI**: Not required for client credentials flow
6. Click **Create**

### 3. Copy Credentials
After creating the OAuth client, you'll see:
- **Client ID**: A UUID like `a38c1ef2-8a40-40c5-ad9e-112156bcafba`
- **Client Secret**: A string like `PLAKd40777f610884dbcb14c5f5d6f59dee0`

**IMPORTANT**: Copy the Client Secret immediately! It's only shown once.

### 4. Configure the Application

#### Option A: Using .env file (Local Development)
1. Navigate to `data-ingestion-service/`
2. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Edit `.env` and update the `SENTINEL_API_KEY`:
   ```bash
   SENTINEL_API_KEY=your-client-id:your-client-secret
   ```
   Example:
   ```bash
   SENTINEL_API_KEY=a38c1ef2-8a40-40c5-ad9e-112156bcafba:PLAKd40777f610884dbcb14c5f5d6f59dee0
   ```

#### Option B: Using config.py (Quick Testing)
1. Edit `data-ingestion-service/app/config.py`
2. Update the `SENTINEL_API_KEY` default value:
   ```python
   SENTINEL_API_KEY: str = "your-client-id:your-client-secret"
   ```

### 5. Verify Setup
Start the data ingestion service and check the logs:
```bash
cd data-ingestion-service
python app/main.py
```

You should see:
```
Data Ingestion Service started
Temporal DB: localhost:5435
Sentinel API Key: Set
OpenWeather API Key: Set
```

### 6. Test API Connection
Test the ingestion endpoint with real APIs:
```bash
curl -X POST "http://localhost:8001/ingest/{land_id}?use_real_apis=true"
```

Check the logs for:
```
Successfully obtained Sentinel Hub access token (expires in 3600s)
Generated X NDVI measurements for land {land_id}
```

## API Key Format

### ✅ Correct Format
```
CLIENT_ID:CLIENT_SECRET
```
Example:
```
a38c1ef2-8a40-40c5-ad9e-112156bcafba:PLAKd40777f610884dbcb14c5f5d6f59dee0
```

### ❌ Incorrect Formats
- Bearer token: `Bearer abc123...` (this is the access token, not the API key)
- Just client ID: `a38c1ef2-8a40-40c5-ad9e-112156bcafba`
- Reversed: `CLIENT_SECRET:CLIENT_ID`

## How Authentication Works

### 1. Token Request (Automatic)
When the service starts or token expires:
```http
POST https://services.sentinel-hub.com/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
client_id=YOUR_CLIENT_ID
client_secret=YOUR_CLIENT_SECRET
```

### 2. Token Response
```json
{
  "access_token": "eyJhbGc...",
  "expires_in": 3600,
  "token_type": "Bearer"
}
```

### 3. API Request (Automatic)
Using the access token:
```http
POST https://services.sentinel-hub.com/api/v1/process
Authorization: Bearer eyJhbGc...
Content-Type: application/json

{
  "input": { ... },
  "evalscript": "...",
  "output": { ... }
}
```

## Troubleshooting

### Error: "Failed to get access token: 401"
**Cause**: Invalid client ID or secret
**Solution**:
1. Verify credentials in Sentinel Hub Dashboard
2. Ensure no extra spaces in the API key
3. Check that the format is `CLIENT_ID:CLIENT_SECRET` with a colon separator
4. Regenerate OAuth client if necessary

### Error: "Failed to authenticate with Sentinel Hub"
**Cause**: Network issue or incorrect OAuth URL
**Solution**:
1. Check internet connection
2. Verify firewall isn't blocking `services.sentinel-hub.com`
3. Check service logs for detailed error message

### Fallback to Simulated Data
If authentication fails, the service automatically falls back to simulated NDVI data:
```json
{
  "ndvi_value": 0.72,
  "metadata": {
    "simulated": true,
    "reason": "Authentication failed: ..."
  }
}
```

This ensures the system keeps working even if the Sentinel API is unavailable.

## API Quotas & Limits

### Free Tier (Trial)
- **Processing Units**: 30,000 per month
- **Requests**: Limited by processing units
- **Resolution**: Up to 10m for Sentinel-2
- **Time Range**: Full Sentinel-2 archive (2015-present)

### Calculation
Each API call consumes processing units based on:
- **Area**: Larger areas = more units
- **Resolution**: Higher resolution = more units
- **Output Format**: TIFF uses more than JPEG

Our current configuration (512x512 TIFF) uses approximately:
- **~10-20 units per request** for a typical farm plot
- **~1,500 requests per month** with free tier

### Monitoring Usage
1. Go to [Dashboard](https://apps.sentinel-hub.com/dashboard)
2. Click **Statistics** tab
3. View processing unit consumption

## Best Practices

### 1. Token Caching
✅ Our service already implements this:
- Tokens cached for their full lifetime (1 hour)
- Automatic refresh 5 minutes before expiry
- No unnecessary token requests

### 2. Error Handling
✅ Our service implements:
- Graceful fallback to simulated data
- Detailed error logging
- Retry logic for transient failures

### 3. Rate Limiting
- Max **10 requests per second** per OAuth client
- Our service processes one land parcel at a time
- No rate limit issues expected for typical usage

### 4. Security
🔒 **Never commit credentials to git!**
- Use `.env` file (already in `.gitignore`)
- Use environment variables in production
- Rotate credentials if exposed

## Production Deployment

### Docker Deployment
Set environment variable in `docker-compose.yml`:
```yaml
data-ingestion:
  environment:
    - SENTINEL_API_KEY=${SENTINEL_API_KEY}
```

Then set in host environment:
```bash
export SENTINEL_API_KEY="client_id:client_secret"
docker-compose up
```

### Kubernetes Deployment
Create a secret:
```bash
kubectl create secret generic sentinel-api-key \
  --from-literal=key='client_id:client_secret'
```

Reference in deployment:
```yaml
env:
  - name: SENTINEL_API_KEY
    valueFrom:
      secretKeyRef:
        name: sentinel-api-key
        key: key
```

## Additional Resources

- [Sentinel Hub Documentation](https://docs.sentinel-hub.com/)
- [Process API Guide](https://docs.sentinel-hub.com/api/latest/api/process/)
- [OAuth Authentication](https://docs.sentinel-hub.com/api/latest/api/overview/authentication/)
- [Evalscript Examples](https://custom-scripts.sentinel-hub.com/)
- [Sentinel-2 Bands](https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l1c/)

## Support

If you encounter issues:
1. Check [Sentinel Hub Status](https://status.sentinel-hub.com/)
2. Review [API Changelog](https://docs.sentinel-hub.com/api/latest/api/changelog/)
3. Contact support: support@sentinel-hub.com
4. Forum: [Sentinel Hub Forum](https://forum.sentinel-hub.com/)
