import json, subprocess, sys

p = subprocess.Popen([sys.executable, "server.py"],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     text=True, encoding="utf-8")

def send(method, params=None, id=None):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if id is not None:
        msg["id"] = id
    p.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
    p.stdin.flush()
    if id is None:
        return None
    return json.loads(p.stdout.readline())["result"]

r = send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "my-client", "version": "1.0"}}, id=1)
print("握手", 1, r["serverInfo"]["name"], r["protocolVersion"])

send("notifications/initialized")

tools = send("tools/list", {}, id=2)
print("工具", tools["tools"][0]["name"], tools["tools"][0]["inputSchema"]["required"])

r = send("tools/call", {"name": "echo", "arguments": {"text": "12-13 良率"}}, id=3)
print("结果", 3, r["content"][0]["text"])

p.stdin.close()
p.wait()