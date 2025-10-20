#!/bin/bash
cd /home/runner/workspace
pkill -9 -f streamlit
sleep 3
streamlit run streamlit_app_enhanced.py --server.port 8501 --server.address 0.0.0.0 --server.headless true --browser.gatherUsageStats false &
sleep 5
curl -s http://localhost:8501/_stcore/health

