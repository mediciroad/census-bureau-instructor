#!/usr/bin/env python3
"""
Enhanced Streamlit app with variable discovery features.
"""

import streamlit as st
import pandas as pd
import numpy as np
import requests
import sys
import os
sys.path.append('census-instructor-llm/src')

from pipeline.generalized_processor import GeneralizedCensusProcessor
from utils.variable_explorer import VariableExplorer
from utils.geography_reference import GeographyReference

@st.cache_resource
def get_processor():
    """Get cached processor instance."""
    return GeneralizedCensusProcessor()

@st.cache_resource
def get_variable_explorer():
    """Get cached variable explorer instance."""
    return VariableExplorer()

def display_variable_discovery():
    """Display variable discovery interface."""
    st.header("🔍 Variable Discovery")
    
    explorer = get_variable_explorer()
    
    # Category selection
    st.subheader("📊 Browse by Category")
    categories = explorer.get_category_summary()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Show category summary
        st.write("**Available Categories:**")
        for category, count in categories.items():
            if count > 0:
                st.write(f"• {category}: {count:,} variables")
    
    with col2:
        # Category dropdown
        selected_category = st.selectbox(
            "Select a category to explore:",
            [cat for cat, count in categories.items() if count > 0]
        )
    
    if selected_category:
        st.subheader(f"📋 Variables in {selected_category}")
        variables = explorer.get_variables_by_category(selected_category)
        
        # Search within category
        search_term = st.text_input(
            f"Search within {selected_category}:",
            placeholder="e.g., 'college', 'degree', 'enrollment'"
        )
        
        if search_term:
            variables = [v for v in variables if search_term.lower() in v[1].lower()]
        
        # Display variables with pagination
        if variables:
            page_size = 20
            total_pages = (len(variables) + page_size - 1) // page_size
            current_page = st.selectbox("Page:", range(1, total_pages + 1)) - 1
            
            start_idx = current_page * page_size
            end_idx = min(start_idx + page_size, len(variables))
            
            st.write(f"Showing {start_idx + 1}-{end_idx} of {len(variables)} variables")
            
            for var_id, concept in variables[start_idx:end_idx]:
                with st.expander(f"{var_id}: {concept[:80]}..."):
                    details = explorer.get_variable_details(var_id)
                    if details:
                        st.json(details)
        else:
            st.info("No variables found matching your search criteria.")

def display_popular_variables():
    """Display popular variables."""
    st.header("⭐ Popular Variables")
    
    explorer = get_variable_explorer()
    popular_vars = explorer.get_popular_variables(15)
    
    st.write("**Commonly used variables for quick access:**")
    
    for var_id, concept in popular_vars:
        with st.expander(f"{var_id}: {concept}"):
            details = explorer.get_variable_details(var_id)
            if details:
                st.json(details)
            
            # Add to query button
            if st.button(f"Add '{var_id}' to query", key=f"add_{var_id}"):
                st.session_state.selected_variables = st.session_state.get('selected_variables', []) + [var_id]

def display_search_variables():
    """Display variable search interface."""
    st.header("🔍 Search Variables")
    
    explorer = get_variable_explorer()
    
    search_query = st.text_input(
        "Search for variables:",
        placeholder="e.g., 'education', 'income', 'housing', 'B23025'"
    )
    
    if search_query:
        results = explorer.search_variables(search_query)
        
        if results:
            st.write(f"Found {len(results)} variables matching '{search_query}':")
            
            for var_id, concept in results[:20]:  # Limit to 20 results
                with st.expander(f"{var_id}: {concept}"):
                    details = explorer.get_variable_details(var_id)
                    if details:
                        st.json(details)
                    
                    # Add to query button
                    if st.button(f"Add '{var_id}' to query", key=f"search_add_{var_id}"):
                        st.session_state.selected_variables = st.session_state.get('selected_variables', []) + [var_id]
        else:
            st.info("No variables found matching your search.")

def display_education_explorer():
    """Display education-specific variable explorer."""
    st.header("🎓 Education Variables Explorer")
    
    explorer = get_variable_explorer()
    education_vars = explorer.get_education_variables()
    
    st.write(f"Found {len(education_vars)} education-related variables")
    
    # Education subcategories
    education_subcategories = {
        'Educational Attainment': [v for v in education_vars if 'attainment' in v[1].lower()],
        'School Enrollment': [v for v in education_vars if 'enrollment' in v[1].lower()],
        'College & University': [v for v in education_vars if 'college' in v[1].lower() or 'university' in v[1].lower()],
        'Field of Study': [v for v in education_vars if 'field' in v[1].lower() or 'major' in v[1].lower()],
        'Grade Level': [v for v in education_vars if 'grade' in v[1].lower()],
        'Other Education': [v for v in education_vars if not any(keyword in v[1].lower() for keyword in ['attainment', 'enrollment', 'college', 'university', 'field', 'major', 'grade'])]
    }
    
    selected_subcategory = st.selectbox(
        "Select education subcategory:",
        list(education_subcategories.keys())
    )
    
    if selected_subcategory:
        variables = education_subcategories[selected_subcategory]
        st.write(f"**{selected_subcategory}** ({len(variables)} variables)")
        
        # Search within subcategory
        search_term = st.text_input(
            f"Search within {selected_subcategory}:",
            placeholder="e.g., 'bachelor', 'high school', 'graduate'"
        )
        
        if search_term:
            variables = [v for v in variables if search_term.lower() in v[1].lower()]
        
        # Display variables
        for var_id, concept in variables[:15]:  # Limit to 15
            with st.expander(f"{var_id}: {concept}"):
                details = explorer.get_variable_details(var_id)
                if details:
                    st.json(details)
                
                # Add to query button
                if st.button(f"Add '{var_id}' to query", key=f"edu_add_{var_id}"):
                    st.session_state.selected_variables = st.session_state.get('selected_variables', []) + [var_id]

def display_geography_explorer():
    """Display geography explorer interface."""
    st.header("🗺️ Geography Explorer")
    
    geography_ref = GeographyReference()
    
    # Geography type selection
    st.subheader("📍 Select Geography Type")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**National Geographies** (no state required):")
        national_geos = geography_ref.get_national_geography_types()
        for geo in national_geos:
            st.write(f"• {geography_ref.format_geography_name(geo)}")
    
    with col2:
        st.write("**State-Specific Geographies** (state required):")
        state_geos = geography_ref.get_state_required_geography_types()
        for geo in state_geos:
            st.write(f"• {geography_ref.format_geography_name(geo)}")
    
    # Geography type dropdown
    all_geos = geography_ref.get_available_geography_types()
    geo_options = [geography_ref.format_geography_name(geo) for geo in all_geos]
    selected_geo_display = st.selectbox(
        "Select Geography Type:",
        geo_options
    )
    
    # Get the actual geography type from display name
    selected_geo = None
    for geo in all_geos:
        if geography_ref.format_geography_name(geo) == selected_geo_display:
            selected_geo = geo
            break
    
    if selected_geo:
        st.subheader(f"📊 Exploring {selected_geo_display}")
        
        # Handle different geography types
        if selected_geo == "zip code tabulation area":
            display_zip_code_explorer(geography_ref)
        elif selected_geo == "metropolitan statistical area/micropolitan statistical area":
            display_metropolitan_explorer(geography_ref)
        elif geography_ref.is_state_required_geography(selected_geo):
            display_state_required_explorer(geography_ref, selected_geo)
        else:
            st.info(f"Select a specific geography type to explore {selected_geo_display}")

def display_zip_code_explorer(geography_ref):
    """Display ZIP code explorer."""
    st.write("**ZIP Code Areas**")
    
    # Common city ranges
    common_ranges = geography_ref.get_common_zip_ranges()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Common Cities:**")
        for city, zip_range in common_ranges.items():
            if st.button(f"{city} ({zip_range})", key=f"zip_{city}"):
                st.session_state.zip_range = zip_range
                st.session_state.selected_city = city
    
    with col2:
        st.write("**Custom ZIP Range:**")
        zip_input = st.text_input(
            "Enter ZIP code range (e.g., 20001-20799):",
            value=st.session_state.get("zip_range", "")
        )
        
        if zip_input:
            st.session_state.zip_range = zip_input
    
    # Show ZIP codes in range
    if st.session_state.get("zip_range"):
        zip_range = st.session_state.zip_range
        if "-" in zip_range:
            start_zip, end_zip = zip_range.split("-")
            zip_codes = geography_ref.get_zip_codes_by_range(start_zip, end_zip)
            
            if zip_codes:
                st.write(f"**ZIP Codes in {zip_range}:**")
                df = pd.DataFrame(zip_codes)
                st.dataframe(df)
            else:
                st.warning("No ZIP codes found in this range.")

def display_metropolitan_explorer(geography_ref):
    """Display metropolitan area explorer."""
    st.write("**Metropolitan/Micropolitan Areas**")
    
    # State selection for filtering
    state_abbr = st.selectbox(
        "Filter by State (optional):",
        ["All States"] + ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", 
                         "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", 
                         "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", 
                         "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", 
                         "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"]
    )
    
    if state_abbr == "All States":
        areas = geography_ref.load_micropolitan_areas()
    else:
        areas = geography_ref.get_micropolitan_areas_by_state(state_abbr)
    
    if areas:
        st.write(f"**Found {len(areas)} areas**")
        df = pd.DataFrame(areas)
        st.dataframe(df)
    else:
        st.info("No areas found for the selected criteria.")

def display_state_required_explorer(geography_ref, geography_type):
    """Display state-required geography explorer."""
    st.write(f"**{geography_ref.format_geography_name(geography_type)}**")
    
    # State selection
    state_abbr = st.selectbox(
        "Select State:",
        ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", 
         "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", 
         "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", 
         "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", 
         "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"]
    )
    
    st.info(f"Select a state to see available {geography_ref.format_geography_name(geography_type)} in that state.")
    st.write(f"**Note:** {geography_ref.format_geography_name(geography_type)} require state selection for API queries.")

def display_results(data, url):
    """Display results in a formatted way."""
    if not data or len(data) < 2:
        st.warning("No data returned from API")
        return
    
    # Create DataFrame
    df = pd.DataFrame(data[1:], columns=data[0])
    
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
    st.set_page_config(
        page_title="Census Data Query Assistant",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 Census Data Query Assistant")
    st.markdown("Ask for Census data in natural language and get instant results!")
    
    # Initialize core objects and data at the top
    geography_ref = GeographyReference()
    all_geos = geography_ref.get_available_geography_types()
    explorer = get_variable_explorer()
    all_categories = explorer.get_category_summary()
    
    # Create a more user-friendly category mapping
    category_display_names = {
        'Population & Demographics': '👥 Population & Demographics',
        'Education': '🎓 Education',
        'Employment & Labor': '💼 Employment & Labor',
        'Income & Poverty': '💰 Income & Poverty',
        'Housing': '🏠 Housing',
        'Transportation': '🚗 Transportation',
        'Health & Insurance': '🏥 Health & Insurance',
        'Race & Ethnicity': '🌍 Race & Ethnicity',
        'Age & Sex': '👶 Age & Sex',
        'Family & Households': '👨‍👩‍👧‍👦 Family & Households',
        'Language & Citizenship': '🗣️ Language & Citizenship',
        'Disability': '♿ Disability',
        'Computer & Internet': '💻 Computer & Internet',
        'Other': '📋 Other'
    }
    
    # Display current sidebar selections
    if 'quick_explore_geo' in st.session_state or 'quick_explore_category' in st.session_state:
        st.markdown("---")
        st.subheader("🎯 Current Selections")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'quick_explore_geo' in st.session_state:
                geo_name = geography_ref.format_geography_name(st.session_state.quick_explore_geo)
                st.info(f"**Selected Geography:** {geo_name}")
                if geography_ref.is_national_geography(st.session_state.quick_explore_geo):
                    st.write("✅ No state required")
                else:
                    st.write("📍 State required")
        
        with col2:
            if 'quick_explore_category' in st.session_state:
                category_display = category_display_names.get(st.session_state.quick_explore_category, st.session_state.quick_explore_category)
                count = all_categories.get(st.session_state.quick_explore_category, 0)
                st.info(f"**Selected Variables:** {category_display}")
                st.write(f"📊 {count:,} variables available")
        
        # Quick explore button
        if st.button("🔍 Explore Selected Options", type="secondary"):
            # Navigate to appropriate tab
            if 'quick_explore_geo' in st.session_state:
                st.session_state.active_tab = "Geography Explorer"
            if 'quick_explore_category' in st.session_state:
                st.session_state.active_tab = "Variable Discovery"
            st.rerun()
        
        st.markdown("---")
    
    # Initialize session state
    if 'selected_variables' not in st.session_state:
        st.session_state.selected_variables = []
    
    # Initialize query session states to ensure synchronization
    if 'query' not in st.session_state:
        st.session_state.query = ''
    if 'viz_query' not in st.session_state:
        st.session_state.viz_query = ''
    
    # Sidebar
    st.sidebar.header("🗺️ Geographic Areas")
    
    # Show total geography count
    st.sidebar.metric("Geography Types Available", f"{len(all_geos)}")
    
    geo_options = [geography_ref.format_geography_name(geo) for geo in all_geos]
    
    selected_geo_display = st.sidebar.selectbox(
        "Select Geography Type:",
        ["All Geography Types"] + geo_options,
        help="Choose from all available Census geography types"
    )
    
    # Show selected geography details
    if selected_geo_display != "All Geography Types":
        selected_geo = None
        for geo in all_geos:
            if geography_ref.format_geography_name(geo) == selected_geo_display:
                selected_geo = geo
                break
        
        if selected_geo:
            st.sidebar.info(f"**{selected_geo_display}**")
            if geography_ref.is_national_geography(selected_geo):
                st.sidebar.write("✅ No state required")
            else:
                st.sidebar.write("📍 State required")
    
    st.sidebar.markdown("---")
    st.sidebar.header("📊 Variable Groups")
    
    # Show total variable count
    total_variables = sum(all_categories.values())
    st.sidebar.metric("Total Variables Available", f"{total_variables:,}")
    
    category_options = ["All Variable Groups"] + [category_display_names.get(cat, cat) for cat in all_categories.keys()]
    selected_category_display = st.sidebar.selectbox(
        "Select Variable Group:",
        category_options,
        help="Choose from all available ACS variable categories"
    )
    
    # Show selected category details
    if selected_category_display != "All Variable Groups":
        # Find the original category name
        selected_category = None
        for cat, display_name in category_display_names.items():
            if display_name == selected_category_display:
                selected_category = cat
                break
        
        if selected_category:
            count = all_categories.get(selected_category, 0)
            st.sidebar.info(f"**{selected_category}**")
            st.sidebar.write(f"📊 {count:,} variables available")
            
            # Show sample variables from this category
            variables = explorer.get_variables_by_category(selected_category)
            if variables:
                st.sidebar.write("**Sample variables:**")
                for var_id, concept in variables[:3]:  # Show first 3
                    st.sidebar.write(f"• {var_id}")
                    st.sidebar.write(f"  {concept[:40]}...")
                if len(variables) > 3:
                    st.sidebar.write(f"... and {len(variables) - 3} more")
    
    st.sidebar.markdown("---")
    st.sidebar.header("⚡ Quick Actions")
    
    # Quick action buttons based on selections
    if selected_geo_display != "All Geography Types" and selected_category_display != "All Variable Groups":
        if st.sidebar.button("🔍 Explore Selected Options", type="primary"):
            # Store selections in session state for navigation
            st.session_state.quick_explore_geo = selected_geo
            st.session_state.quick_explore_category = selected_category
            st.rerun()
    
    # Show current selections summary
    if selected_geo_display != "All Geography Types":
        st.sidebar.write("**Selected Geography:**")
        st.sidebar.write(f"📍 {selected_geo_display}")
    
    if selected_category_display != "All Variable Groups":
        st.sidebar.write("**Selected Variables:**")
        st.sidebar.write(f"📊 {selected_category_display}")
    
    # Recent selections
    if 'recent_selections' not in st.session_state:
        st.session_state.recent_selections = []
    
    if selected_geo_display != "All Geography Types" or selected_category_display != "All Variable Groups":
        current_selection = {
            'geo': selected_geo_display,
            'category': selected_category_display,
            'timestamp': pd.Timestamp.now()
        }
        
        # Add to recent selections if not already there
        if current_selection not in st.session_state.recent_selections:
            st.session_state.recent_selections.insert(0, current_selection)
            # Keep only last 5 selections
            st.session_state.recent_selections = st.session_state.recent_selections[:5]
    
    # Display recent selections
    if st.session_state.recent_selections:
        st.sidebar.markdown("---")
        st.sidebar.header("🕒 Recent Selections")
        for i, selection in enumerate(st.session_state.recent_selections[:3]):  # Show last 3
            if selection['geo'] != "All Geography Types":
                st.sidebar.write(f"📍 {selection['geo']}")
            if selection['category'] != "All Variable Groups":
                st.sidebar.write(f"📊 {selection['category']}")
            if i < len(st.session_state.recent_selections) - 1:
                st.sidebar.write("---")
    
    st.sidebar.markdown("---")
    st.sidebar.header("ℹ️ About")
    st.sidebar.markdown("""
    This app converts natural language queries into Census API calls.
    
    **Features:**
    - Natural language processing
    - Comprehensive variable discovery
    - Geographic area exploration
    - Data visualization
    - API query generation
    
    **Data Sources:**
    - American Community Survey (ACS)
    - 2021 & 2023 data available
    - ACS1 & ACS5 estimates
    """)
    
    # Data availability info
    st.sidebar.markdown("---")
    st.sidebar.header("📅 Data Availability")
    st.sidebar.write("**Years Available:**")
    st.sidebar.write("• 2023 (Latest)")
    st.sidebar.write("• 2021")
    
    st.sidebar.write("**Survey Types:**")
    st.sidebar.write("• ACS1 (1-year estimates)")
    st.sidebar.write("• ACS5 (5-year estimates)")
    
    st.sidebar.write("**Coverage:**")
    st.sidebar.write("• National coverage")
    st.sidebar.write("  - Geographic areas: 50 states + DC")
    st.sidebar.write("  - Population: 330M+ residents")
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "💬 Natural Language Query", 
        "🔍 Variable Discovery", 
        "⭐ Popular Variables",
        "🎓 Education Explorer",
        "🗺️ Geography Explorer",
        "🔍 Search Variables",
        "📊 Visualization"
    ])
    
    # Set active tab based on sidebar selections
    if 'active_tab' in st.session_state:
        if st.session_state.active_tab == "Geography Explorer":
            tab5 = st.container()
        elif st.session_state.active_tab == "Variable Discovery":
            tab2 = st.container()
        # Clear the active tab after using it
        del st.session_state.active_tab
    
    with tab1:
        st.header("💬 Natural Language Query")
        
        # Show selected variables
        if st.session_state.selected_variables:
            st.write("**Selected Variables:**")
            for var in st.session_state.selected_variables:
                st.write(f"• {var}")
            
            if st.button("Clear Selected Variables"):
                st.session_state.selected_variables = []
                st.rerun()
        
        # Query input (with session state support)
        query = st.text_area(
            "Describe what Census data you want:",
            value=st.session_state.get('query', ''),
            placeholder="e.g., 'Give me unemployment data for state legislative districts in California' or 'Show me population by race for counties in Texas'",
            height=100,
            key="query_input"
        )
        
        # Bidirectional session state synchronization
        if query != st.session_state.get('query', ''):
            st.session_state.query = query
        
        # Sync from query to query_input if they differ
        if st.session_state.get('query', '') != st.session_state.get('query_input', ''):
            st.session_state.query_input = st.session_state.get('query', '')
        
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
                    # Set both session state variables to ensure synchronization
                    st.session_state.query = example
                    st.session_state.query_input = example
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
    
    with tab2:
        display_variable_discovery()
    
    with tab3:
        display_popular_variables()
    
    with tab4:
        display_education_explorer()
    
    with tab5:
        display_geography_explorer()
    
    with tab6:
        display_search_variables()
    
    with tab7:
        display_visualization_tab()

def display_visualization_tab():
    """Display the visualization tab with LLM-powered chart recommendations."""
    st.header("📊 Data Visualization")
    
    st.markdown("""
    Transform your Census data into interactive visualizations! This tool uses AI to recommend the best chart types 
    for your data and automatically creates beautiful, interactive plots using Plotly.
    """)
    
    # Initialize session state for visualization query
    if 'viz_query' not in st.session_state:
        st.session_state.viz_query = ''
    
    # Query input for visualization
    viz_query = st.text_area(
        "Enter your data query for visualization:",
        value=st.session_state.viz_query,
        placeholder="e.g., 'Show unemployment rates by congressional district in California' or 'Compare income levels across counties in Texas'",
        height=100,
        key="viz_query_input"
    )
    
    # Bidirectional session state synchronization
    if viz_query != st.session_state.viz_query:
        st.session_state.viz_query = viz_query
    
    # Sync from viz_query to viz_query_input if they differ
    if st.session_state.get('viz_query', '') != st.session_state.get('viz_query_input', ''):
        st.session_state.viz_query_input = st.session_state.get('viz_query', '')
    
    # Visualization preferences
    col1, col2 = st.columns(2)
    
    with col1:
        user_chart_preference = st.selectbox(
            "Preferred chart type (optional):",
            [
                "Let AI decide",
                "Bar Chart", "Grouped Bar Chart", "Stacked Bar Chart", "Horizontal Bar Chart",
                "Line Chart", "Multi-Line Chart", "Area Chart", "Stacked Area Chart",
                "Scatter Plot", "Bubble Chart", "Histogram", "Box Plot",
                "Pie Chart", "Donut Chart", "Heatmap", "Treemap", "Sunburst",
                "Radial Chart", "Polar Chart",
                "Choropleth Map", "Bubble Map", "Dot Density Map"
            ]
        )
    
    with col2:
        enable_multiple_viz = st.checkbox(
            "Generate multiple visualizations",
            value=True,
            help="Create multiple chart types when appropriate"
        )
    
    # Advanced options
    with st.expander("🔧 Advanced Options"):
        col1, col2 = st.columns(2)
        
        with col1:
            color_scheme = st.selectbox(
                "Color scheme:",
                ["viridis", "plasma", "blues", "reds", "greens", "RdBu", "RdYlBu", "plotly", "set1"]
            )
            
        with col2:
            chart_size = st.selectbox(
                "Chart size:",
                ["Medium (800x800)", "Small (600x533)", "Large (1200x1067)", "Extra Large (1600x1333)"]
            )
    
    # Generate visualizations button
    if st.button("🎨 Generate Visualizations", type="primary"):
        if not viz_query.strip():
            st.error("Please enter a query for visualization")
            return
        
        with st.spinner("🤖 Processing query and generating visualizations..."):
            try:
                # Import visualization modules
                from visualization.analyzer import DataAnalyzer
                from visualization.generator import VisualizationGenerator
                from visualization.models import GeographicVisualizationConfig
                from pipeline.generalized_processor import GeneralizedCensusProcessor
                
                # Process the query to get data
                processor = get_processor()
                api_query, url = processor.process_query(viz_query)
                
                # Test the API call and get data
                result = processor.test_api_call(url)
                
                if not result["success"]:
                    st.error(f"❌ Failed to retrieve data: {result.get('error', 'Unknown error')}")
                    return
                
                # Get the actual data
                import requests
                response = requests.get(url)
                data = response.json()
                
                if len(data) < 2:
                    st.error("❌ No data returned from the Census API")
                    return
                
                # Convert to DataFrame
                df = pd.DataFrame(data[1:], columns=data[0])
                
                # Clean Census data: replace suppressed/not available values with NaN
                def clean_census_data(df):
                    """Replace Census Bureau suppressed values with NaN for better visualization."""
                    for col in df.columns:
                        if col not in ['NAME'] and not any(term in col.lower() for term in ['state', 'county', 'district', 'tract']):
                            # Replace -666666666 with NaN (Census Bureau suppressed indicator)
                            df[col] = df[col].replace('-666666666', np.nan)
                            df[col] = df[col].replace(-666666666, np.nan)
                            # Also handle string variations
                            df[col] = df[col].replace('-666666666.0', np.nan)
                            df[col] = df[col].replace('-666666666.00', np.nan)
                            
                            # Handle other common Census data issues
                            df[col] = df[col].replace('(X)', np.nan)  # Suppressed for confidentiality
                            df[col] = df[col].replace('(Z)', np.nan)  # Value greater than zero but less than 0.5
                            df[col] = df[col].replace('(NA)', np.nan)  # Not available
                            df[col] = df[col].replace('(D)', np.nan)   # Withheld to avoid disclosing data
                    
                    return df
                
                # Apply data cleaning
                df = clean_census_data(df)
                
                # Log data cleaning results
                cleaned_count = df.isna().sum().sum()
                if cleaned_count > 0:
                    st.info(f"🧹 Cleaned {cleaned_count} suppressed/missing values from Census data")
                    print(f"🔍 Data cleaning: Replaced {cleaned_count} suppressed values with NaN")
                
                # Convert numeric columns
                for col in df.columns:
                    if col not in ['NAME'] and not any(term in col.lower() for term in ['state', 'county', 'district', 'tract']):
                        try:
                            df[col] = pd.to_numeric(df[col], errors='ignore')
                        except:
                            pass
                
                st.success(f"✅ Retrieved {len(df)} records for visualization")
                
                # Analyze data characteristics
                analyzer = DataAnalyzer()
                # Use the actual geography type from the API query (which reflects the real data structure)
                geography_type = list(api_query.geography.for_clause.keys())[0] if api_query.geography.for_clause else 'unknown'
                # If no geography found in API query, fall back to extraction from user query
                if geography_type == 'unknown':
                    geography_type = processor.extract_geography_type(viz_query)
                
                characteristics = analyzer.analyze_data(df, viz_query, geography_type)
                
                # Get visualization recommendations
                # Map dropdown options to analyzer expectations
                preference_mapping = {
                    "Bar Chart": "bar_chart",
                    "Grouped Bar Chart": "grouped_bar",
                    "Stacked Bar Chart": "stacked_bar", 
                    "Horizontal Bar Chart": "horizontal_bar",
                    "Line Chart": "line",
                    "Multi-Line Chart": "multi_line",
                    "Area Chart": "area",
                    "Stacked Area Chart": "stacked_area",
                    "Scatter Plot": "scatter_plot",
                    "Bubble Chart": "bubble",
                    "Histogram": "histogram",
                    "Box Plot": "box",
                    "Pie Chart": "pie",
                    "Donut Chart": "donut",
                    "Heatmap": "heatmap",
                    "Treemap": "treemap",
                    "Sunburst": "sunburst",
                    "Radial Chart": "radial",
                    "Polar Chart": "polar",
                    "Choropleth Map": "choropleth",
                    "Bubble Map": "bubble_map",
                    "Dot Density Map": "dot_density_map"
                }
                
                user_pref = None if user_chart_preference == "Let AI decide" else preference_mapping.get(user_chart_preference, user_chart_preference.lower().replace(" ", "_"))
                
                # Debug: Print user preference mapping
                print(f"🔍 Debug - User selected: {user_chart_preference}")
                print(f"🔍 Debug - Mapped to: {user_pref}")
                print(f"🔍 Debug - Geography type: {geography_type}")
                print(f"🔍 Debug - Has geographic data: {characteristics.has_geographic_data}")
                print(f"🔍 Debug - Primary metric: {characteristics.primary_metric}")
                
                recommendations = analyzer.recommend_visualizations(characteristics, viz_query, user_pref)
                
                if not enable_multiple_viz and recommendations:
                    recommendations = recommendations[:1]
                
                # Generate visualizations (limit to first 2 for speed)
                generator = VisualizationGenerator()
                state_fips = list(api_query.geography.in_clause.values())[0] if api_query.geography.in_clause else None
                
                # Debug: Print state FIPS for verification
                print(f"🔍 Debug - State FIPS from API query: {state_fips}")
                print(f"🔍 Debug - Geography in_clause: {api_query.geography.in_clause}")
                print(f"🔍 Debug - Geography for_clause: {api_query.geography.for_clause}")
                
                # Debug: Print user color scheme preference
                print(f"🎨 **DEBUG:** User selected color scheme: {color_scheme}")
                
                # Limit recommendations for faster generation
                limited_recommendations = recommendations[:2] if len(recommendations) > 2 else recommendations
                figures = generator.generate_visualizations(df, limited_recommendations, geography_type, state_fips, user_color_scheme=color_scheme)
                
                if not figures:
                    st.error("❌ Failed to generate any visualizations")
                    return
                
                # Display the data
                st.subheader("📋 Data Summary")
                st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)} | **Geography:** {geography_type}")
                
                # Check for Washington DC state legislative district special case
                if geography_type in ['state legislative district (upper chamber)', 'state legislative district (lower chamber)'] and state_fips == '11':
                    st.info("🗺️ **Note:** Washington DC has 8 wards that function as state legislative districts. Using TIGER2024 boundaries for accurate mapping.")
                
                with st.expander("🔍 View Raw Data"):
                    st.dataframe(df, use_container_width=True)
                
                # Display visualizations
                st.subheader("📊 Generated Visualizations")
                
                for i, (fig, rec) in enumerate(zip(figures, limited_recommendations[:len(figures)])):
                    st.markdown(f"### {i+1}. {rec.title}")
                    st.markdown(f"**Chart Type:** {rec.chart_type.replace('_', ' ').title()}")
                    st.markdown(f"**Reasoning:** {rec.reasoning}")
                    
                    if rec.alternatives:
                        st.markdown(f"**Alternatives:** {', '.join(rec.alternatives)}")
                    
                    # Apply chart size first
                    size_map = {
                        "Small (600x533)": (600, 533),
                        "Medium (800x800)": (800, 800), 
                        "Large (1200x1067)": (1200, 1067),
                        "Extra Large (1600x1333)": (1600, 1333)
                    }
                    width, height = size_map[chart_size]
                    fig.update_layout(width=width, height=height)
                    
                    # Color scheme is now applied at the configuration level, so just verify it
                    if fig.data and len(fig.data) > 0:
                        final_colorscale = getattr(fig.data[0], 'colorscale', 'No colorscale property')
                        st.write(f"🎨 **Debug:** Final colorscale from configuration: {final_colorscale}")
                    
                    # Display the chart
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Add download option
                    fig_html = fig.to_html(include_plotlyjs='cdn')
                    st.download_button(
                        label=f"📥 Download {rec.chart_type.replace('_', ' ').title()}",
                        data=fig_html,
                        file_name=f"census_viz_{rec.chart_type}_{i+1}.html",
                        mime="text/html",
                        key=f"download_{i}"
                    )
                
                # Display recommendations summary
                st.subheader("🤖 AI Recommendations Summary")
                rec_df = pd.DataFrame([{
                    'Chart Type': rec.chart_type.replace('_', ' ').title(),
                    'Confidence': f"{rec.confidence:.1%}",
                    'Geographic': "Yes" if rec.is_geographic else "No",
                    'Reasoning': rec.reasoning[:100] + "..." if len(rec.reasoning) > 100 else rec.reasoning
                } for rec in recommendations])
                
                st.dataframe(rec_df, use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error generating visualizations: {str(e)}")
                st.error("Please check your query and try again.")
    
    # Example visualizations
    with st.expander("💡 Example Visualization Queries"):
        examples = [
            "Show population by state in a choropleth map",
            "Compare unemployment rates across congressional districts in California",
            "Display median income by county in Texas as a bar chart",
            "Create a scatter plot of income vs education levels by state",
            "Show housing tenure by census tract in Washington DC",
            "Generate multiple charts for poverty rates by metropolitan area in Florida"
        ]
        
        for i, example in enumerate(examples, 1):
            if st.button(f"Example {i}: {example}", key=f"viz_example_{i}"):
                # Set both session state variables to ensure synchronization
                st.session_state.viz_query = example
                st.session_state.viz_query_input = example
                st.rerun()

if __name__ == "__main__":
    main() 