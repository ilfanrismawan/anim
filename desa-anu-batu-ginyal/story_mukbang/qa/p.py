s = open("build_mukbang.py", encoding="utf8").read()
def g(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)
g("[.86 - .86 * abs", "[.74 - .74 * abs")
g(".0165, .001), (", ".0165, .007), ("); s = s.replace(".0175, .003)", ".0175, .009)")
g("    for a, v in zip(sp.points, pt):", "    pt = [V((v.x, v.y, max(v.z, .906 + .010 * (1 if v.y > .1 else 0)))) for v in pt]\n    for a, v in zip(sp.points, pt):")
g("a.co = pt[j] + ge * (1 - j / n) ** 2", "a.co = pt[j] + ge * (1 - j / n) ** 2")
g("(39.8, .5), (40.6, .45), (42, .72)]", "(39.6, .62), (40.3, .5), (41.2, .74), (42, .78)]")
g("(39, 5), (40.4, 12), (41, 9), (42, 16)]", "(39, 6), (40.2, 16), (40.7, 9), (42, 24)]")
open("build_mukbang.py", "w", encoding="utf8").write(s)
