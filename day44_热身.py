for i in range(3):
    print(i, "块" + str(i + 1))

r = {"ids": [["块3", "块5"]]}
print(len(r["ids"]), len(r["ids"][0]), r["ids"][0][1])

tests = [["报警A09", "块3"],
         ["密封圈坏了", "块4"],
         ["电脑死机了", "无"]]
print(len(tests), tests[1][0], tests[2][1])
