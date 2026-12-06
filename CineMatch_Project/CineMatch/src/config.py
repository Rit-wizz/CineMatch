from pathlib import Path
import os
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
MOVIES_CSV = DATA_DIR / "movies.csv"
DB_PATH = DATA_DIR / "cinematch.db"

def get_tmdb_api_key() -> str:
    # Streamlit secrets are preferred for deployed apps; .env is optional locally.
    try:
        value = st.secrets.get("TMDB_API_KEY", "")
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv("TMDB_API_KEY", "").strip()

TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"
