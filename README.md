# AIAG 02 – Agentic AI Powered Real-Time Phone Number & WhatsApp Validation API

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Project Overview

A production-ready REST API built with Flask that validates phone numbers and checks WhatsApp availability using an **Agentic AI Architecture**. The system uses autonomous agents that work together to provide reliable, real-time validation with intelligent retry mechanisms and confidence scoring.

### 🏗️ Architecture

This project implements a **Multi-Agent System** where each agent has a specific responsibility:

```
┌─────────────────────────────────────────────────────────────┐
│                    API Orchestrator                         │
│                      (Flask App)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┬────────────────────┐
        │              │               │                    │
        ▼              ▼               ▼                    ▼
┌──────────────┐ ┌──────────┐ ┌────────────┐ ┌──────────────────┐
│ Validation   │ │ Decision │ │ WhatsApp   │ │ Retry & Recovery │
│   Agent      │ │  Agent   │ │ Detection  │ │     Agent        │
└──────────────┘ └──────────┘ └────────────┘ └──────────────────┘
        │              │               │                    │
        └──────────────┴───────────────┴────────────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │ Confidence Scoring     │
                    │       Agent            │
                    └────────────────────────┘
```

### 🤖 Agent Responsibilities

1. **ValidationAgent**: Validates phone numbers using external APIs (NumVerify/Abstract/Twilio)
2. **DecisionAgent**: Intelligently decides whether WhatsApp verification should be attempted
3. **WhatsAppDetectionAgent**: Detects WhatsApp availability using Twilio WhatsApp API
4. **RetryAndRecoveryAgent**: Handles API failures with exponential backoff retry logic
5. **ConfidenceScoringAgent**: Calculates confidence scores based on multiple factors

## 🚀 Features

✅ **Real-time phone validation** using external APIs  
✅ **WhatsApp availability detection** via Twilio  
✅ **Intelligent decision-making** to optimize API calls  
✅ **Automatic retry mechanism** with exponential backoff  
✅ **Confidence scoring** (0-100) based on response reliability  
✅ **Multiple API provider support** (NumVerify, Abstract, Twilio)  
✅ **Production-ready error handling**  
✅ **RESTful JSON API** with comprehensive responses  

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- API keys for:
  - **NumVerify** (free tier available) OR **Abstract API** OR **Twilio Lookup**
  - **Twilio Account** (for WhatsApp detection)

## 🛠️ Installation

### 1. Clone or Download the Project

```bash
cd "c:\Users\surya\Downloads\Hackathon"
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```bash
copy .env.example .env
```

Edit `.env` file with your API keys:

```env
# Choose your phone validation provider
PHONE_VALIDATION_PROVIDER=numverify

# NumVerify API (Get from https://numverify.com/)
NUMVERIFY_API_KEY=your_api_key_here

# Twilio API (Get from https://www.twilio.com/console)
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

## 🔑 Getting API Keys

### NumVerify (Recommended for Free Tier)

1. Visit [https://numverify.com/](https://numverify.com/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Free tier: 100 requests/month

### Abstract API (Alternative)

1. Visit [https://www.abstractapi.com/phone-validation-api](https://www.abstractapi.com/phone-validation-api)
2. Sign up for free
3. Get your API key
4. Free tier: 250 requests/month

### Twilio (Required for WhatsApp)

1. Visit [https://www.twilio.com/console](https://www.twilio.com/console)
2. Sign up and verify your account
3. Get your Account SID and Auth Token
4. Enable WhatsApp on your Twilio number
5. Note: Twilio requires phone verification and may need payment method

## ▶️ Running the API

### Development Mode

```bash
python app.py
```

The API will start on `http://localhost:5000`

### Production Mode (Using Gunicorn)

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📡 API Endpoints

### 1. Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": 1706889600.0,
  "provider": "numverify",
  "message": "All systems operational"
}
```

### 2. Validate Phone Number

```http
POST /validate
Content-Type: application/json

{
  "number": "+919876543210"
}
```

**Response:**
```json
{
  "number": "+919876543210",
  "format_valid": true,
  "country": "IN",
  "country_name": "India",
  "carrier": "Airtel",
  "line_type": "mobile",
  "whatsapp_available": true,
  "whatsapp_status": "inferred",
  "retries": 0,
  "confidence_score": 87.5,
  "confidence_level": "High",
  "source": "real-time",
  "processing_time_ms": 1234.56,
  "agents_used": {
    "validation": "numverify",
    "whatsapp": "validation_inference",
    "retries": false,
    "confidence_scoring": true
  },
  "decision_log": {
    "whatsapp_check_approved": true,
    "reason": "Mobile number detected - checking WhatsApp availability",
    "decision_confidence": 90
  }
}
```

### 3. Get Configuration

```http
GET /config
```

**Response:**
```json
{
  "provider": "numverify",
  "max_retries": 3,
  "retry_delay": 2.0,
  "timeout": 10,
  "configuration_valid": true,
  "confidence_weights": {
    "validation_success": 40,
    "whatsapp_confirmed": 40,
    "retry_penalty": 5,
    "api_response_quality": 20
  }
}
```

## 🧪 Testing with Postman

### Step 1: Import Collection

Create a new Postman collection with these requests:

**Request 1: Health Check**
- Method: `GET`
- URL: `http://localhost:5000/health`

**Request 2: Validate Indian Mobile Number**
- Method: `POST`
- URL: `http://localhost:5000/validate`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "number": "+919876543210"
}
```

**Request 3: Validate US Number**
- Method: `POST`
- URL: `http://localhost:5000/validate`
- Body:
```json
{
  "number": "+14155552671"
}
```

**Request 4: Test Invalid Number**
- Method: `POST`
- URL: `http://localhost:5000/validate`
- Body:
```json
{
  "number": "+1234567890"
}
```

**Request 5: Detailed Response**
- Method: `POST`
- URL: `http://localhost:5000/validate`
- Body:
```json
{
  "number": "+919876543210",
  "detailed": true
}
```

### Step 2: Test Scenarios

1. **Valid Mobile Number**: Should return validation success + WhatsApp check
2. **Landline Number**: Should skip WhatsApp check
3. **Invalid Number**: Should return low confidence score
4. **Number without +**: Should return 400 error

## 📊 Confidence Scoring Logic

The system calculates confidence scores (0-100) based on:

| Factor | Weight | Description |
|--------|--------|-------------|
| Validation Success | 40 points | Phone validation successful with complete data |
| WhatsApp Confirmation | 40 points | WhatsApp availability determined reliably |
| Retry Penalty | -5 per retry | Deduction for each API retry (max -15) |
| API Response Quality | 20 points | Completeness of API response data |

**Confidence Levels:**
- 90-100: Very High
- 75-89: High
- 60-74: Medium
- 40-59: Low
- 0-39: Very Low

## 🔧 Configuration Options

Edit `.env` to customize:

```env
# API Provider Selection
PHONE_VALIDATION_PROVIDER=numverify  # Options: numverify, abstract, twilio

# Retry Configuration
MAX_RETRIES=3
RETRY_DELAY=2.0
REQUEST_TIMEOUT=10

# Flask Configuration
DEBUG=True
PORT=5000
HOST=0.0.0.0
```

## 📁 Project Structure

```
Hackathon/
│
├── app.py                      # Main Flask application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not in git)
├── .env.example               # Example environment file
├── README.md                   # This file
│
└── agents/
    ├── validation_agent.py     # Phone validation logic
    ├── decision_agent.py       # Decision-making logic
    ├── whatsapp_agent.py      # WhatsApp detection logic
    ├── retry_agent.py         # Retry and recovery logic
    └── confidence_agent.py    # Confidence scoring logic
```

## 🐛 Troubleshooting

### Issue: "Configuration issues detected"

**Solution:** Make sure you've added your API keys to the `.env` file.

### Issue: "Request timeout"

**Solution:** Check your internet connection and increase `REQUEST_TIMEOUT` in `.env`.

### Issue: "Invalid API key"

**Solution:** Verify your API keys are correct and active.

### Issue: Port 5000 already in use

**Solution:** Change the port in `.env`:
```env
PORT=8000
```

## 🎓 Understanding the Agentic Architecture

### Why Multi-Agent System?

1. **Separation of Concerns**: Each agent has a single responsibility
2. **Reusability**: Agents can be used independently
3. **Scalability**: Easy to add new agents or modify existing ones
4. **Maintainability**: Changes to one agent don't affect others
5. **Testability**: Each agent can be tested in isolation

### Agent Interaction Flow

```
1. User Request → Flask API
2. Flask → ValidationAgent (with RetryAgent wrapper)
3. ValidationAgent → External Phone API
4. DecisionAgent → Evaluates if WhatsApp check needed
5. If approved → WhatsAppDetectionAgent (with RetryAgent)
6. ConfidenceScoringAgent → Calculates reliability score
7. Flask → Returns JSON response to user
```

## 🚀 Production Deployment Tips

1. **Use Gunicorn**: Better than Flask's development server
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Enable CORS** (if needed for frontend):
   ```python
   from flask_cors import CORS
   CORS(app)
   ```

3. **Use Environment Variables**: Never commit `.env` to git

4. **Add Rate Limiting**: Prevent API abuse

5. **Setup Logging**: Monitor agent decisions and errors

6. **Use Redis**: Cache validation results

## 📝 License

MIT License - feel free to use this project for your hackathon!

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork the repository
- Add new agents
- Improve existing logic
- Add more API providers
- Enhance error handling

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the agent code comments
3. Test with `/health` endpoint first
4. Verify API keys are valid

## 🎉 Hackathon Ready!

This project is designed to be:
- ✅ Easy to understand
- ✅ Well-documented
- ✅ Production-style code
- ✅ Extensible architecture
- ✅ Demo-ready with Postman

**Good luck with your hackathon!** 🚀

---

**Built with ❤️ using Flask and Agentic AI Architecture**
