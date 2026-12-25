import chromadb
import streamlit as st
from langchain_deepseek import ChatDeepSeek
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()

# ① 加载 + 切分：手册放在“手册”文件夹里，一本一本读
names = ["设备维修手册2", "设备维修手册3", "设备维修手册4"]

def clean(block):
    out = []
    for ln in block.replace("\u3000", " ").split("\n"):
        ln = ln.strip()
        if ln != "":
            out.append(ln)
    return out

# ② 文字 → 向量：两本手册的关键词合在一起，25 组
# ② 切分：保养块按周期拆成一行一块，标题单独一行并带上周期
def load_chunks(path):
    text = open(path, encoding="utf-8").read()
    chunks = []
    for block in text.split("\n\n"):
        lines = clean(block)
        if lines == []:
            continue
        title = lines[0]
        if "保养" in title and len(lines) > 2:
            for ln in lines[1:]:
                chunks.append("【" + title.strip("【】") + "·" + ln[:2] + "】\n" + ln)
        else:
            chunks.append("\n".join(lines))
    return chunks

dims = [["温", "烫", "热"],
        ["液压", "油"],
        ["冷却"],
        ["水"],
        ["顶针"],
        ["保养", "清洗", "清理"],
        ["更换", "换","坏"],
        ["加热圈"],
        ["干燥", "烘料"],
        ["机械手"],
        ["吸盘", "掉"],
        ["原点"],
        ["过滤网"],
        ["密封圈", "漏"],       
        ["气压", "压力"],
        ["缺水", "补水"],
        ["制冷", "不冷"],
        ["每班"],
        ["每周"],
        ["每月"],
        ["空压机"],
        ["料筒"],
        ["冷水机"],
        ["模温机"],
        ["油位"],
        ["气", "管"]]

def to_vec(t):
    v = []
    for group in dims:
        n = 0
        for w in group:
            if w in t:
                n = n + 1
        v.append(n)
    return v

# ③ 建库：每一块都记下来自哪本手册（metadatas）
client = chromadb.Client()
col = client.get_or_create_collection(name="manual", metadata={"hnsw:space": "ip"})
ids = []
docs = []
vecs = []
metas = []
for name in names:
    for c in load_chunks("手册/" + name + ".txt"):
        ids.append("块" + str(len(ids) + 1))
        docs.append(c)
        vecs.append(to_vec(c))
        metas.append({"file": name})
col.upsert(ids=ids, documents=docs, embeddings=vecs, metadatas=metas)

# ④ 检索：每个结果是 [手册名, 块的文字]
def search(question):
    r = col.query(query_embeddings=[to_vec(question)], n_results=2)
    found = []
    for i in range(len(r["ids"][0])):
        if r["distances"][0][i] < 1:
            found.append([r["metadatas"][0][i]["file"], r["documents"][0][i]])
    return found

# ⑤ 链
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

# ⑥ RAG：来源里写上手册名
def rag(question):
    found = search(question)
    print("问：", question, "| 用了", len(found), "块")
    if len(found) == 0:
        return "手册里没有写（没问 AI）"
    ref = ""
    src = "来源："
    for i in range(len(found)):
        file = found[i][0]
        text = found[i][1]
        ref = ref + "[资料" + str(i + 1) + "]" + text + "\n\n"
        src = src + " 资料" + str(i + 1) + " " + file + text.splitlines()[0]
    answer = chain.invoke({"manual": ref, "question": question})
    return answer + "\n\n" + src

# ⑦ 网页：侧栏显示加载了哪些手册
st.sidebar.header("已加载的手册")
for name in names:
    st.sidebar.write(name)
st.sidebar.write("共 " + str(len(ids)) + " 块")

st.title("注塑车间维修助手")
st.caption("根据车间设备维修手册回答，每条回答都附手册来源")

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

    # ⑧ 考卷：只测检索，不问 AI（不花钱）。第 1 名是对的那块才算命中
exam = [["油太烫了怎么办？", "【E07 液压油温过高】"],
        ["模温机漏水", "【模温机漏水】"],
        ["产品老是掉", "【A05 机械手掉件】"],
        ["顶针退不回来", "【E12 顶针没有退回】"],
        ["加热圈坏了", "【加热圈更换】"],
        ["机械手回不到原点", "【A09 机械手不回原点】"],
        ["干燥机温度不够", "【A01 干燥机温度不够】"],
        ["机器响了", "无"],
         ["空压机气压上不去", "【K01 空压机压力不够】"],
        ["冷水机不冷了", "【冷水机不制冷】"],
        ["冷水机缺水", "【冷水机缺水报警】"]]

if st.sidebar.button("跑考卷"):
    ok = 0
    for t in exam:
        ask = t[0]
        want = t[1]
        found = search(ask)
        top = "无"
        if len(found) > 0:
            top = found[0][1].splitlines()[0]
        if top == want:
            ok = ok + 1
            st.sidebar.write("✔ " + ask)
        else:
            st.sidebar.write("✘ " + ask + " → " + top)
    st.sidebar.write("命中 " + str(ok) + " / " + str(len(exam)))