import re
content = open("Vue/src/App.vue", encoding="utf-8").read()
# Fix backslash-bactick to just backtick
content = content.replace("\\\u0060", "\u0060")
# Fix backslash-dollar to just dollar
content = content.replace("\\\u0024", "\u0024")
open("Vue/src/App.vue", "w", encoding="utf-8", newline="").write(content)
print("Fixed escape sequences")
print("Sample:", repr(content[200:250]))
