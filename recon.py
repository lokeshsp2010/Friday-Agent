import os

base = r"C:\Users\lokes\OneDrive\Desktop\Takeout\Takeout"
targets = ["Mail", "Google Chat", "My Activity", "NotebookLM", 
           "Calendar", "Contacts", "Tasks"]

for folder in targets:
    path = os.path.join(base, folder)
    print(f"\n{'='*50}")
    print(f"📁 {folder}")
    print(f"{'='*50}")
    for root, dirs, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            size = os.path.getsize(fp) / (1024*1024)
            rel = os.path.relpath(fp, path)
            print(f"  {rel:<60} {size:.3f} MB")