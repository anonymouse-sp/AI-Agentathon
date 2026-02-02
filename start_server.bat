@echo off
echo ======================================================================
echo AIAG 02 - Agentic AI Phone ^& WhatsApp Validation API
echo ======================================================================
echo.
echo Starting Flask Server...
echo The API will be available at: http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo ======================================================================
echo.

set PYTHONIOENCODING=utf-8
python3.12 app.py

pause
