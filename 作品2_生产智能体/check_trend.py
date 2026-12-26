answers = [
    "12-12 良率 97.4%",
    "12-12 良率 97.4%，12-13 良率 96.5%",
    "12-12 良率 96.5%，12-13 良率 97.4%"
]
for a in answers:
    old = "97.4" in a
    both = "97.4" in a and "96.5" in a
    paired = "12-12 良率 97.4%" in a and "12-13 良率 96.5%" in a
    print(old, both, paired)