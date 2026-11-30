import requests, json
import pandas as pd

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}
system = """你是注塑车间的维修记录员。把用户的一句话整理成 json，只输出 json。
格式样例：
{"机台": "注塑5号", "维修原因", "停机分钟": 8}
停机分钟必须是数字；"""

def parse(text):
    body = {"model": "deepseek-flash",
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": text}],
            "thinking": {"type": "disabled"},
            "response_format": {"type": "json_object"},
            "max_tokens": 200}
    r = requests.post(url, headers=headers, json=body, timeout=60)
    content = r.json()["choices"][0]["message"]["content"]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        print("解析失败：", repr(content))
        return None

# ① 读
lines = open("维修原始记录.txt", encoding="utf-8").read().splitlines()
print("读到", len(lines), "行")

# ② 整理
records = []
for line in lines:
    if line.strip() == "":
        continue
    d = parse(line)
    if d is None:
        continue
    d["原话"] = line
    records.append(d)
    print("整理好：", d["机台"], d["维修原因"],d["停机分钟"])

# ③ 汇总
df = pd.DataFrame(records)
print(df.shape)
by_machine = df.groupby("机台")["停机分钟"].sum().reset_index()
by_machine = by_machine.sort_values("停机分钟", ascending=False)
print(by_machine)

print("停机最多", by_machine.iloc[0]["机台"])
heavy = by_machine[by_machine["停机分钟"] >= 60]["机台"].tolist()
print("停机 >= 60 分钟的机台", heavy)

# ④ 出报告
with pd.ExcelWriter("维修报告.xlsx") as w:
    df.to_excel(w, sheet_name="明细", index=False)
    by_machine.to_excel(w, sheet_name="按机台", index=False)
    
print("总停机", df["停机分钟"].sum(), "分钟，报告已生成：维修报告.xlsx")