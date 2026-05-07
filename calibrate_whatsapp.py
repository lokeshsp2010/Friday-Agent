import pyautogui
import time

print("=" * 50)
print("WHATSAPP COORDINATE CALIBRATOR")
print("=" * 50)
print()
print("Step 1: Open WhatsApp Web in Chrome NOW")
print("Step 2: Wait for it to fully load")
print("Step 3: Come back here and press Enter")
input()

print("\nMove your mouse to the SEARCH BOX in WhatsApp")
print("(The box that says 'Search or start new chat')")
print("You have 5 seconds...")
for i in range(5, 0, -1):
    print(f"{i}...", end=" ", flush=True)
    time.sleep(1)
x, y = pyautogui.position()
print(f"\n✅ Search box: ({x}, {y})")
SEARCH_X, SEARCH_Y = x, y

print("\nMove your mouse to the FIRST CHAT RESULT area")
print("(Where contacts appear after searching)")
print("You have 5 seconds...")
for i in range(5, 0, -1):
    print(f"{i}...", end=" ", flush=True)
    time.sleep(1)
x, y = pyautogui.position()
print(f"\n✅ First result: ({x}, {y})")
RESULT_X, RESULT_Y = x, y

print("\nMove your mouse to the MESSAGE INPUT BOX")
print("(The 'Type a message' box at the bottom)")
print("You have 5 seconds...")
for i in range(5, 0, -1):
    print(f"{i}...", end=" ", flush=True)
    time.sleep(1)
x, y = pyautogui.position()
print(f"\n✅ Message box: ({x}, {y})")
MSG_X, MSG_Y = x, y

print("\n" + "=" * 50)
print("YOUR WHATSAPP COORDINATES:")
print("=" * 50)
print(f"SEARCH_X, SEARCH_Y  = {SEARCH_X}, {SEARCH_Y}")
print(f"RESULT_X, RESULT_Y  = {RESULT_X}, {RESULT_Y}")
print(f"MSG_X, MSG_Y        = {MSG_X}, {MSG_Y}")
print()

# Save to file
with open("whatsapp_coords.txt", "w") as f:
    f.write(f"SEARCH_X={SEARCH_X}\n")
    f.write(f"SEARCH_Y={SEARCH_Y}\n")
    f.write(f"RESULT_X={RESULT_X}\n")
    f.write(f"RESULT_Y={RESULT_Y}\n")
    f.write(f"MSG_X={MSG_X}\n")
    f.write(f"MSG_Y={MSG_Y}\n")

print("✅ Saved to whatsapp_coords.txt")
print("Now paste these into friday_tools.py send_whatsapp method!")