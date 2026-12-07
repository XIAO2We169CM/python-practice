from langchain_deepseek import ChatDeepSeek
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

key = open(r"E:\我的密钥\deepseek.txt", encoding="utf-8").read().strip()

# ① 模型：一句话顶 day41 的 ask() 整个函数
llm = ChatDeepSeek(model="deepseek-flash",
                   api_key=key,
                   max_tokens=300,
                   extra_body={"thinking": {"type": "disabled"}})

# ② 直接问一句
r = llm.invoke("用一句话说说注塑机是干什么的")
print(type(r).__name__)
print(r.content)
print("-" * 20)

# ③ 提示词模板：{manual} {question} 是空格，用的时候再填
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是注塑车间的设备维修助手。只根据下面的手册内容回答，"
               "手册里没有的，就回答“手册里没有写”。\n手册内容：\n{manual}"),
    ("user", "{question}")])

# ④ 链：模板 → 模型 → 只要文字
chain = prompt | llm | StrOutputParser()

manual = "【E07 液压油温过高】\n处理：先停机，打开冷却水阀。"
questions = ["油太烫了怎么办？", "机器响了"]
for q in questions:
    print("问：", q)
    print("答：", chain.invoke({"manual": manual, "question": q}))
    print("-" * 20)