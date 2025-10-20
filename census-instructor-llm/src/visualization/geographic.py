"""
Geographic visualization specialist for Census data mapping.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple
import numpy as np

from .tiger_loader import TigerLineLoader
from .models import GeographicVisualizationConfig

class GeographicVisualizer:
    """Specialized geographic visualization handler."""
    
    def __init__(self):
        """Initialize the geographic visualizer."""
        self.tiger_loader = TigerLineLoader()
        
        # Default map configurations
        self.map_configs = {
            'choropleth': {
                'opacity': 0.7,
                'color_scale': 'viridis',
                'line_width': 0.5
            },
            'bubble_map': {
                'size_max': 50,
                'opacity': 0.8,
                'color_scale': 'viridis'
            },
            'dot_density': {
                'dot_size': 3,
                'opacity': 0.6,
                'dots_per_unit': 100
            }
        }
    
    def create_geographic_visualization(
        self,
        df: pd.DataFrame,
        config: GeographicVisualizationConfig,
        state_fips: Optional[str] = None
    ) -> Optional[go.Figure]:
        """
        Create a geographic visualization based on configuration.
        
        Args:
            df: Census data DataFrame
            config: Geographic visualization configuration
            state_fips: Optional state FIPS for filtering
            
        Returns:
            Plotly figure or None if failed
        """
        try:
            if config.map_type == 'choropleth':
                return self._create_choropleth_map(df, config, state_fips)
            elif config.map_type == 'bubble_map':
                return self._create_bubble_map(df, config, state_fips)
            elif config.map_type == 'dot_density':
                return self._create_dot_density_map(df, config, state_fips)
            else:
                print(f"⚠️  Unsupported map type: {config.map_type}")
                return None
                
        except Exception as e:
            print(f"⚠️  Error creating geographic visualization: {e}")
            return None
    
    def _create_choropleth_map(
        self,
        df: pd.DataFrame,
        config: GeographicVisualizationConfig,
        state_fips: Optional[str] = None
    ) -> Optional[go.Figure]:
        """Create a choropleth map with TIGER/Line boundaries."""
        try:
            print(f"🗺️  Creating choropleth map for {config.geographic_level}...")
            
            # Load appropriate GeoJSON data
            geojson_data = self.tiger_loader.load_geojson(
                config.geographic_level, 
                config.state_fips or state_fips
            )
            
            if not geojson_data:
                return self._create_fallback_map(df, config, state_fips)
            
            # Prepare data for mapping
            geojson_prepared, df_prepared = self.tiger_loader.prepare_data_for_mapping(
                df, geojson_data, config.geographic_level, config.value_column
            )
            
            # Determine location column for matching
            location_col = self._find_location_column(df_prepared, config.geographic_level)
            if not location_col:
                print("⚠️  Could not find appropriate location column for mapping")
                return None
            
            # Get map center and zoom
            center_lat, center_lon = self.tiger_loader.get_map_center(
                config.geographic_level, 
                config.state_fips or state_fips
            )
            zoom = config.zoom_level or self.tiger_loader.get_zoom_level(
                config.geographic_level, 
                len(geojson_prepared['features'])
            )
            
            # Create the choropleth map
            fig = px.choropleth_mapbox(
                df_prepared,
                geojson=geojson_prepared,
                locations=location_col,
                color=config.value_column,
                hover_name='NAME' if 'NAME' in df_prepared.columns else location_col,
                hover_data={col: True for col in df_prepared.select_dtypes(include=[np.number]).columns},
                title=config.title,
                color_continuous_scale=config.color_scale,
                mapbox_style="carto-positron",
                zoom=zoom,
                center={"lat": config.center_lat or center_lat, "lon": config.center_lon or center_lon},
                opacity=self.map_configs['choropleth']['opacity'],
                width=800,
                height=600
            )
            
            # Update layout
            fig.update_layout(
                title={
                    'text': config.title,
                    'x': 0.5,
                    'xanchor': 'center'
                },
                font=dict(size=12),
                margin=dict(l=0, r=0, t=50, b=0)
            )
            
            return fig
            
        except Exception as e:
            print(f"⚠️  Error creating choropleth map: {e}")
            return self._create_fallback_map(df, config, state_fips)
    
    def _create_bubble_map(
        self,
        df: pd.DataFrame,
        config: GeographicVisualizationConfig,
        state_fips: Optional[str] = None
    ) -> Optional[go.Figure]:
        """Create a bubble map (requires coordinate data)."""
        try:
            # For now, this is a placeholder since we need lat/lon coordinates
            # In a full implementation, we'd geocode the geographic identifiers
            print("🔄 Bubble maps require coordinate data - falling back to choropleth")
            config.map_type = 'choropleth'
            return self._create_choropleth_map(df, config, state_fips)
            
        except Exception as e:
            print(f"⚠️  Error creating bubble map: {e}")
            return None
    
    def _create_dot_density_map(
        self,
        df: pd.DataFrame,
        config: GeographicVisualizationConfig,
        state_fips: Optional[str] = None
    ) -> Optional[go.Figure]:
        """Create a dot density map."""
        try:
            # This would require more complex processing to distribute dots
            # For now, fall back to choropleth
            print("🔄 Dot density maps require special processing - falling back to choropleth")
            config.map_type = 'choropleth'
            return self._create_choropleth_map(df, config, state_fips)
            
        except Exception as e:
            print(f"⚠️  Error creating dot density map: {e}")
            return None
    
    def _create_fallback_map(
        self,
        df: pd.DataFrame,
        config: GeographicVisualizationConfig,
        state_fips: Optional[str] = None
    ) -> Optional[go.Figure]:
        """Create fallback map using built-in Plotly geographies."""
        try:
            print(f"🔄 Creating fallback map for {config.geographic_level}")
            
            if config.geographic_level == 'state':
                # Use built-in US states
                state_col = self._find_state_column(df)
                if state_col:
                    fig = px.choropleth(
                        df,
                        locations=state_col,
                        color=config.value_column,
                        locationmode='USA-states',
                        title=config.title,
                        color_continuous_scale=config.color_scale,
                        scope='usa'
                    )
                    return fig
                    
            elif config.geographic_level == 'county':
                # Use built-in counties with FIPS
                df_copy = df.copy()
                
                # Create proper 5-digit FIPS codes for county mapping
                if 'state' in df.columns and 'county' in df.columns:
                    df_copy['fips'] = df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(3)
                else:
                    # Try to find existing FIPS column
                    fips_col = self._find_fips_column(df)
                    if fips_col:
                        df_copy['fips'] = df[fips_col].astype(str).str.zfill(5)
                    else:
                        print("⚠️  No FIPS data found for county mapping")
                        return None
                
                fig = px.choropleth(
                    df_copy,
                    locations='fips',
                    color=config.value_column,
                    locationmode='USA-counties',
                    title=config.title,
                    color_continuous_scale=config.color_scale,
                    scope='usa'
                )
                return fig
            
            # If no built-in map available, return None
            print(f"⚠️  No fallback map available for {config.geographic_level}")
            return None
            
        except Exception as e:
            print(f"⚠️  Error creating fallback map: {e}")
            return None
    
    def _find_location_column(self, df: pd.DataFrame, geography_type: str) -> Optional[str]:
        """Find the appropriate location column for the geography type."""
        # Check for FIPS-related columns first
        fips_columns = [col for col in df.columns if 'fips' in col.lower() or 'geoid' in col.lower()]
        if fips_columns:
            return fips_columns[0]
        
        # Check for geography-specific columns
        geography_columns = [col for col in df.columns if geography_type.replace(' ', '').lower() in col.lower()]
        if geography_columns:
            return geography_columns[0]
        
        # Check for common geographic identifiers
        geo_patterns = ['state', 'county', 'tract', 'district', 'place']
        for pattern in geo_patterns:
            matching_cols = [col for col in df.columns if pattern in col.lower()]
            if matching_cols:
                return matching_cols[0]
        
        # Default to second column (often a geographic identifier)
        if len(df.columns) > 1:
            return df.columns[1]
        
        return None
    
    def _find_state_column(self, df: pd.DataFrame) -> Optional[str]:
        """Find state column for built-in state maps."""
        state_patterns = ['state', 'st', 'state_fips', 'state_code']
        for pattern in state_patterns:
            matching_cols = [col for col in df.columns if pattern in col.lower()]
            if matching_cols:
                return matching_cols[0]
        return None
    
    def _find_fips_column(self, df: pd.DataFrame) -> Optional[str]:
        """Find FIPS column for built-in county maps."""
        fips_patterns = ['fips', 'county_fips', 'geoid', 'county']
        for pattern in fips_patterns:
            matching_cols = [col for col in df.columns if pattern in col.lower()]
            if matching_cols:
                return matching_cols[0]
        return None
    
    def get_supported_geographies(self) -> List[str]:
        """Get list of supported geographic levels for mapping."""
        return list(self.tiger_loader.geography_layers.keys())
    
    def validate_geographic_data(self, df: pd.DataFrame, geography_type: str) -> Dict[str, Any]:
        """
        Validate if the DataFrame is suitable for geographic visualization.
        
        Args:
            df: Census data DataFrame
            geography_type: Geographic level
            
        Returns:
            Validation results dictionary
        """
        result = {
            'is_valid': False,
            'has_location_column': False,
            'has_numeric_data': False,
            'location_column': None,
            'numeric_columns': [],
            'issues': []
        }
        
        try:
            # Check for location column
            location_col = self._find_location_column(df, geography_type)
            if location_col:
                result['has_location_column'] = True
                result['location_column'] = location_col
            else:
                result['issues'].append("No geographic identifier column found")
            
            # Check for numeric data
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                result['has_numeric_data'] = True
                result['numeric_columns'] = numeric_cols
            else:
                result['issues'].append("No numeric columns found for visualization")
            
            # Check if geography type is supported
            if geography_type not in self.get_supported_geographies():
                result['issues'].append(f"Geography type '{geography_type}' not supported for mapping")
            
            # Overall validation
            result['is_valid'] = (
                result['has_location_column'] and 
                result['has_numeric_data'] and 
                len(result['issues']) == 0
            )
            
        except Exception as e:
            result['issues'].append(f"Validation error: {str(e)}")
        
        return result