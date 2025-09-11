# 🆓 Free AI Document Research System Setup

## 📋 Requirements
- Python 3.8+
- 4GB RAM minimum (8GB recommended)
- 10GB free disk space for AI models

## 🚀 Quick Setup

### 1. Install Ollama (Free Local AI)

**Windows:**
1. Download from: https://ollama.ai/download
2. Install the executable
3. Open Command Prompt and run:
```cmd
ollama serve
```

**macOS:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve
```

### 2. Download AI Models (Free)

```bash
# Recommended: Llama 3.1 8B (4.7GB download)
ollama pull llama3.1:8b

# Alternative for lower-end systems: Llama 3.1 1B (1.5GB)
ollama pull llama3.1:1b

# Alternative: Mistral 7B (4.1GB)
ollama pull mistral:7b
```

### 3. Setup Python Environment

```bash
# Create project directory
mkdir ai-research-system
cd ai-research-system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 4. Setup MongoDB (Free Options)

**Option A: Local MongoDB**
- Download from: https://www.mongodb.com/try/download/community
- Install and start service

**Option B: MongoDB Atlas (Free 512MB)**
1. Go to: https://www.mongodb.com/atlas
2. Create free account
3. Create free cluster
4. Get connection string
5. Update .env file:
```env
MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
```

### 5. Run the Application

```bash
# Start Ollama (in separate terminal)
ollama serve

# Start backend
python server.py

# The API will be available at: http://localhost:8001
```

## 🔧 Configuration Options

### Model Selection (in .env file):
```env
# High accuracy (requires 8GB RAM)
OLLAMA_MODEL=llama3.1:8b

# Balanced (requires 4GB RAM)
OLLAMA_MODEL=llama3.1:1b

# Code-focused
OLLAMA_MODEL=codellama:7b

# Lightweight
OLLAMA_MODEL=mistral:7b
```

### Performance Tips:
1. **RAM Usage**: 8B models need ~8GB RAM, 1B models need ~4GB
2. **CPU**: More cores = faster inference
3. **Storage**: Models are cached locally (~5GB per model)

## 📊 Expected Performance

### With Ollama + Llama 3.1:
- **Summary Generation**: 10-30 seconds
- **Query Answering**: 5-15 seconds
- **Accuracy**: Very good for scientific content
- **Cost**: $0 (completely free)

### Fallback Mode (No Ollama):
- **Summary Generation**: <1 second (extractive)
- **Query Answering**: <1 second (keyword matching)
- **Accuracy**: Basic but functional
- **Cost**: $0

## 🚨 Troubleshooting

### Ollama Not Working:
1. Check if service is running: `ollama list`
2. Check model downloaded: `ollama list`
3. Test model: `ollama run llama3.1:8b "Hello"`

### Low Memory:
1. Use smaller model: `llama3.1:1b`
2. Close other applications
3. Enable system swap file

### Slow Performance:
1. Use GPU if available (Ollama auto-detects)
2. Reduce model size
3. Limit concurrent requests

## 🎯 Next Steps

1. Start with `llama3.1:1b` for testing
2. Upgrade to `llama3.1:8b` for better quality
3. Try different models for specialized content
4. Monitor system resources and adjust accordingly

## 💡 Model Recommendations

| Use Case | Model | RAM Required | Quality |
|----------|-------|--------------|---------|
| Testing | llama3.1:1b | 4GB | Good |
| Production | llama3.1:8b | 8GB | Excellent |
| Code Analysis | codellama:7b | 8GB | Excellent |
| General Purpose | mistral:7b | 8GB | Very Good |

Your system will work completely offline once models are downloaded!