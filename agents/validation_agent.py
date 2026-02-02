"""
Validation Agent - Responsible for validating phone numbers using external APIs
This agent calls real phone validation APIs to verify number validity, country, and carrier
"""
import requests
from config import Config


class ValidationAgent:
    """Agent responsible for phone number validation using external APIs"""
    
    def __init__(self):
        self.provider = Config.PHONE_VALIDATION_PROVIDER
        self.timeout = Config.REQUEST_TIMEOUT
    
    def validate_phone_number(self, phone_number):
        """
        Validates a phone number using the configured external API
        
        Args:
            phone_number (str): Phone number in international format (e.g., +919876543210)
        
        Returns:
            dict: Validation result containing validity, country, carrier, and metadata
        """
        try:
            if self.provider == 'numverify':
                return self._validate_with_numverify(phone_number)
            elif self.provider == 'abstract':
                return self._validate_with_abstract(phone_number)
            elif self.provider == 'twilio':
                return self._validate_with_twilio(phone_number)
            else:
                return self._create_error_response(f"Unknown provider: {self.provider}")
        
        except requests.exceptions.Timeout:
            return self._create_error_response("Request timeout")
        except requests.exceptions.RequestException as e:
            return self._create_error_response(f"Request failed: {str(e)}")
        except Exception as e:
            return self._create_error_response(f"Unexpected error: {str(e)}")
    
    def _validate_with_numverify(self, phone_number):
        """Validate using NumVerify API"""
        # Remove '+' from phone number as NumVerify doesn't accept it
        clean_number = phone_number.replace('+', '')
        
        params = {
            'access_key': Config.NUMVERIFY_API_KEY,
            'number': clean_number,
            'format': 1
        }
        
        response = requests.get(
            Config.NUMVERIFY_BASE_URL,
            params=params,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            return self._create_error_response(f"API returned status {response.status_code}")
        
        data = response.json()
        
        # Check if API returned an error
        if not data.get('valid', False) and 'error' in data:
            return self._create_error_response(data['error'].get('info', 'Unknown API error'))
        
        # Extract relevant information
        return {
            'success': True,
            'format_valid': data.get('valid', False),
            'number': data.get('international_format', phone_number),
            'local_format': data.get('local_format', ''),
            'country': data.get('country_code', 'Unknown'),
            'country_name': data.get('country_name', 'Unknown'),
            'location': data.get('location', ''),
            'carrier': data.get('carrier', 'Unknown'),
            'line_type': data.get('line_type', 'Unknown'),
            'provider': 'numverify',
            'raw_response': data
        }
    
    def _validate_with_abstract(self, phone_number):
        """Validate using Abstract API"""
        params = {
            'api_key': Config.ABSTRACT_API_KEY,
            'phone': phone_number
        }
        
        response = requests.get(
            Config.ABSTRACT_BASE_URL,
            params=params,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            return self._create_error_response(f"API returned status {response.status_code}")
        
        data = response.json()
        
        # Check for API errors
        if 'error' in data:
            return self._create_error_response(data['error'].get('message', 'Unknown API error'))
        
        return {
            'success': True,
            'format_valid': data.get('valid', False),
            'number': data.get('phone', phone_number),
            'local_format': data.get('local_format', ''),
            'country': data.get('country', {}).get('code', 'Unknown'),
            'country_name': data.get('country', {}).get('name', 'Unknown'),
            'location': data.get('location', ''),
            'carrier': data.get('carrier', 'Unknown'),
            'line_type': data.get('type', 'Unknown'),
            'provider': 'abstract',
            'raw_response': data
        }
    
    def _validate_with_twilio(self, phone_number):
        """Validate using Twilio Lookup API"""
        url = f"{Config.TWILIO_LOOKUP_BASE_URL}{phone_number}"
        
        response = requests.get(
            url,
            params={'Type': 'carrier'},
            auth=(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN),
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            return self._create_error_response(f"API returned status {response.status_code}")
        
        data = response.json()
        
        carrier_info = data.get('carrier', {})
        
        return {
            'success': True,
            'format_valid': True,  # If Twilio returns data, number is valid
            'number': data.get('phone_number', phone_number),
            'local_format': data.get('national_format', ''),
            'country': data.get('country_code', 'Unknown'),
            'country_name': '',
            'location': '',
            'carrier': carrier_info.get('name', 'Unknown'),
            'line_type': carrier_info.get('type', 'Unknown'),
            'provider': 'twilio',
            'raw_response': data
        }
    
    def _create_error_response(self, error_message):
        """Creates a standardized error response"""
        return {
            'success': False,
            'format_valid': False,
            'number': '',
            'local_format': '',
            'country': 'Unknown',
            'country_name': 'Unknown',
            'location': '',
            'carrier': 'Unknown',
            'line_type': 'Unknown',
            'provider': self.provider,
            'error': error_message,
            'raw_response': None
        }
    
    def get_validation_quality_score(self, validation_result):
        """
        Calculates a quality score for the validation response
        Used by the confidence agent to determine overall confidence
        
        Returns:
            int: Score from 0-100
        """
        if not validation_result.get('success', False):
            return 0
        
        score = 0
        
        # Basic validation success
        if validation_result.get('format_valid', False):
            score += 40
        
        # Country information available
        if validation_result.get('country', 'Unknown') != 'Unknown':
            score += 20
        
        # Carrier information available
        if validation_result.get('carrier', 'Unknown') != 'Unknown':
            score += 20
        
        # Line type information available
        if validation_result.get('line_type', 'Unknown') != 'Unknown':
            score += 10
        
        # Local format available
        if validation_result.get('local_format', ''):
            score += 10
        
        return min(score, 100)
