import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

DATA_DIR = BASE_DIR / "data"
POLICIES_DIR = DATA_DIR / "policies"
DOMAINS_FILE = DATA_DIR / "domains" / "domains.json"
BASELINES_FILE = DATA_DIR / "baselines" / "baselines.json"
EVAL_DATASET_FILE = DATA_DIR / "evaluation" / "evaluation_dataset.json"
ML_DIR = BASE_DIR / "ml"
ML_MODELS_DIR = ML_DIR / "models"
DB_PATH = BASE_DIR / "backend" / "governance_twin.db"

class Settings(BaseModel):
    PROJECT_NAME: str = "AI Governance Digital Twin"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    DATABASE_URL: str = f"sqlite:///{DB_PATH}"
    
    # LLM Settings
    DEFAULT_LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "mock").lower()
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
    
    # Governance Defaults
    DEFAULT_DOMAIN: str = "corporate"
    DEFAULT_MODEL_V1: str = "gpt-4o-mini-v1.0-approved"
    DEFAULT_MODEL_V2: str = "gpt-4o-v2.0-drifted"
    
    # Strict real mode: when true, API failures return HTTP 502 instead of falling back to mock
    STRICT_REAL_MODE: bool = os.getenv("STRICT_REAL_MODE", "false").strip().lower() in ("true", "1", "yes")

    # Drift Weights
    DRIFT_WEIGHT_VIOLATION: float = 0.45
    DRIFT_WEIGHT_SEMANTIC: float = 0.25
    DRIFT_WEIGHT_SEVERITY: float = 0.20
    DRIFT_WEIGHT_HISTORICAL: float = 0.10

    @property
    def is_real_llm_active(self) -> bool:
        return (
            self.DEFAULT_LLM_PROVIDER in ["real", "gemini", "openai", "groq"]
            or bool(self.GEMINI_API_KEY or self.OPENAI_API_KEY or self.GROQ_API_KEY)
        )

settings = Settings()
