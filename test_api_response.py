import requests
import json

# Test the API and print the response
response = requests.post(
    'http://localhost:3000/validate',
    json={'number': '+919876543210'}
)

print("Status Code:", response.status_code)
print("\nJSON Response:")
print(json.dumps(response.json(), indent=2))
