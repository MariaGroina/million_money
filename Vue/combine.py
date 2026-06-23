import sys
with open("Vue/src/App.vue", "w", encoding="utf-8") as out:
    for fn in ["part_a.txt", "part_b1.txt", "part_b2.txt", "part_b3.txt", "part_c.txt", "part_d.txt"]:
        with open("Vue/" + fn, "r", encoding="utf-8") as inp:
            out.write(inp.read())
        out.write("\n\n")
print("Combined OK")
