#!/usr/bin/env python3
"""
Variable explorer utility for Census data discovery.
"""

import json
import re
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class VariableExplorer:
    """Explorer for Census variables to help users discover available data."""
    
    def __init__(self, metadata_file: str = "census-instructor-llm/faiss_metadata/2023-acs-acs5.json"):
        """Initialize with metadata file."""
        self.metadata_file = metadata_file
        self.variables = {}
        self.concepts = defaultdict(list)
        self.categories = {}
        self._load_metadata()
        self._categorize_variables()
    
    def _load_metadata(self):
        """Load variable metadata from JSON file."""
        try:
            with open(self.metadata_file, 'r') as f:
                self.variables = json.load(f)
            
            # Group variables by concept
            for var_id, var_data in self.variables.items():
                concept = var_data.get('concept', 'Unknown')
                self.concepts[concept].append(var_id)
                
        except Exception as e:
            print(f"Error loading metadata: {e}")
            self.variables = {}
    
    def _categorize_variables(self):
        """Categorize variables into major topic areas."""
        self.categories = {
            'Population & Demographics': [],
            'Education': [],
            'Employment & Labor': [],
            'Income & Poverty': [],
            'Housing': [],
            'Transportation': [],
            'Health & Insurance': [],
            'Race & Ethnicity': [],
            'Age & Sex': [],
            'Family & Households': [],
            'Language & Citizenship': [],
            'Disability': [],
            'Computer & Internet': [],
            'Other': []
        }
        
        # Define category keywords
        category_keywords = {
            'Population & Demographics': ['population', 'total population', 'demographics'],
            'Education': ['education', 'school', 'college', 'university', 'degree', 'enrollment', 'attainment'],
            'Employment & Labor': ['employment', 'labor', 'occupation', 'industry', 'workforce', 'unemployed'],
            'Income & Poverty': ['income', 'earnings', 'poverty', 'median', 'money', 'salary'],
            'Housing': ['housing', 'home', 'house', 'tenure', 'mortgage', 'rent', 'units'],
            'Transportation': ['transportation', 'commute', 'vehicle', 'car', 'public transit', 'travel'],
            'Health & Insurance': ['health', 'insurance', 'medical', 'disability', 'healthcare'],
            'Race & Ethnicity': ['race', 'ethnicity', 'hispanic', 'latino', 'black', 'white', 'asian'],
            'Age & Sex': ['age', 'sex', 'male', 'female', 'elderly', 'senior', 'young'],
            'Family & Households': ['family', 'household', 'marital', 'children', 'parent'],
            'Language & Citizenship': ['language', 'citizenship', 'foreign', 'immigrant', 'speak'],
            'Disability': ['disability', 'disabled', 'limitation'],
            'Computer & Internet': ['computer', 'internet', 'technology', 'digital'],
        }
        
        # Categorize each concept
        for concept, var_ids in self.concepts.items():
            concept_lower = concept.lower()
            categorized = False
            
            for category, keywords in category_keywords.items():
                if any(keyword in concept_lower for keyword in keywords):
                    self.categories[category].extend(var_ids)
                    categorized = True
                    break
            
            if not categorized:
                self.categories['Other'].extend(var_ids)
    
    def get_category_summary(self) -> Dict[str, int]:
        """Get count of variables in each category."""
        return {category: len(vars) for category, vars in self.categories.items()}
    
    def get_variables_by_category(self, category: str) -> List[Tuple[str, str]]:
        """Get variables in a specific category with their concepts."""
        var_ids = self.categories.get(category, [])
        return [(var_id, self.variables[var_id].get('concept', 'Unknown')) 
                for var_id in var_ids if var_id in self.variables]
    
    def search_variables(self, query: str) -> List[Tuple[str, str]]:
        """Search variables by concept or variable ID."""
        query_lower = query.lower()
        results = []
        
        for var_id, var_data in self.variables.items():
            concept = var_data.get('concept', '').lower()
            if query_lower in concept or query_lower in var_id.lower():
                results.append((var_id, var_data.get('concept', 'Unknown')))
        
        return results[:50]  # Limit results
    
    def get_variable_details(self, var_id: str) -> Optional[Dict]:
        """Get detailed information about a specific variable."""
        if var_id in self.variables:
            var_data = self.variables[var_id]
            return {
                'id': var_id,
                'concept': var_data.get('concept', 'Unknown'),
                'label': var_data.get('label', 'Unknown'),
                'group': var_data.get('group', 'Unknown'),
                'predicateType': var_data.get('predicateType', 'Unknown'),
                'limit': var_data.get('limit', 0)
            }
        return None
    
    def get_popular_variables(self, limit: int = 20) -> List[Tuple[str, str]]:
        """Get commonly used variables."""
        popular_concepts = [
            'Total Population',
            'Educational Attainment for the Population 25 Years and Over',
            'Median Household Income in the Past 12 Months (in 2023 Inflation-Adjusted Dollars)',
            'Employment Status for the Population 16 Years and Over',
            'Tenure',
            'Race',
            'Sex by Age',
            'Language Spoken at Home for the Population 5 Years and Over'
        ]
        
        results = []
        for concept in popular_concepts:
            if concept in self.concepts:
                var_ids = self.concepts[concept][:3]  # Take first 3 variables from each concept
                for var_id in var_ids:
                    results.append((var_id, concept))
        
        return results[:limit]
    
    def get_education_variables(self) -> List[Tuple[str, str]]:
        """Get all education-related variables."""
        return self.get_variables_by_category('Education')
    
    def get_employment_variables(self) -> List[Tuple[str, str]]:
        """Get all employment-related variables."""
        return self.get_variables_by_category('Employment & Labor')
    
    def get_income_variables(self) -> List[Tuple[str, str]]:
        """Get all income-related variables."""
        return self.get_variables_by_category('Income & Poverty')
    
    def get_housing_variables(self) -> List[Tuple[str, str]]:
        """Get all housing-related variables."""
        return self.get_variables_by_category('Housing')

def test_variable_explorer():
    """Test the variable explorer."""
    explorer = VariableExplorer()
    
    print("📊 Variable Explorer Test")
    print("=" * 50)
    
    # Show category summary
    print("\n📋 Variable Categories:")
    summary = explorer.get_category_summary()
    for category, count in summary.items():
        print(f"• {category}: {count} variables")
    
    # Show education variables
    print(f"\n🎓 Education Variables (showing first 5):")
    education_vars = explorer.get_education_variables()[:5]
    for var_id, concept in education_vars:
        print(f"• {var_id}: {concept}")
    
    # Show popular variables
    print(f"\n⭐ Popular Variables:")
    popular_vars = explorer.get_popular_variables(10)
    for var_id, concept in popular_vars:
        print(f"• {var_id}: {concept}")
    
    # Test search
    print(f"\n🔍 Search Results for 'income':")
    search_results = explorer.search_variables('income')[:5]
    for var_id, concept in search_results:
        print(f"• {var_id}: {concept}")

if __name__ == "__main__":
    test_variable_explorer() 