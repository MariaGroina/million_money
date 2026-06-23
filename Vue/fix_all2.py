content = open("Vue/src/App.vue", encoding="utf-8").read()

# Fix: the bad replace('}"', '}') broke many patterns
# Need to fix specific known patterns
# 1. Line 409: isYou }> }> -> isYou }"> 
content = content.replace("isYou }> }>", 'isYou }"> ')

# 2. Fix specific leaderboard line - isYou }> -> isYou }">
lines = content.split("\n")
for i, l in enumerate(lines):
    if "leaderboard-row" in l and "isYou }>" in l and "isYou }\">" not in l:
        lines[i] = l.replace("isYou }>", 'isYou }">')
content = "\n".join(lines)

# 3. Fix line 11: showLargeScreen true 排行榜 -> 大屏幕
content = content.replace("showLargeScreen = true" + chr(34) + chr(62) + chr(25490) + chr(34892) + chr(27036),
                          "showLargeScreen = true" + chr(34) + chr(62) + chr(22823) + chr(23631) + chr(24149))

open("Vue/src/App.vue", "w", encoding="utf-8", newline="").write(content)
print("All fixes applied")
