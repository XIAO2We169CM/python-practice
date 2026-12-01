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

lines = open("设备维修手册.txt", encoding="utf-8").read().splitlines()
print("手册共", len(lines), "段")

question = "注塑机报警E07怎么处理？"
word = "E07"

# ⓪ 对照组：不给手册，直接问
a1 = ask([{"role": "user", "content": question}])
print("【不给手册】", a1)

# ① 检索：找出含关键词的段落
found = []
for line in lines:
    if word in line:
        found.append(line)
print("找到", len(found), "段：", found)

# ② 增强：把找到的段落拼进 system
ref = ""
for f in found:
    ref = ref + f + "\n"
system = ("你是注塑车间的设备维修助手。只根据下面的手册内容回答，"
          "手册里没有的，就回答“手册里没有写”。\n手册内容：\n" + ref)

# ③ 生成：AI 照着手册回答
a2 = ask([{"role": "system", "content": system},
          {"role": "user", "content": question}])
print("【给了手册】", a2)