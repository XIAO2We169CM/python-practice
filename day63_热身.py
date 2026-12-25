# A 我猜：1.0 [] 
#  -2.0 [-2.0] 
#  0.0 [-2.0, 0.0] 
#  1.1 [-2.0, 0.0]
found = []
for d in [1.0, -2.0, 0.0, 1.1]:
    if d < 1:
        found.append(d)
    print(d, found)

# B 我猜：1 2 ['气', '管'] 2
a = [["油位"]]
b = a + [["气", "管"]]
print(len(a), len(b), b[-1], len(b[-1]))

# C 我猜：False 2 2
want = ["检查", "清理"]
heads = ["漏水", "清理", "检查"]
got = 0
for h in heads:
    if h in want:
        got += 1
print(heads[0] in want, got, len(want))

# D 我猜：2 1
hit = 0
tot = 0
for want, heads in [([], []), ([], ["甲"]), (["乙"], ["乙"])]:
    tot += len(want)
    if not want:
        if not heads:
            hit += 1
        continue
    if heads and heads[0] in want:
        hit += 1
print(hit, tot)