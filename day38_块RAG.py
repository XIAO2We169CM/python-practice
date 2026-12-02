import requests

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

# ⓪ 加载 + 切分
text = open("设备维修手册2.txt", encoding="utf-8").read()
chunks = []
for c in text.split("\n\n"):
    if c.strip() != "":
        chunks.append(c.strip())
print("手册切成", len(chunks), "块")

question = "注塑机报警E07怎么处理？"
word = "E07"

# ① 检索：找出含关键词的块
found = []
for c in chunks:
    if word in c:
        found.append(c)
print("找到", len(found), "块")

# ② 增强：块与块之间空一行
ref = ""
for f in found:
    ref = ref + f + "\n\n"
system = ("你是注塑车间的设备维修助手。只根据下面的手册内容回答，"
          "手册里没有的，就回答“手册里没有写”。\n手册内容：\n" + ref)

# ③ 生成
a2 = ask([{"role": "system", "content": system},
          {"role": "user", "content": question}])
print("【给了手册】", a2)