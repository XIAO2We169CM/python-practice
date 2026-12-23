print("== A ==")
# 我猜：2 12-12 良率，12-13 良率
parts = []
for d in ["12-12", "12-13"]:
    parts.append(d + " 良率")
print(len(parts), "，".join(parts))

print("== B ==")
# 我猜：3 C线 98.1
n = 0
for r in [("A线", 96.5), ("B线", 91.2), ("C线", 98.1)]:
    n = n + 1
print(n, r[0], r[1])

print("== C ==")
# 我猜：False 1 A线
rows = []
for line in ["A线", "D线"]:
    if line == "A线":
        rows.append(line)
print(rows == [], len(rows), "，".join(rows))