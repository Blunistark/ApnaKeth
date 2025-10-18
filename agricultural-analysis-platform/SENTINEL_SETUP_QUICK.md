# 🚀 Quick Start: Setting Up Sentinel Hub API

## Current Status
❌ The API credentials in your config are **invalid or expired**

Error: `invalid_client` or `Invalid client credentials`

## What You Need to Do

### Option 1: Get New Credentials (Recommended)

1. **Go to Sentinel Hub Dashboard**
   - Visit: https://apps.sentinel-hub.com/dashboard
   - If you don't have an account, sign up first: https://www.sentinel-hub.com/

2. **Navigate to OAuth Clients**
   ```
   Dashboard → User Settings (top right) → OAuth clients tab
   ```

3. **Create New OAuth Client**
   - Click "+ Create new OAuth client"
   - Name: "Agricultural Analysis Platform"
   - Grant Type: ✅ **Client Credentials** (IMPORTANT!)
   - Click "Create"

4. **Copy Credentials**
   ```
   You'll see:
   📋 Client ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
   🔑 Client Secret: PLAKxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   
   ⚠️  IMPORTANT: Copy the secret NOW! It's only shown once.
   ```

5. **Update Your Config**
   
   **Method A: Edit config.py** (Quick test)
   ```bash
   # File: data-ingestion-service/app/config.py
   # Line 16-17:
   SENTINEL_API_KEY: str = "YOUR_CLIENT_ID:YOUR_CLIENT_SECRET"
   ```
   
   **Method B: Create .env file** (Recommended)
   ```bash
   cd data-ingestion-service
   cp .env.example .env
   nano .env  # or use any text editor
   
   # Update this line:
   SENTINEL_API_KEY=YOUR_CLIENT_ID:YOUR_CLIENT_SECRET
   ```

6. **Test Authentication**
   ```bash
   cd d:\ApnaKeth\agricultural-analysis-platform
   python test_sentinel_auth.py
   ```
   
   You should see:
   ```
   ✅ SUCCESS! Obtained access token
   ```

### Option 2: Use Simulated Data (No API Required)

If you don't want to set up Sentinel Hub right now, the system works perfectly with simulated data:

```bash
# When calling the ingest endpoint, use:
POST /ingest/{land_id}?use_real_apis=false

# Or just omit the parameter (defaults to false):
POST /ingest/{land_id}
```

The simulated data is realistic and works with all ML models!

## Testing After Setup

### 1. Restart the Data Ingestion Service
```bash
# Stop the current service (Ctrl+C in its terminal)
# Then restart:
cd data-ingestion-service
python app/main.py
```

Look for:
```
Data Ingestion Service started
Sentinel API Key: Set ✓
```

### 2. Test with Real APIs
```bash
# PowerShell:
Invoke-WebRequest -Uri "http://localhost:8001/ingest/95d55263-93a5-46c2-adad-f945d977bcca?use_real_apis=true" -Method POST
```

### 3. Check Logs
You should see:
```
Successfully obtained Sentinel Hub access token (expires in 3600s)
Generated 6 NDVI measurements for land ...
```

## Troubleshooting

### Still Getting 401 Error?

1. **Double-check the format:**
   ```
   ✅ Correct:   a38c1ef2-xxxx:PLAKd40777f6108...
   ❌ Wrong:     a38c1ef2-xxxx PLAKd40777f6108...  (missing colon)
   ❌ Wrong:     PLAKd40777f6108:a38c1ef2-xxxx...  (reversed)
   ```

2. **Verify OAuth client type:**
   - Must be "Client Credentials" grant type
   - NOT "Authorization Code" or "Implicit"

3. **Try regenerating the client:**
   - Delete the old OAuth client in dashboard
   - Create a new one
   - Copy new credentials

### Need Help?

See the full guide: **SENTINEL_HUB_SETUP.md**

Or check Sentinel Hub docs: https://docs.sentinel-hub.com/api/latest/api/overview/authentication/

## What Happens Next

Once authentication works:
1. ✅ Service fetches **real satellite images** from Sentinel-2
2. ✅ Calculates **actual NDVI** values (not simulated)
3. ✅ Processes **30 days of historical data**
4. ✅ ML models analyze **real agricultural conditions**

For now, the system works great with simulated data while you set this up!
