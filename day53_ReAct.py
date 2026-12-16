import json
import sqlite3
import requests

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}

# ① 工具 1：查某条线某天的良率（Day52 的数据库版）
conn = sqlite3.connect("file:生产.db?mode=ro", uri=True)
cur = conn.cursor()

def get_yield(line, day):
    cur.execute("SELECT total, good FROM prod WHERE line = ? AND day = ?", [line, day])
    r = cur.fetchone()
    if r == None:
        return "没有 " + line + " " + day + " 的数据"
    return line + " " + day + " 良率 " + str(round(r[1] / r[0] * 100, 1)) + "%"

# ② 工具 2：查某天良率最低的产线
def get_worst(day):
    worst = ""
    worst_rate = 101
    cur.execute("SELECT line, total, good FROM prod WHERE day = ?", [day])
    for r in cur.fetchall():
        rate = r[2] / r[1] * 100
        if rate < worst_rate:
            worst_rate = rate
            worst = r[0]
    if worst == "":
        return day + " 没有数据"
    return day + " 良率最低 " + worst + " " + str(round(worst_rate, 1)) + "%"

tools = [
    {"type": "function",
     "function": {"name": "get_yield",
                  "description": "查某条产线某天的良率",
                  "parameters": {"type": "object",
                                 "properties": {"line": {"type": "string", "description": "产线名，比如 A线"},
                                                "day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                                 "required": ["line", "day"]}}},
    {"type": "function",
     "function": {"name": "get_worst",
                  "description": "查某天良率最低的产线，返回线名和良率",
                  "parameters": {"type": "object",
                                 "properties": {"day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                                 "required": ["day"]}}}]

def ask(messages):
    body = {"model": "deepseek-flash", "messages": messages, "tools": tools,
            "thinking": {"type": "disabled"}, "max_tokens": 300}
    r = requests.post(url, headers=headers, json=body, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]

# ③ 外层每圈问一次模型，内层逐个执行它提出的调用
def run(question, limit=4):
    messages = [{"role": "system", "content": "生产数字必须查工具。每轮只请求一个工具，得到结果后再决定下一步。缺数据就说明，禁止猜测。"},
                {"role": "user", "content": question}]
    for i in range(limit):
        msg = ask(messages)
        calls = msg.get("tool_calls")
        print("第", i + 1, "轮")
        if not calls:
            print("回答", msg.get("content"))
            return
        messages.append(msg)
        for call in calls:
            f = call["function"]
            args = json.loads(f["arguments"])
            print("行动", f["name"], args)
            if f["name"] == "get_worst":
                result = get_worst(args["day"])
            elif f["name"] == "get_yield":
                result = get_yield(args["line"], args["day"])
            else:
                result = "未知工具"
            print("观察", result)
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
    print("达到轮数上限，尚未取得最终回答")

question = "先查12-13良率最低的线，再查同一条线12-12的良率，列出两天的数字。"
run(question, limit=1)
#run(question)
conn.close()