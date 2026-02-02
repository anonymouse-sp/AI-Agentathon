"""
AIAG 02 – Agentic AI Powered Real-Time Phone Number & WhatsApp Validation API
A production-style REST API using Flask with autonomous agent architecture
"""
from flask import Flask, request, jsonify, render_template
from config import Config
from agents.validation_agent import ValidationAgent
from agents.decision_agent import DecisionAgent
from agents.whatsapp_agent import WhatsAppDetectionAgent
from agents.retry_agent import RetryAndRecoveryAgent
from agents.confidence_agent import ConfidenceScoringAgent
import time

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize agents
validation_agent = ValidationAgent()
decision_agent = DecisionAgent()
whatsapp_agent = WhatsAppDetectionAgent()
retry_agent = RetryAndRecoveryAgent()
confidence_agent = ConfidenceScoringAgent()


@app.route('/')
def index():
    """Serve the web UI"""
    return render_template('index.html')


@app.route('/api')
def api_info():
    """API information endpoint"""
    return jsonify({
        'service': 'AIAG 02 - Agentic AI Phone & WhatsApp Validation API',
        'version': '1.0.0',
        'description': 'Real-time phone number validation with WhatsApp availability detection',
        'architecture': 'Multi-Agent System',
        'endpoints': {
            '/validate': {
                'method': 'POST',
                'description': 'Validate phone number and check WhatsApp availability',
                'body': {
                    'number': '+919876543210'
                }
            },
            '/health': {
                'method': 'GET',
                'description': 'Check API health status'
            }
        },
        'agents': {
            'ValidationAgent': 'Validates phone numbers using external APIs',
            'DecisionAgent': 'Makes intelligent routing decisions',
            'WhatsAppDetectionAgent': 'Detects WhatsApp availability',
            'RetryAndRecoveryAgent': 'Handles failures with retry logic',
            'ConfidenceScoringAgent': 'Calculates result reliability scores'
        }
    })


@app.route('/health')
def health():
    """Health check endpoint"""
    config_errors = Config.validate_config()
    
    if config_errors:
        return jsonify({
            'status': 'unhealthy',
            'errors': config_errors,
            'message': 'API configuration is incomplete. Please check environment variables.'
        }), 503
    
    return jsonify({
        'status': 'healthy',
        'timestamp': time.time(),
        'provider': Config.PHONE_VALIDATION_PROVIDER,
        'message': 'All systems operational'
    })


@app.route('/validate', methods=['POST'])
def validate_phone():
    """
    Main validation endpoint
    Orchestrates all agents to validate phone number and check WhatsApp availability
    """
    start_time = time.time()
    
    # Parse request
    data = request.get_json()
    
    if not data or 'number' not in data:
        return jsonify({
            'error': 'Missing required field: number',
            'example': {
                'number': '+919876543210'
            }
        }), 400
    
    phone_number = data['number']
    
    # Validate phone number format
    if not phone_number.startswith('+'):
        return jsonify({
            'error': 'Phone number must be in international format starting with +',
            'example': '+919876543210'
        }), 400
    
    try:
        # Step 1: Validation Agent with Retry
        print(f"[Orchestrator] Starting validation for {phone_number}")
        
        validation_with_retry = retry_agent.execute_with_retry(
            validation_agent.validate_phone_number,
            'phone_validation',
            phone_number
        )
        
        validation_result = validation_with_retry['result']
        validation_retries = validation_with_retry['retries']
        
        print(f"[Orchestrator] Validation completed with {validation_retries} retries")
        
        # Step 2: Decision Agent determines if WhatsApp check should proceed
        decision = decision_agent.should_check_whatsapp(validation_result)
        print(f"[Orchestrator] Decision: {decision['reason']}")
        
        whatsapp_result = None
        whatsapp_retries = 0
        
        # Step 3: WhatsApp Detection Agent (if decision approves)
        if decision['should_proceed']:
            print(f"[Orchestrator] Checking WhatsApp availability")
            
            # Pass validation result to WhatsApp agent for intelligent inference
            whatsapp_with_retry = retry_agent.execute_with_retry(
                lambda: whatsapp_agent.check_whatsapp_availability(phone_number, validation_result),
                'whatsapp_detection'
            )
            
            whatsapp_result = whatsapp_with_retry['result']
            whatsapp_retries = whatsapp_with_retry['retries']
            
            print(f"[Orchestrator] WhatsApp check completed with {whatsapp_retries} retries")
        else:
            print(f"[Orchestrator] WhatsApp check skipped: {decision['reason']}")
        
        # Step 4: Calculate total retries
        total_retries = validation_retries + whatsapp_retries
        
        # Step 5: Confidence Scoring Agent calculates reliability
        confidence_data = confidence_agent.calculate_confidence_score(
            validation_result,
            whatsapp_result,
            total_retries,
            decision_agent.get_decision_log()
        )
        
        print(f"[Orchestrator] Confidence score: {confidence_data['confidence_score']}")
        
        # Step 6: Build response
        end_time = time.time()
        processing_time = round((end_time - start_time) * 1000, 2)  # milliseconds
        
        response = {
            'number': validation_result.get('number', phone_number),
            'format_valid': validation_result.get('format_valid', False),
            'country': validation_result.get('country', 'Unknown'),
            'country_name': validation_result.get('country_name', 'Unknown'),
            'carrier': validation_result.get('carrier', 'Unknown'),
            'line_type': validation_result.get('line_type', 'Unknown'),
            'whatsapp_available': whatsapp_result.get('whatsapp_available') if whatsapp_result else None,
            'whatsapp_status': whatsapp_result.get('status') if whatsapp_result else 'not_checked',
            'retries': total_retries,
            'confidence_score': confidence_data['confidence_score'],
            'confidence_level': confidence_data['confidence_level'],
            'source': 'real-time',
            'processing_time_ms': processing_time,
            'agents_used': {
                'validation': validation_result.get('provider', 'unknown'),
                'whatsapp': whatsapp_result.get('method') if whatsapp_result else 'skipped',
                'retries': total_retries > 0,
                'confidence_scoring': True
            },
            'decision_log': {
                'whatsapp_check_approved': decision['should_proceed'],
                'reason': decision['reason'],
                'decision_confidence': decision['confidence']
            }
        }
        
        # Add detailed breakdown if requested
        if data.get('detailed', False):
            response['detailed_breakdown'] = {
                'validation_details': validation_result,
                'whatsapp_details': whatsapp_result,
                'confidence_breakdown': confidence_data['score_breakdown'],
                'retry_log': validation_with_retry.get('retry_log', []) + 
                            (whatsapp_with_retry.get('retry_log', []) if whatsapp_result else [])
            }
        
        # Determine HTTP status code based on results
        if not validation_result.get('success', False):
            status_code = 422  # Unprocessable Entity
        else:
            status_code = 200
        
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            'error': 'Internal server error',
            'message': str(e),
            'number': phone_number,
            'source': 'error-handler'
        }), 500


@app.route('/config', methods=['GET'])
def get_config():
    """Returns current API configuration (without sensitive data)"""
    config_errors = Config.validate_config()
    
    return jsonify({
        'provider': Config.PHONE_VALIDATION_PROVIDER,
        'max_retries': Config.MAX_RETRIES,
        'retry_delay': Config.RETRY_DELAY,
        'timeout': Config.REQUEST_TIMEOUT,
        'configuration_valid': len(config_errors) == 0,
        'configuration_errors': config_errors if config_errors else None,
        'confidence_weights': Config.CONFIDENCE_WEIGHTS
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'The requested endpoint does not exist',
        'available_endpoints': ['/', '/health', '/validate', '/config']
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors"""
    return jsonify({
        'error': 'Method not allowed',
        'message': 'The HTTP method is not allowed for this endpoint'
    }), 405


if __name__ == '__main__':
    print("=" * 70)
    print("AIAG 02 - Agentic AI Phone & WhatsApp Validation API")
    print("=" * 70)
    print(f"Provider: {Config.PHONE_VALIDATION_PROVIDER}")
    print(f"Max Retries: {Config.MAX_RETRIES}")
    print(f"Port: {Config.PORT}")
    print("=" * 70)
    
    # Check configuration
    config_errors = Config.validate_config()
    if config_errors:
        print("\nWARNING: Configuration issues detected:")
        for error in config_errors:
            print(f"   - {error}")
        print("\nPlease update your .env file with the required API keys.")
        print("The API will start but may not function correctly until configured.\n")
    else:
        print("\nConfiguration validated successfully")
        print("All agents ready to process requests\n")
    
    print("=" * 70)
    print(f"Starting server on http://{Config.HOST}:{Config.PORT}")
    print("=" * 70)
    
    # Start Flask server
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
