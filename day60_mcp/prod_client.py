import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
p = subprocess.Popen([sys.executable, os.path.join(here, "prod_server.py")],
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
                        "clientInfo": {"name": "prod-client", "version": "1.0"}}, id=1)
print("握手", 1, r["serverInfo"]["name"], r["protocolVersion"])

send("notifications/initialized")

tools = send("tools/list", {}, id=2)
print("工具", [t["name"] for t in tools["tools"]])

r = send("tools/call", {"name": "get_trend", "arguments": {"line": "A线"}}, id=3)
print("结果", 3, r["content"][0]["text"])

r = send("tools/call", {"name": "get_worst", "arguments": {"day": "12-13"}}, id=4)
print("结果", 4, r["content"][0]["text"])

r = send("tools/call", {"name": "get_yield", "arguments": {"line": "D线", "day": "12-13"}}, id=5)
print("结果", 5, r["content"][0]["text"], r["isError"])

r = send("tools/call", {"name": "get_xxx", "arguments": {}}, id=6)
print("结果", 6, r["content"][0]["text"], r["isError"])

p.stdin.close()
p.wait()