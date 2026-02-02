"""
Debug configuration loading
"""
from config import Config
from dotenv import load_dotenv
import os

load_dotenv()

print("="*70)
print("CONFIGURATION DEBUG")
print("="*70)

print("\nDirect os.getenv check:")
print(f"TWILIO_ACCOUNT_SID from env: '{os.getenv('TWILIO_ACCOUNT_SID')}'")
print(f"TWILIO_AUTH_TOKEN from env: '{os.getenv('TWILIO_AUTH_TOKEN')}'")
print(f"TWILIO_WHATSAPP_NUMBER from env: '{os.getenv('TWILIO_WHATSAPP_NUMBER')}'")

print("\nConfig class values:")
print(f"Config.TWILIO_ACCOUNT_SID: '{Config.TWILIO_ACCOUNT_SID}'")
print(f"Config.TWILIO_AUTH_TOKEN: '{Config.TWILIO_AUTH_TOKEN}'")
print(f"Config.TWILIO_WHATSAPP_NUMBER: '{Config.TWILIO_WHATSAPP_NUMBER}'")

print("\nBoolean checks:")
print(f"bool(Config.TWILIO_ACCOUNT_SID): {bool(Config.TWILIO_ACCOUNT_SID)}")
print(f"bool(Config.TWILIO_AUTH_TOKEN): {bool(Config.TWILIO_AUTH_TOKEN)}")
print(f"bool(Config.TWILIO_WHATSAPP_NUMBER): {bool(Config.TWILIO_WHATSAPP_NUMBER)}")

print("\nValidation errors:")
errors = Config.validate_config()
print(f"Errors: {errors}")

print("\n" + "="*70)
