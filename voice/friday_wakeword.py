import os
import sys
import threading
import time

import speech_recognition as sr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "voice"))
from friday_voiceprint import VoicePrint


class FridayWakeWord:
    def __init__(self, on_wake_callback):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.callback = on_wake_callback
        self.listening = False
        self.thread = None
        self.voiceprint = VoicePrint()

        self.wake_phrases = [
            "hey friday",
            "hi friday",
            "okay friday",
            "ok friday",
            "friday",
            "hey freddy",
        ]
        self.paused = False
        print("Wake word engine ready. Say 'Hey Friday'.")

    def _listen_loop(self):
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

        while self.listening:
            if self.paused:
                time.sleep(0.1)
                continue

            try:
                with self.mic as source:
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=3)

                if not self.voiceprint.is_lokesh(audio, threshold=15):
                    print("[Wake word: voice not recognized as Lokesh; ignored]")
                    continue

                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    print(f"[Wake listener: '{text}']")

                    if any(phrase in text for phrase in self.wake_phrases):
                        print("Wake word detected. Lokesh's voice confirmed.")
                        self.callback()
                except sr.UnknownValueError:
                    pass
                except sr.RequestError:
                    time.sleep(2)
            except sr.WaitTimeoutError:
                pass
            except Exception:
                time.sleep(1)

    def start(self):
        self.listening = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
        print("Wake word listener active (voice-locked to Lokesh).")

    def stop(self):
        self.listening = False
