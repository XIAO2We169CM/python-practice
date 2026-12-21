import json, sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

TOOLS = [{"name": "echo",
          "description": "把收到的话原样返回",
          "inputSchema": {"type": "object",
                          "properties": {"text": {"type": "string", "description": "要返回的话"}},
                          "required": ["text"]}}]

def echo(text):
    return "你说：" + text

def handle(msg):
    m = msg.get("method")
    if m == "initialize":
        return {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "echo-server", "version": "1.0"}}
    if m == "tools/list":
        return {"tools": TOOLS}
    if m == "tools/call":
        p = msg["params"]
        if p["name"] == "echo":
            text = echo(p["arguments"]["text"])
        else:
            text = "未知工具"
        return {"content": [{"type": "text", "text": text}], "isError": False}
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