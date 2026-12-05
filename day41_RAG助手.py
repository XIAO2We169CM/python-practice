import requests
import chromadb

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}

def ask(messages):
    body = {"model": "deepseek-flash",
            "messages": messages,
            "thinking": {"type": "disabled"},
            "max_tokens": 300}
    r = requests.post(url, headers=headers, json=body, timeout=60)
    return r.json()["choices"][0]["message"]["content"]

# ① 加载 + 切分
def load_chunks(path):
    text = open(path, encoding="utf-8").read()
    chunks = []
    for c in text.split("\n\n"):
        if c.strip() != "":
            chunks.append(c.strip())
    return chunks

# ② 文字 → 向量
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

# ③ 建库：存到硬盘上的“向量库”文件夹
client = chromadb.PersistentClient(path="向量库")
col = client.get_or_create_collection(name="manual", metadata={"hnsw:space": "ip"})
chunks = load_chunks("设备维修手册2.txt")
ids = []
vecs = []
for i in range(len(chunks)):
    ids.append("块" + str(i + 1))
    vecs.append(to_vec(chunks[i]))
col.upsert(ids=ids, documents=chunks, embeddings=vecs)
print("库里有", col.count(), "块")

# ④ 检索：要前 2 名，过门槛才用
def search(question):
    r = col.query(query_embeddings=[to_vec(question)], n_results=2)
    found = []
    for i in range(len(r["ids"][0])):
        if r["distances"][0][i] < 1:
            found.append(r["documents"][0][i])
    return found

# ⑤ 增强 + 生成
def rag(question):
    found = search(question)
    print("问：", question, "| 用了", len(found), "块")
    if len(found) == 0:
        return "手册里没有写（没问 AI）"
    ref = ""
    for f in found:
        ref = ref + f + "\n\n"
    system = ("你是注塑车间的设备维修助手。只根据下面的手册内容回答，"
              "只回答和问题直接有关的内容，"
              "手册里没有的，就回答“手册里没有写”。\n手册内容：\n" + ref)
    return ask([{"role": "system", "content": system},
                {"role": "user", "content": question}])

questions = ["油太烫了怎么办？", "冷却器多久清洗一次？", "机器响了","顶针卡住了怎么办？"]
for q in questions:
    print("答：", rag(q))
    print("-" * 20)