"""
Configuration file for the Phone Number and WhatsApp Validation API
Loads environment variables and defines constants for the agentic system
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Phone Validation API Configuration
    # Using NumVerify by default, but can be switched to AbstractAPI or Twilio
    PHONE_VALIDATION_PROVIDER = os.getenv('PHONE_VALIDATION_PROVIDER', 'numverify')
    
    # NumVerify API
    NUMVERIFY_API_KEY = os.getenv('NUMVERIFY_API_KEY', '')
    NUMVERIFY_BASE_URL = 'http://apilayer.net/api/validate'
    
    # Abstract API (alternative)
    ABSTRACT_API_KEY = os.getenv('ABSTRACT_API_KEY', '')
    ABSTRACT_BASE_URL = 'https://phonevalidation.abstractapi.com/v1/'
    
    # Twilio Lookup API (alternative)
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_LOOKUP_BASE_URL = 'https://lookups.twilio.com/v1/PhoneNumbers/'
    
    # Twilio WhatsApp API Configuration
    TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', '')  # Format: whatsapp:+14155238886
    
    # Retry and Recovery Configuration
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    RETRY_DELAY = float(os.getenv('RETRY_DELAY', 2.0))  # seconds
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 10))  # seconds
    
    # Confidence Scoring Weights
    CONFIDENCE_WEIGHTS = {
        'validation_success': 40,  # Phone validation successful
        'whatsapp_confirmed': 40,  # WhatsApp availability confirmed
        'retry_penalty': 5,        # Penalty per retry (max 3 retries = 15 points)
        'api_response_quality': 20  # Based on completeness of API response
    }
    
    @staticmethod
    def validate_config():
        """Validates that required configuration is present"""
        errors = []
        
        if Config.PHONE_VALIDATION_PROVIDER == 'numverify' and not Config.NUMVERIFY_API_KEY:
            errors.append("NUMVERIFY_API_KEY is not set")
        elif Config.PHONE_VALIDATION_PROVIDER == 'abstract' and not Config.ABSTRACT_API_KEY:
            errors.append("ABSTRACT_API_KEY is not set")
        elif Config.PHONE_VALIDATION_PROVIDER == 'twilio':
            if not Config.TWILIO_ACCOUNT_SID or not Config.TWILIO_AUTH_TOKEN:
                errors.append("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN are required for Twilio")
        
        if not Config.TWILIO_ACCOUNT_SID or not Config.TWILIO_AUTH_TOKEN:
            errors.append("Twilio credentials required for WhatsApp detection")
        
        if not Config.TWILIO_WHATSAPP_NUMBER:
            errors.append("TWILIO_WHATSAPP_NUMBER is not set")
        
        return errors
