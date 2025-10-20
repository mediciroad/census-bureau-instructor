# 🗺️ Comprehensive Geography Types Reference

## Overview
The Census Instructor LLM now supports **40+ geography types** covering all major Census geographies available in the 2023 ACS 5-year estimates.

## 📊 Supported Geography Types

### 🏛️ Administrative Geographies
- **United States** (`us`)
  - Keywords: "united states", "us", "nation", "national"
- **Region** (`region`)
  - Census regions (Northeast, Midwest, South, West)
- **Division** (`division`)
  - Census divisions (9 total)
- **State** (`state`)
  - All 50 states + DC + Puerto Rico
- **County** (`county`)
  - All counties, parishes, boroughs

### 🗳️ Legislative Districts
- **Congressional District** (`congressional district`)
  - Keywords: "congressional district", "house district", "district"
- **State Legislative District (Upper Chamber)** (`state legislative district (upper chamber)`)
  - Keywords: "senate district", "upper chamber", "ward" (for DC)
- **State Legislative District (Lower Chamber)** (`state legislative district (lower chamber)`)
  - Keywords: "house district", "assembly district", "lower chamber"

### 🏘️ Census Geographic Units
- **Census Tract** (`tract`)
  - Keywords: "census tract", "tract"
  - Note: API uses "tract", not "census tract"
- **Block Group** (`block group`)
  - Sub-tract level geography
- **County Subdivision** (`county subdivision`)
  - Townships, towns, etc.
- **Subminor Civil Division** (`subminor civil division`)
  - Smaller administrative units

### 🏙️ Places and Urban Areas
- **Place** (`place`)
  - Keywords: "place", "city", "town", "village", "neighborhood", "suburb", "borough"
- **Consolidated City** (`consolidated city`)
  - Cities that are consolidated with counties
- **Urban Area** (`urban area`)
  - Urbanized areas and urban clusters

### 🌆 Metropolitan and Statistical Areas
- **Metropolitan/Micropolitan Statistical Area** (`metropolitan statistical area/micropolitan statistical area`)
  - Keywords: "metropolitan statistical area", "metropolitan area", "metro area", "msa", "cbsa"
- **Combined Statistical Area** (`combined statistical area`)
  - Keywords: "combined statistical area", "csa"
- **Metropolitan Division** (`metropolitan division`)
  - Subdivisions of large metro areas

### 🎓 School Districts
- **Unified School District** (`school district (unified)`)
  - Keywords: "school district", "unified school district"
- **Elementary School District** (`school district (elementary)`)
  - Keywords: "elementary school district"
- **Secondary School District** (`school district (secondary)`)
  - Keywords: "secondary school district"

### 📮 Specialized Geographies
- **ZIP Code Tabulation Area** (`zip code tabulation area`)
  - Keywords: "zip code", "zip code tabulation area", "zcta"
- **Public Use Microdata Area** (`public use microdata area`)
  - Keywords: "public use microdata area", "puma"

### 🏛️ Tribal Areas
- **American Indian Area/Alaska Native Area/Hawaiian Home Land** (`american indian area/alaska native area/hawaiian home land`)
  - Keywords: "tribal area"
- **Reservation** (`american indian area/alaska native area (reservation or statistical entity only)`)
  - Keywords: "reservation"
- **Tribal Census Tract** (`tribal census tract`)
- **Tribal Block Group** (`tribal block group`)
- **Alaska Native Regional Corporation** (`alaska native regional corporation`)

## 🔄 Smart Fallback System

When a requested geography isn't available, the system uses intelligent fallbacks:

### Geography-Specific Fallbacks:
- **Census Tract** → Block Group → County
- **Metropolitan Area** → Combined Statistical Area → County
- **School Districts** → Unified → Elementary → Secondary → County
- **ZIP Codes** → Census Tract → County
- **Urban Areas** → Place → County
- **Tribal Areas** → Tribal Census Tract → Tribal Block Group → County

### Universal Fallbacks:
All geographies ultimately fall back to: **County → State → US**

## 🎯 Examples

### Working Queries:
```
✅ "Give me population data for zip codes in New York"
   → Generates: for=tract:*&in=state:36 (fallback from ZIP to tract)

✅ "Show me income data for school districts in Texas"  
   → Generates: for=school district (unified):*&in=state:48

✅ "Get unemployment for urban areas in California"
   → Generates: for=place:*&in=state:06 (fallback from urban area to place)

✅ "Show poverty rates for PUMAs in Florida"
   → Generates: for=public use microdata area:*&in=state:12
```

## 🚀 Key Features

1. **Comprehensive Coverage**: Supports all major Census geography types
2. **Smart Mapping**: Maps colloquial terms to official Census API names
3. **Intelligent Fallbacks**: Gracefully handles unavailable geographies
4. **State Validation**: Checks if geography is available in specific states
5. **API Testing**: Validates generated URLs before returning results

This makes the system truly generalized and capable of handling virtually any geographic query for US Census data!