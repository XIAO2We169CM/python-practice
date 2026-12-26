import chromadb, os

#SRC = r"E:\workbuddy\AI学习\AI应用开发求职\python练习\作品1_维修助手\手册"
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "手册")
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

# ③ 维度：17 组 + 3 组周期 + 4 组设备 + 1 组油位 + 1 组气管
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

client = chromadb.Client()
col = client.get_or_create_collection(name="manual26", metadata={"hnsw:space": "ip"})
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
            # 拒答题没有应召回的资料，分母不变
            continue
        if heads != [] and heads[0] in want:
            hit = hit + 1
        else:
            miss.append(ask)
        for h in heads:
            if h in want:
                got = got + 1
        tot = tot + len(want)
    assert tot == sum(len(w) for ask, w in exam)
    return hit, got, tot, miss

print("块数", len(ids))
print("维度", len(dims))
for k in (1, 2, 3):
    hit, got, tot, miss = evaluate(k)
    print("k=" + str(k), "命中", str(hit) + "/" + str(len(exam)), "召回", str(got) + "/" + str(tot),
          "错题：", " ".join(miss))

# ⑤ 补充问法：暂定标签，用于诊断，不作为生产准确率
outside = [
    ["油温太高了怎么弄", ["【E07 液压油温过高】"]],
    ["机器手夹不住产品", ["【A05 机械手掉件】"]],
    ["吸盘漏气", ["【每周保养·检查】"]],
    ["气管漏气怎么办", ["【每周保养·检查】"]],
    ["空压机打不上气", ["【K01 空压机压力不够】"]],
    ["冷水机报警说没水", ["【冷水机缺水报警】"]],
    ["料筒加热不够", ["【E01 料筒温度过低】"]],
    ["模具温度上不去", []],  # 没有对应故障条目，不能推断为漏水
    ["今天开机要做什么保养", ["【日常保养·每班】"]],
    ["冷却器什么时候洗", ["【日常保养·每月】"]],
    ["干燥机烘不干料", ["【A01 干燥机温度不够】"]],
    ["顶针卡住了", ["【E12 顶针没有退回】"]],
    ["机械手回零失败", ["【A09 机械手不回原点】"]],
    ["加热圈烧了", ["【加热圈更换】"]],
    ["冷水机制冷效果差", ["【冷水机不制冷】"]],
    ["设备有异响", []]]

def evaluate_outside():
    hit = 0
    miss = []
    for ask, want in outside:
        found = search(ask, 1)
        heads = [f[1].splitlines()[0] for f in found]
        if (not want and not heads) or (heads and heads[0] in want):
            hit += 1
        else:
            miss.append(ask)
            print(ask, "实际", heads, "期望", want)
    return hit, miss

print("--- 考卷外 ---")
hit, miss = evaluate_outside()
print("命中", str(hit) + "/" + str(len(outside)), "错题：", " ".join(miss))
