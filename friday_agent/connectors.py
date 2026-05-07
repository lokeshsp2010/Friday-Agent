import json
import mailbox
import os
import re
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def _extract_zip(source: Path) -> Path:
    temp_dir = Path(tempfile.mkdtemp(prefix="friday_takeout_"))
    with zipfile.ZipFile(source) as archive:
        archive.extractall(temp_dir)
    return temp_dir


@dataclass
class TakeoutIndex:
    root: Path
    calendar_events: list[str] = field(default_factory=list)
    contacts: list[str] = field(default_factory=list)
    tasks: list[str] = field(default_factory=list)
    drive_files: list[str] = field(default_factory=list)
    mail_subjects: list[str] = field(default_factory=list)
    chat_messages: list[str] = field(default_factory=list)
    searches: list[str] = field(default_factory=list)

    @classmethod
    def load(cls, source: str | os.PathLike[str]) -> "TakeoutIndex":
        source_path = Path(source).expanduser().resolve()
        if not source_path.exists():
            raise FileNotFoundError(f"Takeout source not found: {source_path}")

        root = _extract_zip(source_path) if source_path.suffix.lower() == ".zip" else source_path
        index = cls(root=root)
        index._scan()
        return index

    def _scan(self) -> None:
        for path in self.root.rglob("*"):
            if not path.is_file():
                continue

            lower = path.name.lower()
            parts = [part.lower() for part in path.parts]
            text = _read_text(path)

            if lower.endswith(".ics"):
                self.calendar_events.extend(self._parse_calendar(text))
            elif lower.endswith(".vcf"):
                self.contacts.extend(self._parse_contacts(text))
            elif lower.endswith(".json") and "tasks" in parts:
                self.tasks.extend(self._parse_tasks_json(text))
            elif lower.endswith(".mbox"):
                self.mail_subjects.extend(self._parse_mbox(path))
            elif lower.endswith(".html") and any("search" in part for part in parts):
                self.searches.extend(self._parse_html_search(text))
            elif lower.endswith(".html") and any("chat" in part for part in parts):
                self.chat_messages.extend(self._parse_html_chat(text))
            elif "drive" in parts:
                self.drive_files.append(str(path.relative_to(self.root)).replace("\\", "/"))

    def _parse_calendar(self, text: str) -> list[str]:
        events = []
        chunks = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.DOTALL | re.IGNORECASE)
        for chunk in chunks:
            summary = re.search(r"SUMMARY:(.*)", chunk)
            start = re.search(r"DTSTART.*:(.*)", chunk)
            title = summary.group(1).strip() if summary else "Untitled event"
            date = start.group(1).strip() if start else "unknown date"
            events.append(f"{title} on {date}")
        return events

    def _parse_contacts(self, text: str) -> list[str]:
        return [match.strip() for match in re.findall(r"FN:(.*)", text) if match.strip()]

    def _parse_tasks_json(self, text: str) -> list[str]:
        tasks = []
        try:
            data = json.loads(text)
            for item in data.get("items", []):
                title = item.get("title", "").strip()
                notes = item.get("notes", "").strip()
                if title:
                    tasks.append(f"{title}: {notes}" if notes else title)
        except Exception:
            pass
        return tasks

    def _parse_mbox(self, path: Path) -> list[str]:
        subjects = []
        try:
            box = mailbox.mbox(path)
            for message in box:
                subject = str(message.get("Subject", "")).strip()
                if subject:
                    subjects.append(subject)
        except Exception:
            pass
        return subjects

    def _parse_html_search(self, text: str) -> list[str]:
        hits = re.findall(r"https?://[^\\s\"'<>]+", text, re.IGNORECASE)
        return [hit.strip() for hit in hits[:200]]

    def _parse_html_chat(self, text: str) -> list[str]:
        snippets = re.findall(r">([^<]{20,200})<", text)
        return [snippet.strip() for snippet in snippets[:200]]

    def summary(self) -> str:
        return (
            f"Takeout indexed from {self.root}\n"
            f"Calendar events: {len(self.calendar_events)}\n"
            f"Contacts: {len(self.contacts)}\n"
            f"Tasks: {len(self.tasks)}\n"
            f"Drive files: {len(self.drive_files)}\n"
            f"Mail subjects: {len(self.mail_subjects)}\n"
            f"Chat messages: {len(self.chat_messages)}\n"
            f"Search entries: {len(self.searches)}"
        )

    def search(self, query: str, limit: int = 5) -> str:
        q = query.lower().strip()
        buckets: list[tuple[str, Iterable[str]]] = [
            ("calendar", self.calendar_events),
            ("contacts", self.contacts),
            ("tasks", self.tasks),
            ("drive", self.drive_files),
            ("mail", self.mail_subjects),
            ("chat", self.chat_messages),
            ("search", self.searches),
        ]
        hits = []
        for name, items in buckets:
            for item in items:
                if q in item.lower():
                    hits.append(f"{name}: {item}")
                    if len(hits) >= limit:
                        return "\n".join(hits)
        return "\n".join(hits) if hits else f"No takeout matches for '{query}'"


class ConnectorHub:
    def __init__(self, tools, gmail=None):
        self.tools = tools
        self.gmail = gmail
        self.takeout: Optional[TakeoutIndex] = None
        self.enabled_features = {
            "web": True,
            "youtube": True,
            "whatsapp": True,
            "files": True,
            "gmail": gmail is not None,
            "takeout": False,
        }

    def attach_gmail(self, gmail) -> None:
        self.gmail = gmail
        self.enabled_features["gmail"] = gmail is not None

    def connect_takeout(self, source: str) -> str:
        self.takeout = TakeoutIndex.load(source)
        self.enabled_features["takeout"] = True
        return self.takeout.summary()

    def card_lines(self) -> list[str]:
        lines = []
        for name, enabled in self.enabled_features.items():
            state = "connected" if enabled else "offline"
            lines.append(f"{name.title():<10} {state}")
        return lines

    def handle(self, user_input: str) -> Optional[str]:
        text = user_input.lower().strip()

        if text.startswith("connect takeout "):
            source = user_input[len("connect takeout "):].strip().strip('"')
            return self.connect_takeout(source)

        if text in {"takeout summary", "show takeout", "takeout status"} and self.takeout:
            return self.takeout.summary()

        if text.startswith("takeout search ") and self.takeout:
            query = user_input[len("takeout search "):].strip()
            return self.takeout.search(query)

        if self.takeout:
            if "calendar" in text:
                return self._format_list("Calendar", self.takeout.calendar_events)
            if any(key in text for key in ["contacts", "people"]):
                return self._format_list("Contacts", self.takeout.contacts)
            if "tasks" in text:
                return self._format_list("Tasks", self.takeout.tasks)
            if any(key in text for key in ["drive", "files"]):
                return self._format_list("Drive", self.takeout.drive_files)
            if any(key in text for key in ["mail", "email"]):
                return self._format_list("Mail", self.takeout.mail_subjects)
            if "chat" in text:
                return self._format_list("Chat", self.takeout.chat_messages)
            if any(key in text for key in ["search", "activity"]):
                return self._format_list("Search", self.takeout.searches)
            query = re.sub(r"(show|find|search|open|read|my|the|takeout|google|all|recent)", "", user_input, flags=re.IGNORECASE).strip()
            query = query or user_input
            return self.takeout.search(query)

        if self.gmail:
            if any(x in text for x in ["unread emails", "how many emails", "check email", "check inbox"]):
                return self.gmail.get_unread_count()
            if any(x in text for x in ["read inbox", "show inbox", "show emails", "read emails", "latest emails"]):
                return self.gmail.read_inbox(max_results=5)
            if "search email" in text or "email from" in text:
                query = re.sub(r"(search email|find email|email from|email about)", "", user_input, flags=re.IGNORECASE).strip()
                return self.gmail.search_emails(query)

        if "open gmail" in text:
            return self.tools.open_gmail()

        if any(token in text for token in ["open youtube", "youtube open"]):
            return self.tools.open_app("youtube")

        if any(token in text for token in ["play ", "put on ", "play youtube", "youtube play"]):
            query = re.sub(r"^(play|put on|play youtube|youtube play)\s+", "", user_input, flags=re.IGNORECASE).strip()
            return self.tools.play_youtube_direct(query or user_input)

        if any(token in text for token in ["message ", "whatsapp ", "text ", "send "]):
            if "whatsapp" in text or "message" in text or "text" in text:
                return self.tools.send_whatsapp(*self._extract_whatsapp(user_input))

        if any(token in text for token in ["screenshot", "capture screen"]):
            return f"Screenshot saved: {self.tools.screenshot()}"

        if text.startswith("type "):
            return self.tools.type_text(user_input[5:].strip())

        if text.startswith("open ") and "." not in text:
            return self.tools.open_app(user_input[5:].strip())

        if "open " in text and ("." in text or "http" in text):
            for word in user_input.split():
                if ("." in word or "http" in word) and len(word) > 3:
                    return self.tools.open_url(word)

        if any(token in text for token in ["search for", "look up", "find out", "latest", "recent", "who is", "google"]):
            query = text
            for token in ["search for", "look up", "find out", "latest", "recent", "who is", "google"]:
                query = query.replace(token, "")
            query = query.strip() or user_input
            return self.tools.search_web(query)

        return None

    def _extract_whatsapp(self, user_input: str) -> tuple[str, str]:
        match = re.search(r"(?:message|text|whatsapp|send|tell)\s+(?:my\s+)?(\w+)\s+(?:that\s+)?(.+)", user_input, re.IGNORECASE)
        if match:
            contact = match.group(1).strip()
            message = match.group(2).strip()
            return contact, message
        return "mom", user_input

    def _format_list(self, title: str, items: Iterable[str], limit: int = 5) -> str:
        values = [item for item in items if item][:limit]
        if not values:
            return f"No {title.lower()} entries found."
        return f"{title}:\n" + "\n".join(f"- {item}" for item in values)
