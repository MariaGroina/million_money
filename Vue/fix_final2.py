import re

with open("Vue/src/App.vue", "r", encoding="utf-8") as f:
    content = f.read()

# Find key positions
script_end = content.find("</script>")
style_start = content.find("<style>")
style_end = content.rfind("</style>") + len("</style>")

# Extract CSS section
css_section = content[style_start:style_end] if style_start > -1 else ""

# Find the start of the orphaned computed section
# It appears after function money() closing brace
computed_start = content.find("  computed: {", content.find("function money"))

# Find the closing brace of the orphaned section and the duplicate export default
dup_export = content.find("export default {", computed_start + 50)

# Build the correct file
# 1. Template + components + function money (up to computed_start)
part1 = content[:computed_start]

# 2. Proper export default header
export_header = '''  components: {
    AmountBoard,
    OfferModal,
    JudgePanel,
    PlayerPanel,
    RoomLog,
    HistoryPanel,
    LeaderBoard
  },
  data() {
    return {
      view: 'home',
      singleGame: null,
      room: null,
      token: localStorage.getItem('moneyGameToken') || '',
      loading: false,
      message: '',
      showLargeScreen: false,
      poller: null,
      multiForm: {
        nickname: localStorage.getItem('moneyGameNickname') || '',
        code: '',
        people: 2,
        first: 3
      },
      joinForm: {
        nickname: localStorage.getItem('moneyGameNickname') || '',
        code: ''
      },
      peopleOptions: [2, 3, 4, 5, 6, 7, 8],
      firstOptions: [1, 2, 3, 4, 5, 6, 7, 8],
      chestIcon
    }
  },
'''

# 3. From computed: { to </script>, skipping the duplicate export default
# The content from computed_start to dup_export is the valid part
# Then we take everything AFTER dup_export to script_end
part3 = content[computed_start:dup_export]  # valid computed + methods (without export default wrapper)

# Skip the duplicate export default section and everything up to </script>
# Keep from </script> to end
part4 = content[script_end:]  # includes </script> + style section

# Combine
new_content = "export default {\n" + export_header + part3 + "\n" + part4

# Now prepend the pre-export default content (template + imports + components + function money)
full_content = part1 + new_content

with open("Vue/src/App.vue", "w", encoding="utf-8", newline="\n") as f:
    f.write(full_content)

print(f"Fixed. File size: {len(full_content)} bytes")
print(f"Part1 ends with: {part1[-50:]}")
print(f"Export header starts: {export_header[:50]}")
