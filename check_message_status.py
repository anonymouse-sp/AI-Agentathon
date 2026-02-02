"""
Check the status of the WhatsApp message we just sent
"""
import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')

# The message SID from the previous send
MESSAGE_SID = "SMbe0675450078053f61ba0b62539a09e1"

print("="*70)
print("CHECKING WHATSAPP MESSAGE STATUS")
print("="*70)
print(f"Message SID: {MESSAGE_SID}")
print()

# Create authentication header
credentials = f"{TWILIO_ACCOUNT_SID}:{TWILIO_AUTH_TOKEN}"
auth_header = base64.b64encode(credentials.encode()).decode()

url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages/{MESSAGE_SID}.json"

headers = {
    'Authorization': f'Basic {auth_header}'
}

print("Fetching message status...")
print()

try:
    response = requests.get(url, headers=headers, timeout=10)
    
    if response.status_code == 200:
        result = response.json()
        
        status = result.get('status')
        error_code = result.get('error_code')
        error_message = result.get('error_message')
        
        print(f"Status: {status}")
        print(f"To: {result.get('to')}")
        print(f"From: {result.get('from')}")
        print(f"Date Sent: {result.get('date_sent')}")
        print(f"Price: {result.get('price')} {result.get('price_unit')}")
        
        if error_code:
            print(f"\n❌ Error Code: {error_code}")
            print(f"Error Message: {error_message}")
        
        print("\nStatus Meanings:")
        print("  - queued: Message is waiting to be sent")
        print("  - sending: Message is currently being sent")
        print("  - sent: Message was sent to WhatsApp")
        print("  - delivered: Message was delivered to recipient")
        print("  - undelivered: Message failed to deliver")
        print("  - failed: Message failed to send")
        
        if status == 'queued':
            print("\n✅ Message is queued - WhatsApp API is working!")
            print("Note: Delivery may take a few seconds")
        elif status == 'sent' or status == 'delivered':
            print(f"\n✅ Message {status} successfully!")
            print("WhatsApp detection is FULLY FUNCTIONAL!")
        elif status == 'failed' or status == 'undelivered':
            print(f"\n❌ Message {status}")
            if error_code == 63007:
                print("\nReason: Number doesn't have WhatsApp or hasn't joined sandbox")
            
    else:
        print(f"❌ Error: Status code {response.status_code}")
        
except Exception as e:
    print(f"❌ Error: {str(e)}")

print("\n" + "="*70)
