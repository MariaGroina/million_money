# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")

with open(r"o:\Awork\PycharmProjects\million_money\Vue\src\App.vue", "r", encoding="utf-8") as f:
    content = f.read()

# Find all ' characters that look out of place
import re

# Find lines with trailing '
for i, line in enumerate(content.split('\n'), 1):
    stripped = line.rstrip('\r')
    if stripped.endswith("'") and not stripped.rstrip("'").endswith("'") and 'template' not in stripped and 'script' not in stripped:
        # Check if it's in a reasonable context
        if 'button>' in stripped or 'div>' in stripped or 'span>' in stripped:
            print(f"Line {i}: {stripped!r}")
