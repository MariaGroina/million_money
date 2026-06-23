# -*- coding: utf-8 -*-
"""
App.vue 中文乱码修复
修复原理：将乱码字符串用 GBK 编码得到原始 UTF-8 字节，再用 UTF-8 解码。
"""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

path = "Vue/src/App.vue"

with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# Find all garbled strings - characters that are likely corrupted Chinese
import re

# Strategy: find all sequences of CJK characters that, when encoded as GBK,
# produce valid UTF-8 bytes that decode to correct Chinese.

def fix_garbled(match):
    s = match.group(0)
    try:
        raw_bytes = s.encode("gbk")
        fixed = raw_bytes.decode("utf-8")
        if fixed != s:
            print(f"  {s!r} -> {fixed!r}")
            return fixed
    except:
        pass
    return s

# Match sequences of characters that look like garbled Chinese (CJK Unified Ideographs)
# The garbled chars are typically in the CJK range U+4E00-U+9FFF or similar
# But we need to be careful not to match already-correct characters

# Let me first find all potential garbled strings in the file
cjk_pattern = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]+')

# Find all CJK sequences
matches = cjk_pattern.findall(text)
print(f"Found {len(matches)} CJK sequences")

# Try to fix each unique one
fixed_count = 0
for m in sorted(set(matches), key=len, reverse=True):
    if len(m) < 2:
        continue
    try:
        raw_bytes = m.encode("gbk")
        fixed = raw_bytes.decode("utf-8")
        if fixed != m and all('\u4e00' <= c <= '\u9fff' for c in fixed):
            text = text.replace(m, fixed)
            fixed_count += 1
            print(f"  {m!r} -> {fixed!r}")
    except:
        pass

print(f"\nFixed {fixed_count} strings")

# Write back
with open(path, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(text)

print("Done!")
