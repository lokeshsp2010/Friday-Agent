import asyncio
import os
import sys
import tempfile
import time

import edge_tts
import pygame
import speech_recognition as sr

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config import MEMORY_DIR


class FridayVoice:
    def __init__(self):
        print("Loading voice system...")
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.voice = "en-IN-NeerjaNeural"
        self.tmp_path = None

        print("Calibrating microphone...")
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        print("Voice system ready.")

    def listen(self):
        with self.mic as source:
            print("\nListening...", end="", flush=True)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=15)
                print(" Got it!")
                text = self.recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text
            except sr.WaitTimeoutError:
                print(" Timeout.")
                return None
            except sr.UnknownValueError:
                print(" Couldn't hear clearly.")
                return None
            except Exception as e:
                print(f" Error: {e}")
                return None

    def speak(self, text):
        for ch in ["*", "•"]:
            text = text.replace(ch, "")
        text = text.strip()
        if not text:
            return
        if len(text) > 500:
            text = text[:500] + "... Let me know if you need more details."

        async def _generate(txt):
            tmp = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".mp3",
                dir=str(MEMORY_DIR),
            )
            tmp_path = tmp.name
            tmp.close()
            communicate = edge_tts.Communicate(txt, self.voice)
            await communicate.save(tmp_path)
            return tmp_path

        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()

            if self.tmp_path and os.path.exists(self.tmp_path):
                try:
                    os.remove(self.tmp_path)
                except Exception:
                    pass
                self.tmp_path = None

            self.tmp_path = asyncio.run(_generate(text))
            pygame.mixer.music.load(self.tmp_path)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

            pygame.mixer.music.unload()
            time.sleep(0.1)

            try:
                os.remove(self.tmp_path)
            except Exception:
                pass
            self.tmp_path = None
        except Exception as e:
            print(f"[Speech error: {e}]")

    def test(self):
        print("\nTesting voice...")
        self.speak("Friday voice system is working. Hello Lokesh.")
        print("Voice test complete.")
