import re
with open("Vue/fix_final3.py", "w", encoding="utf-8") as f:
    f.write("""import re
with open(\"Vue/src/App.vue\", \"r\", encoding=\"utf-8\") as f:
    content = f.read()
content = content.replace(chr(0xfeff), \"\")
# Fix progress assignment to use backticks
content = re.sub(
    r\"const progress = this\\.room\\.offerStatus \\? '[^']*' : ''\",
    \"const progress = this.room.offerStatus ? `已选择 \" + chr(36) + \"{this.room.offerStatus.decided}/\" + chr(36) + \"{this.room.offerStatus.total}。` : ''\"
)
with open(\"Vue/src/App.vue\", \"w\", encoding=\"utf-8\") as f:
    f.write(content)
print(\"Done\")
""")
