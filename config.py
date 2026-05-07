"""
FRIDAY — Centralized Path Configuration
Handles both script mode and PyInstaller frozen exe mode.
"""
import sys
import os

def get_base_dir():
    """Get the base directory of the FRIDAY project.
    When running as a PyInstaller exe, this is the directory containing the exe.
    When running as a script, this is the directory containing friday.py.
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        return os.path.dirname(sys.executable)
    else:
        # Running as script — use this file's location (project root)
        return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()

# ── Directory Paths ──────────────────────────
MEMORY_DIR   = os.path.join(BASE_DIR, "memory")
TOOLS_DIR    = os.path.join(BASE_DIR, "tools")
VOICE_DIR    = os.path.join(BASE_DIR, "voice")
ASSETS_DIR   = os.path.join(BASE_DIR, "assets")
DATA_DIR     = os.path.join(BASE_DIR, "data")
BRAIN_DIR    = os.path.join(BASE_DIR, "brain")

# ── File Paths ───────────────────────────────
VECTOR_DB_PATH    = os.path.join(MEMORY_DIR, "vector")
EPISODIC_DB_PATH  = os.path.join(MEMORY_DIR, "episodic", "friday.db")
VOICEPRINT_PATH   = os.path.join(MEMORY_DIR, "voiceprint.pkl")
CREDENTIALS_PATH  = os.path.join(TOOLS_DIR, "credentials.json")
TOKEN_PATH        = os.path.join(TOOLS_DIR, "token.json")
WHATSAPP_COORDS   = os.path.join(BASE_DIR, "whatsapp_coords.txt")
LOGO_PATH         = os.path.join(ASSETS_DIR, "friday_logo.png")
LOGO_ICO_PATH     = os.path.join(ASSETS_DIR, "friday_logo.ico")

# ── Ensure directories exist ─────────────────
for d in [MEMORY_DIR, TOOLS_DIR, VOICE_DIR, ASSETS_DIR,
          os.path.join(MEMORY_DIR, "episodic"),
          os.path.join(MEMORY_DIR, "vector")]:
    os.makedirs(d, exist_ok=True)
