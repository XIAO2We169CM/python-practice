text = open("设备维修手册2.txt", encoding="utf-8").read()

# 方法 1：按行切
lines = text.splitlines()
print("按行切：", len(lines), "行")
for line in lines:
    if "E07" in line:
        print("  找到：", line)

# 方法 2：按空行切成块
chunks = []
for c in text.split("\n\n"):
    if c.strip() != "":
        chunks.append(c.strip())
print("按空行切：", len(chunks), "块")
for c in chunks:
    print(len(c), "字 |", c.splitlines()[0])

word = "E07"
for c in chunks:
    if word in c:
        print("找到这一块：")
        print(c)