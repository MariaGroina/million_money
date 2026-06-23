import re
content = open("Vue/src/App.vue", encoding="utf-8").read()
# Fix :class bindings where " after } was removed
# The bad replace turned :class="{... }" into :class="{... }
# Fix: find :class="{" + content + "}" and add missing " between } and >
# Regex captures: \1 = :class="{... }" including }, \2 = > or newline
# Replacement: \1"\2  adds " back after }
content = re.sub(r'(:class="\{[^}]*\})([>\n])', r'\1"\2', content)
open("Vue/src/App.vue", "w", encoding="utf-8", newline="").write(content)
print("Data fixed")
