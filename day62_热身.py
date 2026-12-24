# A 我猜：['A', 'B', ''] 2
text = "A\n\nB\n\n"
parts = text.split("\n\n")
print(parts, len([x for x in parts if x.strip()]))

# B 我猜：[3, 2]
dims = [["气", "管", "漏"], ["保养", "每周"]]
t = "气管漏气，每周保养要检查"
v = []
for group in dims:
    n = 0
    for w in group:
        if w in t:
            n += 1
    v.append(n)
print(v)

# C 我猜：[0.999, -2.0] 2
keep = []
for d in [0.999, 1.0, -2.0, 1.5, 1.0]:
    if d < 1:
        keep.append(d)
print(keep, len(keep))

# D 我猜：UnicodeDecodeError
data = "趋势".encode("gbk")
try:
    print(data.decode("utf-8"))
except UnicodeDecodeError as e:
    print(type(e).__name__)