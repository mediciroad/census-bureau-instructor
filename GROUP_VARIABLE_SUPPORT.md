# Census Group Variable Support

## Overview

The Census Data Visualization Tool now supports **Census Group Variables** (e.g., B12006) and automatically:
1. Detects when you query a group variable
2. Fetches ALL variables in that group from the Census API
3. Recommends appropriate visualizations for grouped data

## What are Group Variables?

Census variables are organized into groups. For example:
- **B12006** = "Median income in the past 12 months by marital status by sex"
  - Contains 50+ individual variables like:
    - B12006_001E: Total
    - B12006_002E: Never married: Male
    - B12006_003E: Never married: Male: Under $25,000
    - ...and many more

When you query **B12006** (without the _XXX suffix), the system now:
- Recognizes this as a group variable pattern
- Calls the Census API groups endpoint
- Fetches all 50+ variables in that group
- Includes them all in your data

## How It Works

### 1. Group Variable Detection
```
Pattern: B[0-9]{5} or C[0-9]{5} (without _XXXE suffix)
Examples: B12006, C24030, B01001
```

When detected, the system:
```
🎯 Detected group variable: B12006
📊 Fetching group variables from Census API...
✅ Found 54 variables in group B12006
📊 Using 20 variables from group B12006 (limited for performance)
```

### 2. Individual Variable Detection
```
Pattern: B[0-9]{5}_[0-9]{3}E
Examples: B12006_001E, B19013_001E
```

When detected:
```
🎯 Detected specific variables: ['B12006_001E', 'B12006_002E']
```

### 3. Data Analysis
Once the data is fetched, the analyzer:
- Detects if 3+ variables come from the same group
- Sets `has_group_data = True`
- Outputs: `📊 Detected group data: 12 variables from group B12006`

### 4. Visualization Recommendations

For group data, the system prioritizes:

**Best Visualizations for Group Data:**
1. **Grouped Bar Charts** - Compare categories side-by-side
2. **Stacked Bar Charts** - Show composition within categories
3. **Heatmaps** - Show patterns across many variables
4. **Multi-Line Charts** - Track trends across groups
5. **Stacked Area Charts** - Show cumulative patterns

**Not Recommended:**
- Single choropleth maps (unless explicitly requested)
- Simple scatter plots (too many variables)

## Example Queries

### Group Variable Query
```
Compare "B12006" across congressional districts in California
```

**What happens:**
1. Detects `B12006` as group variable
2. Fetches all 54 variables from group B12006
3. Gets data for all California congressional districts
4. Recommends: **Grouped Bar Chart** showing marital status income breakdowns
5. Alternative: Heatmap showing patterns across districts

### Multiple Specific Variables
```
Show B12006_001E, B12006_002E, and B12006_010E for states
```

**What happens:**
1. Detects 3 specific variable codes
2. Fetches only those 3 variables
3. Recommends: **Grouped Bar Chart** comparing the 3 metrics

## Benefits

### ✅ Before (Without Group Support)
- Query: "Compare B12006 across districts"
- Result: Falls back to B01003_001E (total population)
- ❌ Not what user wanted!

### ✅ After (With Group Support)
- Query: "Compare B12006 across districts"
- Result: Fetches all 54 B12006 variables
- ✅ Shows complete marital status by income breakdown!

## Technical Details

### API Endpoint Used
```
https://api.census.gov/data/2023/acs/acs5/groups/{group_code}.json
```

### Variables Retrieved
- Only estimate variables (ending in E)
- Excludes margin of error (M, MA)
- Excludes annotations (EA)
- Limited to first 20 variables for performance

### Code Location
- **Detection**: `census-instructor-llm/src/pipeline/generalized_processor.py`
  - `detect_group_variable()` - Detects B12006 pattern
  - `fetch_group_variables()` - Calls Census API
  - `find_variables_for_query()` - Updated to check for groups first

- **Analysis**: `census-instructor-llm/src/visualization/analyzer.py`
  - `analyze_data()` - Detects group data from column patterns
  - `has_group_data` field added to DataCharacteristics

- **Models**: `census-instructor-llm/src/visualization/models.py`
  - `DataCharacteristics.has_group_data` - Boolean flag

## Common Census Groups

| Group Code | Description | Variables |
|------------|-------------|-----------|
| B01001 | Sex by Age | 49 variables |
| B12006 | Median Income by Marital Status | 54 variables |
| B15003 | Educational Attainment | 25 variables |
| B19001 | Household Income | 17 variables |
| B25001 | Housing Units | 1 variable |
| C24030 | Sex by Industry | 76 variables |

## Testing

Try these test queries:
1. `Compare B12006 across congressional districts in California`
2. `Show B01001 for all states` (age/sex distribution)
3. `Visualize C24030 by county in Texas` (industry breakdown)
4. `Display B15003 across state legislative districts in Washington` (education)

## Notes

- Group variable detection is **case-insensitive** (B12006 or b12006 both work)
- If a group has 100+ variables, only the first 20 are fetched (for API performance)
- Individual variable codes still work as before (B12006_001E)
- Mixed queries work: "Show B12006 and B19013_001E" fetches the group + the specific variable
