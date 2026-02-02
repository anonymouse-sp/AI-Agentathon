"""
Test script for the Phone & WhatsApp Validation API
Demonstrates all endpoints and features
"""
import requests
import json

BASE_URL = "http://localhost:3000"

def print_response(title, response):
    """Pretty print API responses"""
    print(f"\n{'='*70}")
    print(f"{title}")
    print(f"{'='*70}")
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2))

def test_root_endpoint():
    """Test the root endpoint"""
    response = requests.get(f"{BASE_URL}/")
    print_response("TEST 1: Root Endpoint (/)", response)

def test_health_endpoint():
    """Test the health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("TEST 2: Health Check (/health)", response)

def test_config_endpoint():
    """Test the config endpoint"""
    response = requests.get(f"{BASE_URL}/config")
    print_response("TEST 3: Configuration (/config)", response)

def test_validate_endpoint():
    """Test the validation endpoint with sample numbers"""
    
    # Test 1: Valid Indian mobile number
    payload = {"number": "+919876543210"}
    response = requests.post(f"{BASE_URL}/validate", json=payload)
    print_response("TEST 4: Validate Indian Number (+919876543210)", response)
    
    # Test 2: Valid US number
    payload = {"number": "+14155552671"}
    response = requests.post(f"{BASE_URL}/validate", json=payload)
    print_response("TEST 5: Validate US Number (+14155552671)", response)
    
    # Test 3: Invalid number format (no +)
    payload = {"number": "9876543210"}
    response = requests.post(f"{BASE_URL}/validate", json=payload)
    print_response("TEST 6: Invalid Format (no +)", response)
    
    # Test 4: Missing number field
    payload = {}
    response = requests.post(f"{BASE_URL}/validate", json=payload)
    print_response("TEST 7: Missing Number Field", response)

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("AIAG 02 - Phone & WhatsApp Validation API - Test Suite")
    print("="*70)
    print(f"Testing API at: {BASE_URL}")
    
    try:
        # Test all endpoints
        test_root_endpoint()
        test_health_endpoint()
        test_config_endpoint()
        test_validate_endpoint()
        
        print("\n" + "="*70)
        print("All tests completed!")
        print("="*70)
        print("\nNote: Some tests may show configuration warnings if API keys")
        print("are not set in the .env file. This is expected behavior.")
        print("\nTo fully test with real validation, add your API keys to .env:")
        print("  - NUMVERIFY_API_KEY (get from https://numverify.com/)")
        print("  - TWILIO credentials (get from https://www.twilio.com/)")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print(f"Make sure the server is running at {BASE_URL}")
        print("Run: python3.12 app.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

if __name__ == "__main__":
    main()
