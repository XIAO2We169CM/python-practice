import chromadb
from langchain_deepseek import ChatDeepSeek
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()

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

# ③ 建库：内存库，每次重建
client = chromadb.Client()
col = client.create_collection(name="manual", metadata={"hnsw:space": "ip"})
chunks = load_chunks("设备维修手册2.txt")
ids = []
vecs = []
for i in range(len(chunks)):
    ids.append("块" + str(i + 1))
    vecs.append(to_vec(chunks[i]))
col.add(ids=ids, documents=chunks, embeddings=vecs)

# ④ 检索：前 2 名，过门槛才用（和 day41 一样）
def search(question):
    r = col.query(query_embeddings=[to_vec(question)], n_results=2)
    found = []
    for i in range(len(r["ids"][0])):
        if r["distances"][0][i] < 1:
            found.append(r["documents"][0][i])
    return found

# ⑤ 链：模板 → 模型 → 只要文字（day44 学的）
llm = ChatDeepSeek(model="deepseek-flash",
                   api_key=key,
                   max_tokens=300,
                   extra_body={"thinking": {"type": "disabled"}})
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是注塑车间的设备维修助手。只根据下面的手册内容回答，"
               "只回答和问题直接有关的内容。"
               #"问题的说法和手册不一样、但意思相同时（比如“油太烫”就是“油温过高”），照手册回答。"
               "手册里没有的，就回答“手册里没有写”。\n手册内容：\n{manual}"),
    ("user", "{question}")])
chain = prompt | llm | StrOutputParser()

# ⑥ RAG：先检索，找到了才问 AI
def rag(question):
    found = search(question)
    print("问：", question, "| 用了", len(found), "块")
    if len(found) == 0:
        return "手册里没有写（没问 AI）"
    ref = ""
    for f in found:
        ref = ref + f + "\n\n"        
    return chain.invoke({"manual": ref, "question": question})

questions = ["油太烫了怎么办？", "冷却器多久清洗一次？", "机器响了"]
for q in questions:
    print("答：", rag(q))
    print("-" * 20)