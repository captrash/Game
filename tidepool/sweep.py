"""The Sweep: dips the ordinary net across the whole pool and sorts the catch by birth number.
Uses only `pool.py net`, so it is safe for the naturalist to read."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
POOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pool.py")
def net(p): return subprocess.run([sys.executable, POOL, "net", *map(str, p)], capture_output=True, text=True, check=True).stdout
with ThreadPoolExecutor(4) as ex:
    out = list(ex.map(net, [(x, y, 4.5) for x in range(4, 96, 8) for y in range(5, 60, 10)]))
catch = {int(l[1:].split()[0]): l for o in out for l in o.splitlines() if l.startswith("#")}
if len(sys.argv) > 1: open(sys.argv[1], "w").write("\n".join(catch[i] for i in sorted(catch)) + "\n")
size = lambda l: int(re.search(r"(\d+) mm", l)[1])
print(len(catch), "animals;", "sizes", sorted(collections.Counter(map(size, catch.values())).items()))
print("over 6 mm or not rasping:"); [print(" ", l) for l in catch.values() if size(l) > 6 or "rasping" not in l]
bins = collections.defaultdict(lambda: [0, 0])
for i, l in catch.items(): bins[i // 200 * 200][" plain " not in l] += 1
print("born     plain marked"); [print(f"{b:<8}{p:6}{m:7}") for b, (p, m) in sorted(bins.items())]
grp = {"plain": [l for l in catch.values() if " plain " in l], "marked": [l for l in catch.values() if " plain " not in l]}
for k, ls in grp.items():
    fed = sum(bool(re.search(r"\b(sound|fat) +at ", l)) for l in ls)
    print(f"{k}: {len(ls)}, sound or fat {100 * fed / max(1, len(ls)):.0f}%")
arm = [tuple(map(int, re.search(r"at (\d+),(\d+)", l).groups())) for l in catch.values() if "armoured" in l]
print(len(arm), "armoured; furthest right, down:", (max(a[0] for a in arm), max(a[1] for a in arm)) if arm else None)
print("strangers:"); [print(" ", l) for l in catch.values() if "unknown" in l]
