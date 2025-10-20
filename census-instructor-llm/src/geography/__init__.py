"""
Geography resolution system for Census data queries.
Handles location name to FIPS code mapping.
"""

from .resolver import GeographyResolver
from .models import GeographyMatch, GeographyType

__all__ = ["GeographyResolver", "GeographyMatch", "GeographyType"] 