import uvicorn
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

if __name__ == "__main__":
    print("=================================================================")
    print(" AI GOVERNANCE DIGITAL TWIN FRAMEWORK")
    print(" Real-Time Policy Drift Detection & Governance of Evolving AI")
    print("=================================================================")
    print("Starting server at: http://127.0.0.1:8000")
    print("API Documentation:  http://127.0.0.1:8000/docs")
    print("Web Dashboard:      http://127.0.0.1:8000/")
    print("=================================================================")
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=False)
