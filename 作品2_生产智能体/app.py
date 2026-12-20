import re
import streamlit as st
from agent import app, tools

SYSTEM = "生产数字必须查工具。每轮只请求一个工具，得到结果后再决定下一步。缺数据就说明，禁止猜测。"

def ask(q):
    return app.invoke({"messages": [{"role": "system", "content": SYSTEM},
                                    {"role": "user", "content": q}], "steps": 0})

def answer_of(result):
    return result["messages"][-1].get("content") or "（达到轮数上限，没有最终回答）"

def observations_of(result):
    return [m["content"] for m in result["messages"] if m["role"] == "tool"]

st.sidebar.header("已加载的工具")
for t in tools:
    st.sidebar.write(t["function"]["name"])

st.title("生产数据智能体")
st.caption("用大白话问产量和良率，程序自己查数据库")

if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    with st.chat_message(role):
        st.write(text)

q = st.chat_input("输入问题，比如：12-13 哪条线良率最低？")
if q:
    with st.chat_message("user"):
        st.write(q)
    result = ask(q)
    answer = answer_of(result)
    obs = observations_of(result)
    with st.chat_message("assistant"):
        st.write(answer)
        with st.expander("查看查询过程"):
            for o in obs:
                st.write(o)
        if not obs and re.search(r"\d", answer):
            st.warning("这一轮没有查工具，回答里的数字没有来源")
    st.session_state.history.append(["user", q])
    st.session_state.history.append(["assistant", answer])

exam = [["12-13 哪条线良率最低？", "B线"],
        ["12-12 A线良率是多少？", "97.4"],
        ["12-13 总产量是多少？", "5900"],
        ["12-13 B线良率是多少？", "91.2"],
        ["12-11 哪条线良率最低？", "没有"],
        ["12-12 总产量是多少？", "3600"],        
        ["A线这两天的良率趋势？", "97.4"]]

if st.sidebar.button("跑考卷"):
    ok = 0
    for ask_q, want in exam:
        a = answer_of(ask(ask_q))
        if want in a:
            ok = ok + 1
            st.sidebar.write("✔ " + ask_q)
        else:
            st.sidebar.write("✘ " + ask_q + " → " + a[:30])
    st.sidebar.write("命中 " + str(ok) + " / " + str(len(exam)))