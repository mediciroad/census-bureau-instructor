"""
Pydantic models for visualization components.
"""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field

class VisualizationRecommendation(BaseModel):
    """LLM recommendation for data visualization."""
    
    chart_type: Literal[
        'bar', 'grouped_bar', 'stacked_bar', 'horizontal_bar',
        'line', 'multi_line', 'area', 'stacked_area',
        'scatter', 'bubble', 'histogram', 'box',
        'pie', 'donut', 'radial', 'polar',
        'choropleth', 'bubble_map', 'dot_density_map',
        'heatmap', 'treemap', 'sunburst'
    ] = Field(description="Primary recommended chart type")
    
    confidence: float = Field(ge=0, le=1, description="Confidence score for recommendation")
    
    reasoning: str = Field(description="Explanation for why this chart type was chosen")
    
    alternatives: List[str] = Field(
        default_factory=list,
        description="Alternative chart types that could work"
    )
    
    is_geographic: bool = Field(
        default=False,
        description="Whether this is a geographic visualization"
    )
    
    x_column: Optional[str] = Field(default=None, description="Recommended X-axis column")
    y_column: Optional[str] = Field(default=None, description="Recommended Y-axis column")
    color_column: Optional[str] = Field(default=None, description="Column for color encoding")
    size_column: Optional[str] = Field(default=None, description="Column for size encoding")
    
    title: str = Field(description="Suggested chart title")
    
    geographic_level: Optional[str] = Field(
        default=None,
        description="Geographic level for mapping (state, county, tract, etc.)"
    )

class DataCharacteristics(BaseModel):
    """Analysis of data characteristics for visualization."""
    
    row_count: int = Field(description="Number of data rows")
    column_count: int = Field(description="Number of data columns")
    
    numeric_columns: List[str] = Field(description="Columns with numeric data")
    categorical_columns: List[str] = Field(description="Columns with categorical data")
    geographic_columns: List[str] = Field(description="Columns with geographic identifiers")
    
    has_geographic_data: bool = Field(description="Whether data includes geographic identifiers")
    has_temporal_data: bool = Field(description="Whether data includes time-based information")
    has_hierarchical_data: bool = Field(description="Whether data has hierarchical structure")
    has_group_data: bool = Field(default=False, description="Whether data contains multiple variables from same Census group (e.g., B12006)")
    
    primary_metric: Optional[str] = Field(description="Main quantitative column")
    geographic_level: Optional[str] = Field(description="Level of geographic aggregation")
    
    data_summary: Dict[str, Any] = Field(description="Statistical summary of key columns")

class ChartConfiguration(BaseModel):
    """Configuration for generating a specific chart."""
    
    chart_type: str = Field(description="Type of chart to generate")
    
    x: Optional[str] = Field(default=None, description="X-axis column")
    y: Optional[str] = Field(default=None, description="Y-axis column") 
    color: Optional[str] = Field(default=None, description="Color grouping column")
    size: Optional[str] = Field(default=None, description="Size encoding column")
    facet_col: Optional[str] = Field(default=None, description="Column for faceting")
    facet_row: Optional[str] = Field(default=None, description="Row faceting column")
    
    title: str = Field(description="Chart title")
    x_title: Optional[str] = Field(default=None, description="X-axis title")
    y_title: Optional[str] = Field(default=None, description="Y-axis title")
    
    width: int = Field(default=800, description="Chart width in pixels")
    height: int = Field(default=600, description="Chart height in pixels")
    
    color_scheme: str = Field(default="viridis", description="Color scheme for the chart")
    
    additional_params: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional parameters for specific chart types"
    )

class GeographicVisualizationConfig(BaseModel):
    """Configuration for geographic visualizations."""
    
    map_type: Literal['choropleth', 'bubble_map', 'dot_density'] = Field(
        description="Type of geographic visualization"
    )
    
    geographic_level: str = Field(description="Geographic level (state, county, tract, etc.)")
    state_fips: Optional[str] = Field(default=None, description="State FIPS code for filtering")
    
    geojson_url: Optional[str] = Field(default=None, description="URL to GeoJSON data")
    location_column: str = Field(description="Column with geographic identifiers")
    value_column: str = Field(description="Column with values to visualize")
    
    zoom_level: Optional[int] = Field(default=None, description="Initial zoom level")
    center_lat: Optional[float] = Field(default=None, description="Map center latitude")
    center_lon: Optional[float] = Field(default=None, description="Map center longitude")
    
    title: str = Field(description="Map title")
    color_scale: str = Field(default="viridis", description="Color scale for values")