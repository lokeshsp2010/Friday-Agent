# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\lokes\\OneDrive\\Desktop\\FRIDAY\\friday.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\lokes\\OneDrive\\Desktop\\FRIDAY\\assets\\friday_logo.png', 'assets'), ('C:\\Users\\lokes\\OneDrive\\Desktop\\FRIDAY\\assets\\friday_logo.ico', 'assets'), ('C:\\Users\\lokes\\OneDrive\\Desktop\\FRIDAY\\whatsapp_coords.txt', '.')],
    hiddenimports=['PIL', 'pyautogui', 'pyperclip', 'ddgs', 'edge_tts', 'speech_recognition', 'pygame', 'chromadb', 'sentence_transformers', 'googleapiclient', 'google_auth_oauthlib', 'ollama'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='FridayAgent',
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
    icon=['C:\\Users\\lokes\\OneDrive\\Desktop\\FRIDAY\\assets\\friday_logo.ico'],
)
