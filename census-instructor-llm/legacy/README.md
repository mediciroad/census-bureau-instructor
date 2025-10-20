# Legacy Files

This folder contains the original files from the Census Data Query Assistant before the modular architecture was implemented. These files are kept for reference and potential migration purposes.

## 📁 Folder Structure

### `old_models/`
Contains the original Pydantic models and schema definitions:
- `census_pydantic_city.py` - Original city-specific Pydantic models
- `census_pydantic_test.py` - Test file for Pydantic models
- `census_pydantic.py` - Original Pydantic model definitions
- `census_pydantic_schema.py` - Schema generation script
- `models.py` - Original models with geography definitions

### `old_scripts/`
Contains the original Python scripts and shell scripts:
- `geography_api_builder*.py` - Geography API builder versions
- `geography_tester*.py` - Geography testing scripts
- `geography_api_tester.py` - Geography API tester
- `main.py` - Original main script with OpenAI integration
- `main_pipeline.py` - Original pipeline implementation
- `main_faiss_*.py` - FAISS upsert scripts
- `main_pinecone_upsert.py` - Pinecone upsert script
- `prepare_and_upsert.py` - Data preparation script
- `faiss_query.py` - Original FAISS query script
- `faiss_query_build_download.py` - FAISS query build and download
- `faiss_index.sh` - FAISS index creation script
- `faiss_metadata.sh` - FAISS metadata script
- `files_folders.sh` - File and folder management script

### `old_notebooks/`
Contains Jupyter notebooks:
- `faiss_query.ipynb` - FAISS query notebook

### `old_data/`
Contains data files:
- `attendance.csv` - Attendance data
- `geography_examples.csv` - Geography examples

## 🔄 Migration Notes

### What Changed

1. **Modular Architecture**: The new `src/` folder contains a modular architecture with:
   - Abstract interfaces for LLM and search providers
   - Factory patterns for easy provider switching
   - Separated concerns (LLM, search, models, etc.)

2. **Provider Agnostic**: The new architecture supports:
   - Multiple LLM providers (OpenAI, Gemini)
   - Multiple search providers (FAISS, Pinecone)
   - Easy switching between providers

3. **Better Testing**: The new architecture supports:
   - Unit testing of individual components
   - Mock providers for testing
   - Comprehensive test coverage

### Migration Path

To migrate from the old files to the new architecture:

1. **LLM Provider**: Replace direct OpenAI calls with the factory pattern:
   ```python
   # Old way
   from openai import OpenAI
   client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
   
   # New way
   from src.llm import LLMFactory
   llm = LLMFactory.get_default_provider()
   ```

2. **Search Provider**: Replace direct FAISS/Pinecone calls:
   ```python
   # Old way
   import faiss
   index = faiss.read_index("path/to/index")
   
   # New way
   from src.search import SearchFactory
   search = SearchFactory.get_default_provider()
   ```

3. **Models**: Use the new modular models:
   ```python
   # Old way
   from models import CensusAPIQuery
   
   # New way
   from src.models import CensusAPIQuery
   ```

## 🧪 Testing Legacy Code

If you need to test the old code:

```bash
# Test old FAISS query
cd legacy/old_scripts
python faiss_query.py

# Test old geography builder
python geography_api_builder.py

# Test old Pydantic models
cd ../old_models
python census_pydantic_test.py
```

## 📋 Files Not Moved

The following files remain in the root directory as they are still relevant:

- `src/` - New modular architecture
- `data/` - Census data files
- `faiss_indexes/` - FAISS index files
- `faiss_metadata/` - FAISS metadata files
- `fips/` - FIPS code files
- `old_data_struct/` - Old data structure files
- `test_modular_architecture.py` - New test script
- `migration_example.py` - Migration demonstration
- `requirements.txt` - Updated requirements
- `README.md` - Updated documentation
- `env.example` - Environment configuration
- `checklist.md` - Development checklist
- `.gitignore` - Git ignore file

## ⚠️ Important Notes

- **No Breaking Changes**: The new architecture maintains compatibility
- **Gradual Migration**: You can migrate components one at a time
- **Backward Compatibility**: Old scripts can still be run from the legacy folder
- **Documentation**: All new functionality is documented in the main README.md

## 🔮 Future Plans

- [ ] Migrate remaining functionality to the new architecture
- [ ] Add more LLM providers (Claude, etc.)
- [ ] Add more search providers (Weaviate, etc.)
- [ ] Create web interface
- [ ] Add performance monitoring 