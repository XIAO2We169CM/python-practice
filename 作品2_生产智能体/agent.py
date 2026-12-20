import json
import os
import sqlite3
import requests
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}

# 数据库在上一级 python练习 文件夹里，无论从哪个文件夹运行都能找到
here = os.path.dirname(os.path.abspath(__file__))
db = os.path.join(os.path.dirname(here), "生产.db")
conn = sqlite3.connect("file:" + db + "?mode=ro", uri=True, check_same_thread=False)
cur = conn.cursor()

# ① 四个工具：查良率、查最低线、查当天总产量、查良率趋势
def get_yield(line, day):
    cur.execute("SELECT total, good FROM prod WHERE line = ? AND day = ?", [line, day])
    r = cur.fetchone()
    if r == None:
        return "没有 " + line + " " + day + " 的数据"
    return line + " " + day + " 良率 " + str(round(r[1] / r[0] * 100, 1)) + "%"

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

def get_output(day):
    cur.execute("SELECT SUM(total), SUM(good) FROM prod WHERE day = ?", [day])
    r = cur.fetchone()
    if r[0] == None:
        return day + " 没有数据"
    return day + " 总产量 " + str(r[0]) + " 良品 " + str(r[1])

def get_trend(line):
    parts = []
    cur.execute("SELECT day, total, good FROM prod WHERE line = ? ORDER BY day", [line])
    for r in cur.fetchall():
        parts.append(r[0] + " 良率 " + str(round(r[2] / r[1] * 100, 1)) + "%")
    if parts == []:
        return "没有 " + line + " 的数据"
    return line + " 趋势：" + "，".join(parts)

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
                                 "required": ["day"]}}},
    {"type": "function",
     "function": {"name": "get_output",
                  "description": "查某天所有产线的总产量和良品数",
                  "parameters": {"type": "object",
                                 "properties": {"day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                                 "required": ["day"]}}},
    {"type": "function",
     "function": {"name": "get_trend",
                  "description": "查某条产线所有日期的良率趋势，按日期从早到晚排列",
                  "parameters": {"type": "object",
                                 "properties": {"line": {"type": "string", "description": "产线名，比如 A线"}},
                                 "required": ["line"]}}}]

def ask(messages):
    body = {"model": "deepseek-flash", "messages": messages, "tools": tools,
            "thinking": {"type": "disabled"}, "max_tokens": 300}
    r = requests.post(url, headers=headers, json=body, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]

# ② 状态：对话记录 messages 和已经问过模型的轮数 steps
class State(TypedDict):
    messages: list
    steps: int

# ③ 问模型节点：把模型的新消息接到 messages 后面，轮数加 1
def agent(s):
    msg = ask(s["messages"])
    print("第", s["steps"] + 1, "轮")
    if not msg.get("tool_calls"):
        print("回答", msg.get("content"))
    return {"messages": s["messages"] + [msg], "steps": s["steps"] + 1}

# ④ 工具节点：逐个执行模型这一轮提出的调用，把结果接回 messages
def run_tools(s):
    results = []
    print("本轮工具数", len(s["messages"][-1]["tool_calls"]))
    for call in s["messages"][-1]["tool_calls"]:
        f = call["function"]
        args = json.loads(f["arguments"])
        if f["name"] == "get_worst":
            result = get_worst(args["day"])
        elif f["name"] == "get_yield":
            result = get_yield(args["line"], args["day"])
        elif f["name"] == "get_output":
            result = get_output(args["day"])
        elif f["name"] == "get_trend":
            result = get_trend(args["line"])
        else:
            result = "未知工具"
        print("行动", f["name"], args)
        print("观察", result)
        results.append({"role": "tool", "tool_call_id": call["id"], "content": result})
    return {"messages": s["messages"] + results}


# ⑤ 路线：轮数到上限就停；有工具请求就去工具节点；否则结束
def route(s):
    if s["steps"] >= 4:
        print("达到轮数上限，尚未取得最终回答")
        return END
    if s["messages"][-1].get("tool_calls"):
        return "tools"
    return END

flow = StateGraph(State)
flow.add_node("agent", agent)
flow.add_node("tools", run_tools)
flow.add_edge(START, "agent")
flow.add_conditional_edges("agent", route, {"tools": "tools", END: END})
flow.add_edge("tools", "agent")
app = flow.compile()

if __name__ == "__main__":
    print(get_trend("A线"))
    print(get_trend("C线"))
    print(get_trend("D线"))
    question = "12-13 哪条线良率最低？那天总产量是多少？"
    result = app.invoke({"messages": [{"role": "system", "content": "生产数字必须查工具。每轮只请求一个工具，得到结果后再决定下一步。缺数据就说明，禁止猜测。"},
                                  {"role": "user", "content": question}], "steps": 0})
    conn.close()
