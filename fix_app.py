# encoding: utf-8
import sys
sys.stdout.reconfigure(encoding="utf-8")

# Read the corrupted file
with open('Vue/src/App.vue', 'r', encoding="utf-8") as f:
    lines = f.readlines()

# Remove blank lines (corruption artifacts)
content_lines = [l for l in lines if l.strip()]

# Write back
with open('Vue/src/App.vue', 'w', encoding="utf-8", newline="") as f:
    for l in content_lines:
        f.write(l.rstrip("\n\r") + "\n")

print(f"Fixed: {len(lines)} -> {len(content_lines)} lines")
