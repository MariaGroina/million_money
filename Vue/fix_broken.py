import re
content = open("Vue/src/App.vue", encoding="utf-8").read()
# Fix ALL broken :class bindings where " after } was removed
# The bad replace turned :class="{... }" into :class="{... }
# Fix: find :class="{" + content + "}"> and add " between } and >
content = re.sub(r'(:class="\{[^}]*)\}(>)', r'\1"\2', content)
open("Vue/src/App.vue", "w", encoding="utf-8", newline="").write(content)
print("Fixed broken :class bindings")
