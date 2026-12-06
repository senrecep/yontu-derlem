"""Word n-grams frequent in model answers (development prompts) and rare in human development texts."""
import sys, re, collections, hashlib, json
sys.path.insert(0, "/home/senrecep/Documents/projects/senrecep/yontu/scripts")
import calibrate
H = calibrate.read_manifest("/home/senrecep/yontu-derlem/en-insan")
K = calibrate.read_manifest("/home/senrecep/yontu-derlem/en-karsi", karsi=True)
def ppart(pid): return "ayrilmis" if int(hashlib.sha256(pid.encode()).hexdigest(), 16) % 10 < 3 else "gelistirme"
TOK = re.compile(r"[A-Za-z']+|[—–:;!?]")
def grams(text, n):
    t = [w.lower() for w in TOK.findall(text)]
    return set(" ".join(t[i:i+n]) for i in range(len(t)-n+1))
res = {}
for reg in ("docs", "commit", "blog"):
    hk = [r for r in H if r["register"] == reg and r["part"] == "gelistirme"]
    kk = [r for r in K if r["register"] == reg and ppart(r["prompt"]) == "gelistirme"]
    for n in (1, 2, 3, 4):
        hc, kc = collections.Counter(), collections.Counter()
        fam, pr = collections.defaultdict(set), collections.defaultdict(set)
        for r in hk: hc.update(grams(r["text"], n))
        for r in kk:
            g = grams(r["text"], n); kc.update(g)
            for x in g: fam[x].add(r["model"]); pr[x].add(r["prompt"])
        out = []
        for x, c in kc.items():
            mdoc = c / len(kk); hdoc = hc[x] / len(hk)
            if len(fam[x]) >= 4 and len(pr[x]) >= 5 and mdoc >= 0.03 and mdoc >= 5 * (hdoc + 0.005):
                out.append((round(mdoc / (hdoc + 0.005), 1), x, round(mdoc, 3), round(hdoc, 3), len(fam[x]), len(pr[x])))
        out.sort(reverse=True)
        res["%s-%d" % (reg, n)] = out[:40]
json.dump(res, open("/home/senrecep/yontu-derlem/en-kural/ngram.json", "w"), indent=0)
for k, v in res.items():
    print("==", k, len(v)); [print("  ", *o) for o in v[:15]]
