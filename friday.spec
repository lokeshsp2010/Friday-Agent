# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENTRYPOINT = BASE_DIR / "friday.py"
LOGO_PNG = BASE_DIR / "assets" / "friday_logo.png"
LOGO_ICO = BASE_DIR / "assets" / "friday_logo.ico"
WHATSAPP_COORDS = BASE_DIR / "whatsapp_coords.txt"

a = Analysis(
    [str(ENTRYPOINT)],
    pathex=[str(BASE_DIR)],
    binaries=[],
    datas=[
        (str(LOGO_PNG), "assets"),
        (str(LOGO_ICO), "assets"),
    ],
    hiddenimports=[
        "PIL",
        "pyautogui",
        "pyperclip",
        "ddgs",
        "edge_tts",
        "speech_recognition",
        "pygame",
        "chromadb",
        "sentence_transformers",
        "googleapiclient",
        "google_auth_oauthlib",
        "ollama",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

if WHATSAPP_COORDS.exists():
    a.datas += [(str(WHATSAPP_COORDS), ".")]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="FridayAgent",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(LOGO_ICO)],
)
