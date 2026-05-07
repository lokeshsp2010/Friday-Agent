import base64
import os
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from friday_paths import TOOLS_DIR

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]
CREDS_PATH = str(TOOLS_DIR / "credentials.json")
TOKEN_PATH = str(TOOLS_DIR / "token.json")
YOUR_EMAIL = "lokeshsp2010@gmail.com"


class FridayGmail:
    def __init__(self):
        print("Loading Gmail...")
        self.service = self._authenticate()
        print("Gmail ready.")

    def _authenticate(self):
        creds = None

        if os.path.exists(TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
                creds = flow.run_local_server(port=0)
            with open(TOKEN_PATH, "w", encoding="utf-8") as f:
                f.write(creds.to_json())

        return build("gmail", "v1", credentials=creds)

    def read_inbox(self, max_results=5, unread_only=True):
        try:
            query = "is:unread" if unread_only else ""
            result = self.service.users().messages().list(
                userId="me",
                maxResults=max_results,
                q=query,
                labelIds=["INBOX"],
            ).execute()

            messages = result.get("messages", [])
            if not messages:
                return "No emails found."

            output = f"{'Unread' if unread_only else 'Latest'} emails:\n\n"
            for msg_ref in messages:
                msg = self.service.users().messages().get(
                    userId="me",
                    id=msg_ref["id"],
                    format="full",
                ).execute()

                headers = msg["payload"]["headers"]
                subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
                sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown")
                date = next((h["value"] for h in headers if h["name"] == "Date"), "")
                snippet = msg.get("snippet", "")

                output += f"From    : {sender}\n"
                output += f"Subject : {subject}\n"
                output += f"Date    : {date[:25]}\n"
                output += f"Preview : {snippet[:150]}\n"
                output += f"ID      : {msg_ref['id']}\n"
                output += "-" * 50 + "\n"

            return output
        except Exception as e:
            return f"Error reading inbox: {e}"

    def read_email_full(self, message_id):
        try:
            msg = self.service.users().messages().get(
                userId="me",
                id=message_id,
                format="full",
            ).execute()

            headers = msg["payload"]["headers"]
            subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
            sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown")
            date = next((h["value"] for h in headers if h["name"] == "Date"), "")
            body = self._extract_body(msg["payload"])

            output = f"Subject : {subject}\n"
            output += f"From    : {sender}\n"
            output += f"Date    : {date[:25]}\n\n"
            output += f"Body:\n{body[:2000]}"
            return output
        except Exception as e:
            return f"Error reading email: {e}"

    def _extract_body(self, payload):
        body = ""
        if "parts" in payload:
            for part in payload["parts"]:
                if part["mimeType"] == "text/plain":
                    data = part["body"].get("data", "")
                    if data:
                        body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                        break
                elif "parts" in part:
                    body = self._extract_body(part)
                    if body:
                        break
        else:
            data = payload["body"].get("data", "")
            if data:
                body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        return body.strip()

    def search_emails(self, query, max_results=5):
        try:
            result = self.service.users().messages().list(
                userId="me",
                maxResults=max_results,
                q=query,
            ).execute()

            messages = result.get("messages", [])
            if not messages:
                return f"No emails found for: '{query}'"

            output = f"Email search results for '{query}':\n\n"
            for msg_ref in messages:
                msg = self.service.users().messages().get(
                    userId="me",
                    id=msg_ref["id"],
                    format="metadata",
                    metadataHeaders=["Subject", "From", "Date"],
                ).execute()
                headers = msg["payload"]["headers"]
                subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
                sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown")
                snippet = msg.get("snippet", "")

                output += f"Subject : {subject}\n"
                output += f"From    : {sender}\n"
                output += f"Preview : {snippet[:100]}\n"
                output += f"ID      : {msg_ref['id']}\n"
                output += "-" * 40 + "\n"

            return output
        except Exception as e:
            return f"Search error: {e}"

    def send_email(self, to, subject, body, reply_to_id=None):
        try:
            message = MIMEMultipart()
            message["to"] = to
            message["from"] = YOUR_EMAIL
            message["subject"] = subject
            message.attach(MIMEText(body, "plain"))

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            send_body = {"raw": raw}
            if reply_to_id:
                send_body["threadId"] = reply_to_id

            self.service.users().messages().send(userId="me", body=send_body).execute()
            return f"Email sent to {to}\nSubject: {subject}"
        except Exception as e:
            return f"Send error: {e}"

    def draft_email(self, to, subject, body):
        try:
            message = MIMEMultipart()
            message["to"] = to
            message["from"] = YOUR_EMAIL
            message["subject"] = subject
            message.attach(MIMEText(body, "plain"))

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            self.service.users().drafts().create(
                userId="me",
                body={"message": {"raw": raw}},
            ).execute()
            return f"Draft saved\nTo: {to}\nSubject: {subject}"
        except Exception as e:
            return f"Draft error: {e}"

    def mark_as_read(self, message_id):
        try:
            self.service.users().messages().modify(
                userId="me",
                id=message_id,
                body={"removeLabelIds": ["UNREAD"]},
            ).execute()
            return "Marked as read."
        except Exception as e:
            return f"Error: {e}"

    def get_unread_count(self):
        try:
            result = self.service.users().messages().list(
                userId="me",
                q="is:unread",
                labelIds=["INBOX"],
            ).execute()
            count = result.get("resultSizeEstimate", 0)
            return f"You have {count} unread emails"
        except Exception as e:
            return f"Error: {e}"
