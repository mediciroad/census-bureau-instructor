#!/bin/bash
# Quick restart script for Census Data Query Assistant

echo "🔄 Restarting Census Data Query Assistant..."

# Stop current server
echo "⏹️  Stopping current server..."
pkill -f streamlit
sleep 2

# Set data paths
export FAISS_INDEX_DIR="census-instructor-llm/faiss-indexes"
export FAISS_META_DIR="census-instructor-llm/faiss_metadata"
export DATA_DIR="census-instructor-llm/data"
export FIPS_DIR="census-instructor-llm/fips"

# Start the application
echo "🚀 Starting server..."
cd /home/runner/workspace
streamlit run streamlit_app_enhanced.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false &

sleep 5
echo ""
echo "✅ Server restarted!"
echo "🌐 Access at: http://localhost:8501"

