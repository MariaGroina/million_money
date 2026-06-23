# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")

import re

# Read the corrupted file
with open("Vue/src/App.vue", "r", encoding="utf-8") as f:
    content = f.read()

# Fix the garbled "???/???" back to 大屏幕
# The original string was: ??? or ???
# Let me check what exact string is there
import re
m = re.search(r'showLargeScreen = true">([^<]+)</button>', content)
if m:
    garbled = m.group(1)
    print(f"Found garbled text: {repr(garbled)}")
    # Replace it with the correct Chinese characters
    content = content.replace(garbled, "\u5927\u5c4f\u5e55")

with open("Vue/src/App.vue", "w", encoding="utf-8", newline="") as f:
    f.write(content)

print("Fixed Chinese characters")
