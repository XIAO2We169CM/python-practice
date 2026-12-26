# A 我猜：[0.5, -2.0, -1.0]
ds = [0.5, -2.0, 1.0, -1.0]
keep = []
for d in ds:
    if d < 1:
        keep.append(d)
print(keep)

# B 我猜：[-2.0, -1.0, 0.5]/n [0.5, -2.0, -1.0]
ds = [0.5, -2.0, 1.0, -1.0]
keep = []
for d in ds:
    if d < 1:
        keep.append(d)
print(sorted(keep))
print(keep)

# C 我猜：2 ['气', '管'] 2/n 3 ['管'] 1
a = [["油位"]]
for b in [a + [["气", "管"]], a + [["气"], ["管"]]]:
    print(len(b), b[-1], len(b[-1]))

# D 我猜：True 1 2/n False 2 2
want = ["检查", "清理"]
for heads in [["清理", "漏水"], ["漏水", "检查", "清理"]]:
    got = 0
    for h in heads:
        if h in want:
            got += 1
    print(heads[0] in want, got, len(want))