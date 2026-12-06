"""Score mined Turkish rules with the model side held out by prompt (sha256(prompt id) % 10 < 3).
Run from the yontu checkout: python3 hepsi_ayri_tr.py AI-C19:teknik ..."""
import sys, hashlib, collections, json
sys.path.insert(0, "scripts"); sys.path.insert(0, "skills/yontu/scripts")
import calibrate
from yontu import engine
H = calibrate.read_manifest("/home/senrecep/yontu-derlem/insan") + calibrate.read_manifest("/home/senrecep/yontu-derlem/insan2")
K = calibrate.read_manifest("/home/senrecep/yontu-derlem/karsi", karsi=True)
kpart = lambda pid: "ayrilmis" if int(hashlib.sha256(pid.encode()).hexdigest(), 16) % 10 < 3 else "gelistirme"
def auc(p, n):
    s = sum((a > b) + 0.5 * (a == b) for a in p for b in n); return round(s / (len(p) * len(n)), 3)
out = {}
for rid, reg in (a.split(":") for a in sys.argv[1:]):
    def side(rows):
        raw = w = 0; rates = []; fam = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            n = sum(1 for f in engine.lint(r["text"], register=reg, config={"enable": [rid]})["findings"] if f["id"] == rid)
            ww = max(1, len(r["text"].split())); raw += n; w += ww; rates.append(1000.0 * n / ww)
            if "model" in r: fam[r["model"]][0] += n; fam[r["model"]][1] += ww
        return raw, w, rates, {m: round(1000.0 * a / b, 2) for m, (a, b) in fam.items()}
    for part in ("gelistirme", "ayrilmis"):
        hr, hw, hrt, _ = side([r for r in H if r["register"] == reg and r["part"] == part])
        kr, kw, krt, fam = side([r for r in K if r["register"] == reg and kpart(r["prompt"]) == part])
        h1, k1 = 1000.0 * hr / hw, 1000.0 * kr / kw
        out["%s %s %s" % (rid, reg, part)] = dict(human=(hr, round(h1, 3)), counter=(kr, round(k1, 3), len(krt)),
            ratio=round(k1 / h1, 1) if h1 else None, auc=auc(krt, hrt), families=sum(v > 0 for v in fam.values()), fam=fam)
print(json.dumps(out, indent=1))
