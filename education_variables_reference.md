# 🎓 Education Variables Reference

## Overview
The Census ACS 2023 5-year estimates contain **625 education-related variables** covering various aspects of educational attainment, enrollment, and outcomes.

## 📚 Major Education Categories

### 1. Educational Attainment (Most Common)
- **Total Population 25 Years and Over by Educational Attainment**
- **Educational Attainment by Sex**
- **Educational Attainment by Age**
- **Educational Attainment by Race/Ethnicity**
- **Educational Attainment by Employment Status**

### 2. School Enrollment
- **School Enrollment by Level (Elementary, High School, College)**
- **School Enrollment by Age**
- **School Enrollment by Sex**
- **Public vs Private School Enrollment**

### 3. College & University
- **College Enrollment by Type (Public, Private)**
- **Graduate School Enrollment**
- **College Enrollment by Age**
- **College Enrollment by Sex**

### 4. Field of Study
- **Field of Bachelor's Degree**
- **Field of Graduate Degree**
- **Major Field of Study by Sex**
- **Major Field of Study by Race/Ethnicity**

### 5. Educational Outcomes
- **Educational Attainment by Income**
- **Educational Attainment by Poverty Status**
- **Educational Attainment by Employment**
- **Educational Attainment by Health Insurance**

## 🔍 Popular Education Variables

### Basic Educational Attainment
- `B15003_001E` - Total Population 25 Years and Over
- `B15003_002E` - No schooling completed
- `B15003_003E` - Nursery to 4th grade
- `B15003_004E` - 5th and 6th grade
- `B15003_005E` - 7th and 8th grade
- `B15003_006E` - 9th grade
- `B15003_007E` - 10th grade
- `B15003_008E` - 11th grade
- `B15003_009E` - 12th grade, no diploma
- `B15003_010E` - High school graduate (includes equivalency)
- `B15003_011E` - Some college, less than 1 year
- `B15003_012E` - Some college, 1 or more years, no degree
- `B15003_013E` - Associate's degree
- `B15003_014E` - Bachelor's degree
- `B15003_015E` - Master's degree
- `B15003_016E` - Professional school degree
- `B15003_017E` - Doctorate degree

### School Enrollment
- `B14001_001E` - Total Population 3 Years and Over Enrolled in School
- `B14001_002E` - Enrolled in nursery school, preschool
- `B14001_003E` - Enrolled in kindergarten
- `B14001_004E` - Enrolled in grade 1 to grade 4
- `B14001_005E` - Enrolled in grade 5 to grade 8
- `B14001_006E` - Enrolled in grade 9 to grade 12
- `B14001_007E` - Enrolled in college, undergraduate years
- `B14001_008E` - Enrolled in graduate or professional school

### Field of Study
- `B15011_001E` - Total Population 25 Years and Over
- `B15011_002E` - Science and Engineering
- `B15011_003E` - Science and Engineering Related Fields
- `B15011_004E` - Business
- `B15011_005E` - Education
- `B15011_006E` - Arts, Humanities and Others
- `B15011_007E` - Other Fields

## 💡 Example Queries

### Basic Educational Attainment
- "Show me educational attainment for counties in California"
- "What's the percentage of college graduates by state"
- "Give me high school graduation rates for congressional districts"

### School Enrollment
- "Show me school enrollment by grade level for counties in Texas"
- "What's the college enrollment rate by state"
- "Give me public vs private school enrollment for metropolitan areas"

### Field of Study
- "Show me college majors by field of study for states"
- "What's the distribution of STEM degrees by congressional district"
- "Give me business degree holders by county"

### Educational Outcomes
- "Show me income by educational attainment for counties"
- "What's the employment rate by education level for states"
- "Give me poverty rates by educational attainment for metropolitan areas"

## 🔧 Using in Queries

You can use these variables in natural language queries:

1. **Direct Variable Reference**: "Show me B15003_014E (bachelor's degree) for counties in California"
2. **Concept-Based**: "Give me college graduation rates for congressional districts in New York"
3. **Outcome-Based**: "Show me income levels by education for metropolitan areas in Florida"

## 📊 Data Availability

Education variables are available for all standard Census geographies:
- **States**: All 50 states + DC
- **Counties**: All 3,000+ counties
- **Congressional Districts**: All 435 districts
- **State Legislative Districts**: Available in most states
- **Metropolitan Areas**: All MSAs
- **Census Tracts**: All tracts (where population allows)

## 🎯 Tips for Effective Queries

1. **Be Specific**: "college graduates" vs "education"
2. **Specify Geography**: Always include the geographic level
3. **Use Common Terms**: "bachelor's degree", "high school", "college enrollment"
4. **Combine with Demographics**: "education by race", "college by age"
5. **Focus on Outcomes**: "income by education", "employment by degree"

## 📈 Sample Results

When you query education data, you'll typically get:
- **Total counts** for each education level
- **Percentages** of population with each attainment level
- **Breakdowns** by age, sex, race, etc.
- **Comparisons** across geographies

This makes it easy to analyze educational patterns and outcomes across different regions and demographic groups. 