"""The Jaw Count: nets in fine detail and reports every animal without a rasping mouth.
  jaws.py          left bank only (x < 12), two passes, as on Night 8
  jaws.py all      the whole pool, one pass
  jaws.py all FILE ... and keep the catch in FILE
Uses only `pool.py net`, so it is safe for the naturalist to read."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
POOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pool.py")
whole = "all" in sys.argv
xs = [1.5 + 3 * i for i in range(32 if whole else 4)]; ys = [1.5 + 3 * i for i in range(20)]
def net(p): return subprocess.run([sys.executable, POOL, "net", *map(str, p)], capture_output=True, text=True, check=True).stdout
with ThreadPoolExecutor(4) as ex: out = list(ex.map(net, [(x, y, 2.2) for _ in range(1 if whole else 2) for x in xs for y in ys]))
C = {int(l[1:].split()[0]): l for o in out for l in o.splitlines() if l.startswith("#")}
J = {i: l for i, l in C.items() if "rasping" not in l}
at = lambda l: tuple(map(int, re.search(r"at (\d+),(\d+)", l).groups())); mm = lambda l: int(re.search(r"(\d+) mm", l)[1])
fed = lambda l: bool(re.search(r"\b(sound|fat) +at ", l))
def tell(n, G):
    if G: print(f"{n}: {len(G)}, fed {100*sum(map(fed,G))/len(G):.0f}%, mean {sum(map(mm,G))/len(G):.1f} mm,", dict(collections.Counter(re.search("naked|leathery|thin-shelled|armoured", l)[0] for l in G)))
    else: print(n, "none")
tell("jawed", list(J.values())); tell("rasping marked", [l for i, l in C.items() if i not in J and " plain " not in l]); tell("rasping plain", [l for i, l in C.items() if i not in J and " plain " in l])
for k in ("blunt", "hooked", "shearing"): tell("  " + k, [l for l in J.values() if k in l])
for a in sys.argv[1:]:
    if a != "all": open(a, "w").write("\n".join(C[i] for i in sorted(C)) + "\n")
print("jaw kinds", dict(collections.Counter(re.search("blunt|hooked|shearing", l)[0] for l in J.values())))
par = lambda l: l.split("parent ")[1].lstrip("#").strip()
print("jawed parent in catch:", sum(par(l).isdigit() and int(par(l)) in J for l in J.values()))
print("where (20 wide x 10 deep):", dict(sorted(collections.Counter((at(l)[0] // 20 * 20, at(l)[1] // 10 * 10) for l in J.values()).items())))
print("largest:"); [print(" ", l) for l in sorted(J.values(), key=mm)[-8:]]
