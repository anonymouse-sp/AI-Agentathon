"""
Decision Agent - Determines whether WhatsApp verification should be attempted
Makes intelligent decisions based on validation results to optimize API usage
"""


class DecisionAgent:
    """Agent responsible for making decisions about workflow continuation"""
    
    def __init__(self):
        self.decision_log = []
    
    def should_check_whatsapp(self, validation_result):
        """
        Decides whether WhatsApp availability should be checked based on validation results
        
        Decision Logic:
        - If validation failed completely, skip WhatsApp check (no point checking invalid numbers)
        - If number is valid and is mobile, proceed with WhatsApp check
        - If number is landline, skip WhatsApp check (landlines can't have WhatsApp)
        - If validation succeeded but line type unknown, proceed with check (benefit of doubt)
        
        Args:
            validation_result (dict): Result from ValidationAgent
        
        Returns:
            dict: Decision result with 'should_proceed', 'reason', and 'confidence'
        """
        # Extract key information
        success = validation_result.get('success', False)
        format_valid = validation_result.get('format_valid', False)
        line_type = validation_result.get('line_type', 'Unknown').lower()
        carrier = validation_result.get('carrier', 'Unknown')
        
        # Decision 1: Validation completely failed
        if not success:
            decision = {
                'should_proceed': False,
                'reason': 'Phone validation failed - number may be invalid',
                'confidence': 10,
                'decision_type': 'validation_failure'
            }
            self._log_decision(decision)
            return decision
        
        # Decision 2: Number format is invalid
        if not format_valid:
            decision = {
                'should_proceed': False,
                'reason': 'Invalid phone number format',
                'confidence': 5,
                'decision_type': 'invalid_format'
            }
            self._log_decision(decision)
            return decision
        
        # Decision 3: Landline detected (landlines cannot have WhatsApp)
        if 'landline' in line_type or 'fixed' in line_type:
            decision = {
                'should_proceed': False,
                'reason': 'Landline numbers cannot have WhatsApp',
                'confidence': 95,
                'decision_type': 'landline_skip'
            }
            self._log_decision(decision)
            return decision
        
        # Decision 4: Mobile number detected (highly likely to have WhatsApp)
        if 'mobile' in line_type or 'cell' in line_type:
            decision = {
                'should_proceed': True,
                'reason': 'Mobile number detected - checking WhatsApp availability',
                'confidence': 90,
                'decision_type': 'mobile_proceed'
            }
            self._log_decision(decision)
            return decision
        
        # Decision 5: VoIP number (can potentially have WhatsApp)
        if 'voip' in line_type:
            decision = {
                'should_proceed': True,
                'reason': 'VoIP number - WhatsApp may be available',
                'confidence': 60,
                'decision_type': 'voip_proceed'
            }
            self._log_decision(decision)
            return decision
        
        # Decision 6: Line type unknown but validation succeeded
        # Proceed with check to be thorough (benefit of doubt)
        decision = {
            'should_proceed': True,
            'reason': 'Line type unknown but number is valid - proceeding with WhatsApp check',
            'confidence': 70,
            'decision_type': 'unknown_proceed'
        }
        self._log_decision(decision)
        return decision
    
    def should_retry(self, attempt_number, max_retries, last_error):
        """
        Decides whether to retry a failed operation
        
        Args:
            attempt_number (int): Current attempt number
            max_retries (int): Maximum allowed retries
            last_error (str): Description of the last error
        
        Returns:
            dict: Retry decision with reason
        """
        if attempt_number >= max_retries:
            return {
                'should_retry': False,
                'reason': f'Maximum retry limit ({max_retries}) reached',
                'attempts_used': attempt_number
            }
        
        # Check if error is retryable
        retryable_errors = ['timeout', 'connection', 'network', '500', '502', '503', '504']
        error_lower = last_error.lower() if last_error else ''
        
        is_retryable = any(err in error_lower for err in retryable_errors)
        
        if not is_retryable:
            return {
                'should_retry': False,
                'reason': f'Error is not retryable: {last_error}',
                'attempts_used': attempt_number
            }
        
        return {
            'should_retry': True,
            'reason': f'Retryable error detected, attempt {attempt_number + 1}/{max_retries}',
            'attempts_used': attempt_number
        }
    
    def evaluate_final_result(self, validation_result, whatsapp_result, retries):
        """
        Evaluates the final result and determines overall success
        
        Args:
            validation_result (dict): Phone validation result
            whatsapp_result (dict or None): WhatsApp detection result
            retries (int): Number of retries performed
        
        Returns:
            dict: Final evaluation
        """
        validation_success = validation_result.get('success', False)
        whatsapp_checked = whatsapp_result is not None
        whatsapp_available = whatsapp_result.get('whatsapp_available', False) if whatsapp_checked else None
        
        if not validation_success:
            return {
                'overall_success': False,
                'status': 'validation_failed',
                'message': 'Phone number validation failed'
            }
        
        if not whatsapp_checked:
            return {
                'overall_success': True,
                'status': 'partial_success',
                'message': 'Phone validated but WhatsApp check skipped'
            }
        
        if whatsapp_available:
            return {
                'overall_success': True,
                'status': 'complete_success',
                'message': 'Phone validated and WhatsApp confirmed'
            }
        else:
            return {
                'overall_success': True,
                'status': 'complete_success',
                'message': 'Phone validated, WhatsApp not available'
            }
    
    def _log_decision(self, decision):
        """Logs decisions for debugging and analysis"""
        self.decision_log.append(decision)
    
    def get_decision_log(self):
        """Returns the log of all decisions made"""
        return self.decision_log
