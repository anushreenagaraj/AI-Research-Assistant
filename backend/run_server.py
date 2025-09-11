import uvicorn
import os
import sys
from pathlib import Path
import requests
import time
from dotenv import load_dotenv


def check_ollama_status():
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama is running and ready!")
            models = response.json().get('models', [])
            if models:
                print(f"📦 Available models: {[model['name'] for model in models]}")
            else:
                print("⚠️  No models downloaded. Run: ollama pull llama3.1:8b")
            return True
    except requests.exceptions.RequestException:
        print("❌ Ollama is not running!")
        print("📋 To start Ollama:")
        print("   1. Open new terminal")
        print("   2. Run: ollama serve")
        print("   3. Download model: ollama pull llama3.1:8b")
        print("   4. Then restart this server")
        return False

def check_mongodb_status():
    """Check if MongoDB is accessible"""
    try:
        from pymongo import MongoClient
        mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        client = MongoClient(mongo_url, serverSelectionTimeoutMS=3000)
        client.server_info()
        print("✅ MongoDB is connected!")
        return True
    except Exception as e:
        print("❌ MongoDB connection failed!")
        print("📋 To fix MongoDB:")
        print("   - Local: Install and start MongoDB service")
        print("   - Cloud: Use MongoDB Atlas free tier")
        print(f"   - Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Starting AI Document Research System ")
    print("=" * 60)
    
    # Load environment variables
    env_file = Path(".env")
    if env_file.exists():
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ Environment variables loaded")
    else:
        print("⚠️  .env file not found, using defaults")
    
    print("\
🔍 Checking system status...")
    
    # Check dependencies
    ollama_ok = check_ollama_status()
    mongodb_ok = check_mongodb_status()
    
    if not mongodb_ok:
        print("\
❌ Cannot start without MongoDB. Please fix MongoDB connection first.")
        sys.exit(1)
    
    if not ollama_ok:
        print("\
⚠️  Starting without Ollama (will use fallback mode)")
        print("   📝 Summary: Simple extractive summaries")
        print("   🔍 Queries: Keyword-based matching")
        print("   💡 For AI features, install and start Ollama")
    
    print("\
" + "=" * 60)
    print("🎯 Starting server on http://localhost:8001")
    print("📖 API docs: http://localhost:8001/docs")
    print("🏥 Health check: http://localhost:8001/api/health")
    print("=" * 60)
    
    # Change to backend directory if it exists
    backend_dir = Path("backend")
    if backend_dir.exists():
        os.chdir(backend_dir)
    
    # Run the server
    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )