"""
Interactive Phone Number Checker
Test any phone number you want to validate
"""
import requests
import json

API_URL = "http://localhost:3000/validate"

def validate_number(phone_number):
    """Send validation request to the API"""
    try:
        response = requests.post(
            API_URL,
            json={"number": phone_number},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "API is not running. Start it with: python3.12 app.py"}
    except Exception as e:
        return {"error": str(e)}

def display_result(result):
    """Pretty print the validation result"""
    print("\n" + "="*70)
    print("VALIDATION RESULT")
    print("="*70)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return
    
    # Basic Info
    print(f"\n📱 Number: {result.get('number')}")
    print(f"✅ Valid Format: {result.get('format_valid')}")
    
    # Location Info
    print(f"\n🌍 Location:")
    print(f"   Country: {result.get('country_name')} ({result.get('country')})")
    
    # Carrier Info
    carrier = result.get('carrier')
    line_type = result.get('line_type')
    print(f"\n📡 Carrier Info:")
    print(f"   Carrier: {carrier if carrier else 'Unknown'}")
    print(f"   Line Type: {line_type}")
    
    # WhatsApp Status
    whatsapp = result.get('whatsapp_available')
    whatsapp_status = result.get('whatsapp_status')
    print(f"\n💬 WhatsApp:")
    if whatsapp is True:
        print(f"   Status: ✅ Likely Available")
    elif whatsapp is False:
        print(f"   Status: ❌ Not Available")
    else:
        print(f"   Status: ⚠️ Unknown/Inferred")
    print(f"   Detection: {whatsapp_status}")
    
    # Confidence Score
    confidence = result.get('confidence_score')
    confidence_level = result.get('confidence_level')
    print(f"\n📊 Confidence:")
    print(f"   Score: {confidence}/100")
    print(f"   Level: {confidence_level}")
    
    # Performance
    retries = result.get('retries')
    processing_time = result.get('processing_time_ms')
    print(f"\n⚡ Performance:")
    print(f"   Retries: {retries}")
    print(f"   Processing Time: {processing_time:.2f}ms")
    
    # Decision Log
    decision = result.get('decision_log', {})
    if decision:
        print(f"\n🤖 Agent Decision:")
        print(f"   Approved WhatsApp Check: {decision.get('whatsapp_check_approved')}")
        print(f"   Reason: {decision.get('reason')}")
        print(f"   Confidence: {decision.get('decision_confidence')}%")

def main():
    print("="*70)
    print("PHONE NUMBER VALIDATION CHECKER")
    print("="*70)
    print("\nThis tool checks any phone number using the API")
    print("Format: +[country_code][number]")
    print()
    print("Examples:")
    print("  Indian:    +919876543210")
    print("  US:        +14155552671")
    print("  UK:        +447700900123")
    print("  Germany:   +491234567890")
    print()
    
    # Check if API is running
    try:
        health = requests.get("http://localhost:3000/health", timeout=5)
        print("✅ API is running\n")
    except:
        print("❌ API is NOT running!")
        print("   Start it with: python3.12 app.py")
        print()
        return
    
    print("="*70)
    
    while True:
        print("\nEnter phone number (or 'quit' to exit):")
        number = input("> ").strip()
        
        if number.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye!")
            break
        
        if not number:
            continue
        
        if not number.startswith('+'):
            print("⚠️  Warning: Phone number should start with + (country code)")
            print(f"   Did you mean: +{number}?")
            correct = input("   Use with + prefix? (y/n): ").strip().lower()
            if correct == 'y':
                number = '+' + number
            else:
                continue
        
        print(f"\n🔍 Validating {number}...")
        result = validate_number(number)
        display_result(result)
        
        print("\n" + "="*70)

if __name__ == "__main__":
    main()
