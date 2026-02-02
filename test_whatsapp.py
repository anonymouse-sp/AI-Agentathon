"""
Direct WhatsApp detection test using the WhatsApp agent
"""
from agents.whatsapp_agent import WhatsAppDetectionAgent
from agents.validation_agent import ValidationAgent
import json

print("="*70)
print("WHATSAPP DETECTION TEST")
print("="*70)

# Initialize agents
whatsapp_agent = WhatsAppDetectionAgent()
validation_agent = ValidationAgent()

# Test numbers
test_numbers = [
    "+919876543210",  # Indian mobile
    "+14155552671",   # US number
    "+447700900123",  # UK mobile
]

for number in test_numbers:
    print(f"\n{'='*70}")
    print(f"Testing: {number}")
    print('='*70)
    
    # First validate the number
    print("\n1. Phone Validation:")
    validation_result = validation_agent.validate_phone_number(number)
    print(f"   Valid: {validation_result.get('format_valid')}")
    print(f"   Country: {validation_result.get('country')}")
    print(f"   Carrier: {validation_result.get('carrier')}")
    print(f"   Line Type: {validation_result.get('line_type')}")
    
    # Then check WhatsApp
    print("\n2. WhatsApp Detection:")
    whatsapp_result = whatsapp_agent.check_whatsapp_availability(number)
    print(f"   Success: {whatsapp_result.get('success')}")
    print(f"   Method: {whatsapp_result.get('method')}")
    print(f"   WhatsApp Available: {whatsapp_result.get('whatsapp_available')}")
    print(f"   Status: {whatsapp_result.get('status')}")
    print(f"   Confidence Level: {whatsapp_result.get('confidence_level')}%")
    
    if 'error' in whatsapp_result:
        print(f"   Error: {whatsapp_result.get('error')}")
    
    if 'note' in whatsapp_result:
        print(f"   Note: {whatsapp_result.get('note')}")
    
    # Get WhatsApp probability estimate
    probability = whatsapp_agent.get_whatsapp_probability(validation_result)
    print(f"\n3. Statistical Probability: {probability}%")

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
