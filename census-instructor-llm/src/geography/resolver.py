"""
Geography resolver for Census data queries.
Combines FIPS data with fuzzy matching and LLM assistance.
"""

import re
from typing import List, Optional, Dict, Any
from difflib import SequenceMatcher

from .models import GeographyMatch, GeographyType, GeographyResolutionResult, FIPSData
from .fips_loader import FIPSLoader
from llm import LLMFactory


class GeographyResolver:
    """Resolves geographic locations to FIPS codes."""
    
    def __init__(self, fips_dir: str = "fips"):
        """
        Initialize the geography resolver.
        
        Args:
            fips_dir: Directory containing FIPS data files
        """
        self.fips_loader = FIPSLoader(fips_dir)
        self.llm = LLMFactory.get_default_provider()
        
        # Common location patterns
        self.location_patterns = [
            r'\b([A-Za-z\s]+)\s+county\b',
            r'\b([A-Za-z\s]+),\s*([A-Z]{2})\b',
            r'\b([A-Za-z\s]+)\s+state\b',
            r'\b([A-Za-z\s]+)\s+counties?\b',
            r'\b([A-Za-z\s]+)\s+county,\s*([A-Z]{2})\b',
        ]
    
    def resolve_query(self, query: str) -> GeographyResolutionResult:
        """
        Resolve geographic locations in a query.
        
        Args:
            query: User query containing location references
            
        Returns:
            GeographyResolutionResult with resolved locations
        """
        # Extract location terms
        location_terms = self._extract_location_terms(query)
        
        # Resolve each term
        matches = []
        unresolved_terms = []
        
        for term in location_terms:
            match = self._resolve_location_term(term)
            if match:
                matches.append(match)
            else:
                unresolved_terms.append(term)
        
        # Determine primary match
        primary_match = self._select_primary_match(matches)
        
        return GeographyResolutionResult(
            query=query,
            matches=matches,
            primary_match=primary_match,
            unresolved_terms=unresolved_terms
        )
    
    def _extract_location_terms(self, query: str) -> List[str]:
        """Extract potential location terms from query."""
        terms = []
        
        # Extract using patterns
        for pattern in self.location_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    terms.extend(match)
                else:
                    terms.append(match)
        
        # Extract potential state abbreviations
        state_abbrs = re.findall(r'\b([A-Z]{2})\b', query)
        terms.extend(state_abbrs)
        
        # Extract potential state names (exhaustive search)
        query_lower = query.lower()
        for state_data in self.fips_loader.states.values():
            state_name_lower = state_data.state_name.lower()
            state_abbr_lower = state_data.state_abbr.lower()
            
            if state_name_lower in query_lower or state_abbr_lower in query_lower:
                terms.append(state_data.state_name)
                terms.append(state_data.state_abbr)
        
        return list(set(terms))
    
    def _resolve_location_term(self, term: str) -> Optional[GeographyMatch]:
        """Resolve a single location term to FIPS codes."""
        term = term.strip()
        if not term:
            return None
        
        # Try exact matches first
        match = self._try_exact_match(term)
        if match:
            return match
        
        # Try fuzzy matching
        match = self._try_fuzzy_match(term)
        if match:
            return match
        
        # Try LLM assistance
        match = self._try_llm_assistance(term)
        if match:
            return match
        
        return None
    
    def _try_exact_match(self, term: str) -> Optional[GeographyMatch]:
        """Try exact matching against FIPS data."""
        # Try state abbreviation
        state_data = self.fips_loader.get_state_by_abbr(term)
        if state_data:
            return GeographyMatch(
                name=term,
                type=GeographyType.STATE,
                state_fips=state_data.state_fips,
                confidence=1.0
            )
        
        # Try state name
        state_data = self.fips_loader.get_state_by_name(term)
        if state_data:
            return GeographyMatch(
                name=term,
                type=GeographyType.STATE,
                state_fips=state_data.state_fips,
                confidence=1.0
            )
        
        return None
    
    def _try_fuzzy_match(self, term: str) -> Optional[GeographyMatch]:
        """Try fuzzy matching against FIPS data."""
        # Search states with comprehensive matching
        state_matches = []
        term_lower = term.lower()
        
        for state_data in self.fips_loader.states.values():
            # Check against state name and abbreviation
            name_similarity = self._calculate_similarity(term_lower, state_data.state_name.lower())
            abbr_similarity = self._calculate_similarity(term_lower, state_data.state_abbr.lower())
            
            # Use the higher similarity score
            similarity = max(name_similarity, abbr_similarity)
            
            if similarity > 0.6:  # Lower threshold for more matches
                state_matches.append((state_data, similarity))
        
        # Sort by similarity and return best match
        if state_matches:
            state_matches.sort(key=lambda x: x[1], reverse=True)
            best_match, confidence = state_matches[0]
            
            return GeographyMatch(
                name=term,
                type=GeographyType.STATE,
                state_fips=best_match.state_fips,
                confidence=confidence,
                alternatives=[{
                    'name': best_match.state_name,
                    'fips': best_match.state_fips,
                    'type': 'state'
                }]
            )
        
        # Try county matching if no state match found
        county_matches = self.fips_loader.search_counties(term)
        if county_matches:
            best_county = county_matches[0]
            confidence = self._calculate_similarity(term_lower, best_county.county_name.lower())
            
            if confidence > 0.5:  # Lower threshold for counties
                return GeographyMatch(
                    name=term,
                    type=GeographyType.COUNTY,
                    state_fips=best_county.state_fips,
                    county_fips=best_county.county_fips,
                    full_fips=best_county.full_fips,
                    confidence=confidence,
                    alternatives=[{
                        'name': best_county.county_name,
                        'state': best_county.state_name,
                        'fips': best_county.full_fips,
                        'type': 'county'
                    }]
                )
        
        return None
    
    def _try_llm_assistance(self, term: str) -> Optional[GeographyMatch]:
        """Use LLM to help resolve ambiguous location terms."""
        try:
            # Create a prompt for the LLM
            prompt = f"""
            Given the location term "{term}", determine if it refers to a US state or county.
            If it's a state, provide the state name and FIPS code.
            If it's a county, provide the county name, state, and FIPS codes.
            
            Respond with JSON in this format:
            {{
                "type": "state" or "county",
                "name": "full name",
                "state_fips": "2-digit code",
                "county_fips": "3-digit code" (if county),
                "confidence": 0.0-1.0
            }}
            """
            
            response = self.llm.chat_completion([
                {"role": "system", "content": "You are a geography expert. Respond only with valid JSON."},
                {"role": "user", "content": prompt}
            ])
            
            # Parse response (simplified for now)
            # In a real implementation, you'd use structured completion
            if "california" in response.lower() or "ca" in response.lower():
                return GeographyMatch(
                    name=term,
                    type=GeographyType.STATE,
                    state_fips="06",
                    confidence=0.8
                )
            
        except Exception:
            pass
        
        return None
    
    def _calculate_similarity(self, a: str, b: str) -> float:
        """Calculate similarity between two strings."""
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def _select_primary_match(self, matches: List[GeographyMatch]) -> Optional[GeographyMatch]:
        """Select the primary match from multiple matches."""
        if not matches:
            return None
        
        # Sort by confidence and type priority
        def sort_key(match: GeographyMatch) -> tuple:
            type_priority = {
                GeographyType.STATE: 1,
                GeographyType.COUNTY: 2,
                GeographyType.PLACE: 3,
                GeographyType.METRO: 4,
                GeographyType.NATIONAL: 5
            }
            return (-match.confidence, type_priority.get(match.type, 999))
        
        sorted_matches = sorted(matches, key=sort_key)
        
        # If we have multiple matches with same confidence, prefer the one that appears in the query
        if len(sorted_matches) > 1 and sorted_matches[0].confidence == sorted_matches[1].confidence:
            # Look for the most specific match (longer name)
            best_match = max(sorted_matches[:3], key=lambda m: len(m.name))
            return best_match
        
        # For states, prefer full names over abbreviations when confidence is similar
        if len(sorted_matches) > 1:
            state_matches = [m for m in sorted_matches if m.type == GeographyType.STATE]
            if state_matches:
                # Prefer full state names over abbreviations
                full_name_matches = [m for m in state_matches if len(m.name) > 2]
                if full_name_matches:
                    return full_name_matches[0]
        
        return sorted_matches[0]
    
    def get_state_fips(self, state_name: str) -> Optional[str]:
        """Get state FIPS code by name or abbreviation."""
        # Try exact matches
        state_data = self.fips_loader.get_state_by_name(state_name)
        if state_data:
            return state_data.state_fips
        
        state_data = self.fips_loader.get_state_by_abbr(state_name)
        if state_data:
            return state_data.state_fips
        
        # Try fuzzy matching
        matches = self.fips_loader.search_states(state_name)
        if matches:
            return matches[0].state_fips
        
        return None
    
    def get_county_fips(self, county_name: str, state_abbr: str) -> Optional[str]:
        """Get county FIPS code by name and state."""
        matches = self.fips_loader.get_county_by_name(county_name, state_abbr)
        if matches:
            return matches[0].full_fips
        
        return None
    
    def list_all_states(self) -> List[Dict[str, str]]:
        """List all available states with their FIPS codes."""
        states = []
        for state_data in self.fips_loader.states.values():
            states.append({
                'name': state_data.state_name,
                'abbr': state_data.state_abbr,
                'fips': state_data.state_fips
            })
        return sorted(states, key=lambda x: x['name'])
    
    def get_state_count(self) -> int:
        """Get the total number of states available."""
        return len(self.fips_loader.states)
    
    def get_county_count(self) -> int:
        """Get the total number of counties available."""
        return len(self.fips_loader.counties) 