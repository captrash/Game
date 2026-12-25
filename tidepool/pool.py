#!/usr/bin/env python3
"""A tide pool that does not exist.

THE NATURALIST MAY NOT READ THIS FILE. (He, she or it wrote it once. Once was enough.)
Use the instruments, described in README.md:

  pool.py night                 let one night's tides go by
  pool.py net X Y [R]           dip a net; describes up to 12 animals, unharmed
  pool.py transect              count animals along five fixed lines
  pool.py follow ID             ask after an animal you have met before
  pool.py water X Y             temperature of the evidence: depth, weed, silt
  pool.py plate FILE.png        paint the pool as it is now
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STATE, SEAL = os.path.join(HERE, "pool.npz"), os.path.join(HERE, "sealed.bin")
W, H, CAP, TICKS = 96, 60, 3000, 4800
G = ["size", "speed", "diet", "scav", "depth", "social", "night", "shell",
     "hue", "spots", "limbs", "brood"]
I = {g: i for i, g in enumerate(G)}


def laws(seed):
    r = np.random.default_rng(seed)
    u = r.uniform
    L = dict(day=int(u(150, 330)), tide=int(u(90, 210)), amp=u(.12, .32), grow=u(.035, .06),
             dim=u(.8, 2.2), graze=u(.10, .17), bite=u(.35, .75), gape=u(.85, 1.4), meta=u(.0045, .0075),
             drag=u(.5, 1.6), shellcost=u(.2, .8), dry=u(.004, .02), mut=u(.02, .045), rot=u(.004, .012),
             drift=u(-.04, .04), life=u(900, 2200))
    menu = ["poison_hue", "warm_vent", "storms", "lucky_limbs", "camouflage", "plague", "crowd_courage", "red_bloom"]
    L["secrets"] = list(r.choice(menu, 3, replace=False))
    L["s"] = r.random(12).tolist()
    return L


def smooth(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + p[1:-1, 1:-1]) / 5
    return a


def found(seed):
    r = np.random.default_rng(seed + 1)
    y, x = np.mgrid[0:H, 0:W]
    bowl = 1 - np.maximum(abs(x / W * 2 - 1) ** 2.5, abs(y / H * 2 - 1) ** 2.5)
    lump = smooth(r.random((H, W)), 40); lump = (lump - lump.min()) / np.ptp(lump)
    depth = np.clip(.55 * bowl + .55 * lump - .05, 0, 1)
    n = 260
    g = r.random((n, len(G))); g[:, 2] *= .6; g[:, 0] *= .6
    return dict(depth=depth, weed=np.full((H, W), .4), silt=np.full((H, W), .1), food=np.full((H, W), .5),
                g=g, x=r.random(n) * W, y=r.random(n) * H, e=np.full(n, .5), age=r.integers(0, 400, n).astype(float),
                id=np.arange(1, n + 1), mum=np.zeros(n, int), gen=np.zeros(n, int),
                t=0, nights=0, nextid=n + 1, born=0, died=0, eaten=0)


def step(S, L, r):
    t, g = S["t"], S["g"]; sec, s = L["secrets"], L["s"]
    sun = max(0., np.sin(2 * np.pi * t / L["day"]))
    level = L["amp"] * np.sin(2 * np.pi * t / L["tide"])
    wet = np.clip(S["depth"] + level, 0, None)
    light = (.15 + sun) * np.exp(-L["dim"] * wet)
    if "red_bloom" in sec and (t / (4000 + 9000 * s[0])) % 1 < .12: light = light * .35
    heat = np.ones((H, W))
    if "warm_vent" in sec:
        yy, xx = np.mgrid[0:H, 0:W]
        heat += 1.6 * np.exp(-((xx - W * (.2 + .6 * s[1])) ** 2 + (yy - H * (.2 + .6 * s[2])) ** 2) / 60)
    w, f, d = S["weed"], S["food"], S["silt"]
    up = L["grow"] * heat * light * w * f * np.clip(1.2 - w, 0, 1)
    up = np.minimum(up, f); w = w + up; f = f - up
    die = .002 * w; w = w - die; d = d + die
    rot = L["rot"] * d; d = d - rot; f = f + rot
    if t % 4 == 0: f, w, d = smooth(f, 2), w * .97 + smooth(w, 1) * .03, d * .9 + smooth(d, 1) * .1
    if "storms" in sec and t % int(2500 + 6000 * s[3]) < 40:
        d = smooth(d, 3); w = w * .985; f = f + w * .015 / .985
    n = len(g)
    if n:
        sz = .15 + .85 * g[:, 0]; sp = g[:, 1]; diet = g[:, 2]; sh = g[:, 7]
        cx, cy = S["x"].astype(int) % W, S["y"].astype(int).clip(0, H - 1)
        cell = cy * W + cx
        crowd = np.bincount(cell, minlength=W * H).reshape(H, W).astype(float)
        near = smooth(crowd, 3)
        awake = np.where(sun > 0, 1 - g[:, 6], g[:, 6]) * .8 + .2
        ax = np.zeros(n); ay = np.zeros(n)
        maps = [(w, (1 - diet) * (1 - g[:, 3])), (d, g[:, 3] * (1 - diet) * 2), (near, diet * 3 + (g[:, 5] - .4) * 3)]
        for m, k in maps:
            p = np.pad(m, 2, mode="edge")
            ax += k * (p[cy + 2, cx + 4] - p[cy + 2, cx]); ay += k * (p[cy + 4, cx + 2] - p[cy, cx + 2])
        p = np.pad(S["depth"], 2, mode="edge"); off = (g[:, 4] - S["depth"][cy, cx]) * 8
        ax += off * (p[cy + 2, cx + 4] - p[cy + 2, cx]); ay += off * (p[cy + 4, cx + 2] - p[cy, cx + 2])
        nn = np.hypot(ax, ay) + .15; v = (.05 + .75 * sp) * awake
        S["x"] = np.clip(S["x"] + v * (ax / nn + r.normal(0, .6, n)) + L["drift"], 0, W - .01)
        S["y"] = np.clip(S["y"] + v * (ay / nn + r.normal(0, .6, n)), 0, H - .01)
        cx, cy = S["x"].astype(int), S["y"].astype(int); cell = cy * W + cx
        # grazing and sifting
        gain = np.zeros(n)
        for name, k in (("w", (1 - diet) ** 1.5 * (1 - g[:, 3])), ("d", (1 - diet) ** 1.5 * g[:, 3] * 1.3)):
            m = (w if name == "w" else d)
            want = L["graze"] * k * sz ** .75 * awake * m[cy, cx] / (m[cy, cx] + .3)
            tot = np.bincount(cell, want, W * H); frac = np.minimum(1, .5 * m.ravel() / (tot + 1e-9))
            got = want * frac[cell]; m -= np.bincount(cell, got, W * H).reshape(H, W); gain += got
        waste = gain * .35; e = S["e"] + gain - waste
        # hunting
        reach = (cy // 3) * W + cx // 3
        order = np.argsort(reach, kind="stable"); sc = reach[order]
        lo = np.searchsorted(sc, reach); hi = np.searchsorted(sc, reach, "right")
        prey = order[lo + (r.random(n) * (hi - lo)).astype(int)]
        big = sz * L["gape"] > sz[prey]
        catch = L["bite"] * diet ** 1.5 * awake * np.clip(.6 + sp - .6 * sp[prey], .05, 1) * (1 - .8 * sh[prey])
        if "crowd_courage" in sec: catch = catch / (1 + (hi - lo - 1) * (.5 + s[4]) * g[prey, 5])
        if "camouflage" in sec:
            catch = catch * (1 - .75 * np.exp(-(((g[prey, 8] - (.2 + .6 * w[cy, cx])) / .15) ** 2)))
        if "lucky_limbs" in sec: catch = catch * (.6 + .8 * (np.cos(12 * g[prey, 10] + 6 * s[5]) > 0))
        hit = (prey != np.arange(n)) & big & (r.random(n) < catch) & (e < 1.6 * sz)
        hit &= np.abs(g - g[prey]).mean(1) > .05
        dead = np.zeros(n, bool); hunters = np.flatnonzero(hit)
        _, first = np.unique(prey[hunters], return_index=True); hunters = hunters[first]
        hunters = hunters[~np.isin(hunters, prey[hunters])]
        v_ = prey[hunters]; meat = e[v_].clip(0) + .5 * sz[v_]
        e[hunters] += meat * .75; waste[hunters] += meat * .25; dead[v_] = True; e[v_] = 0
        if "poison_hue" in sec:
            bad = np.abs((g[v_, 8] - s[6] + .5) % 1 - .5) < .09
            sick = hunters[bad]; loss = np.minimum(e[sick].clip(0), .5 * sz[sick]); e[sick] -= loss; waste[sick] += loss
        S["eaten"] += len(v_)
        # cost of living
        cost = L["meta"] * sz ** .75 * (1 + L["drag"] * sp ** 2 * awake + L["shellcost"] * sh + .2 * diet)
        dryc = (wet[cy, cx] <= 0.02) * L["dry"] * (1 - .85 * sh)
        if "plague" in sec and (t / (3000 + 7000 * s[7])) % 1 < .1: cost = cost * (1 + .5 * np.minimum(near[cy, cx], 3))
        cost = np.minimum(cost + dryc, e.clip(0)); e = e - cost; waste += cost
        S["age"] += 1
        gone = ~dead & ((e <= 1e-6) | (r.random(n) < (S["age"] / L["life"]) ** 4 * .004))
        body = np.where(gone, e.clip(0) + .5 * sz, 0)
        d = d + np.bincount(cell, body, W * H).reshape(H, W)
        f = f + np.bincount(cell, waste, W * H).reshape(H, W)
        S["e"] = e; keep = ~(dead | gone); S["died"] += int((~keep).sum())
        # young
        kid = .5 * sz * (.35 + .65 * g[:, 11]); mums = np.flatnonzero(keep & (e > 1.1 * sz + kid * .5) & (S["age"] > 60))
        mums = mums[:max(0, CAP - n)]
        gg = np.clip(g[mums] + r.normal(0, L["mut"], (len(mums), len(G))) * (r.random((len(mums), len(G))) < .35), 0, 1)
        spare = e[mums] * .5; body = .5 * (.15 + .85 * gg[:, 0]); give = spare - body
        ok = give > .02; mums, gg, spare, give = mums[ok], gg[ok], spare[ok], give[ok]
        S["e"][mums] -= spare; b = len(mums)
        new = dict(g=gg, x=S["x"][mums].copy(), y=S["y"][mums].copy(), e=give, age=np.zeros(b),
                   id=np.arange(S["nextid"], S["nextid"] + b), mum=S["id"][mums], gen=S["gen"][mums] + 1)
        S["nextid"] += b; S["born"] += b
        for k in new: S[k] = np.concatenate([S[k][keep], new[k]])
    if r.random() < .004:   # something washes in over the lip
        gg = r.random((1, len(G))); one = dict(g=gg, x=[r.random() * W], y=[.5], e=[.4], age=[0.], id=[S["nextid"]], mum=[0], gen=[0])
        S["nextid"] += 1
        for k in one: S[k] = np.concatenate([S[k], one[k]])
    S["weed"], S["food"], S["silt"] = w, f, d
    S["t"] += 1


def save(S): np.savez_compressed(STATE, **{k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype.kind == "f" else v) for k, v in S.items()})
def load():
    z = np.load(STATE); return {k: (z[k].astype(float) if z[k].dtype.kind == "f" else z[k]) if z[k].ndim else int(z[k]) for k in z}
def seed(): return int.from_bytes(open(SEAL, "rb").read(), "big")

HUES = ["rust", "amber", "olive", "green", "teal", "slate-blue", "violet", "rose"]
def pick(v, words): return words[min(int(v * len(words)), len(words) - 1)]
def describe(S, i):
    g = S["g"][i]; q = lambda k: g[I[k]]
    mm = 3 + 45 * q("size")
    teeth = pick(q("diet"), ["rasping mouth", "blunt jaws", "hooked jaws", "great shearing jaws"])
    return (f"#{S['id'][i]:<6} {mm:4.0f} mm  {pick(q('hue'), HUES):<10} {pick(q('spots'), ['plain','flecked','spotted','banded']):<8}"
            f"{2*int(1+q('limbs')*7):>3} limbs  {pick(q('shell'), ['naked','leathery','thin-shelled','armoured']):<13}{teeth:<20}"
            f"{pick(q('scav'), ['no sieve','short sieve','long sieve']):<12}{pick(q('speed'), ['creeping','ambling','brisk','darting']):<9}"
            f"{pick(S['e'][i]/(.15+.85*q('size')), ['starved','lean','sound','fat']):<8}"
            f"at {S['x'][i]:.0f},{S['y'][i]:.0f}  parent {'unknown' if not S['mum'][i] else '#'+str(S['mum'][i])}")


def plate(S, out):
    import colorsys
    from PIL import Image, ImageDraw
    k = 12; dep, w = S["depth"], S["weed"]
    base = np.stack([222 - 150 * dep - 70 * w, 214 - 95 * dep - 18 * w, 190 - 50 * dep - 95 * w], -1).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(base).resize((W * k, H * k), Image.BICUBIC); D = ImageDraw.Draw(im)
    for i in np.argsort(-S["g"][:, 0]):
        g = S["g"][i]; x, y, R = S["x"][i] * k, S["y"][i] * k, 2.5 + 11 * g[0]
        c = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(g[8] * .92, .65, .82)); ink = (40, 34, 30)
        th = (S["id"][i] * 2.399) % 6.283; L_ = int(1 + g[10] * 7); ca, sa = np.cos(th), np.sin(th)
        rot = lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca)
        for j in range(L_):
            a = R * (-.8 + 1.6 * (j + .5) / L_)
            for q in (-1, 1): D.line([rot(a, 0), rot(a * 1.15, q * R * 1.15)], fill=ink)
        body = [rot(R * np.cos(p), R * .62 * np.sin(p)) for p in np.linspace(0, 6.283, 18)[:-1]]
        D.polygon(body, fill=c, outline=ink)
        if g[7] > .5: D.line(body + [body[0]], fill=ink, width=2 + int(R / 6))
        if g[2] > .5: [D.line([rot(R * .9, q * R * .15), rot(R * 1.5, q * R * .4)], fill=ink, width=2) for q in (-1, 1)]
        if g[9] > .25 and R > 4:
            for a in (-.45, 0, .45): px, py = rot(a * R, 0); D.ellipse([px - R * .13, py - R * .13, px + R * .13, py + R * .13], fill=ink)
    im.save(out, optimize=True)


def main(a):
    if not a: return print(__doc__)
    S = load()
    if a[0] == "night":
        L = laws(seed()); r = np.random.default_rng([seed(), S["nights"]]); b, d, e = S["born"], S["died"], S["eaten"]
        for _ in range(TICKS): step(S, L, r)
        S["nights"] += 1; save(S); n = S["eaten"] - e
        print(f"Night {S['nights']} has passed. Heard in the dark: "
              f"{'no' if not n else 'a few' if n < 60 else 'many' if n < 1000 else 'very many'} struggles.")
    elif a[0] == "net":
        x, y = float(a[1]), float(a[2]); R = float(a[3]) if len(a) > 3 else 4
        hit = np.flatnonzero(np.hypot(S["x"] - x, S["y"] - y) < R); print(f"{len(hit)} animals within {R:g} of {x:g},{y:g}")
        r = np.random.default_rng(); [print(describe(S, i)) for i in r.permutation(hit)[:12]]
    elif a[0] == "transect":
        for y in (6, 18, 30, 42, 54):
            m = abs(S["y"] - y) < 1.5; c = np.histogram(S["x"][m], 12, (0, W))[0]
            print(f"y={y:<3}" + "".join(f"{v:4d}" for v in c) + f"   total {c.sum()}")
    elif a[0] == "follow":
        i = np.flatnonzero(S["id"] == int(a[1])); kids = np.flatnonzero(S["mum"] == int(a[1]))
        print(describe(S, i[0]) if len(i) else "Not found. Dead, presumably."); print("living young:", *S["id"][kids][:20])
    elif a[0] == "water":
        x, y = int(float(a[1])), int(float(a[2])); print({k: round(float(S[k][y, x]), 2) for k in ("depth", "weed", "silt")})
    elif a[0] == "plate": plate(S, a[1])
    else: print(__doc__)


if __name__ == "__main__": main(sys.argv[1:])
