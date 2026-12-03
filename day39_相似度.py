text = open("设备维修手册2.txt", encoding="utf-8").read()
chunks = []
for c in text.split("\n\n"):
    if c.strip() != "":
        chunks.append(c.strip())

# 每一组 = 一种意思，组里是意思相近的字词
dims = [["温", "烫", "热"],
        ["液压", "油"],
        ["冷却", "水"],
        ["顶针"],
        ["保养", "清洗", "清理"],
        ["更换", "换"]]


# 文字 → 向量：每组数一数有几个词出现
def to_vec(t):
    v = []
    for group in dims:
        n = 0
        for w in group:
            if w in t:
                n = n + 1
        v.append(n)
    return v

# 相似分：同一位置相乘再加起来
def score(a, b):
    s = 0
    for i in range(len(a)):
        s = s + a[i] * b[i]
    return s

question = "油太烫了怎么办？"
q = to_vec(question)
print("问题向量：", q)

best = ""
best_s = -1
for c in chunks:
    s = score(q, to_vec(c))
    print(s, to_vec(c), c.splitlines()[0])
    if s > best_s:
        best_s = s
        best = c
print("最像的一块：")
print(best)