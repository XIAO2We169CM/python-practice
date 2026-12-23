import chromadb, os

SRC = r"E:\workbuddy\AI学习\AI应用开发求职\python练习\作品1_维修助手\手册"
names = ["设备维修手册2", "设备维修手册3", "设备维修手册4"]

# ① 数据清洗：去掉空行、行首尾空格、全角空格
def clean(block):
    out = []
    for ln in block.replace("\u3000", " ").split("\n"):
        ln = ln.strip()
        if ln != "":
            out.append(ln)
    return out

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

# ③ 维度：17 组 + 3 组周期 + 4 组设备 + 1 组油位
dims = [["温", "烫", "热"],
        ["液压", "油"],
        ["冷却"],
        ["水"],
        ["顶针"],
        ["保养", "清洗", "清理"],
        ["更换", "换", "坏"],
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
        ["油位"]]

def to_vec(t):
    v = []
    for group in dims:
        n = 0
        for w in group:
            if w in t:
                n = n + 1
        v.append(n)
    return v

client = chromadb.Client()
col = client.get_or_create_collection(name="manual", metadata={"hnsw:space": "ip"})
ids, docs, vecs, metas = [], [], [], []
for name in names:
    for c in load_chunks(os.path.join(SRC, name + ".txt")):
        ids.append("块" + str(len(ids) + 1))
        docs.append(c)
        vecs.append(to_vec(c))
        metas.append({"file": name})
col.upsert(ids=ids, documents=docs, embeddings=vecs, metadatas=metas)

def search(question, k=2):
    r = col.query(query_embeddings=[to_vec(question)], n_results=k)
    found = []
    for i in range(len(r["ids"][0])):
        if r["distances"][0][i] < 1:
            found.append([r["metadatas"][0][i]["file"], r["documents"][0][i]])
    return found

exam = [["油太烫了怎么办？", ["【E07 液压油温过高】"]],
        ["模温机漏水", ["【模温机漏水】"]],
        ["产品老是掉", ["【A05 机械手掉件】"]],
        ["顶针退不回来", ["【E12 顶针没有退回】"]],
        ["加热圈坏了", ["【加热圈更换】"]],
        ["机械手回不到原点", ["【A09 机械手不回原点】"]],
        ["干燥机温度不够", ["【A01 干燥机温度不够】"]],
        ["机器响了", []],
        ["空压机气压上不去", ["【K01 空压机压力不够】"]],
        ["冷水机不冷了", ["【冷水机不制冷】"]],
        ["冷水机缺水", ["【冷水机缺水报警】"]],
        ["料筒温度比设定值低20度", ["【E01 料筒温度过低】"]],
        ["空压机温度过高", ["【K03 空压机温度过高】"]],
        ["每班保养要做什么？", ["【日常保养·每班】"]],
        ["每周保养做什么？", ["【每周保养·清理】", "【每周保养·检查】"]],
        ["每月保养做什么？", ["【日常保养·每月】", "【每月保养·清理】", "【每月保养·检查】"]],
        ["过滤网多久清理一次？", ["【每周保养·清理】"]],
        ["液压油位多久检查一次？", ["【日常保养·每周】"]],
        ["冷却器多久清洗一次？", ["【日常保养·每月】"]],
        ["吸盘和气管漏气要查什么？", ["【每周保养·检查】"]]]

# ④ 评测：命中率（第 1 名对不对）+ 召回率（该给的资料给全没有）
def evaluate(k=2):
    hit = 0
    got = 0
    tot = 0
    miss = []
    for t in exam:
        ask = t[0]
        want = t[1]
        found = search(ask, k)
        heads = [f[1].splitlines()[0] for f in found]
        if want == []:
            if heads == []:
                hit = hit + 1
            else:
                miss.append(ask)
            tot = tot + 1
            continue
        if heads != [] and heads[0] in want:
            hit = hit + 1
        else:
            miss.append(ask)
        for h in heads:
            if h in want:
                got = got + 1
        tot = tot + len(want)
    return hit, got, tot, miss

print("块数", len(ids))
print("维度", len(dims))
for k in (1, 2, 3):
    hit, got, tot, miss = evaluate(k)
    print("k=" + str(k), "命中", str(hit) + "/" + str(len(exam)), "召回", str(got) + "/" + str(tot),
          "错题：", " ".join(miss))