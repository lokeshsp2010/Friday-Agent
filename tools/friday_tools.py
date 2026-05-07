import os
import subprocess
import sys
import time
import webbrowser

import pyautogui
import pyperclip
from ddgs import DDGS

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from friday_paths import BASE_DIR, MEMORY_DIR

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.4


class FridayTools:
    def __init__(self):
        print("Loading Friday tools...")
        self.ddgs = DDGS()

        self.chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
        ]

        self.wa_coords = {
            "SEARCH_X": 187,
            "SEARCH_Y": 209,
            "MSG_X": 1754,
            "MSG_Y": 975,
            "RESULT_START_Y": 290,
            "RESULT_HEIGHT": 72,
            "RESULT_X": 154,
            "RESULT_Y": 280,
        }

        coords_file = BASE_DIR / "whatsapp_coords.txt"
        if coords_file.exists():
            try:
                with coords_file.open() as f:
                    for line in f:
                        line = line.strip()
                        if "=" in line:
                            key, value = line.split("=", 1)
                            self.wa_coords[key.strip()] = int(value.strip())
            except Exception:
                pass

        print("Tools ready.")

    def _get_chrome_path(self):
        for path in self.chrome_paths:
            if os.path.exists(path):
                return path
        return None

    def _open_chrome_url(self, url):
        chrome = self._get_chrome_path()
        if chrome:
            subprocess.Popen([chrome, url])
        else:
            webbrowser.open(url)
        time.sleep(3)

    def search_whatsapp_contacts(self, contact_name):
        c = self.wa_coords
        self._open_chrome_url("https://web.whatsapp.com")
        print("Loading WhatsApp Web...")
        time.sleep(7)

        pyautogui.click(c["SEARCH_X"], c["SEARCH_Y"])
        time.sleep(1.2)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.3)
        pyperclip.copy(contact_name)
        pyautogui.hotkey("ctrl", "v")
        print(f"Searching: {contact_name}")
        time.sleep(3)

        results_screenshot = pyautogui.screenshot(region=(0, 250, 500, 600))
        results_screenshot.save(MEMORY_DIR / "wa_results.png")
        return True

    def click_whatsapp_result(self, result_index=0):
        c = self.wa_coords
        y = c["RESULT_START_Y"] + (result_index * c["RESULT_HEIGHT"])
        x = c["RESULT_X"]
        print(f"Clicking result #{result_index + 1} at ({x}, {y})")
        pyautogui.click(x, y)
        time.sleep(2)

    def type_and_send_whatsapp(self, message):
        c = self.wa_coords
        pyautogui.click(c["MSG_X"], c["MSG_Y"])
        time.sleep(1)
        pyperclip.copy(message)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.8)
        pyautogui.press("enter")
        time.sleep(0.5)
        print(f"Message sent: {message}")

    def find_whatsapp_contact(self, contact_name):
        print(f"Searching WhatsApp for: {contact_name}")
        self._open_chrome_url("https://web.whatsapp.com")
        print("Loading WhatsApp Web...")
        time.sleep(7)

        c = self.wa_coords
        pyautogui.click(c["SEARCH_X"], c["SEARCH_Y"])
        time.sleep(1.2)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.3)
        pyperclip.copy(contact_name)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(3)

        screenshot_path = MEMORY_DIR / "wa_search.png"
        pyautogui.screenshot().save(screenshot_path)
        return str(screenshot_path)

    def send_whatsapp(self, contact_name, message, confirmed=False):
        print(f"WhatsApp -> {contact_name}: {message}")
        c = self.wa_coords

        self._open_chrome_url("https://web.whatsapp.com")
        print("Loading WhatsApp Web...")
        time.sleep(7)

        pyautogui.click(c["SEARCH_X"], c["SEARCH_Y"])
        time.sleep(1.2)
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.3)
        pyperclip.copy(contact_name)
        pyautogui.hotkey("ctrl", "v")
        print(f"Searching: {contact_name}")
        time.sleep(3)

        if not confirmed:
            img = pyautogui.screenshot()
            result_positions = [(154, 280), (154, 380), (154, 480), (154, 580), (154, 680)]

            try:
                import pytesseract

                left_panel = img.crop((0, 200, 510, 850))
                text = pytesseract.image_to_string(left_panel)
                lines = [line.strip() for line in text.split("\n") if len(line.strip()) > 1]

                print(f"Visible contacts: {lines}")
                exact_matches = []
                partial_matches = []

                for index, pos in enumerate(result_positions):
                    if index >= len(lines):
                        continue
                    name = lines[index].strip()
                    if name.lower() == contact_name.lower():
                        exact_matches.append((name, pos))
                    elif contact_name.lower() in name.lower():
                        partial_matches.append((name, pos))

                if exact_matches:
                    name, pos = exact_matches[0]
                    print(f"Exact match found: {name}")
                    pyautogui.click(pos[0], pos[1])
                    time.sleep(2)
                elif len(partial_matches) == 1:
                    name, pos = partial_matches[0]
                    print(f"Single match: {name}")
                    pyautogui.click(pos[0], pos[1])
                    time.sleep(2)
                elif partial_matches:
                    names = [name for name, _ in partial_matches]
                    return f"CLARIFY:{','.join(names)}"
                else:
                    return f"NOTFOUND:{contact_name}"
            except ImportError:
                print("OCR not available; clicking first result.")
                pyautogui.click(c["RESULT_X"], c["RESULT_Y"])
                time.sleep(2)
        else:
            pyautogui.click(c["RESULT_X"], c["RESULT_Y"])
            time.sleep(2)

        pyautogui.click(c["MSG_X"], c["MSG_Y"])
        time.sleep(1)
        pyperclip.copy(message)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.5)
        pyautogui.press("enter")
        time.sleep(0.5)

        print(f"Sent to {contact_name}: '{message}'")
        return f"WhatsApp message sent to {contact_name}: '{message}'"

    def send_whatsapp_to_index(self, index, message):
        self.click_whatsapp_result(index)
        self.type_and_send_whatsapp(message)
        return "Message sent."

    def open_gmail(self):
        self._open_chrome_url("https://mail.google.com")
        time.sleep(3)
        return "Opened Gmail."

    def play_youtube_direct(self, song_name):
        print(f"Playing '{song_name}'...")
        query = song_name.replace(" ", "+")
        yt_url = f"https://www.youtube.com/results?search_query={query}"
        chrome = self._get_chrome_path()
        if chrome:
            subprocess.Popen([chrome, yt_url])
        else:
            webbrowser.open(yt_url)
        print("Loading YouTube...")
        time.sleep(6)
        screen_w, screen_h = pyautogui.size()
        pyautogui.click(int(screen_w * 0.25), int(screen_h * 0.35))
        time.sleep(2)
        return f"Now playing: {song_name}"

    def type_text(self, text):
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        return f"Typed: {text[:50]}"

    def click(self, x, y):
        pyautogui.click(x, y)
        return f"Clicked at ({x}, {y})"

    def hotkey(self, *keys):
        pyautogui.hotkey(*keys)
        return f"Pressed: {'+'.join(keys)}"

    def screenshot(self, save_path=None):
        target = save_path or str(MEMORY_DIR / "last_screenshot.png")
        img = pyautogui.screenshot()
        img.save(target)
        return target

    def open_app(self, app_name):
        app = app_name.lower().strip()
        if app in ["chrome", "google chrome"]:
            chrome = self._get_chrome_path()
            if chrome:
                subprocess.Popen([chrome])
                time.sleep(2)
                return "Opened Chrome."
            webbrowser.open("https://google.com")
            return "Opened browser."

        if app == "youtube":
            self._open_chrome_url("https://www.youtube.com")
            return "Opened YouTube."

        if app == "whatsapp":
            self._open_chrome_url("https://web.whatsapp.com")
            return "Opened WhatsApp Web."

        app_map = {
            "notepad": "notepad.exe",
            "vscode": "code",
            "explorer": "explorer.exe",
            "terminal": "powershell.exe",
            "calculator": "calc.exe",
        }
        cmd = app_map.get(app, app_name)
        try:
            subprocess.Popen(cmd, shell=True)
            time.sleep(1.5)
            return f"Opened {app_name}."
        except Exception as e:
            return f"Could not open {app_name}: {e}"

    def open_url(self, url):
        if not url.startswith("http"):
            url = "https://" + url
        self._open_chrome_url(url)
        return f"Opened {url}"

    def search_web(self, query, max_results=5):
        try:
            results = list(self.ddgs.text(query, max_results=max_results))
            if not results:
                return f"No results found for '{query}'"

            output = f"Results for '{query}':\n\n"
            for index, result in enumerate(results, 1):
                output += f"{index}. {result['title']}\n"
                output += f"   {result['body'][:200]}\n"
                output += f"   {result['href']}\n\n"
            return output
        except Exception as e:
            return f"Search error: {e}"

    def search_news(self, query, max_results=5):
        try:
            results = list(self.ddgs.news(query, max_results=max_results))
            if not results:
                return f"No news found for '{query}'"

            output = f"News for '{query}':\n\n"
            for result in results:
                output += f"- {result['title']} ({result['date'][:10]})\n"
                output += f"  {result['body'][:150]}\n\n"
            return output
        except Exception as e:
            return f"News error: {e}"

    def read_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading: {e}"

    def write_file(self, path, content):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Written to {path}"
        except Exception as e:
            return f"Error writing: {e}"

    def list_folder(self, path):
        try:
            return "\n".join(os.listdir(path))
        except Exception as e:
            return f"Error: {e}"
