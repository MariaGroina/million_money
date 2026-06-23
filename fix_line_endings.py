# -*- coding: utf-8 -*-
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

path = "Vue/src/App.vue"
with open(path, "rb") as f:
    raw = f.read()

# Fix double CRLF
raw = raw.replace(b'\r\r\n', b'\r\n')

with open(path, "wb") as f:
    f.write(raw)

print("Fixed line endings")
