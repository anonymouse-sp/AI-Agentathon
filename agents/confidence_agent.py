"""
Confidence Scoring Agent - Calculates confidence scores for validation results
Uses multiple factors to determine reliability of the response
"""
from config import Config


class ConfidenceScoringAgent:
    """Agent responsible for calculating confidence scores based on multiple factors"""
    
    def __init__(self):
        self.weights = Config.CONFIDENCE_WEIGHTS
    
    def calculate_confidence_score(self, validation_result, whatsapp_result, retry_count, decision_log=None):
        """
        Calculates overall confidence score for the validation result
        
        Scoring Factors:
        1. Validation Success (40 points max)
           - Phone validation successful and format valid
           - Country and carrier information available
        
        2. WhatsApp Confirmation (40 points max)
           - WhatsApp availability successfully determined
           - Higher score if WhatsApp confirmed available
        
        3. Retry Penalty (15 points deduction max)
           - 5 points deducted per retry
           - More retries = lower confidence
        
        4. API Response Quality (20 points max)
           - Completeness of API response
           - Quality of validation data
        
        Args:
            validation_result (dict): Phone validation result
            whatsapp_result (dict or None): WhatsApp detection result
            retry_count (int): Number of retries performed
            decision_log (list): Optional decision log from DecisionAgent
        
        Returns:
            dict: Confidence score details
        """
        score_breakdown = {}
        total_score = 0
        
        # Factor 1: Validation Success (40 points)
        validation_score = self._calculate_validation_score(validation_result)
        score_breakdown['validation_score'] = validation_score
        total_score += validation_score
        
        # Factor 2: WhatsApp Confirmation (40 points)
        whatsapp_score = self._calculate_whatsapp_score(whatsapp_result)
        score_breakdown['whatsapp_score'] = whatsapp_score
        total_score += whatsapp_score
        
        # Factor 3: Retry Penalty (deduct up to 15 points)
        retry_penalty = self._calculate_retry_penalty(retry_count)
        score_breakdown['retry_penalty'] = retry_penalty
        total_score -= retry_penalty
        
        # Factor 4: API Response Quality (20 points)
        quality_score = self._calculate_quality_score(validation_result, whatsapp_result)
        score_breakdown['quality_score'] = quality_score
        total_score += quality_score
        
        # Ensure score is within 0-100 range
        total_score = max(0, min(100, total_score))
        
        # Determine confidence level
        confidence_level = self._get_confidence_level(total_score)
        
        return {
            'confidence_score': round(total_score, 2),
            'confidence_level': confidence_level,
            'score_breakdown': score_breakdown,
            'factors': {
                'validation_success': validation_result.get('success', False),
                'format_valid': validation_result.get('format_valid', False),
                'whatsapp_checked': whatsapp_result is not None,
                'whatsapp_available': whatsapp_result.get('whatsapp_available') if whatsapp_result else None,
                'retry_count': retry_count,
                'api_response_complete': self._is_response_complete(validation_result)
            }
        }
    
    def _calculate_validation_score(self, validation_result):
        """
        Calculates score based on validation success (max 40 points)
        """
        score = 0
        
        # Base score for successful validation
        if validation_result.get('success', False):
            score += 15
        
        # Score for valid format
        if validation_result.get('format_valid', False):
            score += 15
        
        # Score for country information
        if validation_result.get('country', 'Unknown') != 'Unknown':
            score += 5
        
        # Score for carrier information
        if validation_result.get('carrier', 'Unknown') != 'Unknown':
            score += 5
        
        return min(score, 40)
    
    def _calculate_whatsapp_score(self, whatsapp_result):
        """
        Calculates score based on WhatsApp detection (max 40 points)
        """
        if whatsapp_result is None:
            # WhatsApp check was skipped (e.g., for landline)
            # Give partial score since decision was made intelligently
            return 20
        
        score = 0
        
        # Base score for successful check
        if whatsapp_result.get('success', False):
            score += 15
        
        # Score based on WhatsApp availability
        whatsapp_available = whatsapp_result.get('whatsapp_available')
        if whatsapp_available is True:
            score += 20  # WhatsApp confirmed
        elif whatsapp_available is False:
            score += 15  # WhatsApp confirmed NOT available (still valuable info)
        else:
            score += 5  # WhatsApp status unknown
        
        # Bonus for high confidence detection method
        confidence_level = whatsapp_result.get('confidence_level', 0)
        if confidence_level >= 90:
            score += 5
        
        return min(score, 40)
    
    def _calculate_retry_penalty(self, retry_count):
        """
        Calculates penalty based on number of retries (max 15 points deduction)
        Each retry indicates potential API instability or issues
        """
        penalty_per_retry = self.weights.get('retry_penalty', 5)
        total_penalty = retry_count * penalty_per_retry
        return min(total_penalty, 15)
    
    def _calculate_quality_score(self, validation_result, whatsapp_result):
        """
        Calculates score based on completeness and quality of API responses (max 20 points)
        """
        score = 0
        
        # Check validation response completeness
        validation_fields = ['country', 'carrier', 'line_type', 'local_format']
        complete_fields = sum(1 for field in validation_fields 
                             if validation_result.get(field, 'Unknown') not in ['Unknown', ''])
        
        # 2.5 points per complete field (max 10 points)
        score += (complete_fields / len(validation_fields)) * 10
        
        # Check WhatsApp response quality
        if whatsapp_result:
            if whatsapp_result.get('method') == 'message_send':
                score += 10  # Highest quality method
            elif whatsapp_result.get('method') == 'lookup_api':
                score += 7  # Medium quality method
            elif whatsapp_result.get('method') == 'validation_inference':
                score += 3  # Inference-based (lower confidence)
        
        return min(score, 20)
    
    def _is_response_complete(self, validation_result):
        """
        Checks if the validation response is complete
        """
        required_fields = ['success', 'format_valid', 'country', 'carrier']
        return all(validation_result.get(field) is not None for field in required_fields)
    
    def _get_confidence_level(self, score):
        """
        Converts numerical score to confidence level description
        """
        if score >= 90:
            return "Very High"
        elif score >= 75:
            return "High"
        elif score >= 60:
            return "Medium"
        elif score >= 40:
            return "Low"
        else:
            return "Very Low"
    
    def get_recommendation(self, confidence_score, validation_result, whatsapp_result):
        """
        Provides recommendations based on confidence score and results
        
        Returns:
            dict: Recommendation with actions and explanations
        """
        recommendations = []
        
        # Low confidence recommendations
        if confidence_score < 60:
            recommendations.append({
                'priority': 'high',
                'action': 'manual_verification',
                'reason': 'Low confidence score - recommend manual verification'
            })
        
        # Validation failed
        if not validation_result.get('success', False):
            recommendations.append({
                'priority': 'high',
                'action': 'check_number_format',
                'reason': 'Phone validation failed - verify number format is correct'
            })
        
        # WhatsApp status unknown
        if whatsapp_result and whatsapp_result.get('whatsapp_available') is None:
            recommendations.append({
                'priority': 'medium',
                'action': 'enable_whatsapp_addon',
                'reason': 'WhatsApp status unknown - enable Twilio WhatsApp addon for accurate detection'
            })
        
        # High retry count
        if validation_result.get('retries', 0) > 2:
            recommendations.append({
                'priority': 'medium',
                'action': 'check_api_health',
                'reason': 'Multiple retries required - check API service health and rate limits'
            })
        
        # High confidence, all good
        if confidence_score >= 85 and not recommendations:
            recommendations.append({
                'priority': 'low',
                'action': 'none',
                'reason': 'High confidence - results are reliable'
            })
        
        return {
            'overall_confidence': confidence_score,
            'recommendation_count': len(recommendations),
            'recommendations': recommendations
        }
