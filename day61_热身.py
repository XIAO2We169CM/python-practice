print("== A ==")
# 我猜：没有 D线 12-13 的数据 False None
r = {"content": [{"type": "text", "text": "没有 D线 12-13 的数据"}], "isError": False}
print(r["content"][0]["text"], r["isError"], r.get("text"))

print("== B ==")
# 我猜：【每月保养·清理】 True ，【每月保养·检查】 True
lines = ["【每月保养】", "清理空压机进气过滤器。", "检查冷水机水泵有没有异响。"]
for ln in lines[1:]:
    print("【" + lines[0].strip("【】") + "·" + ln[:2] + "】", ln[:2] in ln)

print("== C ==")
# 我猜：[-3.0, -1.0] 2
dists = [-3.0, 1.0, -1.0, 1.0]
found = []
for d in dists:
    if d < 1:
        found.append(d)
print(found, len(found))