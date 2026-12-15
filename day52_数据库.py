import sqlite3

# ① 连接数据库：没有这个文件就自动新建
conn = sqlite3.connect("生产.db")
cur = conn.cursor()

# ② 建表：每次运行先删掉旧表，再重新建
cur.execute("DROP TABLE IF EXISTS prod")
cur.execute("CREATE TABLE prod (day TEXT, line TEXT, total INTEGER, good INTEGER)")

# ③ 插入数据：一行 = 一条记录
rows = [["12-13", "A线", 2000, 1930],
        ["12-13", "B线", 1800, 1642],
        ["12-13", "C线", 2100, 2060],
        ["12-12", "A线", 1900, 1850],
        ["12-12", "B线", 1700, 1600]]
for r in rows:
    cur.execute("INSERT INTO prod VALUES (?, ?, ?, ?)", r)
conn.commit()

# ④ 查全部
print("== 全部")
cur.execute("SELECT * FROM prod")
for r in cur.fetchall():
    print(r)

# ⑤ 加条件：只查 12-13
print("== 12-13")
cur.execute("SELECT line, total, good FROM prod WHERE day = ?", ["12-13"])
for r in cur.fetchall():
    print(r[0], "良率", round(r[2] / r[1] * 100, 1), "%")

# ⑥ 函数：查某条线某天的良率（明天交给 AI 调用）
def get_yield(line, day):
    cur.execute("SELECT total, good FROM prod WHERE line = ? AND day = ?", [line, day])
    r = cur.fetchone()
    if r == None:
        return "没有 " + line + " " + day + " 的数据"
    return line + " " + day + " 良率 " + str(round(r[1] / r[0] * 100, 1)) + "%"

print("==", get_yield("B线", "12-13"))
print("==", get_yield("D线", "12-13"))
conn.close()