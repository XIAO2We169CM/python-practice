print("== A ==")
# 我猜：True False 12-13
a = "12-13 良率最低的是 B线（91.2%）"
print("B线" in a, "97.4" in a, a[:5])

print("== B ==")
# 我猜：[] 0 True
import sqlite3
c = sqlite3.connect(":memory:")
c.execute("CREATE TABLE prod (day TEXT, line TEXT, total INTEGER, good INTEGER)")
rows = c.execute("SELECT day FROM prod WHERE line = 'D线'").fetchall()
print(rows, len(rows), rows == [])

print("== C ==")
# 我猜：None False 2
note = {"jsonrpc": "2.0", "method": "notifications/initialized"}
req = {"jsonrpc": "2.0", "method": "tools/list", "id": 2}
print(note.get("id"), "id" in note, req.get("id"))