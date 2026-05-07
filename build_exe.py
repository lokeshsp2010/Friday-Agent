from PyInstaller.__main__ import run

from friday_paths import BASE_DIR, LOGO_ICO_PATH, LOGO_PATH


def main():
    entrypoint = BASE_DIR / "friday.py"
    coords = BASE_DIR / "whatsapp_coords.txt"

    args = [
        str(entrypoint),
        "--name=FridayAgent",
        "--onefile",
        "--console",
        f"--icon={LOGO_ICO_PATH}",
        f"--add-data={LOGO_PATH};assets",
        f"--add-data={LOGO_ICO_PATH};assets",
    ]

    if coords.exists():
        args.append(f"--add-data={coords};.")

    for module in [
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
    ]:
        args.append(f"--hidden-import={module}")

    run(args)


if __name__ == "__main__":
    main()
