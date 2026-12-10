import chromadb
import streamlit as st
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

# ③ 建库：内存库。网页每操作一次程序就从头跑一遍，所以用 get_or_create + upsert
client = chromadb.Client()
col = client.get_or_create_collection(name="manual", metadata={"hnsw:space": "ip"})
chunks = load_chunks("设备维修手册2.txt")
ids = []
vecs = []
for i in range(len(chunks)):
    ids.append("块" + str(i + 1))
    vecs.append(to_vec(chunks[i]))
col.upsert(ids=ids, documents=chunks, embeddings=vecs)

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
               "问题的说法和手册不一样、但意思相同时（比如“油太烫”就是“油温过高”），照手册回答。"
               "回答最后写上用的是哪条资料，比如（来自资料1）。"
               "手册里没有的，就回答“手册里没有写”。\n手册内容：\n{manual}"),
    ("user", "{question}")])
chain = prompt | llm | StrOutputParser()

# ⑥ RAG：先检索，找到了才问 AI；资料编上号，回答后面附上来源
def rag(question):
    found = search(question)
    print("问：", question, "| 用了", len(found), "块")
    if len(found) == 0:
        return "手册里没有写（没问 AI）"
    ref = ""
    src = "来源："
    for i in range(len(found)):
        ref = ref + "[资料" + str(i + 1) + "]" + found[i] + "\n\n"
        src = src + " 资料" + str(i + 1) + found[i].splitlines()[0]
    answer = chain.invoke({"manual": ref, "question": question})
    return answer + "\n\n" + src

# ⑦ 网页：标题 + 聊天记录 + 输入框
st.title("注塑车间维修助手")
st.caption("根据《设备维修手册2》回答，每条回答都附手册来源")

if "history" not in st.session_state:
    st.session_state.history = []

for m in st.session_state.history:
    with st.chat_message(m[0]):
        st.write(m[1])

q = st.chat_input("输入问题，比如：油太烫了怎么办？")
if q:
    with st.chat_message("user"):
        st.write(q)
    a = rag(q)
    with st.chat_message("assistant"):
        st.write(a)
    st.session_state.history.append(["user", q])
    st.session_state.history.append(["assistant", a])