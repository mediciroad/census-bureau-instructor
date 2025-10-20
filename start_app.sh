#!/bin/bash
# Census Data Query Assistant - Startup Script
# This script sets up the environment and starts the Streamlit application

echo "🚀 Starting Census Data Query Assistant..."

# Set data paths to point to census-instructor-llm directory
export FAISS_INDEX_DIR="census-instructor-llm/faiss-indexes"
export FAISS_META_DIR="census-instructor-llm/faiss_metadata"
export DATA_DIR="census-instructor-llm/data"
export FIPS_DIR="census-instructor-llm/fips"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating from template..."
    if [ -f "env.example" ]; then
        cp env.example .env
        echo "✅ Created .env file from env.example"
        echo "📝 Please edit .env file and add your API keys:"
        echo "   - GEMINI_API_KEY (required for LLM functionality)"
        echo "   - Other keys as needed"
    else
        echo "❌ No env.example file found. Please create .env manually."
    fi
fi

# Load environment variables
if [ -f ".env" ]; then
    echo "📋 Loading environment variables from .env..."
    export $(grep -v '^#' .env | xargs)
fi

# Check for required API key
if [ -z "$GEMINI_API_KEY" ] || [ "$GEMINI_API_KEY" = "your_gemini_api_key_here" ]; then
    echo "⚠️  Warning: GEMINI_API_KEY not set or using placeholder value"
    echo "   The application will have limited functionality without a valid API key"
    echo "   Get your free API key from: https://makersuite.google.com/app/apikey"
fi

# Install dependencies if needed
echo "📦 Checking dependencies..."
python -c "import streamlit" 2>/dev/null || {
    echo "Installing missing dependencies..."
    pip install -q streamlit pandas plotly requests pydantic python-dotenv google-generativeai faiss-cpu numpy geopandas
}

# Start the application
echo "🌐 Starting Streamlit application..."
echo "   URL: http://localhost:8501"
echo "   Press Ctrl+C to stop"

streamlit run streamlit_app_enhanced.py \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false
