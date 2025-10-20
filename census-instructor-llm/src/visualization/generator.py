"""
Plotly-based visualization generator for Census data.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Any, Optional, Union
import numpy as np

from .models import ChartConfiguration, VisualizationRecommendation
from .tiger_loader import TigerLineLoader

class VisualizationGenerator:
    """Generates interactive Plotly visualizations for Census data."""
    
    def __init__(self):
        """Initialize the visualization generator."""
        self.tiger_loader = TigerLineLoader()
        
        # Color schemes for different data types
        self.color_schemes = {
            'sequential': ['viridis', 'plasma', 'blues', 'reds', 'greens'],
            'diverging': ['RdBu', 'RdYlBu', 'spectral', 'coolwarm'],
            'categorical': ['plotly', 'set1', 'set2', 'pastel', 'dark']
        }
        
        # Chart type mappings to Plotly functions
        self.chart_functions = {
            'bar': self._create_bar_chart,
            'grouped_bar': self._create_grouped_bar_chart,
            'stacked_bar': self._create_stacked_bar_chart,
            'horizontal_bar': self._create_horizontal_bar_chart,
            'line': self._create_line_chart,
            'multi_line': self._create_multi_line_chart,
            'area': self._create_area_chart,
            'stacked_area': self._create_stacked_area_chart,
            'scatter': self._create_scatter_plot,
            'bubble': self._create_bubble_chart,
            'histogram': self._create_histogram,
            'box': self._create_box_plot,
            'pie': self._create_pie_chart,
            'donut': self._create_donut_chart,
            'heatmap': self._create_heatmap,
            'treemap': self._create_treemap,
            'sunburst': self._create_sunburst,
            'radial': self._create_radial_chart,
            'polar': self._create_polar_chart,
            'choropleth': self._create_choropleth_map,
            'bubble_map': self._create_bubble_map,
            'dot_density_map': self._create_dot_density_map
        }
    
    def generate_visualizations(
        self, 
        df: pd.DataFrame, 
        recommendations: List[VisualizationRecommendation],
        geography_type: str,
        state_fips: Optional[str] = None,
        user_color_scheme: Optional[str] = None
    ) -> List[go.Figure]:
        """
        Generate multiple visualizations based on recommendations.
        
        Args:
            df: Census data DataFrame
            recommendations: List of visualization recommendations
            geography_type: Geographic level of data
            state_fips: State FIPS code for geographic filtering
            user_color_scheme: Optional user preference for color scheme
            
        Returns:
            List of Plotly figures
        """
        figures = []
        
        for i, rec in enumerate(recommendations):
            try:
                print(f"📊 Generating {rec.chart_type} visualization...")
                
                # Clean data for visualization (remove NaN values that could cause plotting issues)
                df_clean = df.copy()
                if rec.y_column and rec.y_column in df_clean.columns:
                    # Remove rows with NaN values in the y-column for better visualization
                    df_clean = df_clean.dropna(subset=[rec.y_column])
                    if len(df_clean) < len(df):
                        print(f"🧹 Removed {len(df) - len(df_clean)} rows with NaN values for {rec.chart_type}")
                
                # Create chart configuration from recommendation
                selected_color_scheme = self._select_color_scheme(rec.chart_type, df_clean, rec.color_column, user_color_scheme)
                print(f"🎨 **DEBUG:** Selected color scheme for {rec.chart_type}: {selected_color_scheme}")
                
                config = ChartConfiguration(
                    chart_type=rec.chart_type,
                    x=rec.x_column,
                    y=rec.y_column,
                    color=rec.color_column,
                    size=rec.size_column,
                    title=rec.title,
                    color_scheme=selected_color_scheme
                )
                
                print(f"🎨 **DEBUG:** ChartConfiguration created with color_scheme: {config.color_scheme}")
                
                # Generate the visualization
                if rec.chart_type in self.chart_functions:
                    fig = self.chart_functions[rec.chart_type](df_clean, config, geography_type, state_fips)
                    if fig:
                        figures.append(fig)
                        print(f"✅ Generated {rec.chart_type} successfully")
                    else:
                        print(f"⚠️  Failed to generate {rec.chart_type}")
                else:
                    print(f"⚠️  Unsupported chart type: {rec.chart_type}")
                    
            except Exception as e:
                print(f"⚠️  Error generating {rec.chart_type}: {e}")
                continue
        
        return figures
    
    def create_choropleth_map(
        self, 
        df: pd.DataFrame, 
        config: ChartConfiguration, 
        geography_type: str, 
        state_fips: str,
        geojson_data: Optional[Dict[str, Any]] = None
    ) -> go.Figure:
        """
        Create a single choropleth map.
        
        Args:
            df: Census data DataFrame
            config: Chart configuration
            geography_type: Geographic level
            state_fips: State FIPS code
            geojson_data: Optional GeoJSON data (if not provided, will be loaded)
            
        Returns:
            Plotly choropleth figure
        """
        try:
            # Load GeoJSON data if not provided
            if geojson_data is None:
                geojson_data = self.tiger_loader.load_geojson(geography_type, state_fips)
                if not geojson_data:
                    print(f"❌ Failed to load GeoJSON data for {geography_type}")
                    return None
            
            # Prepare data for mapping
            prepared_geojson, prepared_df = self.tiger_loader.prepare_data_for_mapping(
                df, geojson_data, geography_type, config.y or config.color, state_fips
            )
            
            # Create the choropleth map
            return self._create_choropleth_map(prepared_df, config, geography_type, state_fips)
            
        except Exception as e:
            print(f"❌ Error creating choropleth map: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _select_color_scheme(self, chart_type: str, df: pd.DataFrame, color_column: Optional[str], user_color_scheme: Optional[str] = None) -> str:
        """Select appropriate color scheme based on chart type and data."""
        print(f"🎨 **DEBUG:** _select_color_scheme called with chart_type: {chart_type}")
        print(f"🎨 **DEBUG:** User color scheme preference: {user_color_scheme}")
        
        # If user has specified a color scheme preference, use it (with validation)
        if user_color_scheme and user_color_scheme != "viridis":
            # Validate that the user's choice is appropriate for the chart type
            if chart_type in ['choropleth', 'bubble_map', 'dot_density_map', 'heatmap']:
                # For geographic charts, user's choice is always valid
                print(f"🎨 **DEBUG:** Using user preference '{user_color_scheme}' for geographic chart")
                return user_color_scheme
            elif chart_type in ['bar', 'line', 'area', 'histogram', 'box', 'pie']:
                # For statistical charts, validate the choice
                if user_color_scheme in ['Reds', 'Blues', 'Greens', 'Purples', 'Oranges', 'RdBu', 'RdYlBu', 'spectral', 'coolwarm']:
                    print(f"🎨 **DEBUG:** Using user preference '{user_color_scheme}' for statistical chart")
                    return user_color_scheme
                else:
                    print(f"🎨 **DEBUG:** User preference '{user_color_scheme}' not suitable for {chart_type}, using default")
        
        # Fallback to automatic selection if no user preference or invalid choice
        if chart_type in ['choropleth', 'bubble_map', 'dot_density_map', 'heatmap']:
            result = 'viridis'  # Sequential for geographic/continuous data
            print(f"🎨 **DEBUG:** Geographic chart type detected, returning: {result}")
            return result
        elif color_column and df[color_column].dtype in ['object', 'category']:
            result = 'plotly'  # Categorical colors
            print(f"🎨 **DEBUG:** Categorical data detected, returning: {result}")
            return result
        else:
            result = 'viridis'  # Default sequential
            print(f"🎨 **DEBUG:** Default case, returning: {result}")
            return result
    
    # Statistical Chart Generators
    def _create_bar_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a standard bar chart."""
        try:
            # Determine appropriate color handling for bar charts
            if config.color and config.color in df.columns:
                if df[config.color].dtype in ['object', 'category']:
                    # Categorical color column - use discrete colors
                    fig = px.bar(
                        df,
                        x=config.x,
                        y=config.y,
                        color=config.color,
                        title=config.title,
                        color_discrete_sequence=px.colors.qualitative.Set1,
                        width=config.width,
                        height=config.height
                    )
                else:
                    # Numeric color column - use continuous colors
                    fig = px.bar(
                        df,
                        x=config.x,
                        y=config.y,
                        color=config.color,
                        title=config.title,
                        color_continuous_scale=config.color_scheme,
                        width=config.width,
                        height=config.height
                    )
            else:
                # No color column - use default colors
                fig = px.bar(
                    df,
                    x=config.x,
                    y=config.y,
                    title=config.title,
                    color_discrete_sequence=px.colors.qualitative.Set1,
                    width=config.width,
                    height=config.height
                )
            
            fig.update_layout(
                xaxis_title=config.x_title or config.x,
                yaxis_title=config.y_title or config.y,
                showlegend=True
            )
            
            return fig
        except Exception as e:
            print(f"Error creating bar chart: {e}")
            return None
    
    def _create_grouped_bar_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a grouped bar chart."""
        try:
            # If multiple numeric columns, create grouped bars
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 1:
                # Melt the dataframe for grouped bars
                id_vars = [col for col in df.columns if col not in numeric_cols]
                melted_df = df.melt(id_vars=id_vars, value_vars=numeric_cols[:4], var_name='metric', value_name='value')
                
                fig = px.bar(
                    melted_df,
                    x=config.x or id_vars[0] if id_vars else 'metric',
                    y='value',
                    color='metric',
                    title=config.title,
                    barmode='group',
                    color_discrete_sequence=px.colors.qualitative.Set1,
                    width=config.width,
                    height=config.height
                )
            else:
                # Fallback to regular bar chart
                return self._create_bar_chart(df, config, geography_type, state_fips)
            
            return fig
        except Exception as e:
            print(f"Error creating grouped bar chart: {e}")
            return None
    
    def _create_stacked_bar_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a stacked bar chart."""
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 1:
                id_vars = [col for col in df.columns if col not in numeric_cols]
                melted_df = df.melt(id_vars=id_vars, value_vars=numeric_cols[:4], var_name='metric', value_name='value')
                
                fig = px.bar(
                    melted_df,
                    x=config.x or id_vars[0] if id_vars else 'metric',
                    y='value',
                    color='metric',
                    title=config.title,
                    barmode='stack',
                    color_discrete_sequence=px.colors.qualitative.Set2,
                    width=config.width,
                    height=config.height
                )
            else:
                return self._create_bar_chart(df, config, geography_type, state_fips)
            
            return fig
        except Exception as e:
            print(f"Error creating stacked bar chart: {e}")
            return None
    
    def _create_horizontal_bar_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a horizontal bar chart."""
        try:
            # Determine appropriate color handling for horizontal bar charts
            if config.color and config.color in df.columns:
                if df[config.color].dtype in ['object', 'category']:
                    # Categorical color column - use discrete colors
                    fig = px.bar(
                        df,
                        y=config.x,  # Swap x and y for horizontal
                        x=config.y,
                        color=config.color,
                        title=config.title,
                        orientation='h',
                        color_discrete_sequence=px.colors.qualitative.Set1,
                        width=config.width,
                        height=config.height
                    )
                else:
                    # Numeric color column - use continuous colors
                    fig = px.bar(
                        df,
                        y=config.x,  # Swap x and y for horizontal
                        x=config.y,
                        color=config.color,
                        title=config.title,
                        orientation='h',
                        color_continuous_scale=config.color_scheme,
                        width=config.width,
                        height=config.height
                    )
            else:
                # No color column - use default colors
                fig = px.bar(
                    df,
                    y=config.x,  # Swap x and y for horizontal
                    x=config.y,
                    title=config.title,
                    orientation='h',
                    color_discrete_sequence=px.colors.qualitative.Set1,
                    width=config.width,
                    height=config.height
                )
            
            return fig
        except Exception as e:
            print(f"Error creating horizontal bar chart: {e}")
            return None
    
    def _create_line_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a line chart."""
        try:
            fig = px.line(
                df,
                x=config.x,
                y=config.y,
                color=config.color,
                title=config.title,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating line chart: {e}")
            return None
    
    def _create_multi_line_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a multi-line chart."""
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 1:
                id_vars = [col for col in df.columns if col not in numeric_cols]
                melted_df = df.melt(id_vars=id_vars, value_vars=numeric_cols[:4], var_name='metric', value_name='value')
                
                fig = px.line(
                    melted_df,
                    x=config.x or id_vars[0] if id_vars else melted_df.index,
                    y='value',
                    color='metric',
                    title=config.title,
                    color_discrete_sequence=px.colors.qualitative.Set1,
                    width=config.width,
                    height=config.height
                )
            else:
                return self._create_line_chart(df, config, geography_type, state_fips)
            
            return fig
        except Exception as e:
            print(f"Error creating multi-line chart: {e}")
            return None
    
    def _create_area_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create an area chart."""
        try:
            fig = px.area(
                df,
                x=config.x,
                y=config.y,
                color=config.color,
                title=config.title,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating area chart: {e}")
            return None
    
    def _create_stacked_area_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a stacked area chart."""
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 1:
                id_vars = [col for col in df.columns if col not in numeric_cols]
                melted_df = df.melt(id_vars=id_vars, value_vars=numeric_cols[:4], var_name='metric', value_name='value')
                
                fig = px.area(
                    melted_df,
                    x=config.x or id_vars[0] if id_vars else melted_df.index,
                    y='value',
                    color='metric',
                    title=config.title,
                    color_discrete_sequence=px.colors.qualitative.Set2,
                    width=config.width,
                    height=config.height
                )
            else:
                return self._create_area_chart(df, config, geography_type, state_fips)
            
            return fig
        except Exception as e:
            print(f"Error creating stacked area chart: {e}")
            return None
    
    def _create_scatter_plot(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a scatter plot."""
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            x_col = config.x or (numeric_cols[0] if len(numeric_cols) > 0 else None)
            y_col = config.y or (numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0])
            
            fig = px.scatter(
                df,
                x=x_col,
                y=y_col,
                color=config.color,
                size=config.size,
                title=config.title,
                color_continuous_scale=config.color_scheme,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating scatter plot: {e}")
            return None
    
    def _create_bubble_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a bubble chart."""
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) >= 2:
                fig = px.scatter(
                    df,
                    x=config.x or numeric_cols[0],
                    y=config.y or numeric_cols[1],
                    size=config.size or numeric_cols[0],
                    color=config.color,
                    title=config.title,
                    color_continuous_scale=config.color_scheme,
                    size_max=50,
                    width=config.width,
                    height=config.height
                )
                return fig
            else:
                return self._create_scatter_plot(df, config, geography_type, state_fips)
        except Exception as e:
            print(f"Error creating bubble chart: {e}")
            return None
    
    def _create_histogram(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a histogram."""
        try:
            fig = px.histogram(
                df,
                x=config.x or config.y,
                color=config.color,
                title=config.title,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating histogram: {e}")
            return None
    
    def _create_box_plot(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a box plot."""
        try:
            fig = px.box(
                df,
                x=config.x,
                y=config.y,
                color=config.color,
                title=config.title,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating box plot: {e}")
            return None
    
    def _create_pie_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a pie chart."""
        try:
            # Limit to top categories for readability
            if len(df) > 10:
                df_top = df.nlargest(10, config.y or df.select_dtypes(include=[np.number]).columns[0])
            else:
                df_top = df
                
            fig = px.pie(
                df_top,
                names=config.x,
                values=config.y,
                title=config.title,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating pie chart: {e}")
            return None
    
    def _create_donut_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a donut chart."""
        try:
            fig = self._create_pie_chart(df, config, geography_type, state_fips)
            if fig:
                fig.update_traces(hole=.3)
            return fig
        except Exception as e:
            print(f"Error creating donut chart: {e}")
            return None
    
    def _create_heatmap(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a heatmap."""
        try:
            # Create correlation matrix for numeric columns
            numeric_df = df.select_dtypes(include=[np.number])
            if len(numeric_df.columns) > 1:
                corr_matrix = numeric_df.corr()
                
                fig = px.imshow(
                    corr_matrix,
                    title=f"Correlation Heatmap - {config.title}",
                    color_continuous_scale=config.color_scheme,
                    width=config.width,
                    height=config.height
                )
                
                return fig
            else:
                print("Not enough numeric columns for heatmap")
                return None
        except Exception as e:
            print(f"Error creating heatmap: {e}")
            return None
    
    def _create_treemap(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a treemap."""
        try:
            # Limit to reasonable number of categories
            if len(df) > 20:
                df_top = df.nlargest(20, config.y or df.select_dtypes(include=[np.number]).columns[0])
            else:
                df_top = df
                
            fig = px.treemap(
                df_top,
                path=[config.x] if config.x else [df_top.columns[0]],
                values=config.y,
                color=config.color or config.y,
                title=config.title,
                color_continuous_scale=config.color_scheme,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating treemap: {e}")
            return None
    
    def _create_sunburst(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a sunburst chart."""
        try:
            # Similar to treemap but hierarchical
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            if len(categorical_cols) >= 1:
                fig = px.sunburst(
                    df.head(50),  # Limit for performance
                    path=categorical_cols[:2],  # Use first 2 categorical columns
                    values=config.y,
                    color=config.color or config.y,
                    title=config.title,
                    color_continuous_scale=config.color_scheme,
                    width=config.width,
                    height=config.height
                )
                return fig
            else:
                return self._create_treemap(df, config, geography_type, state_fips)
        except Exception as e:
            print(f"Error creating sunburst chart: {e}")
            return None
    
    def _create_radial_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a radial/polar bar chart."""
        try:
            fig = px.bar_polar(
                df.head(20),  # Limit for readability
                r=config.y,
                theta=config.x,
                color=config.color,
                title=config.title,
                color_continuous_scale=config.color_scheme,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating radial chart: {e}")
            return None
    
    def _create_polar_chart(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a polar chart."""
        try:
            fig = px.line_polar(
                df.head(20),
                r=config.y,
                theta=config.x,
                color=config.color,
                title=config.title,
                line_close=True,
                color_discrete_sequence=px.colors.qualitative.Set1,
                width=config.width,
                height=config.height
            )
            
            return fig
        except Exception as e:
            print(f"Error creating polar chart: {e}")
            return None
    
    # Geographic Chart Generators
    def _create_choropleth_map(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a choropleth map using TIGER/Line data."""
        try:
            print(f"🗺️  Creating choropleth map for {geography_type}...")
            
            # Load GeoJSON data
            geojson_data = self.tiger_loader.load_geojson(geography_type, state_fips)
            if not geojson_data:
                print(f"⚠️  Could not load GeoJSON for {geography_type}, falling back to built-in maps")
                return self._create_fallback_choropleth(df, config, geography_type, state_fips)
            
            # Prepare data for mapping
            geojson_data, df_prepared = self.tiger_loader.prepare_data_for_mapping(
                df, geojson_data, geography_type, config.y or config.color, state_fips
            )
            
            # Get map center and zoom
            # For metropolitan areas in Florida, use Florida center
            if geography_type == "metropolitan statistical area/micropolitan statistical area" and state_fips == "12":
                center_lat, center_lon = 27.6648, -81.5158  # Florida center
                zoom = 6  # Zoom to show all of Florida
                print(f"🗺️  Using Florida center for metropolitan areas: ({center_lat}, {center_lon})")
            else:
                center_lat, center_lon = self.tiger_loader.get_map_center(geography_type, state_fips)
                zoom = self.tiger_loader.get_zoom_level(geography_type, len(geojson_data['features']))
            
            # Find the appropriate location column for matching
            location_col = None
            
            # For metropolitan areas, use the county-based mapping we created
            if geography_type == "metropolitan statistical area/micropolitan statistical area":
                if 'metro_area' in df_prepared.columns:
                    # Use the metro_area column that maps counties to metropolitan areas
                    location_col = 'metro_area'
                    print(f"🗺️  Using metropolitan area mapping column: {location_col}")
                    print(f"🔍 Metro area values: {df_prepared[location_col].unique().tolist()}")
                else:
                    # Fallback to original metropolitan area column
                    metro_cols = [col for col in df_prepared.columns if 'metropolitan' in col.lower() or 'micropolitan' in col.lower()]
                    if metro_cols:
                        location_col = metro_cols[0]
                        print(f"🗺️  Using fallback metropolitan area column: {location_col}")
                    else:
                        print(f"⚠️  No metropolitan area mapping found")
            
            # For tracts, prioritize GEOID column for proper mapping
            elif geography_type == "tract":
                if 'geoid' in df_prepared.columns:
                    location_col = 'geoid'
                    print(f"🗺️  Using GEOID column for tract mapping: {location_col}")
                elif 'tract' in df_prepared.columns:
                    location_col = 'tract'
                    print(f"⚠️  Using tract column (may cause mapping issues): {location_col}")
                else:
                    # Look for tract-related columns
                    tract_cols = [col for col in df_prepared.columns if 'tract' in col.lower()]
                    if tract_cols:
                        location_col = tract_cols[0]
                        print(f"⚠️  Using fallback tract column: {location_col}")
            
            # For congressional districts and counties, use GEOID if available (auto-detected format)
            elif geography_type in ["congressional district", "county"] and 'geoid' in df_prepared.columns:
                location_col = 'geoid'
            elif geography_type == "congressional district":
                district_cols = [col for col in df_prepared.columns if 'district' in col.lower()]
                if district_cols:
                    location_col = district_cols[0]
            elif geography_type == "county":
                county_cols = [col for col in df_prepared.columns if 'county' in col.lower()]
                if county_cols:
                    location_col = county_cols[0]
            
            # For state legislative districts, prioritize GEOID column for proper mapping
            elif geography_type in ["state legislative district (upper chamber)", "state legislative district (lower chamber)"]:
                print(f"🔍 Checking for state legislative district columns...")
                print(f"🔍 Available columns: {list(df_prepared.columns)}")
                print(f"🔍 GEOID column exists: {'geoid' in df_prepared.columns}")
                if 'geoid' in df_prepared.columns:
                    location_col = 'geoid'
                    print(f"🗺️  Using GEOID column for state legislative district mapping: {location_col}")
                else:
                    # Look for district-related columns
                    district_cols = [col for col in df_prepared.columns if 'district' in col.lower()]
                    if district_cols:
                        location_col = district_cols[0]
                        print(f"⚠️  Using fallback district column: {location_col}")
                    else:
                        print(f"⚠️  No district column found for state legislative districts")
            
            # Fall back to geographic columns
            if not location_col:
                geo_cols = [col for col in df_prepared.columns if any(
                    geo_term in col.lower() for geo_term in ['geoid', 'fips', 'district', 'county', 'state', 'tract']
                )]
                if geo_cols:
                    location_col = geo_cols[0]
                else:
                    location_col = df_prepared.columns[1] if len(df_prepared.columns) > 1 else df_prepared.columns[0]
            
            print(f"🗺️  Using location column: {location_col}")
            print(f"🔍 Data sample for choropleth:")
            print(f"   - Location values: {df_prepared[location_col].head(3).tolist()}")
            print(f"   - Color values: {df_prepared[config.y or config.color].head(3).tolist()}")
            print(f"   - Data shape: {df_prepared.shape}")
            
            # Create choropleth map
            # Determine the correct featureidkey based on GeoJSON structure
            featureidkey = "properties.GEOID"  # Default
            if geojson_data['features']:
                sample_feature = geojson_data['features'][0]
                if 'properties' in sample_feature:
                    if 'GEO_ID' in sample_feature['properties']:
                        featureidkey = "properties.GEO_ID"
                    elif 'GEOID' in sample_feature['properties']:
                        featureidkey = "properties.GEOID"
                    elif 'id' in sample_feature:
                        featureidkey = "id"
            
            print(f"🔍 Using featureidkey: {featureidkey}")
            
            # Debug: Print what colorscale value is being passed
            print(f"🎨 **DEBUG:** config.color_scheme value: {config.color_scheme}")
            print(f"🎨 **DEBUG:** Using config.color_scheme for colorscale")
            print(f"🎨 **DEBUG:** Final colorscale being used: {config.color_scheme}")
            
            fig = px.choropleth_mapbox(
                df_prepared,
                geojson=geojson_data,
                locations=location_col,
                featureidkey=featureidkey,
                color=config.y or config.color,
                title=config.title,
                color_continuous_scale=config.color_scheme,  # Use dropdown value
                mapbox_style="carto-positron",
                zoom=zoom,
                center={"lat": center_lat, "lon": center_lon},
                opacity=0.7,
                width=config.width,
                height=config.height
            )
            
            return fig
            
        except Exception as e:
            print(f"Error creating choropleth map: {e}")
            return self._create_fallback_choropleth(df, config, geography_type, state_fips)
    
    def _create_fallback_choropleth(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a fallback choropleth using built-in Plotly maps."""
        try:
            if geography_type == 'state':
                # Use built-in state choropleth
                df_copy = df.copy()
                
                # Find state column or create state abbreviations
                state_col = None
                if 'state' in df.columns:
                    state_col = 'state'
                elif any('state' in col.lower() for col in df.columns):
                    state_col = next(col for col in df.columns if 'state' in col.lower())
                
                # Create state abbreviations if we have FIPS codes
                if state_col and df_copy[state_col].dtype in ['int64', 'object']:
                    # Map FIPS codes to state abbreviations
                    fips_to_abbrev = {
                        '01': 'AL', '02': 'AK', '04': 'AZ', '05': 'AR', '06': 'CA', '08': 'CO', '09': 'CT', '10': 'DE', '11': 'DC', '12': 'FL',
                        '13': 'GA', '15': 'HI', '16': 'ID', '17': 'IL', '18': 'IN', '19': 'IA', '20': 'KS', '21': 'KY', '22': 'LA', '23': 'ME',
                        '24': 'MD', '25': 'MA', '26': 'MI', '27': 'MN', '28': 'MS', '29': 'MO', '30': 'MT', '31': 'NE', '32': 'NV', '33': 'NH',
                        '34': 'NJ', '35': 'NM', '36': 'NY', '37': 'NC', '38': 'ND', '39': 'OH', '40': 'OK', '41': 'OR', '42': 'PA', '44': 'RI',
                        '45': 'SC', '46': 'SD', '47': 'TN', '48': 'TX', '49': 'UT', '50': 'VT', '51': 'VA', '53': 'WA', '54': 'WV', '55': 'WI', '56': 'WY'
                    }
                    df_copy['state_abbrev'] = df_copy[state_col].astype(str).str.zfill(2).map(fips_to_abbrev)
                    state_col = 'state_abbrev'
                
                if not state_col:
                    print("⚠️  No state identifiers found, falling back to bar chart")
                    return self._create_bar_chart(df, config, geography_type, state_fips)
                
                fig = px.choropleth(
                    df_copy,
                    locations=state_col,
                    color=config.y or config.color,
                    locationmode='USA-states',
                    title=config.title,
                    color_continuous_scale=config.color_scheme,
                    scope='usa',
                    width=config.width,
                    height=config.height
                )
                return fig
            elif geography_type == 'county':
                # For county fallback, we need to load and filter GeoJSON data
                print(f"🗺️  Loading county GeoJSON for fallback choropleth...")
                
                # Load county GeoJSON
                county_geojson = self.tiger_loader.load_geojson('county', state_fips)
                if not county_geojson or 'features' not in county_geojson:
                    print(f"⚠️  Could not load county GeoJSON for fallback")
                    return self._create_bar_chart(df, config, geography_type, state_fips)
                
                # Filter to specific state
                state_fips_str = str(state_fips).zfill(2)
                filtered_features = []
                for feature in county_geojson['features']:
                    if 'properties' in feature and 'STATE' in feature['properties']:
                        if str(feature['properties']['STATE']) == state_fips_str:
                            filtered_features.append(feature)
                
                if not filtered_features:
                    print(f"⚠️  No counties found for state {state_fips_str}")
                    return self._create_bar_chart(df, config, geography_type, state_fips)
                
                county_geojson['features'] = filtered_features
                print(f"✅ Filtered to {len(filtered_features)} counties for state {state_fips_str}")
                
                # Prepare data with GEOID
                df_copy = df.copy()
                if 'state' in df_copy.columns and 'county' in df_copy.columns:
                    df_copy['geoid'] = df_copy['state'].astype(str).str.zfill(2) + df_copy['county'].astype(str).str.zfill(3)
                    location_col = 'geoid'
                else:
                    location_col = df_copy.columns[1]
                
                # Get map center for the state
                center_lat, center_lon = self.tiger_loader.get_map_center('county', state_fips)
                zoom = self.tiger_loader.get_zoom_level('county', len(filtered_features))
                
                # Determine the correct featureidkey for fallback choropleth
                fallback_featureidkey = "properties.GEOID"  # Default
                if county_geojson['features']:
                    sample_feature = county_geojson['features'][0]
                    if 'properties' in sample_feature:
                        if 'GEO_ID' in sample_feature['properties']:
                            fallback_featureidkey = "properties.GEO_ID"
                        elif 'GEOID' in sample_feature['properties']:
                            fallback_featureidkey = "properties.GEOID"
                        elif 'id' in sample_feature:
                            fallback_featureidkey = "id"
                
                print(f"🔍 Using fallback featureidkey: {fallback_featureidkey}")
                
                # Create choropleth with filtered GeoJSON
                fig = px.choropleth_mapbox(
                    df_copy,
                    geojson=county_geojson,
                    locations=location_col,
                    featureidkey=fallback_featureidkey,
                    color=config.y or config.color,
                    title=config.title,
                    color_continuous_scale=config.color_scheme,
                    mapbox_style="carto-positron",
                    zoom=zoom,
                    center={"lat": center_lat, "lon": center_lon},
                    opacity=0.7,
                    width=config.width,
                    height=config.height
                )
                
                return fig
            elif geography_type in ['state legislative district (upper chamber)', 'state legislative district (lower chamber)']:
                # State legislative districts now have TIGER2024 support
                print(f"Creating choropleth for {geography_type} with TIGER2024 boundaries")
                return self._create_choropleth_map(df, config, geography_type, state_fips)
            elif geography_type in ['tract', 'block group']:
                # For census tracts and block groups, create a robust choropleth solution
                print(f"Creating robust choropleth for {geography_type}")
                try:
                    # Strategy 1: Try to load tract GeoJSON directly
                    tract_geojson = self.tiger_loader.load_geojson(geography_type, state_fips)
                    if tract_geojson and 'features' in tract_geojson and len(tract_geojson['features']) > 0:
                        print(f"✅ Successfully loaded {len(tract_geojson['features'])} {geography_type} features")
                        
                        # Create proper tract choropleth
                        df_copy = df.copy()
                        
                        # Extract tract identifiers from the data
                        if 'tract' in df_copy.columns:
                            # Create proper tract ID for matching
                            df_copy['tract_id'] = df_copy['tract'].astype(str).str.zfill(6)
                            location_col = 'tract_id'
                        elif 'TRACT' in df_copy.columns:
                            df_copy['tract_id'] = df_copy['TRACT'].astype(str).str.zfill(6)
                            location_col = 'tract_id'
                        else:
                            # Use the first geographic column
                            geo_cols = [col for col in df_copy.columns if any(
                                geo_term in col.lower() for geo_term in ['tract', 'fips', 'geoid']
                            )]
                            location_col = geo_cols[0] if geo_cols else df_copy.columns[1]
                        
                        # Get map center and zoom
                        center_lat, center_lon = self.tiger_loader.get_map_center(geography_type, state_fips)
                        zoom = self.tiger_loader.get_zoom_level(geography_type, len(tract_geojson['features']))
                        
                        # Create choropleth with tract boundaries
                        fig = px.choropleth_mapbox(
                            df_copy,
                            geojson=tract_geojson,
                            locations=location_col,
                            featureidkey="properties.GEOID",
                            color=config.y or config.color,
                            title=config.title,
                            color_continuous_scale=config.color_scheme,
                            mapbox_style="carto-positron",
                            zoom=zoom,
                            center={"lat": center_lat, "lon": center_lon},
                            opacity=0.7,
                            width=config.width,
                            height=config.height
                        )
                        
                        return fig
                    
                    # Strategy 2: Fallback to county boundaries with proper data aggregation
                    print(f"⚠️  TIGER/Line {geography_type} failed, using county boundaries with data aggregation")
                    county_geojson = self.tiger_loader.load_geojson('county', state_fips)
                    if county_geojson and 'features' in county_geojson:
                        # Filter to the specific state
                        state_fips_str = str(state_fips).zfill(2)
                        filtered_features = []
                        for feature in county_geojson['features']:
                            if 'properties' in feature and 'STATE' in feature['properties']:
                                if str(feature['properties']['STATE']) == state_fips_str:
                                    filtered_features.append(feature)
                        
                        if filtered_features:
                            county_geojson['features'] = filtered_features
                            print(f"✅ Using {len(filtered_features)} counties as base for {geography_type}")
                            
                            # Create county-level aggregation of tract data
                            df_copy = df.copy()
                            
                            # Extract county information from tract data
                            # Census tract names often include county information
                            if 'NAME' in df_copy.columns:
                                # Extract county from tract names (e.g., "Census Tract 1, Washington County, DC")
                                df_copy['county_extracted'] = df_copy['NAME'].str.extract(r', ([^,]+), [A-Z]{2}$')
                                if df_copy['county_extracted'].notna().any():
                                    location_col = 'county_extracted'
                                else:
                                    # Try to extract from the end of the name
                                    df_copy['county_extracted'] = df_copy['NAME'].str.extract(r'([^,]+), [A-Z]{2}$')
                                    location_col = 'county_extracted'
                            else:
                                # Use the first geographic column as fallback
                                geo_cols = [col for col in df_copy.columns if any(
                                    geo_term in col.lower() for geo_term in ['county', 'state', 'district']
                                )]
                                location_col = geo_cols[0] if geo_cols else df_copy.columns[1]
                            
                            # Get map center for the state
                            center_lat, center_lon = self.tiger_loader.get_map_center('county', state_fips)
                            zoom = self.tiger_loader.get_zoom_level('county', len(filtered_features))
                            
                            # Create choropleth with county boundaries
                            fig = px.choropleth_mapbox(
                                df_copy,
                                geojson=county_geojson,
                                locations=location_col,
                                featureidkey="properties.GEOID",
                                color=config.y or config.color,
                                title=f"{config.title} (County-level aggregation)",
                                color_continuous_scale=config.color_scheme,
                                mapbox_style="carto-positron",
                                zoom=zoom,
                                center={"lat": center_lat, "lon": center_lon},
                                opacity=0.7,
                                width=config.width,
                                height=config.height
                            )
                            
                            return fig
                        else:
                            print(f"⚠️  No counties found for state {state_fips_str}")
                            return self._create_bar_chart(df, config, geography_type, state_fips)
                    else:
                        print(f"⚠️  Could not load county GeoJSON for fallback")
                        return self._create_bar_chart(df, config, geography_type, state_fips)
                except Exception as e:
                    print(f"⚠️  Error creating robust {geography_type} choropleth: {e}")
                    return self._create_bar_chart(df, config, geography_type, state_fips)
            else:
                # Fall back to bar chart for other geographies
                print(f"No built-in map available for {geography_type}, creating bar chart")
                return self._create_bar_chart(df, config, geography_type, state_fips)
                
        except Exception as e:
            print(f"Error creating fallback choropleth: {e}")
            return self._create_bar_chart(df, config, geography_type, state_fips)
    
    def _create_bubble_map(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a bubble map."""
        try:
            # This would require lat/lon coordinates
            # For now, fall back to scatter plot
            print("Bubble map requires coordinate data, creating scatter plot instead")
            return self._create_bubble_chart(df, config, geography_type, state_fips)
        except Exception as e:
            print(f"Error creating bubble map: {e}")
            return None
    
    def _create_dot_density_map(self, df: pd.DataFrame, config: ChartConfiguration, geography_type: str, state_fips: str) -> go.Figure:
        """Create a dot density map."""
        try:
            # This would require coordinate data and special processing
            # For now, fall back to scatter plot
            print("Dot density map requires coordinate data, creating scatter plot instead")
            return self._create_scatter_plot(df, config, geography_type, state_fips)
        except Exception as e:
            print(f"Error creating dot density map: {e}")
            return None