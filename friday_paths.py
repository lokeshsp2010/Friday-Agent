from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MEMORY_DIR = BASE_DIR / "memory"
TOOLS_DIR = BASE_DIR / "tools"
VOICE_DIR = BASE_DIR / "voice"
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
MODEL_DIR = BASE_DIR / "brain" / "model"
LOGO_PATH = ASSETS_DIR / "friday_logo.png"
LOGO_ICO_PATH = ASSETS_DIR / "friday_logo.ico"
VECTOR_DB_PATH = MEMORY_DIR / "vector"
EPISODIC_DB_PATH = MEMORY_DIR / "episodic" / "friday.db"
VOICEPRINT_PATH = MEMORY_DIR / "voiceprint.pkl"
APP_NAME = "Friday Agent"


def app_path(*parts: str) -> Path:
    return BASE_DIR.joinpath(*parts)
