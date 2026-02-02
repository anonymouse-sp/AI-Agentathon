"""
Test Twilio credentials directly to diagnose the issue
"""
import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')

print("="*70)
print("TWILIO CREDENTIALS TEST")
print("="*70)
print(f"Account SID: {TWILIO_ACCOUNT_SID}")
print(f"Auth Token: {TWILIO_AUTH_TOKEN[:10]}... (hidden)")
print()

# Test 1: Basic authentication
print("Test 1: Testing Twilio Authentication...")
url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}.json"

credentials = f"{TWILIO_ACCOUNT_SID}:{TWILIO_AUTH_TOKEN}"
auth_header = base64.b64encode(credentials.encode()).decode()

headers = {
    'Authorization': f'Basic {auth_header}'
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Authentication SUCCESSFUL!")
        print(f"Account Status: {data.get('status')}")
        print(f"Account Type: {data.get('type')}")
        print(f"Friendly Name: {data.get('friendly_name')}")
    elif response.status_code == 401:
        print("❌ Authentication FAILED - Invalid credentials")
        print(f"Error: {response.json()}")
    else:
        print(f"⚠️ Unexpected response: {response.status_code}")
        print(f"Response: {response.text}")
        
except requests.exceptions.Timeout:
    print("❌ Request timed out")
except requests.exceptions.RequestException as e:
    print(f"❌ Request failed: {str(e)}")
except Exception as e:
    print(f"❌ Error: {str(e)}")

print()
print("="*70)

# Test 2: Check if WhatsApp number is valid
print("\nTest 2: Testing WhatsApp Number Format...")
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')
print(f"WhatsApp Number: {TWILIO_WHATSAPP_NUMBER}")

if TWILIO_WHATSAPP_NUMBER and TWILIO_WHATSAPP_NUMBER.startswith('whatsapp:'):
    print("✅ WhatsApp number format is correct")
else:
    print("❌ WhatsApp number format is incorrect")

print()
print("="*70)
print("DIAGNOSIS COMPLETE")
print("="*70)
