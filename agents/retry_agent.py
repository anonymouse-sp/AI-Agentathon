"""
Retry and Recovery Agent - Handles API failures with intelligent retry mechanisms
Implements exponential backoff and prevents infinite retry loops
"""
import time
from config import Config


class RetryAndRecoveryAgent:
    """Agent responsible for handling failures and orchestrating retries"""
    
    def __init__(self):
        self.max_retries = Config.MAX_RETRIES
        self.base_delay = Config.RETRY_DELAY
        self.retry_history = []
    
    def execute_with_retry(self, operation_func, operation_name, *args, **kwargs):
        """
        Executes an operation with automatic retry on failure
        
        Uses exponential backoff strategy:
        - 1st retry: wait base_delay seconds
        - 2nd retry: wait base_delay * 2 seconds
        - 3rd retry: wait base_delay * 4 seconds
        
        Args:
            operation_func: The function to execute
            operation_name (str): Name of the operation for logging
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function
        
        Returns:
            dict: Result with 'result', 'retries', and 'retry_log'
        """
        attempts = 0
        last_error = None
        retry_log = []
        
        while attempts <= self.max_retries:
            try:
                # Record attempt
                attempt_info = {
                    'attempt': attempts + 1,
                    'operation': operation_name,
                    'timestamp': time.time()
                }
                
                # Execute the operation
                result = operation_func(*args, **kwargs)
                
                # Check if operation was successful
                if result.get('success', False):
                    attempt_info['status'] = 'success'
                    retry_log.append(attempt_info)
                    
                    return {
                        'result': result,
                        'retries': attempts,
                        'retry_log': retry_log,
                        'final_status': 'success'
                    }
                else:
                    # Operation failed, but might be retryable
                    last_error = result.get('error', 'Unknown error')
                    attempt_info['status'] = 'failed'
                    attempt_info['error'] = last_error
                    retry_log.append(attempt_info)
                    
                    # Check if we should retry
                    if attempts < self.max_retries:
                        if self._is_retryable_error(last_error):
                            # Calculate backoff delay
                            delay = self._calculate_backoff_delay(attempts)
                            
                            attempt_info['will_retry'] = True
                            attempt_info['retry_delay'] = delay
                            
                            print(f"[RetryAgent] {operation_name} failed (attempt {attempts + 1}), retrying in {delay}s...")
                            time.sleep(delay)
                            attempts += 1
                        else:
                            # Error is not retryable
                            attempt_info['will_retry'] = False
                            attempt_info['reason'] = 'Error not retryable'
                            
                            return {
                                'result': result,
                                'retries': attempts,
                                'retry_log': retry_log,
                                'final_status': 'failed_not_retryable'
                            }
                    else:
                        # Max retries reached
                        attempt_info['will_retry'] = False
                        attempt_info['reason'] = 'Max retries reached'
                        
                        return {
                            'result': result,
                            'retries': attempts,
                            'retry_log': retry_log,
                            'final_status': 'failed_max_retries'
                        }
            
            except Exception as e:
                # Unexpected exception occurred
                last_error = str(e)
                attempt_info = {
                    'attempt': attempts + 1,
                    'operation': operation_name,
                    'status': 'exception',
                    'error': last_error,
                    'timestamp': time.time()
                }
                retry_log.append(attempt_info)
                
                if attempts < self.max_retries:
                    delay = self._calculate_backoff_delay(attempts)
                    attempt_info['will_retry'] = True
                    attempt_info['retry_delay'] = delay
                    
                    print(f"[RetryAgent] Exception in {operation_name} (attempt {attempts + 1}), retrying in {delay}s...")
                    time.sleep(delay)
                    attempts += 1
                else:
                    attempt_info['will_retry'] = False
                    attempt_info['reason'] = 'Max retries reached'
                    
                    return {
                        'result': {
                            'success': False,
                            'error': f"Operation failed after {attempts + 1} attempts: {last_error}"
                        },
                        'retries': attempts,
                        'retry_log': retry_log,
                        'final_status': 'failed_exception'
                    }
        
        # Should not reach here, but just in case
        return {
            'result': {
                'success': False,
                'error': f"Operation failed after {attempts} attempts: {last_error}"
            },
            'retries': attempts,
            'retry_log': retry_log,
            'final_status': 'failed_unknown'
        }
    
    def _is_retryable_error(self, error_message):
        """
        Determines if an error is worth retrying
        
        Retryable errors:
        - Network timeouts
        - Connection errors
        - Server errors (5xx)
        - Rate limiting (429)
        
        Non-retryable errors:
        - Invalid API key
        - Invalid phone number format
        - Client errors (4xx except 429)
        """
        if not error_message:
            return False
        
        error_lower = error_message.lower()
        
        # Retryable error patterns
        retryable_patterns = [
            'timeout',
            'connection',
            'network',
            'temporary',
            '500',
            '502',
            '503',
            '504',
            '429',  # Rate limiting
            'rate limit',
            'unavailable'
        ]
        
        # Non-retryable error patterns
        non_retryable_patterns = [
            'invalid api key',
            'authentication failed',
            'unauthorized',
            'forbidden',
            'invalid format',
            'bad request',
            '401',
            '403',
            '404'
        ]
        
        # Check non-retryable first (higher priority)
        for pattern in non_retryable_patterns:
            if pattern in error_lower:
                return False
        
        # Check retryable patterns
        for pattern in retryable_patterns:
            if pattern in error_lower:
                return True
        
        # Default: retry unknown errors (be conservative)
        return True
    
    def _calculate_backoff_delay(self, attempt_number):
        """
        Calculates delay for exponential backoff
        
        Formula: base_delay * (2 ^ attempt_number)
        With a maximum cap to prevent extremely long waits
        """
        max_delay = 30  # Maximum 30 seconds
        delay = self.base_delay * (2 ** attempt_number)
        return min(delay, max_delay)
    
    def get_retry_statistics(self, retry_log):
        """
        Analyzes retry log and returns statistics
        
        Returns:
            dict: Statistics about the retry attempts
        """
        if not retry_log:
            return {
                'total_attempts': 0,
                'successful_attempts': 0,
                'failed_attempts': 0,
                'total_retry_time': 0
            }
        
        total_attempts = len(retry_log)
        successful_attempts = sum(1 for log in retry_log if log.get('status') == 'success')
        failed_attempts = total_attempts - successful_attempts
        total_retry_time = sum(log.get('retry_delay', 0) for log in retry_log)
        
        return {
            'total_attempts': total_attempts,
            'successful_attempts': successful_attempts,
            'failed_attempts': failed_attempts,
            'total_retry_time': total_retry_time,
            'retry_efficiency': (successful_attempts / total_attempts * 100) if total_attempts > 0 else 0
        }
    
    def create_fallback_response(self, operation_name, error_message):
        """
        Creates a fallback response when all retries fail
        Provides graceful degradation
        """
        return {
            'success': False,
            'operation': operation_name,
            'error': error_message,
            'status': 'failed_with_retries',
            'message': f"Operation {operation_name} failed after multiple retry attempts",
            'fallback': True
        }
