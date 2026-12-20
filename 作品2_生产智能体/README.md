# Factory-Agent 生产数据智能体

## 解决什么问题
班组长用大白话问产量和良率，程序自己查 SQLite 数据库、自己决定再查什么，
最后给出带数字的回答。缺数据时如实说明，不编造。

## 怎么运行
1. 在 python练习 文件夹下放好 生产.db
2. 命令行版：python 作品2_生产智能体/agent.py
3. 网页版：streamlit run 作品2_生产智能体/app.py

## 技术点
- DeepSeek Function Calling，模型自己决定调用哪个工具
- LangGraph 状态图：agent 节点问模型，tools 节点执行工具，条件边决定去向
- SQLite 只读连接（mode=ro），不会改动生产数据
- Streamlit 界面，对话区 + 查询过程 + 侧栏考卷
- 第 4 个工具 get_trend：查单条产线的良率趋势（ORDER BY + 列表拼接

## 考卷结果
7 题命中 7 题。没命中的一题：原因写在这里。