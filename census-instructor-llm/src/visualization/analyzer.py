"""
Data analyzer for determining optimal visualization types using LLM.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llm.factory import LLMFactory
from .models import DataCharacteristics, VisualizationRecommendation

class DataAnalyzer:
    """Analyzes Census data and recommends optimal visualizations using LLM."""
    
    def __init__(self):
        """Initialize the analyzer with LLM client."""
        self.llm = LLMFactory.create_provider()
        
        # Geographic column patterns
        self.geographic_patterns = [
            'state', 'county', 'tract', 'block group', 'congressional district',
            'state legislative district', 'place', 'fips', 'geoid', 'geocode'
        ]
        
        # Common Census variable patterns
        self.census_patterns = {
            'population': ['B01003', 'total population', 'population'],
            'income': ['B19013', 'B19001', 'median income', 'household income'],
            'unemployment': ['B23025', 'unemployment', 'labor force'],
            'housing': ['B25001', 'B25003', 'housing units', 'tenure'],
            'education': ['B15003', 'B15002', 'educational attainment'],
            'poverty': ['B17001', 'poverty', 'below poverty'],
            'race': ['B02001', 'B03002', 'race', 'ethnicity', 'hispanic'],
            'age': ['B01001', 'age', 'median age']
        }
    
    def analyze_data(self, df: pd.DataFrame, original_query: str, geography_type: str) -> DataCharacteristics:
        """
        Analyze dataframe characteristics for visualization recommendations.
        
        Args:
            df: Census data DataFrame
            original_query: Original user query for context
            geography_type: Geographic level of the data
            
        Returns:
            DataCharacteristics object
        """
        # Basic data info
        row_count = len(df)
        column_count = len(df.columns)
        
        # Categorize columns
        numeric_columns = []
        categorical_columns = []
        geographic_columns = []
        
        for col in df.columns:
            col_lower = col.lower()
            
            # Check if geographic
            if any(pattern in col_lower for pattern in self.geographic_patterns):
                geographic_columns.append(col)
                categorical_columns.append(col)
            # Check if numeric
            elif df[col].dtype in ['int64', 'float64', 'int32', 'float32']:
                # Skip FIPS codes and ID columns even if numeric
                if not any(pattern in col_lower for pattern in ['fips', 'id', 'code', 'geoid']):
                    numeric_columns.append(col)
            else:
                categorical_columns.append(col)
        
        # Detect data characteristics
        has_geographic_data = len(geographic_columns) > 0 or geography_type != 'unknown'
        has_temporal_data = any('year' in col.lower() or 'date' in col.lower() for col in df.columns)
        has_hierarchical_data = len(categorical_columns) > 1
        
        # Detect group variable data (many columns from same Census group)
        has_group_data = False
        group_pattern = r'([BC][0-9]{5})_\d{3}E'
        groups_found = set()
        for col in numeric_columns:
            import re
            match = re.match(group_pattern, col)
            if match:
                groups_found.add(match.group(1))
        
        # If we have 3+ variables from the same group, it's group data
        if len(numeric_columns) >= 3:
            for col in numeric_columns:
                match = re.match(group_pattern, col)
                if match:
                    group_code = match.group(1)
                    same_group_count = sum(1 for c in numeric_columns if c.startswith(group_code))
                    if same_group_count >= 3:
                        has_group_data = True
                        print(f"📊 Detected group data: {same_group_count} variables from group {group_code}")
                        break
        
        # Identify primary metric
        primary_metric = None
        if numeric_columns:
            # Exclude columns that are likely counts/totals for finding primary metric
            metric_candidates = [col for col in numeric_columns if not any(word in col.lower() for word in ['total', 'count', '_001e'])]
            primary_metric = metric_candidates[0] if metric_candidates else numeric_columns[0]
        
        # Generate data summary
        data_summary = {}
        for col in numeric_columns[:5]:  # Limit to first 5 numeric columns
            try:
                data_summary[col] = {
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean()),
                    'null_count': int(df[col].isnull().sum())
                }
            except:
                pass
        
        return DataCharacteristics(
            row_count=row_count,
            column_count=column_count,
            numeric_columns=numeric_columns,
            categorical_columns=categorical_columns,
            geographic_columns=geographic_columns,
            has_geographic_data=has_geographic_data,
            has_temporal_data=has_temporal_data,
            has_hierarchical_data=has_hierarchical_data,
            primary_metric=primary_metric,
            geographic_level=geography_type,
            data_summary=data_summary,
            has_group_data=has_group_data
        )
    
    def recommend_visualizations(
        self, 
        characteristics: DataCharacteristics, 
        original_query: str,
        user_preference: Optional[str] = None
    ) -> List[VisualizationRecommendation]:
        """
        Use LLM to recommend optimal visualizations for the data.
        
        Args:
            characteristics: Data characteristics analysis
            original_query: Original user query for context
            user_preference: Optional user-specified visualization preference
            
        Returns:
            List of visualization recommendations
        """
        # Prepare context for LLM
        context = {
            "original_query": original_query,
            "row_count": characteristics.row_count,
            "column_count": characteristics.column_count,
            "numeric_columns": characteristics.numeric_columns,
            "categorical_columns": characteristics.categorical_columns,
            "geographic_columns": characteristics.geographic_columns,
            "has_geographic_data": characteristics.has_geographic_data,
            "geographic_level": characteristics.geographic_level,
            "primary_metric": characteristics.primary_metric,
            "data_summary": characteristics.data_summary,
            "user_preference": user_preference
        }
        
        system_prompt = """You are a data visualization expert specializing in Census data analysis. 
Your job is to recommend the best visualization types for Census data based on the data characteristics and user intent.

Available Chart Types:
STATISTICAL CHARTS:
- bar: Single category comparisons
- grouped_bar: Multiple categories side-by-side  
- stacked_bar: Parts of a whole
- horizontal_bar: Long category names
- line: Trends over time or ordered values
- multi_line: Multiple trend comparisons
- area/stacked_area: Cumulative values over time
- scatter: Correlation between two variables
- bubble: Three-dimensional relationships
- histogram: Distribution of values
- box: Statistical distribution
- pie/donut: Parts of a whole (max 7 categories)
- heatmap: Matrix of values
- treemap: Hierarchical data
- radial/polar: Circular representations

GEOGRAPHIC CHARTS (when geographic data available):
- choropleth: Color-coded regions by value
- bubble_map: Sized circles on map
- dot_density_map: Point density representation

Guidelines:
1. For geographic data (states, counties, tracts): Prioritize choropleth maps
2. For comparisons between geographic areas: Use bar charts as alternative
3. For time series: Use line charts
4. For categorical breakdowns: Use grouped/stacked bars
5. For distributions: Use histograms or box plots
6. For correlations: Use scatter plots
7. Consider multiple visualizations when data supports different perspectives

Provide 1-3 visualization recommendations, prioritizing the most effective for the data and query."""

        user_prompt = f"""
Data Context: {json.dumps(context, indent=2)}

Based on this Census data analysis, recommend the best visualization types. Consider:
1. The original user query intent
2. Data structure and geographic level  
3. Types of variables (numeric vs categorical)
4. Whether geographic visualization is appropriate
5. User preference if specified

Return your recommendations as a JSON array of objects with this structure:
[
  {{
    "chart_type": "choropleth",
    "confidence": 0.9,
    "reasoning": "Geographic data with state-level aggregation is perfect for choropleth mapping",
    "alternatives": ["bar", "bubble_map"],
    "is_geographic": true,
    "x_column": null,
    "y_column": "B01003_001E", 
    "color_column": "B01003_001E",
    "size_column": null,
    "title": "Population by State",
    "geographic_level": "state"
  }}
]

IMPORTANT: Return ONLY valid JSON, no additional text."""

        try:
            # Try structured completion first, fall back to text parsing
            try:
                # Create messages for structured completion
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
                response = self.llm.structured_completion(
                    messages,
                    response_model=List[VisualizationRecommendation]
                )
                return response
            except AttributeError:
                # Fallback for LLMs without structured completion
                print("⚠️  LLM doesn't support structured completion, using fallback recommendations")
                return self._fallback_recommendations(characteristics, original_query, user_preference)
        except Exception as e:
            print(f"⚠️  LLM visualization recommendation failed: {e}")
            # Fallback to rule-based recommendations
            return self._fallback_recommendations(characteristics, original_query, user_preference)
    
    def _fallback_recommendations(
        self, 
        characteristics: DataCharacteristics, 
        original_query: str,
        user_preference: Optional[str] = None
    ) -> List[VisualizationRecommendation]:
        """
        Fallback rule-based recommendations when LLM fails.
        
        Args:
            characteristics: Data characteristics
            original_query: Original query
            user_preference: Optional user-specified chart type
            
        Returns:
            List of fallback recommendations
        """
        recommendations = []
        
        # Check if user specified a preference
        print(f"🔍 Debug - User preference in fallback: {user_preference}")
        if user_preference:
            print(f"🔍 Debug - Processing user preference: {user_preference}")
            # Handle user preference first
            if user_preference == "scatter_plot" and len(characteristics.numeric_columns) >= 2:
                # Check if this is geographic data - scatter plots don't make sense for geographic data
                if characteristics.has_geographic_data:
                    print(f"⚠️  Warning: User requested scatter plot for geographic data. Recommending choropleth instead.")
                    # For geographic data, override scatter plot with choropleth
                    recommendations.append(VisualizationRecommendation(
                        chart_type="choropleth",
                        confidence=0.85,
                        reasoning=f"Geographic data is better visualized with maps than scatter plots. Using choropleth for {characteristics.geographic_level}.",
                        alternatives=["bar", "scatter", "bubble_map"],
                        is_geographic=True,
                        y_column=characteristics.primary_metric,
                        color_column=characteristics.primary_metric,
                        title=f"{characteristics.primary_metric} by {characteristics.geographic_level}",
                        geographic_level=characteristics.geographic_level
                    ))
                else:
                    # Non-geographic data with multiple numeric columns - scatter plot makes sense
                    recommendations.append(VisualizationRecommendation(
                        chart_type="scatter",
                        confidence=0.9,
                        reasoning=f"User requested scatter plot and data has {len(characteristics.numeric_columns)} numeric columns for correlation analysis",
                        alternatives=["bubble", "line"],
                        is_geographic=False,
                        x_column=characteristics.numeric_columns[0],
                        y_column=characteristics.numeric_columns[1],
                        title=f"Correlation: {characteristics.numeric_columns[0]} vs {characteristics.numeric_columns[1]}"
                    ))
            elif user_preference == "choropleth":
                # User explicitly requested choropleth - try to create it
                if characteristics.has_geographic_data:
                    # Use primary metric if available, otherwise use first numeric column
                    value_column = characteristics.primary_metric or (characteristics.numeric_columns[0] if characteristics.numeric_columns else None)
                    if value_column:
                        recommendations.append(VisualizationRecommendation(
                            chart_type="choropleth",
                            confidence=0.9,
                            reasoning="User requested choropleth map and data has geographic information",
                            alternatives=["bar", "bubble_map"],
                            is_geographic=True,
                            y_column=value_column,
                            color_column=value_column,
                            title=f"{value_column} by {characteristics.geographic_level}",
                            geographic_level=characteristics.geographic_level
                        ))
                    else:
                        # No numeric columns - can't create choropleth
                        print(f"⚠️  Warning: User requested choropleth but no numeric columns available. Using bar chart.")
                        recommendations.append(VisualizationRecommendation(
                            chart_type="bar",
                            confidence=0.7,
                            reasoning="User requested choropleth but no numeric data available. Using bar chart instead.",
                            alternatives=["horizontal_bar"],
                            is_geographic=False,
                            title=f"Data by {characteristics.geographic_level}"
                        ))
                else:
                    # No geographic data - choropleth not possible
                    print(f"⚠️  Warning: User requested choropleth but data is not geographic. Using bar chart.")
                    recommendations.append(VisualizationRecommendation(
                        chart_type="bar",
                        confidence=0.7,
                        reasoning="User requested choropleth but data lacks geographic information. Using bar chart instead.",
                        alternatives=["horizontal_bar", "scatter"],
                        is_geographic=False,
                        x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                        y_column=characteristics.numeric_columns[0] if characteristics.numeric_columns else None,
                        title="Data Overview"
                    ))
            elif user_preference == "bar_chart":
                recommendations.append(VisualizationRecommendation(
                    chart_type="bar",
                    confidence=0.9,
                    reasoning="User requested bar chart",
                    alternatives=["grouped_bar", "horizontal_bar"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level or 'category'}"
                ))
            elif user_preference == "grouped_bar":
                recommendations.append(VisualizationRecommendation(
                    chart_type="grouped_bar",
                    confidence=0.9,
                    reasoning="User requested grouped bar chart",
                    alternatives=["stacked_bar", "bar"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level or 'category'}"
                ))
            elif user_preference == "stacked_bar":
                recommendations.append(VisualizationRecommendation(
                    chart_type="stacked_bar",
                    confidence=0.9,
                    reasoning="User requested stacked bar chart",
                    alternatives=["grouped_bar", "bar"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level or 'category'}"
                ))
            elif user_preference == "horizontal_bar":
                recommendations.append(VisualizationRecommendation(
                    chart_type="horizontal_bar",
                    confidence=0.9,
                    reasoning="User requested horizontal bar chart",
                    alternatives=["bar", "grouped_bar"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level or 'category'}"
                ))
            elif user_preference == "line":
                recommendations.append(VisualizationRecommendation(
                    chart_type="line",
                    confidence=0.9,
                    reasoning="User requested line chart",
                    alternatives=["multi_line", "area"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} over time"
                ))
            elif user_preference == "area":
                recommendations.append(VisualizationRecommendation(
                    chart_type="area",
                    confidence=0.9,
                    reasoning="User requested area chart",
                    alternatives=["stacked_area", "line"],
                    is_geographic=False,
                    x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                    y_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} over time"
                ))
            elif user_preference == "bubble":
                recommendations.append(VisualizationRecommendation(
                    chart_type="bubble",
                    confidence=0.9,
                    reasoning="User requested bubble chart",
                    alternatives=["scatter", "bubble_map"],
                    is_geographic=False,
                    x_column=characteristics.numeric_columns[0] if len(characteristics.numeric_columns) >= 1 else None,
                    y_column=characteristics.numeric_columns[1] if len(characteristics.numeric_columns) >= 2 else characteristics.primary_metric,
                    title=f"Bubble chart of {characteristics.primary_metric}"
                ))
            elif user_preference == "histogram":
                recommendations.append(VisualizationRecommendation(
                    chart_type="histogram",
                    confidence=0.9,
                    reasoning="User requested histogram",
                    alternatives=["box", "bar"],
                    is_geographic=False,
                    y_column=characteristics.primary_metric,
                    title=f"Distribution of {characteristics.primary_metric}"
                ))
            elif user_preference == "box":
                recommendations.append(VisualizationRecommendation(
                    chart_type="box",
                    confidence=0.9,
                    reasoning="User requested box plot",
                    alternatives=["histogram", "violin"],
                    is_geographic=False,
                    y_column=characteristics.primary_metric,
                    title=f"Distribution of {characteristics.primary_metric}"
                ))
            elif user_preference == "pie":
                recommendations.append(VisualizationRecommendation(
                    chart_type="pie",
                    confidence=0.9,
                    reasoning="User requested pie chart",
                    alternatives=["donut", "bar"],
                    is_geographic=False,
                    y_column=characteristics.primary_metric,
                    title=f"Breakdown of {characteristics.primary_metric}"
                ))
            elif user_preference == "donut":
                recommendations.append(VisualizationRecommendation(
                    chart_type="donut",
                    confidence=0.9,
                    reasoning="User requested donut chart",
                    alternatives=["pie", "bar"],
                    is_geographic=False,
                    y_column=characteristics.primary_metric,
                    title=f"Breakdown of {characteristics.primary_metric}"
                ))
            elif user_preference == "bubble_map" and characteristics.has_geographic_data:
                recommendations.append(VisualizationRecommendation(
                    chart_type="bubble_map",
                    confidence=0.9,
                    reasoning="User requested bubble map and data has geographic information",
                    alternatives=["choropleth", "dot_density_map"],
                    is_geographic=True,
                    y_column=characteristics.primary_metric,
                    color_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level}",
                    geographic_level=characteristics.geographic_level
                ))
            elif user_preference == "dot_density_map" and characteristics.has_geographic_data:
                recommendations.append(VisualizationRecommendation(
                    chart_type="dot_density_map",
                    confidence=0.9,
                    reasoning="User requested dot density map and data has geographic information",
                    alternatives=["choropleth", "bubble_map"],
                    is_geographic=True,
                    y_column=characteristics.primary_metric,
                    color_column=characteristics.primary_metric,
                    title=f"{characteristics.primary_metric} by {characteristics.geographic_level}",
                    geographic_level=characteristics.geographic_level
                ))
            else:
                # User preference not supported for this data, fall through to rules
                pass
        
        # Rule 1: Geographic data -> Choropleth (HIGHEST PRIORITY for geographic data)
        if not recommendations and characteristics.has_geographic_data and characteristics.primary_metric:
            recommendations.append(VisualizationRecommendation(
                chart_type="choropleth",
                confidence=0.95,
                reasoning="Geographic data with numeric values is ideal for choropleth mapping",
                alternatives=["bar", "bubble_map"],
                is_geographic=True,
                y_column=characteristics.primary_metric,
                color_column=characteristics.primary_metric,
                title=f"{characteristics.primary_metric} by {characteristics.geographic_level}",
                geographic_level=characteristics.geographic_level
            ))
        
        # Rule 2: Multiple numeric columns (non-geographic) -> Scatter plot for correlation analysis
        elif not recommendations and len(characteristics.numeric_columns) >= 2:
            recommendations.append(VisualizationRecommendation(
                chart_type="scatter", 
                confidence=0.85,
                reasoning="Multiple numeric columns are perfect for correlation analysis with scatter plots",
                alternatives=["bubble", "line"],
                is_geographic=False,
                x_column=characteristics.numeric_columns[0],
                y_column=characteristics.numeric_columns[1],
                title=f"Correlation: {characteristics.numeric_columns[0]} vs {characteristics.numeric_columns[1]}"
            ))
        
        # Rule 3: Multiple numeric columns -> Grouped bar (fallback)
        if not recommendations and len(characteristics.numeric_columns) > 1:
            recommendations.append(VisualizationRecommendation(
                chart_type="grouped_bar", 
                confidence=0.7,
                reasoning="Multiple numeric columns allow for comparison across categories",
                alternatives=["stacked_bar", "line"],
                is_geographic=False,
                x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                y_column=characteristics.numeric_columns[0],
                title=f"Comparison of {', '.join(characteristics.numeric_columns[:3])}"
            ))
        
        # Rule 4: Single metric -> Bar chart
        if not recommendations and characteristics.primary_metric:
            recommendations.append(VisualizationRecommendation(
                chart_type="bar",
                confidence=0.6,
                reasoning="Single metric across categories is well-suited for bar charts",
                alternatives=["horizontal_bar", "pie"],
                is_geographic=False,
                x_column=characteristics.categorical_columns[0] if characteristics.categorical_columns else None,
                y_column=characteristics.primary_metric,
                title=f"{characteristics.primary_metric} by Category"
            ))
        
        return recommendations if recommendations else [
            VisualizationRecommendation(
                chart_type="bar",
                confidence=0.5,
                reasoning="Default bar chart for general data exploration",
                alternatives=["scatter", "heatmap"],
                is_geographic=False,
                title="Data Overview"
            )
        ]