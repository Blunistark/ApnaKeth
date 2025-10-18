"""
Test script to verify Sentinel Hub OAuth authentication
Run this to test your API credentials before using the full service
"""
import asyncio
import httpx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_sentinel_auth():
    api_key = os.getenv("SENTINEL_API_KEY")
    
    if not api_key:
        print("❌ ERROR: SENTINEL_API_KEY not found in environment")
        print("Please set it in .env file or as environment variable")
        return False
    
    print(f"✓ API Key found: {api_key[:20]}...{api_key[-10:]}")
    
    # Parse credentials
    if ':' not in api_key:
        print("❌ ERROR: API key must be in format CLIENT_ID:CLIENT_SECRET")
        return False
    
    client_id, client_secret = api_key.split(':', 1)
    print(f"✓ Client ID: {client_id}")
    print(f"✓ Client Secret: {'*' * len(client_secret)}")
    
    # Test OAuth authentication
    print("\n🔐 Testing OAuth authentication...")
    oauth_url = "https://services.sentinel-hub.com/oauth/token"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                oauth_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": client_id,
                    "client_secret": client_secret
                },
                headers={
                    "Content-Type": "application/x-www-form-urlencoded"
                }
            )
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data["access_token"]
                expires_in = token_data.get("expires_in", 3600)
                
                print(f"✅ SUCCESS! Obtained access token")
                print(f"   Token: {access_token[:30]}...")
                print(f"   Expires in: {expires_in} seconds ({expires_in/60:.1f} minutes)")
                print(f"   Token type: {token_data.get('token_type', 'Bearer')}")
                return True
            else:
                print(f"❌ FAILED: HTTP {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

async def main():
    print("=" * 60)
    print("Sentinel Hub API Authentication Test")
    print("=" * 60)
    
    success = await test_sentinel_auth()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Authentication successful!")
        print("Your Sentinel Hub API is configured correctly.")
        print("\nNext steps:")
        print("1. Start the data ingestion service")
        print("2. Test with: POST /ingest/{land_id}?use_real_apis=true")
    else:
        print("❌ Authentication failed!")
        print("\nTroubleshooting:")
        print("1. Verify credentials at https://apps.sentinel-hub.com/dashboard")
        print("2. Check format: CLIENT_ID:CLIENT_SECRET")
        print("3. Ensure OAuth client has 'Client Credentials' grant type")
        print("4. See SENTINEL_HUB_SETUP.md for detailed guide")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
