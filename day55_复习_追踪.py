# 复习课：边运行边看变量
rows = [("A线", 96.5), ("B线", 91.2), ("C线", 98.1)]

print("== 1. 圈内打印和圈外打印 ==")
for name, rate in rows:
    print("圈内", name, rate)
print("圈外", name, rate)

print("== 2. 找最低良率 ==")
low = 101
worst = ""
for name, rate in rows:
    if rate < low:
        low = rate
        worst = name
    print("本圈", name, rate, "| 目前最低", worst, low)
print("结果", worst, low, "| 循环变量", name, rate)

print("== 3. return 结束函数 ==")
def find(target):
    for name, rate in rows:
        if name == target:
            print("找到", name)
            return rate
        print("跳过", name)
    print("全部查完")
    return -1.0

print("返回", find("B线"))
print("返回", find("D线"))