print("== A ==")
# 我猜：
names = []
for q in ["油太烫", "模温机漏水", "机器响了"]:
    a = "答" + q
names.append(a)
print(len(names), names)

print("== B ==")
# 我猜：
found = [["设备维修手册2", "【E07】"],
         ["设备维修手册3", "【模温机漏水】"],
         ["设备维修手册2", "【E12】"]]
for i in range(len(found)):
    if found[i][0] == "设备维修手册2":
        print("资料" + str(i + 1), found[i][1])

print("== C ==")
# 我猜：
ok = 0
for t in ["✔", "✘", "✔"]:
    if t == "✔":
        ok = ok + 1
print("命中", ok)
