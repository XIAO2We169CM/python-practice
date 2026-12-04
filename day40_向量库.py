import chromadb

# ⓪ 加载 + 切分（Day38）
text = open("设备维修手册2.txt", encoding="utf-8").read()
chunks = []
for c in text.split("\n\n"):
    if c.strip() != "":
        chunks.append(c.strip())

# ① 文字 → 向量（Day39，6 组）
dims = [["温", "烫", "热"],
        ["液压", "油"],
        ["冷却", "水"],
        ["顶针"],
        ["保养", "清洗", "清理"],
        ["更换", "换"]]

def to_vec(t):
    v = []
    for group in dims:
        n = 0
        for w in group:
            if w in t:
                n = n + 1
        v.append(n)
    return v

# ② 建库，把每块存进去：编号、原文、向量
client = chromadb.Client()
col = client.create_collection(name="manual", metadata={"hnsw:space": "ip"})
ids = []
vecs = []
for i in range(len(chunks)):
    ids.append("块" + str(i + 1))
    vecs.append(to_vec(chunks[i]))
col.add(ids=ids, documents=chunks, embeddings=vecs)
print("存进去", col.count(), "块")

# ③ 查：问题变向量，要前 2 名
question = "冷却器多久清洗一次？"
r = col.query(query_embeddings=[to_vec(question)], n_results=2)
print(r["ids"])
print(r["distances"])
for i in range(len(r["ids"][0])):
    print(r["ids"][0][i], r["distances"][0][i], r["documents"][0][i].splitlines()[0])
#for i in range(len(r["ids"][0])):
    #if r["distances"][0][i] < 1:
        #print("用：", r["documents"][0][i].splitlines()[0])
    #else:
        #print("不用：", r["ids"][0][i])