import os, json, re, mailbox
from bs4 import BeautifulSoup

BASE = r"C:\Users\lokes\OneDrive\Desktop\Takeout\Takeout"
OUT  = r"C:\Users\lokes\OneDrive\Desktop\friday\data\processed"
os.makedirs(OUT, exist_ok=True)

YOUR_EMAIL = "lokeshsp2010@gmail.com"
training_data = []

def clean(text):
    text = re.sub(r'\s+', ' ', text or "")
    text = re.sub(r'http\S+', '', text)
    return text.strip()

def add(instruction, response, source):
    if len(response.strip()) > 20:
        training_data.append({
            "instruction": instruction,
            "response": response.strip(),
            "source": source
        })

# ============================================================
# 1. MAIL
# ============================================================
print("Processing Mail...")
mbox_path = os.path.join(BASE, "Mail", "All mail Including Spam and Trash.mbox")

try:
    mbox = mailbox.mbox(mbox_path)
    sent_count = 0
    for msg in mbox:
        from_addr = str(msg.get("From", ""))
        if YOUR_EMAIL.lower() not in from_addr.lower():
            continue

        subject = clean(str(msg.get("Subject", "")))

        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
            except:
                pass

        lines = body.split('\n')
        clean_lines = []
        for line in lines:
            if line.startswith('>') or 'wrote:' in line.lower():
                break
            clean_lines.append(line)
        body = clean(' '.join(clean_lines))

        if len(body) < 30:
            continue

        add(f"Write an email about: {subject}", body, "gmail_sent")
        add(f"How would Lokesh respond to an email with subject '{subject}'?", body, "gmail_sent")
        sent_count += 1

    print(f"  OK: {sent_count} sent emails")
except Exception as e:
    print(f"  ERROR Mail: {e}")


# ============================================================
# 2. GOOGLE CHAT
# ============================================================
print("Processing Google Chat...")
chat_base = os.path.join(BASE, "Google Chat", "Groups")
chat_count = 0

for space in os.listdir(chat_base):
    msg_file = os.path.join(chat_base, space, "messages.json")
    if not os.path.exists(msg_file):
        continue
    try:
        with open(msg_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for m in data.get("messages", []):
            creator = m.get("creator", {})
            email   = creator.get("email", "")
            name    = creator.get("name", "")
            text    = clean(m.get("text", ""))
            if YOUR_EMAIL.lower() in email.lower() or "lokesh" in name.lower():
                if text and len(text) > 5:
                    add("How does Lokesh communicate casually?", text, "google_chat")
                    chat_count += 1
    except:
        pass

print(f"  OK: {chat_count} chat messages")


# ============================================================
# 3. SEARCH ACTIVITY
# ============================================================
print("Processing Search Activity...")
search_file = os.path.join(BASE, "My Activity", "Search", "MyActivity.html")
search_count = 0

try:
    with open(search_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    for a in soup.find_all('a'):
        href = a.get('href', '')
        text = clean(a.get_text())
        if 'google.com/search' in href and len(text) > 3:
            add("What topics does Lokesh search for and care about?",
                f"Lokesh searched for: {text}", "search_activity")
            search_count += 1
            if search_count >= 500:
                break

    print(f"  OK: {search_count} searches")
except Exception as e:
    print(f"  ERROR Search: {e}")


# ============================================================
# 4. GEMINI ACTIVITY
# ============================================================
print("Processing Gemini Activity...")
gemini_file = os.path.join(BASE, "My Activity", "Gemini Apps", "MyActivity.html")
gemini_count = 0

try:
    with open(gemini_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    for entry in soup.find_all(string=True):
        text = clean(entry)
        if len(text) > 30 and len(text) < 500:
            add("What kinds of things does Lokesh ask AI assistants?", text, "gemini_activity")
            gemini_count += 1
            if gemini_count >= 200:
                break

    print(f"  OK: {gemini_count} Gemini prompts")
except Exception as e:
    print(f"  ERROR Gemini: {e}")


# ============================================================
# 5. NOTEBOOKLM
# ============================================================
print("Processing NotebookLM...")
nb_base = os.path.join(BASE, "NotebookLM")
nb_count = 0

for notebook in os.listdir(nb_base):
    chat_dir = os.path.join(nb_base, notebook, "Chat History")
    if not os.path.isdir(chat_dir):
        continue
    for chat_file in os.listdir(chat_dir):
        if not chat_file.endswith('.html'):
            continue
        try:
            with open(os.path.join(chat_dir, chat_file), 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
            text = clean(soup.get_text())
            if len(text) > 50:
                add("What has Lokesh been researching and learning about?", text[:500], "notebooklm")
                nb_count += 1
        except:
            pass

print(f"  OK: {nb_count} notebook sessions")


# ============================================================
# 6. CALENDAR
# ============================================================
print("Processing Calendar...")
cal_path = os.path.join(BASE, "Calendar", "lokeshsp2010@gmail.com.ics")
cal_count = 0

try:
    with open(cal_path, 'r', encoding='utf-8') as f:
        content = f.read()

    events = re.findall(r'BEGIN:VEVENT(.*?)END:VEVENT', content, re.DOTALL)
    event_list = []

    for event in events:
        summary_match = re.search(r'SUMMARY:(.*)', event)
        dtstart_match = re.search(r'DTSTART.*:(.*)', event)
        if summary_match:
            title = clean(summary_match.group(1))
            date  = clean(dtstart_match.group(1)) if dtstart_match else "unknown"
            event_list.append(f"{title} on {date}")
            cal_count += 1

    if event_list:
        add(
            "What does Lokesh's schedule and calendar look like?",
            "Lokesh's calendar events include: " + "; ".join(event_list[:50]),
            "calendar"
        )

    print(f"  OK: {cal_count} calendar events")
except Exception as e:
    print(f"  ERROR Calendar: {e}")


# ============================================================
# 7. CONTACTS
# ============================================================
print("Processing Contacts...")
vcf_path = os.path.join(BASE, "Contacts", "All Contacts", "All Contacts.vcf")
contacts = []

try:
    with open(vcf_path, 'r', encoding='utf-8') as f:
        content = f.read()

    names = re.findall(r'FN:(.*)', content)
    for name in names:
        name = clean(name)
        if name:
            contacts.append(name)

    if contacts:
        add(
            "Who are the people in Lokesh's life and contacts?",
            "People in Lokesh's contacts: " + ", ".join(contacts),
            "contacts"
        )
    print(f"  OK: {len(contacts)} contacts")
except Exception as e:
    print(f"  ERROR Contacts: {e}")


# ============================================================
# 8. TASKS
# ============================================================
print("Processing Tasks...")
tasks_path = os.path.join(BASE, "Tasks", "Tasks.json")

try:
    with open(tasks_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    tasks = []
    for item in data.get("items", []):
        title = clean(item.get("title", ""))
        notes = clean(item.get("notes", ""))
        if title:
            tasks.append(title + (f": {notes}" if notes else ""))

    if tasks:
        add(
            "What are Lokesh's tasks and priorities?",
            "Lokesh's tasks: " + "; ".join(tasks),
            "tasks"
        )
    print(f"  OK: {len(tasks)} tasks")
except Exception as e:
    print(f"  ERROR Tasks: {e}")


# ============================================================
# SAVE
# ============================================================
print("\nSaving dataset...")

jsonl_path = os.path.join(OUT, "friday_training_data.jsonl")
with open(jsonl_path, 'w', encoding='utf-8') as f:
    for item in training_data:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')

print("\n" + "="*60)
print("DATASET SUMMARY")
print("="*60)

sources = {}
for item in training_data:
    s = item["source"]
    sources[s] = sources.get(s, 0) + 1

for source, count in sorted(sources.items(), key=lambda x: -x[1]):
    print(f"  {source:<25} {count:>5} samples")

print(f"\n  TOTAL SAMPLES:  {len(training_data)}")
print(f"  SAVED TO:       {jsonl_path}")
print("="*60)
print("\nFriday's training dataset is ready!")