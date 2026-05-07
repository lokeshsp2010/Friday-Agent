import os
import queue
import re
import sys
import threading

import ollama

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "memory"))
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
sys.path.insert(0, os.path.join(BASE_DIR, "voice"))


def configure_stdio():
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


configure_stdio()

from friday_briefing import get_morning_briefing
from friday_gmail import FridayGmail
from friday_memory import FridayMemory
from friday_tools import FridayTools
from friday_voice import FridayVoice
from friday_wakeword import FridayWakeWord
from friday_paths import APP_NAME
from friday_agent.connectors import ConnectorHub
from friday_agent.ui import FridayAgentUI


class FridayAgentApp:
    def __init__(self):
        self.memory = FridayMemory()
        self.tools = FridayTools()
        self.voice = FridayVoice()
        self.ui = FridayAgentUI()
        self.gmail = None
        self.gmail_enabled = False
        self.hub = None
        self.wakeword = None
        self.conversation_history = []
        self.voice_mode = False
        self.friday_awake = False
        self.pending_action = None
        self.keyboard_queue = queue.Queue()

        try:
            self.gmail = FridayGmail()
            self.gmail_enabled = True
        except Exception as error:
            print(f"Gmail offline: {error}")

        self.hub = ConnectorHub(self.tools, self.gmail if self.gmail_enabled else None)

    def _startup_banner(self):
        stats = self.memory.memory_stats()
        print("=" * 62)
        print(f"  {APP_NAME}")
        print(f"  Memory : {stats['conversation_turns']} turns | {stats['saved_facts']} facts")
        print(f"  Gmail  : {'Connected' if self.gmail_enabled else 'Offline'}")
        print("  Say 'Hey Friday' to wake up")
        print("  Type 'connect takeout <path>' to import Google Takeout")
        print("=" * 62)

    def _keyboard_reader(self):
        while True:
            try:
                line = input("\nYou: ").strip()
                self.keyboard_queue.put(line)
            except EOFError:
                break

    def _chat(self, messages, user_input, tool_result=None):
        try:
            response = ollama.chat(model="friday", messages=messages)
            return response["message"]["content"]
        except Exception as error:
            print(f"Ollama unavailable: {error}")
            if tool_result:
                return tool_result if isinstance(tool_result, str) else "Done."
            lowered = user_input.lower()
            if any(token in lowered for token in ["open", "play", "search", "screenshot", "type"]):
                return "Command received."
            return "Friday Agent is offline from Ollama. Start the local model server for full replies."

    def _build_context(self, user_input):
        relevant = self.memory.recall(user_input, n=3)
        recent = self.memory.get_recent(limit=6)
        facts = self.memory.get_all_facts()
        context = ""

        if facts:
            context += "FACTS ABOUT LOKESH:\n"
            for fact, _category in facts[-10:]:
                context += f"- {fact}\n"
            context += "\n"
        if relevant:
            context += f"RELEVANT MEMORIES:\n{relevant}\n\n"
        if recent:
            context += f"RECENT:\n{recent}\n"
        return context

    def _voice_prompt(self):
        if self.gmail_enabled:
            return get_morning_briefing(self.gmail, self.memory)
        import datetime

        now = datetime.datetime.now()
        hour = now.hour
        greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        return f"{greeting} Lokesh. Friday Agent is ready. What do you need?"

    def on_wake(self):
        if self.friday_awake:
            return
        self.wakeword.paused = True
        self.voice_mode = True
        self.ui.show("READY", "I'm listening, Lokesh")
        briefing = self._voice_prompt()
        self.voice.speak(briefing)
        print(f"{APP_NAME}: {briefing}")
        self.friday_awake = True

    def _handle_input(self, user_input):
        lowered = user_input.lower().strip()

        if lowered == "train voice":
            self.wakeword.voiceprint.train(samples=10)
            self.voice.speak("Voice training complete. Friday Agent will now only wake up for your voice.")
            return

        if lowered in ["go to sleep", "sleep", "bye friday", "goodbye friday"]:
            self.friday_awake = False
            self.voice_mode = False
            self.wakeword.paused = False
            self.ui.hide()
            self.voice.speak("Going to sleep. Say Hey Friday when you need me.")
            print("Friday Agent sleeping.")
            return

        if lowered == "wake":
            self.on_wake()
            return

        if lowered == "show":
            self.ui.show()
            return

        if lowered == "hide":
            self.ui.hide()
            return

        if lowered == "quit":
            self.voice.speak("Goodbye Lokesh.")
            self.wakeword.stop()
            raise KeyboardInterrupt

        if lowered == "connectors":
            self.ui.update_connectors(self.hub.card_lines())
            print("\n".join(self.hub.card_lines()))
            return

        if lowered == "memory":
            stats = self.memory.memory_stats()
            msg = f"Memory: {stats['conversation_turns']} turns, {stats['saved_facts']} facts."
            print(f"\n{msg}")
            if self.voice_mode:
                self.voice.speak(msg)
            return

        if lowered.startswith("recall "):
            result = self.memory.recall(user_input[7:], n=3) or "Nothing found."
            print(f"\n{result}")
            return

        connector_result = self.hub.handle(user_input)
        if connector_result:
            self.conversation_history.append({"role": "user", "content": user_input})
            self.conversation_history.append({"role": "assistant", "content": connector_result})
            self.memory.save_conversation(user_input, connector_result)
            if self.ui.visible:
                self.ui.update_status("READY", "Listening...")
            return connector_result

        context = self._build_context(user_input)
        enriched = f"[MEMORY]\n{context}[END]\n\n{user_input}" if context else user_input
        self.conversation_history.append({"role": "user", "content": enriched})
        reply = self._chat(self.conversation_history, user_input)
        self.conversation_history[-1]["content"] = user_input
        self.conversation_history.append({"role": "assistant", "content": reply})
        self.memory.save_conversation(user_input, reply)

        if any(token in user_input.lower() for token in ["i am", "i'm", "my project", "remember", "i want", "i need"]):
            self.memory.save_fact(f"Lokesh said: {user_input}", "personal")

        if self.ui.visible:
            self.ui.update_status("READY", "Listening...")
        return reply

    def run(self):
        self._startup_banner()
        self.ui.update_connectors(self.hub.card_lines())
        self.wakeword = FridayWakeWord(on_wake_callback=self.on_wake)
        self.wakeword.start()
        self.voice.speak("Friday Agent is running. Say Hey Friday when you need me.")

        threading.Thread(target=self._keyboard_reader, daemon=True).start()

        while True:
            try:
                if self.voice_mode and self.friday_awake:
                    user_input = self.voice.listen()
                    if user_input is None:
                        continue
                else:
                    try:
                        user_input = self.keyboard_queue.get(timeout=0.1)
                    except queue.Empty:
                        continue
            except KeyboardInterrupt:
                self.wakeword.paused = False
                self.voice.speak("Shutting down. Goodbye Lokesh.")
                self.wakeword.stop()
                break

            if not user_input:
                continue

            print("\nFriday Agent: ", end="", flush=True)
            reply = self._handle_input(user_input)
            if reply:
                print(reply)
                if self.voice_mode:
                    self.voice.speak(reply)


def main():
    FridayAgentApp().run()
