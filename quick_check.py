"""
Quick single number checker - pass number as argument
Usage: python3.12 quick_check.py +919876543210
"""
import sys
import requests
import json

if len(sys.argv) < 2:
    print("Usage: python3.12 quick_check.py <phone_number>")
    print("Example: python3.12 quick_check.py +919876543210")
    sys.exit(1)

phone_number = sys.argv[1]

print(f"Checking: {phone_number}")
print("="*70)

try:
    response = requests.post(
        "http://localhost:3000/validate",
        json={"number": phone_number},
        headers={"Content-Type": "application/json"},
        timeout=30
    )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
except requests.exceptions.ConnectionError:
    print("❌ API is not running!")
    print("Start it with: python3.12 app.py")
except Exception as e:
    print(f"❌ Error: {e}")
