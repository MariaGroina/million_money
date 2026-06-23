import re
with open("Vue/fix_progress.py", "w", encoding="utf-8") as f:
    f.write("""import re
with open(\"Vue/src/App.vue\", \"r\", encoding=\"utf-8\") as f:
    content = f.read()
# Fix progress assignment - change single quotes to backticks
content = re.sub(
    r\"const progress = this\\.room\\.offerStatus \\? '[^']*' : ''\",
    \"const progress = this.room.offerStatus ? `\"
    + chr(36) + \"{this.room.offerStatus.decided}/\" + chr(36) + \"{this.room.offerStatus.total}。` : ''\"
)
# Fix usage lines
content = content.replace(
    \"'你已完成本轮选择，等待其他玩家。\" + chr(36) + \"{progress}'\",
    \"`你已完成本轮选择，等待其他玩家。\" + chr(36) + \"{progress}`\"
)
content = content.replace(
    \"'同意后你的金额变为报价，拒绝后继续下一轮；所有玩家选择后游戏推进。\" + chr(36) + \"{progress}'\",
    \"`同意后你的金额变为报价，拒绝后继续下一轮；所有玩家选择后游戏推进。\" + chr(36) + \"{progress}`\"
)
with open(\"Vue/src/App.vue\", \"w\", encoding=\"utf-8\") as f:
    f.write(content)
print(\"Fixed progress variable\")
""")
