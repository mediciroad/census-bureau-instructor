#!/usr/bin/env python3
"""
Streamlit app for natural language Census data queries.
"""

import streamlit as st
import sys
import os

# Add the census-instructor-llm/src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'census-instructor-llm', 'src'))

from pipeline.generalized_processor import GeneralizedCensusProcessor
import requests
import pandas as pd
import json

# Page configuration
st.set_page_config(
    page_title="Census Data Query Assistant",
    page_icon="📊",
    layout="wide"
)

# Initialize the processor
@st.cache_resource
def get_processor():
    """Get cached processor instance."""
    return GeneralizedCensusProcessor()

def display_results(data, url):
    """Display Census API results in a nice format."""
    if not data or len(data) < 2:
        st.error("No data returned from Census API")
        return
    
    # Convert to DataFrame
    headers = data[0]
    df = pd.DataFrame(data[1:], columns=headers)
    
    # Display summary
    st.success(f"✅ Found {len(df)} records")
    
    # Display the URL
    with st.expander("🔗 Generated Census API URL"):
        st.code(url, language="bash")
    
    # Display data
    st.subheader("📊 Census Data Results")
    st.dataframe(df, use_container_width=True)
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name="census_data.csv",
        mime="text/csv"
    )

def main():
    """Main Streamlit app."""
    st.title("📊 Census Data Query Assistant")
    st.markdown("Ask for Census data in natural language and get instant results!")
    
    # Sidebar
    st.sidebar.header("ℹ️ About")
    st.sidebar.markdown("""
    This app converts natural language queries into Census API calls.
    
    **Supported Geography Types:**
    - States
    - Counties  
    - Congressional Districts
    - State Legislative Districts
    - Census Tracts
    - Metropolitan Areas
    
    **Supported Data Types:**
    - Population
    - Unemployment
    - Income
    - Housing
    - Education
    - Race/Ethnicity
    """)
    
    # Main content
    st.markdown("### 💬 Enter your query")
    
    # Initialize session state
    if 'query' not in st.session_state:
        st.session_state.query = ''
    
    # Query input (with session state support)
    query = st.text_area(
        "Describe what Census data you want:",
        value=st.session_state.get('query', ''),
        placeholder="e.g., 'Give me unemployment data for state legislative districts in California' or 'Show me population by race for counties in Texas'",
        height=100,
        key="query_input"
    )
    
    # Update session state when query changes
    if query != st.session_state.get('query', ''):
        st.session_state.query = query
    
    # Example queries
    with st.expander("💡 Example Queries"):
        examples = [
            "Give me unemployment data for state legislative districts in California",
            "Show me population by race for congressional districts in Texas", 
            "What's the median income for counties in New York",
            "Give me housing data for census tracts in Washington DC",
            "Show me education data for metropolitan areas in Florida"
        ]
        
        for i, example in enumerate(examples, 1):
            if st.button(f"Example {i}: {example[:50]}{'...' if len(example) > 50 else ''}", key=f"example_{i}"):
                st.session_state.query = example
                st.rerun()
    
    # Process button
    if st.button("🚀 Generate Census API Call", type="primary"):
        if not query.strip():
            st.error("Please enter a query")
            return
        
        # Show processing
        with st.spinner("Processing your query..."):
            try:
                processor = get_processor()
                
                # Process the query
                api_query, url = processor.process_query(query)
                
                # Test the API call
                result = processor.test_api_call(url)
                
                if result["success"]:
                    st.success("✅ Query processed successfully!")
                    
                    # Display the generated query details
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📋 Query Details")
                        st.json({
                            "vintage": api_query.vintage,
                            "dataset": api_query.dataset,
                            "variables": api_query.get_variables,
                            "geography": {
                                "type": list(api_query.geography.for_clause.keys())[0],
                                "state_fips": api_query.geography.in_clause.get("state")
                            }
                        })
                    
                    with col2:
                        st.subheader("🔗 API URL")
                        st.code(url, language="bash")
                        
                        # Show geography fallback info if available
                        if hasattr(api_query, 'geography_fallback'):
                            st.subheader("🔄 Geography Fallback")
                            st.info(f"Requested: {api_query.geography_fallback.get('requested', 'Unknown')}")
                            st.success(f"Used: {api_query.geography_fallback.get('used', 'Unknown')}")
                            if api_query.geography_fallback.get('attempts'):
                                st.write("**Attempted geographies:**")
                                for attempt in api_query.geography_fallback['attempts']:
                                    st.write(f"• {attempt}")
                    
                    # Fetch and display results
                    try:
                        response = requests.get(url)
                        if response.status_code == 200:
                            data = response.json()
                            display_results(data, url)
                        else:
                            st.error(f"API call failed: {response.status_code}")
                            st.text(response.text[:500])
                    except Exception as e:
                        st.error(f"Error fetching data: {e}")
                
                else:
                    st.error(f"❌ API call failed: {result['error']}")
                    st.text(f"URL: {result['url']}")
                    if 'response' in result:
                        st.text(f"Response: {result['response']}")
                        
            except Exception as e:
                st.error(f"❌ Error processing query: {e}")
                st.exception(e)

if __name__ == "__main__":
    main() 