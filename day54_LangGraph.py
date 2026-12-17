from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    line: str
    rate: float
    note: str

# 第一个节点读取练习数据
def lookup(s):
    data = {"A线": 96.5, "B线": 91.2, "C线": 98.1}
    rate = data.get(s["line"], -1.0)
    print("查询", s["line"], rate)
    return {"rate": rate}

# 第二个节点读取更新后的状态
def judge(s):
    if s["rate"] == -1.0:
        return {"note": "没有记录"}
    if s["rate"] < 95:
        return {"note": "需要复查"}
    return {"note": "达标"}

flow = StateGraph(State)
flow.add_node("lookup", lookup)
flow.add_node("judge", judge)
flow.add_edge(START, "lookup")
flow.add_edge("lookup", "judge")
flow.add_edge("judge", END)
app = flow.compile()

for line in ["A线", "B线", "D线"]:
    result = app.invoke({"line": line, "rate": -1.0, "note": ""})
    print("结论", result["line"], result["note"])