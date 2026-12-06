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
dims = [["温", "烫", "热"],
        ["液压", "油"],
        ["冷却", "水"],
        ["顶针"],
        ["保养", "清洗", "清理"],
        ["更换", "换"],
        ["E12"],
        ["万用表", "电阻"]]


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
chunks = load_chunks("设备维修手册2.txt")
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
tests = [["油太烫了怎么办？", "块2"],
         ["冷却器多久清洗一次？", "块5"],
         ["顶针卡住了怎么办？", "块3"],
         ["怎么换加热圈？", "块4"],
         ["料筒温度上不去", "块1"],
         ["屏幕显示E12", "块3"],
         ["万用表测什么？", "块4"],
         ["机器响了", "无"],
         ["水管漏水了", "无"],
         ["液压油温超过55度", "块2"]]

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