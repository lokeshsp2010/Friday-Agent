import json
import re
from bs4 import BeautifulSoup

IN_PATH  = r"C:\Users\lokes\OneDrive\Desktop\friday\data\processed\friday_training_data.jsonl"
OUT_PATH = r"C:\Users\lokes\OneDrive\Desktop\friday\data\processed\friday_clean.jsonl"

def clean_response(text):
    # Remove HTML tags
    if '<' in text and '>' in text:
        text = BeautifulSoup(text, 'html.parser').get_text()
    # Remove image placeholders
    text = re.sub(r'\[image:.*?\]', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    # Decode HTML entities leftover
    text = text.replace('&nbsp;', ' ').replace('&rsquo;', "'")
    text = text.replace('&mdash;', '—').replace('&amp;', '&')
    text = text.replace('&ndash;', '–').replace('&ldquo;', '"')
    text = text.replace('&rdquo;', '"').replace('&lsquo;', "'")
    return text

kept    = 0
removed = 0
cleaned = 0

with open(IN_PATH, 'r', encoding='utf-8') as fin, \
     open(OUT_PATH, 'w', encoding='utf-8') as fout:
    
    for line in fin:
        item = json.loads(line.strip())
        
        response    = clean_response(item.get("response", ""))
        instruction = item.get("instruction", "").strip()
        
        # Skip bad samples
        if len(response) < 30:          # Too short
            removed += 1
            continue
        if '[image:' in response:       # Image placeholders
            removed += 1
            continue
        if response.startswith('http'): # Just a URL
            removed += 1
            continue
        if len(response) > 3000:        # Trim very long ones
            response = response[:3000]
            cleaned += 1
        
        item["response"] = response
        item["instruction"] = instruction
        fout.write(json.dumps(item, ensure_ascii=False) + '\n')
        kept += 1

print("=" * 50)
print(f"  Original samples : 1517")
print(f"  Removed (bad)    : {removed}")
print(f"  Cleaned (HTML)   : {cleaned}")
print(f"  Final samples    : {kept}")
print(f"  Saved to         : friday_clean.jsonl")
print("=" * 50)

# Preview 2 clean samples
print("\n PREVIEW — 2 clean samples:\n")
with open(OUT_PATH, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i >= 2: break
        item = json.loads(line)
        print(f"INSTRUCTION: {item['instruction']}")
        print(f"RESPONSE: {item['response'][:200]}...")
        print(f"SOURCE: {item['source']}")
        print("-" * 50)