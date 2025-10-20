# Census Data Query Assistant

A modular, AI-powered assistant that converts natural language queries into structured U.S. Census Bureau API requests. Supports multiple LLM providers (OpenAI, Gemini) and search backends (FAISS, Pinecone).

## 🚀 Features

- **Natural Language Processing**: Convert queries like "poverty by race in households in Washington DC" into structured Census API parameters
- **Multi-Provider Support**: Switch between OpenAI and Gemini LLM providers
- **Flexible Search**: Use FAISS for local search or Pinecone for cloud-based search
- **Structured Output**: Type-safe responses using Pydantic models
- **Geography Resolution**: Automatic mapping of location names to FIPS codes
- **Semantic Search**: Vector similarity search for Census variables
- **Modular Architecture**: Easy to test, extend, and maintain

## 📋 Prerequisites

- Python 3.8+
- Google Gemini API key (or OpenAI API key)
- Optional: Pinecone API key for cloud search

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd census-instructor-llm
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## ⚙️ Configuration

Create a `.env` file with your API keys:

```env
# LLM Provider (gemini or openai)
LLM_PROVIDER=gemini

# Gemini API (required for Gemini)
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API (optional, for OpenAI provider)
OPENAI_API_KEY=your_openai_api_key_here

# Search Provider (faiss or pinecone)
SEARCH_PROVIDER=faiss

# Pinecone API (optional, for cloud search)
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=census-variables

# Model Configuration
DEFAULT_LLM_MODEL=gemini-pro
DEFAULT_EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSION=1536

# Data Paths
DATA_DIR=data
FAISS_INDEX_DIR=faiss_indexes
FAISS_META_DIR=faiss_metadata
```

## 🏗️ Architecture

The application uses a modular architecture with clear separation of concerns:

```
src/
├── llm/                    # LLM provider abstractions
│   ├── base.py            # Abstract LLM interface
│   ├── gemini_client.py   # Gemini implementation
│   ├── openai_client.py   # OpenAI implementation
│   └── factory.py         # Provider factory
├── search/                 # Search provider abstractions
│   ├── base.py            # Abstract search interface
│   ├── faiss_search.py    # FAISS implementation
│   ├── pinecone_search.py # Pinecone implementation
│   └── factory.py         # Provider factory
├── models/                 # Pydantic data models
│   ├── census_models.py   # Census API models
│   └── query_models.py    # Query processing models
├── geography/              # Geography resolution
├── pipeline/               # Query processing pipeline
└── utils/                  # Utilities and configuration
```

## 🧪 Testing

Run the test script to verify your setup:

```bash
python test_modular_architecture.py
```

This will test:
- LLM provider initialization
- Search provider setup
- Configuration management
- Census query generation

## 📚 Usage Examples

### Basic Usage

```python
from src.llm import LLMFactory
from src.search import SearchFactory
from src.models import DatasetInfo, GeographyInfo

# Create providers
llm = LLMFactory.get_default_provider()
search = SearchFactory.get_default_provider()

# Process a query
query = "Give me poverty data by race for California counties in 2023"

# Extract dataset info
dataset_info = llm.structured_completion(
    messages=[
        {"role": "system", "content": "Extract dataset information."},
        {"role": "user", "content": query}
    ],
    response_model=DatasetInfo
)

print(f"Dataset: {dataset_info}")
```

### Switching Providers

```python
# Use OpenAI instead of Gemini
llm = LLMFactory.create_provider("openai")

# Use Pinecone instead of FAISS
search = SearchFactory.create_provider("pinecone")
```

### Search Variables

```python
# Search for Census variables
query_vector = llm.embeddings("poverty by race")
results = search.search(
    query_vector=query_vector,
    top_k=10,
    namespace="2023-acs-acs1"
)

for result in results:
    print(f"Variable: {result['code']} - {result['label']}")
```

## 🔄 Migration from OpenAI to Gemini

The modular architecture makes it easy to switch providers:

1. **Update environment variables**:
   ```env
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=your_key_here
   ```

2. **Update code** (minimal changes needed):
   ```python
   # Old OpenAI code
   from openai import OpenAI
   client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
   
   # New modular code
   from src.llm import LLMFactory
   llm = LLMFactory.get_default_provider()  # Uses Gemini by default
   ```

3. **Test the migration**:
   ```bash
   python test_modular_architecture.py
   ```

## 🧪 Testing Framework

The modular architecture supports comprehensive testing:

```python
# Test individual components
def test_llm_provider():
    llm = LLMFactory.create_provider("gemini")
    response = llm.chat_completion([{"role": "user", "content": "Hello"}])
    assert len(response) > 0

def test_search_provider():
    search = SearchFactory.create_provider("faiss")
    stats = search.get_stats()
    assert "index_files" in stats
```

## 📊 Data Structure

The application works with Census data organized by:

- **Year**: 2021, 2023, etc.
- **Dataset**: acs, decennial, etc.
- **Subset**: acs1, acs5, etc.
- **Variables**: Individual Census variables with metadata
- **Geography**: FIPS codes for states, counties, etc.

## 🔧 Development

### Adding New LLM Providers

1. Create a new client class implementing `LLMProvider`
2. Add the provider to `LLMFactory`
3. Update configuration validation

### Adding New Search Providers

1. Create a new search class implementing `SearchProvider`
2. Add the provider to `SearchFactory`
3. Update configuration validation

### Extending Models

1. Add new Pydantic models in `src/models/`
2. Update the pipeline to use new models
3. Add tests for new functionality

## 📈 Performance

- **FAISS**: Fast local search, suitable for development and small datasets
- **Pinecone**: Scalable cloud search, suitable for production
- **Gemini**: Cost-effective alternative to OpenAI
- **OpenAI**: High-quality responses with instructor framework

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the test script output
2. Verify your API keys and configuration
3. Review the error messages for specific issues
4. Open an issue with detailed information

## 🔮 Roadmap

- [ ] Web interface for query input
- [ ] Query caching and optimization
- [ ] Support for more Census datasets
- [ ] Advanced geography resolution
- [ ] Query suggestion system
- [ ] Performance monitoring dashboard 