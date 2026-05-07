import os

takeout_path = r"C:\Users\lokes\OneDrive\Desktop\Takeout\Takeout"

print("=" * 60)
print("FRIDAY DATA EXPLORER")
print("=" * 60)

valuable = []

for folder in sorted(os.listdir(takeout_path)):
    folder_path = os.path.join(takeout_path, folder)
    if os.path.isdir(folder_path):
        file_count = 0
        folder_size = 0
        for root, dirs, files in os.walk(folder_path):
            for f in files:
                fp = os.path.join(root, f)
                try:
                    folder_size += os.path.getsize(fp)
                    file_count += 1
                except:
                    pass
        
        size_mb = folder_size / (1024 * 1024)
        flag = ""
        if folder in ["Mail", "Google Chat", "Calendar", "Drive",
                      "Contacts", "My Activity", "Tasks", "NotebookLM"]:
            flag = " ← VALUABLE"
            valuable.append((folder, size_mb, file_count))
        
        print(f"{folder:<40} {size_mb:>8.2f} MB  ({file_count} files){flag}")

print("=" * 60)
print("\nKEY FOLDERS FOR FRIDAY:")
for name, size, count in valuable:
    print(f"  → {name}: {size:.2f} MB, {count} files")