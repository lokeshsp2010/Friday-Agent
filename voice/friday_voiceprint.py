import os
import pickle
import time
import sys

import numpy as np
import speech_recognition as sr

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import VOICEPRINT_PATH


class VoicePrint:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.voiceprint = None
        self._load()

    def _load(self):
        if os.path.exists(VOICEPRINT_PATH):
            with open(VOICEPRINT_PATH, "rb") as f:
                self.voiceprint = pickle.load(f)
            print("Voiceprint loaded.")
        else:
            print("No voiceprint found. Run training first.")

    def _get_audio_features(self, audio_data):
        raw = np.frombuffer(audio_data.get_raw_data(), dtype=np.int16).astype(np.float32)
        if len(raw) == 0:
            return None

        energy = np.mean(raw ** 2)
        zcr = np.mean(np.abs(np.diff(np.sign(raw))))
        chunks = np.array_split(raw, 10)
        energies = [np.mean(chunk ** 2) for chunk in chunks if len(chunk) > 0]

        return np.array([
            energy,
            zcr,
            np.std(raw),
            np.max(np.abs(raw)),
            np.mean(np.abs(raw)),
            *energies,
        ])

    def train(self, samples=10):
        print("=" * 50)
        print("FRIDAY VOICE TRAINING")
        print("=" * 50)
        print(f"I will record {samples} samples of your voice.")
        print("Say 'Hey Friday' clearly each time.")
        print("Make sure you are in a quiet room.")
        print()

        all_features = []
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)

        for index in range(samples):
            print(f"Sample {index + 1}/{samples} - Say 'Hey Friday' now...")
            try:
                with self.mic as source:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                features = self._get_audio_features(audio)
                if features is not None:
                    all_features.append(features)
                    print(f"  Sample {index + 1} recorded.")
                else:
                    print(f"  Sample {index + 1} failed. Try again.")
                time.sleep(1)
            except sr.WaitTimeoutError:
                print("  Timeout. Speak louder.")

        if len(all_features) < 5:
            print("Not enough samples. Please retrain.")
            return False

        features_array = np.array(all_features)
        self.voiceprint = {
            "mean": np.mean(features_array, axis=0),
            "std": np.std(features_array, axis=0),
            "min": np.min(features_array, axis=0),
            "max": np.max(features_array, axis=0),
        }

        with open(VOICEPRINT_PATH, "wb") as f:
            pickle.dump(self.voiceprint, f)

        print()
        print("=" * 50)
        print(f"Voiceprint saved. ({len(all_features)} samples)")
        print("Friday will now only wake up for your voice.")
        print("=" * 50)
        return True

    def is_lokesh(self, audio_data, threshold=2.5):
        if self.voiceprint is None:
            return True

        features = self._get_audio_features(audio_data)
        if features is None:
            return False

        mean = self.voiceprint["mean"]
        std = np.where(self.voiceprint["std"] < 0.001, 0.001, self.voiceprint["std"])
        z_scores = np.abs((features - mean) / std)
        distance = np.mean(z_scores[:5])

        print(f"[Voice match score: {distance:.2f}; threshold: {threshold}]")
        return distance < threshold
