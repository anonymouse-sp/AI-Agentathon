"""
WhatsApp Detection Agent - Verifies WhatsApp availability using Twilio API
Uses Twilio's WhatsApp-enabled number to check if a phone number has WhatsApp
"""
import requests
import base64
from config import Config


class WhatsAppDetectionAgent:
    """Agent responsible for detecting WhatsApp availability on phone numbers"""
    
    def __init__(self):
        self.account_sid = Config.TWILIO_ACCOUNT_SID
        self.auth_token = Config.TWILIO_AUTH_TOKEN
        self.whatsapp_number = Config.TWILIO_WHATSAPP_NUMBER
        self.timeout = Config.REQUEST_TIMEOUT
        
        # Create auth header for Twilio API
        if self.account_sid and self.auth_token:
            credentials = f"{self.account_sid}:{self.auth_token}"
            self.auth_header = base64.b64encode(credentials.encode()).decode()
        else:
            self.auth_header = None
    
    def check_whatsapp_availability(self, phone_number, phone_validation_result=None):
        """
        Checks if a phone number has WhatsApp enabled
        
        Strategy:
        1. Use Twilio WhatsApp API to attempt a message delivery check
        2. Check if the number is registered on WhatsApp
        3. If Twilio fails (Trial limitations), use statistical inference
        
        Args:
            phone_number (str): Phone number in international format (e.g., +919876543210)
            phone_validation_result (dict): Optional validation data for inference
        
        Returns:
            dict: WhatsApp availability result with status and metadata
        """
        if not self.auth_header:
            return self._create_error_response("Twilio credentials not initialized - missing credentials")
        
        try:
            # Method 1: Try using Twilio message validation (most accurate)
            result = self._check_with_validation_request(phone_number)
            
            # If Twilio succeeded with a definitive answer, return it
            if result.get('success', False) and result.get('whatsapp_available') is not None:
                return result
            
            # Method 2: Twilio failed or returned unknown - use intelligent inference
            # This happens with Trial accounts (error 63015) or other API issues
            return self._infer_whatsapp_availability(phone_number, phone_validation_result)
        
        except Exception as e:
            return self._create_error_response(f"WhatsApp check failed: {str(e)}")
    
    def _check_with_lookup_api(self, phone_number):
        """
        Uses Twilio Lookup API to check WhatsApp availability
        This is the most accurate method if the WhatsApp addon is enabled
        """
        try:
            # Note: This requires the WhatsApp addon to be enabled in Twilio account
            # It may incur additional charges
            url = f"{Config.TWILIO_LOOKUP_BASE_URL}{phone_number}"
            
            # Try to get WhatsApp information via Lookup API
            response = requests.get(
                url,
                params={'Type': 'carrier'},
                auth=(self.account_sid, self.auth_token),
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # If lookup succeeds, we can infer WhatsApp may be available
                # (This is a simplified check - actual WhatsApp status requires addon)
                return {
                    'success': True,
                    'whatsapp_available': None,  # Unknown without addon
                    'number': phone_number,
                    'method': 'lookup_api',
                    'status': 'unknown',
                    'message': 'Number exists but WhatsApp status requires addon',
                    'carrier_info': data.get('carrier', {}),
                    'confidence_level': 50  # Medium confidence
                }
            
            # If lookup fails, number might be invalid
            return self._create_error_response(f"Lookup API returned status {response.status_code}")
        
        except Exception as e:
            # If lookup fails, try alternative method
            return {'success': False, 'error': str(e)}
    
    def _check_with_validation_request(self, phone_number):
        """
        Alternative method: Validates WhatsApp number by actually trying to send a test message
        This method will detect if WhatsApp is available by checking Twilio's response
        """
        try:
            # Format the recipient number for WhatsApp
            to_number = f"whatsapp:{phone_number}"
            
            # Try to send a test message using Twilio API
            # This will fail with specific error codes if WhatsApp is not available
            url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"
            
            headers = {
                'Authorization': f'Basic {self.auth_header}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {
                'From': self.whatsapp_number,
                'To': to_number,
                'Body': 'Verification test - Please ignore this message'
            }
            
            response = requests.post(url, headers=headers, data=data, timeout=self.timeout)
            response_data = response.json()
            
            # Check response status
            if response.status_code in [200, 201]:
                # Message was accepted - WhatsApp is available
                status = response_data.get('status', 'unknown')
                if status in ['queued', 'sent', 'delivered', 'accepted']:
                    return {
                        'success': True,
                        'whatsapp_available': True,
                        'number': phone_number,
                        'method': 'twilio_message_validation',
                        'status': status,
                        'message_sid': response_data.get('sid'),
                        'confidence_level': 95
                    }
            
            # Check for specific error codes
            error_code = response_data.get('code')
            error_message = response_data.get('message', '')
            
            # Error 63007: Not a WhatsApp number
            if error_code == 63007 or 'not a valid WhatsApp' in error_message:
                return {
                    'success': True,
                    'whatsapp_available': False,
                    'number': phone_number,
                    'method': 'twilio_message_validation',
                    'status': 'not_whatsapp_enabled',
                    'message': 'Number does not have WhatsApp',
                    'confidence_level': 95
                }
            
            # Error 63015: Trial account sandbox restriction
            if error_code == 63015:
                return {
                    'success': True,
                    'whatsapp_available': None,
                    'number': phone_number,
                    'method': 'twilio_trial_limitation',
                    'status': 'unknown',
                    'message': 'Cannot verify - Twilio Trial account requires sandbox approval',
                    'confidence_level': 0
                }
            
            # Other errors - unknown status
            return {
                'success': True,
                'whatsapp_available': None,
                'number': phone_number,
                'method': 'twilio_api_error',
                'status': 'unknown',
                'message': f'Unable to verify WhatsApp status: {error_message}',
                'error_code': error_code,
                'confidence_level': 0
            }
        
        except Exception as e:
            return self._create_error_response(f"Validation request failed: {str(e)}")
    
    def _check_with_message_send(self, phone_number):
        """
        Actual message send method using REST API (CAUTION: This will send a real message and incur costs)
        Only use this in production with proper controls
        """
        try:
            to_number = f"whatsapp:{phone_number}"
            
            # Prepare request to Twilio Messages API
            url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"
            
            headers = {
                'Authorization': f'Basic {self.auth_header}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {
                'From': self.whatsapp_number,
                'To': to_number,
                'Body': 'Validation test'
            }
            
            response = requests.post(url, headers=headers, data=data, timeout=self.timeout)
            
            if response.status_code in [200, 201]:
                message_data = response.json()
                status = message_data.get('status', 'unknown')
                
                if status in ['queued', 'sent', 'delivered']:
                    return {
                        'success': True,
                        'whatsapp_available': True,
                        'number': phone_number,
                        'method': 'message_send',
                        'status': status,
                        'message_sid': message_data.get('sid'),
                        'confidence_level': 95  # High confidence
                    }
                else:
                    return {
                        'success': True,
                        'whatsapp_available': False,
                        'number': phone_number,
                        'method': 'message_send',
                        'status': status,
                        'message_sid': message_data.get('sid'),
                        'confidence_level': 90
                    }
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                error_message = error_data.get('message', f'HTTP {response.status_code}')
                
                # Parse Twilio errors
                if 'not a valid WhatsApp' in error_message or '63007' in error_message:
                    return {
                        'success': True,
                        'whatsapp_available': False,
                        'number': phone_number,
                        'method': 'message_send',
                        'status': 'not_whatsapp_enabled',
                        'confidence_level': 95
                    }
                
                return self._create_error_response(f"Message send failed: {error_message}")
        
        except Exception as e:
            error_str = str(e)
            
            # Parse Twilio errors
            if 'not a valid WhatsApp' in error_str or '63007' in error_str:
                return {
                    'success': True,
                    'whatsapp_available': False,
                    'number': phone_number,
                    'method': 'message_send',
                    'status': 'not_whatsapp_enabled',
                    'confidence_level': 95
                }
            
            return self._create_error_response(f"Message send failed: {error_str}")
    
    def _infer_whatsapp_availability(self, phone_number, phone_validation_result):
        """
        Intelligently infers WhatsApp availability when direct API check fails
        Conservative approach: Only returns definitive results for obvious cases (landlines)
        """
        if not phone_validation_result:
            # No validation data - return unknown
            return {
                'success': True,
                'whatsapp_available': None,
                'number': phone_number,
                'method': 'no_validation_data',
                'status': 'unknown',
                'message': 'Cannot verify WhatsApp - API check failed and no validation data available',
                'confidence_level': 0
            }
        
        line_type = phone_validation_result.get('line_type', 'Unknown').lower()
        country = phone_validation_result.get('country', 'Unknown')
        
        # Landlines cannot have WhatsApp - this is definitive
        if 'landline' in line_type or 'fixed' in line_type:
            return {
                'success': True,
                'whatsapp_available': False,
                'number': phone_number,
                'method': 'inference_landline',
                'status': 'not_available',
                'message': 'Landline numbers cannot have WhatsApp',
                'confidence_level': 98
            }
        
        # For mobile and other types - return unknown since we can't verify
        # This is more honest than guessing
        return {
            'success': True,
            'whatsapp_available': None,
            'number': phone_number,
            'method': 'api_unavailable',
            'status': 'unknown',
            'message': 'Cannot verify WhatsApp availability - Twilio Trial account cannot check WhatsApp without sandbox approval. Upgrade to paid account for accurate WhatsApp detection.',
            'confidence_level': 0,
            'note': 'Mobile numbers may or may not have WhatsApp - verification requires Twilio paid account or sandbox-approved numbers'
        }
    
    def get_whatsapp_probability(self, phone_validation_result):
        """
        Estimates the probability of WhatsApp availability based on validation data
        Uses heuristics when direct detection is not possible
        
        Returns:
            int: Probability percentage (0-100)
        """
        line_type = phone_validation_result.get('line_type', 'Unknown').lower()
        country = phone_validation_result.get('country', 'Unknown')
        
        # Base probability by line type
        if 'mobile' in line_type:
            base_probability = 70  # 70% of mobile users have WhatsApp globally
        elif 'voip' in line_type:
            base_probability = 40
        elif 'landline' in line_type:
            base_probability = 0  # Landlines cannot have WhatsApp
        else:
            base_probability = 50  # Unknown type
        
        # Adjust by country (WhatsApp penetration varies by region)
        high_penetration_countries = ['IN', 'BR', 'MX', 'ID', 'PK', 'BD']
        if country in high_penetration_countries:
            base_probability = min(base_probability + 15, 95)
        
        return base_probability
    
    def _create_error_response(self, error_message):
        """Creates a standardized error response"""
        return {
            'success': False,
            'whatsapp_available': None,
            'number': '',
            'method': 'none',
            'status': 'error',
            'error': error_message,
            'confidence_level': 0
        }
