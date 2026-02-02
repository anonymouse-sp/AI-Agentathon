"""
Test actual Twilio WhatsApp API call to see the exact error
"""
import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')

print("="*70)
print("TWILIO WHATSAPP MESSAGE SEND TEST")
print("="*70)
print(f"From: {TWILIO_WHATSAPP_NUMBER}")
print(f"To: whatsapp:+919876543210 (Indian Mobile)")
print()

# Create authentication header
credentials = f"{TWILIO_ACCOUNT_SID}:{TWILIO_AUTH_TOKEN}"
auth_header = base64.b64encode(credentials.encode()).decode()

url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"

headers = {
    'Authorization': f'Basic {auth_header}',
    'Content-Type': 'application/x-www-form-urlencoded'
}

data = {
    'From': TWILIO_WHATSAPP_NUMBER,
    'To': 'whatsapp:+919876543210',
    'Body': 'Test message from Phone Validation API'
}

print("Sending WhatsApp message via Twilio...")
print()

try:
    response = requests.post(url, headers=headers, data=data, timeout=10)
    
    print(f"Status Code: {response.status_code}")
    print()
    
    if response.status_code in [200, 201]:
        result = response.json()
        print("✅ Message sent successfully!")
        print(f"Message SID: {result.get('sid')}")
        print(f"Status: {result.get('status')}")
        print(f"To: {result.get('to')}")
        print(f"From: {result.get('from')}")
    else:
        print("❌ Message failed!")
        result = response.json()
        print(f"Error Code: {result.get('code')}")
        print(f"Error Message: {result.get('message')}")
        print()
        print("Full Response:")
        import json
        print(json.dumps(result, indent=2))
        
        # Explain common errors
        error_code = result.get('code')
        if error_code == 63007:
            print("\n" + "="*70)
            print("ERROR EXPLANATION:")
            print("="*70)
            print("Error 63007: Number is not a WhatsApp endpoint")
            print("\nThis means:")
            print("1. The number doesn't have WhatsApp installed, OR")
            print("2. For Trial accounts: The number hasn't joined your sandbox")
            print("\nTo fix for Trial accounts:")
            print("1. Send this message from your test phone to: +1 415 523 8886")
            print("   'join <your-sandbox-code>'")
            print("2. You'll find your sandbox code at:")
            print("   https://console.twilio.com/us1/develop/sms/try-it-out/whatsapp-learn")
        elif error_code == 21211:
            print("\n" + "="*70)
            print("ERROR EXPLANATION:")
            print("="*70)
            print("Error 21211: Invalid 'To' phone number")
            print("\nThis means the phone number format is incorrect.")
        
except requests.exceptions.Timeout:
    print("❌ Request timed out")
except Exception as e:
    print(f"❌ Error: {str(e)}")

print("\n" + "="*70)
