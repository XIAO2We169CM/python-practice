import requests
import json

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()
url = "https://api.deepseek.com/chat/completions"
headers = {"Authorization": "Bearer " + key}

# ① 你写的函数：查某条产线昨天的良率
data = {"A线": 96.5, "B线": 91.2, "C线": 98.1}

def get_yield(line):
    if line in data:
        return line + " 昨天良率 " + str(data[line]) + "%"
    return "没有 " + line + " 的数据"

# ② 工具说明书：告诉 AI 有这个函数、要什么参数
tools = [{"type": "function",
          "function": {"name": "get_yield",
                       "description": "查某条产线昨天的良率",
                       "parameters": {"type": "object",
                                      "properties": {"line": {"type": "string",
                                                              "description": "产线名，比如 A线"}},
                                      "required": ["line"]}}}]

def ask(messages):
    body = {"model": "deepseek-flash",
            "messages": messages,
            "tools": tools,
            "thinking": {"type": "disabled"},
            "max_tokens": 300}
    r = requests.post(url, headers=headers, json=body, timeout=60)
    return r.json()["choices"][0]["message"]

# ③ 问一次：AI 自己决定要不要调用函数
def run(question):
    print("==", question)
    messages = [{"role": "user", "content": question}]
    msg = ask(messages)
    calls = msg.get("tool_calls")
    if calls == None:
        print("AI 直接回答：", msg["content"])
        return
    # ④ AI 想调用函数：取出函数名和参数，由你的 Python 来执行
    call = calls[0]
    name = call["function"]["name"]
    args = json.loads(call["function"]["arguments"])
    print("AI 想调用：", name, args)
    result = get_yield(args["line"])
    print("函数返回：", result)
    # ⑤ 把结果还给 AI，再问一次
    messages.append(msg)
    messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
    msg2 = ask(messages)
    print("AI 回答：", msg2["content"])

run("B线昨天良率多少？")
run("D线昨天良率多少？")
run("加热圈坏了怎么办？")