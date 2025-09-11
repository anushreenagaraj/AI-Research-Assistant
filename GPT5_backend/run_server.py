import uvicorn
import os
from pathlib import Path

if __name__ == "__main__":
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