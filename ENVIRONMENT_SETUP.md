# Census Data Query Assistant - Environment Setup Guide

## 🔑 Required API Keys

To use the Census Data Query Assistant, you need at least one API key:

### **Essential (Required for LLM functionality)**
- **Google Gemini API Key** - Get free from [Google AI Studio](https://makersuite.google.com/app/apikey)

### **Optional (For enhanced features)**
- **OpenAI API Key** - Alternative LLM provider from [OpenAI Platform](https://platform.openai.com/api-keys)
- **Pinecone API Key** - For cloud-based vector search from [Pinecone](https://app.pinecone.io/)
- **Mapbox API Key** - For enhanced mapping features from [Mapbox](https://www.mapbox.com/)

## 🚀 Quick Start

### 1. **Set up Environment File**
```bash
# Copy the example environment file
cp env.example .env

# Edit the .env file with your API keys
nano .env  # or use your preferred editor
```

### 2. **Add Your API Keys**
Edit the `.env` file and replace the placeholder values:

```env
# Required for basic functionality
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Optional - only if you want to use OpenAI instead
OPENAI_API_KEY=your_openai_api_key_here

# Optional - only if you want cloud-based search
PINECONE_API_KEY=your_pinecone_api_key_here
```

### 3. **Start the Application**
```bash
# Option 1: Use the startup script (recommended)
./start_app.sh

# Option 2: Manual start
export PYTHONPATH="/home/runner/workspace:$PYTHONPATH"
streamlit run streamlit_app_enhanced.py --server.port 8501 --server.address 0.0.0.0
```

### 4. **Access the Application**
Open your browser to: **http://localhost:8501**

## 📋 Environment Variables Reference

### **Core Configuration**
| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LLM_PROVIDER` | No | `gemini` | LLM provider (`gemini` or `openai`) |
| `GEMINI_API_KEY` | **Yes** | - | Google Gemini API key |
| `SEARCH_PROVIDER` | No | `faiss` | Search provider (`faiss` or `pinecone`) |

### **API Keys**
| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | **Yes** | Google Gemini API key for LLM |
| `OPENAI_API_KEY` | No | OpenAI API key (alternative LLM) |
| `PINECONE_API_KEY` | No | Pinecone API key (cloud search) |
| `MAPBOX_API_KEY` | No | Mapbox API key (enhanced maps) |

### **Model Configuration**
| Variable | Default | Description |
|----------|---------|-------------|
| `DEFAULT_LLM_MODEL` | `gemini-2.5-flash` | Gemini model to use |
| `DEFAULT_EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `EMBEDDING_DIMENSION` | `1536` | Embedding vector dimension |

### **Data Paths**
| Variable | Default | Description |
|----------|---------|-------------|
| `DATA_DIR` | `data` | Census data directory |
| `FAISS_INDEX_DIR` | `faiss_indexes` | FAISS index directory |
| `FAISS_META_DIR` | `faiss_metadata` | FAISS metadata directory |

### **Performance Settings**
| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_RECORDS_DISPLAY` | `1000` | Max records in visualizations |
| `MAX_VARIABLES_PER_QUERY` | `5` | Max variables per query |
| `REQUEST_TIMEOUT` | `30` | API request timeout (seconds) |

## 🔧 Troubleshooting

### **Common Issues**

1. **"ModuleNotFoundError: No module named 'src'"**
   ```bash
   # Solution: Set PYTHONPATH
   export PYTHONPATH="/home/runner/workspace:$PYTHONPATH"
   ```

2. **"GEMINI_API_KEY not found"**
   ```bash
   # Solution: Add your API key to .env file
   echo "GEMINI_API_KEY=your_key_here" >> .env
   ```

3. **"Streamlit command not found"**
   ```bash
   # Solution: Install dependencies
   pip install streamlit pandas plotly requests pydantic python-dotenv google-generativeai faiss-cpu numpy geopandas
   ```

4. **"Port 8501 already in use"**
   ```bash
   # Solution: Kill existing processes
   pkill -f streamlit
   # Or use a different port
   streamlit run streamlit_app_enhanced.py --server.port 8502
   ```

### **Getting API Keys**

#### **Google Gemini API Key (Required)**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key
5. Add to your `.env` file: `GEMINI_API_KEY=your_key_here`

#### **OpenAI API Key (Optional)**
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create account
3. Click "Create new secret key"
4. Copy the generated key
5. Add to your `.env` file: `OPENAI_API_KEY=your_key_here`

#### **Pinecone API Key (Optional)**
1. Go to [Pinecone Console](https://app.pinecone.io/)
2. Sign up for free account
3. Go to API Keys section
4. Copy your API key
5. Add to your `.env` file: `PINECONE_API_KEY=your_key_here`

## 🎯 Minimal Setup (Just to get started)

If you want to get the application running quickly with minimal configuration:

```bash
# 1. Create .env file with just the essential key
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env

# 2. Start the application
./start_app.sh
```

## 🔒 Security Notes

- **Never commit your `.env` file** to version control
- **Keep your API keys secure** and don't share them
- **Use environment variables** in production deployments
- **Rotate your API keys** regularly for security

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify your API keys are correct
3. Ensure all dependencies are installed
4. Check the application logs for specific error messages

---

**Happy Census Data Querying!** 📊

