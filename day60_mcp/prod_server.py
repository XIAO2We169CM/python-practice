import json, os, sqlite3, sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

# 数据库在上一级文件夹里：用 __file__ 拼绝对路径，换哪个目录运行都找得到
here = os.path.dirname(os.path.abspath(__file__))
db = os.path.join(os.path.dirname(here), "生产.db")
conn = sqlite3.connect("file:" + db + "?mode=ro", uri=True)
cur = conn.cursor()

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

TOOLS = [
    {"name": "get_yield",
     "description": "查某条产线某天的良率",
     "inputSchema": {"type": "object",
                     "properties": {"line": {"type": "string", "description": "产线名，比如 A线"},
                                    "day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                     "required": ["line", "day"]}},
    {"name": "get_worst",
     "description": "查某天良率最低的产线，返回线名和良率",
     "inputSchema": {"type": "object",
                     "properties": {"day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                     "required": ["day"]}},
    {"name": "get_output",
     "description": "查某天所有产线的总产量和良品数",
     "inputSchema": {"type": "object",
                     "properties": {"day": {"type": "string", "description": "日期，格式 MM-DD，比如 12-13"}},
                     "required": ["day"]}},
    {"name": "get_trend",
     "description": "查某条产线所有日期的良率趋势，按日期从早到晚排列",
     "inputSchema": {"type": "object",
                     "properties": {"line": {"type": "string", "description": "产线名，比如 A线"}},
                     "required": ["line"]}}]

# 和 Day58 的 run_tools 一个套路：按名字分发
def call_tool(name, args):
    if name == "get_yield":
        return get_yield(args["line"], args["day"])
    if name == "get_worst":
        return get_worst(args["day"])
    if name == "get_output":
        return get_output(args["day"])
    if name == "get_trend":
        return get_trend(args["line"])
    raise KeyError(name)

def handle(msg):
    m = msg.get("method")
    if m == "initialize":
        return {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "prod-server", "version": "1.0"}}
    if m == "tools/list":
        return {"tools": TOOLS}
    if m == "tools/call":
        p = msg["params"]
        try:
            text = call_tool(p["name"], p["arguments"])
            err = False
        except KeyError as e:
            text = "调用失败：" + str(e)
            err = True
        return {"content": [{"type": "text", "text": text}], "isError": err}
    return None

while True:
    line = sys.stdin.readline()
    if line == "":
        break
    line = line.strip()
    if line == "":
        continue
    msg = json.loads(line)
    result = handle(msg)
    if result is None:
        continue
    print(json.dumps({"jsonrpc": "2.0", "id": msg.get("id"), "result": result}, ensure_ascii=False), flush=True)