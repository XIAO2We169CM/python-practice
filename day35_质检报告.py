import requests, json
import pandas as pd

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}
system = """你是注塑车间的质检记录员。把用户的一句话整理成 json，只输出 json。
格式样例：
{"机台": "注塑5号", "缺陷": "飞边", "数量": 8}
数量必须是数字；没有缺陷时，缺陷写"无"，数量写 0。"""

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
lines = open("质检原始记录.txt", encoding="utf-8").read().splitlines()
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
    print("整理好：", d["机台"], d["缺陷"], d["数量"])

# ③ 汇总
df = pd.DataFrame(records)
print(df.shape)
by_machine = df.groupby("机台")["数量"].sum().reset_index()
by_machine = by_machine.sort_values("数量", ascending=False)
by_defect = df[df["缺陷"] != "无"].groupby("缺陷")["数量"].sum().reset_index()
by_defect = by_defect.sort_values("数量", ascending=False)
print(by_machine)
print(by_defect)

# ④ 出报告
with pd.ExcelWriter("质检报告.xlsx") as w:
    df.to_excel(w, sheet_name="明细", index=False)
    by_machine.to_excel(w, sheet_name="按机台", index=False)
    by_defect.to_excel(w, sheet_name="按缺陷", index=False)
print("今天不良合计", df["数量"].sum(), "个，报告已生成：质检报告.xlsx")