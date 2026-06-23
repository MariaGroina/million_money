import re
lines = open("Vue/src/App.vue", encoding="utf-8").read().split("\n")
# Fix the broken structure at lines 358-383
# 358:       chestIcon  (last data property, needs closing)
# 359-383: broken content (misplaced modeTitle body, out-of-place computed props)
# 384+:    correct structure

# Replace lines 357 to 383 (inclusive)
# First get the current content around line 358 for context check
print("Before fix:")
print(f"L358: {lines[358][:60]}")
print(f"L359: {lines[359][:60]}")

# New lines to insert
new_lines = [
    "      chestIcon",
    "    }",
    "  },",
    "  computed: {",
    "    showLargeScreenBtn() {",
    "      return (this.view === 'singleGame' && this.singleGame) || (this.view === 'multiRoom' && this.room)",
    "    },",
    "    activeAmounts() {",
    "      if (this.view === 'singleGame' && this.singleGame) return this.singleGame.amountBoard",
    "      if (this.view === 'multiRoom' && this.room) return this.room.amountBoard",
    "      return []",
    "    },",
    "    modeTitle() {",
    "      if (this.view === 'singleGame') return chr244+chr064+chr188+chr044+chr032",
    '      if (this.view === \'multiRoom\') return `多人房间 ${this.room ? this.room.code : \'\'}`',
    "      if (this.view === 'multiLobby') return '多人模式'",
    "      return ''",
    "    },",
]

# Replace lines 358 to 383 with new_lines
lines[358:384] = new_lines

open("Vue/src/App.vue", "w", encoding="utf-8", newline="").write("\n".join(lines))
print("Fixed structure at lines 358-383")
