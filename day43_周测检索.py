import chromadb

# ① 加载 + 切分（和 day41 一样）
def load_chunks(path):
    text = open(path, encoding="utf-8").read()
    chunks = []
    for c in text.split("\n\n"):
        if c.strip() != "":
            chunks.append(c.strip())
    return chunks

# ② 文字 → 向量（和 day41 一样，6 组）
dims = [["干燥", "烘料"],
        ["温度", "热"],
        ["机械手"],
        ["吸盘", "掉"],
        ["原点"],
        ["水"],
        ["保养", "清理", "过滤网"],
        ["密封圈","A09"]]


def to_vec(t):
    v = []
    for group in dims:
        n = 0
        for w in group:
            if w in t:
                n = n + 1
        v.append(n)
    return v

# ③ 建库：测试用内存库，每次重建（改 dims 也不怕）
client = chromadb.Client()
col = client.create_collection(name="test", metadata={"hnsw:space": "ip"})
chunks = load_chunks("设备维修手册3.txt")
ids = []
vecs = []
for i in range(len(chunks)):
    ids.append("块" + str(i + 1))
    vecs.append(to_vec(chunks[i]))
col.add(ids=ids, documents=chunks, embeddings=vecs)

# ④ 检索：这次只要块的编号
def search_ids(question):
    r = col.query(query_embeddings=[to_vec(question)], n_results=2)
    found = []
    for i in range(len(r["ids"][0])):
        if r["distances"][0][i] < 1:
            found.append(r["ids"][0][i])
    return found

# ⑤ 考卷：[问题, 应该找到的块]，"无" = 手册里没有，一块都不该找
tests = [["干燥机温度上不去", "块1"],
         ["产品老是掉", "块2"],
         ["机械手不回原点怎么办？", "块3"],
         ["模温机漏水", "块4"],
         ["过滤网多久清理一次？", "块5"],
         ["报警A09", "块3"],
         ["密封圈坏了", "块4"],
         ["电脑死机了", "无"]]

# ⑥ 批改
ok = 0
for t in tests:
    q = t[0]
    want = t[1]
    found = search_ids(q)
    if want == "无" and len(found) == 0:
        ok = ok + 1
        print("✔", q, "| 一块都没找，对")
    elif want in found:
        ok = ok + 1
        print("✔", q, "| 找到", want)
    else:
        print("✘", q, "| 应该", want, "| 实际", found)
print("命中", ok, "/", len(tests), "=", round(ok / len(tests) * 100), "%")