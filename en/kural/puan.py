#!/usr/bin/env python3
"""Score a candidate English or Turkish rule on the DEVELOPMENT parts only (never the held-out part).

Usage: puan.py [--lang tr] REGISTER 'REGEX' [--per text|paragraph] [--min N] [--flags i]
Human: en-insan, part gelistirme (calibrate.part by sha). Counter: en-karsi answers whose
prompt id hashes to the development part (sha256(prompt) % 10 >= 3).
A finding = a unit (text or paragraph) with at least N matches; raw = number of findings.
Prints JSON: counter/human raw and per 1,000 words, per-family rate, families firing,
families whose own rate is >= 2x the human rate, ratio, text-level AUC, human rate by native.
"""
import argparse, collections, hashlib, json, re, sys
sys.path.insert(0, "/home/senrecep/Documents/projects/senrecep/yontu/scripts")
import calibrate

_H = _K = None


LANG = "en"
SOURCES = {"en": (["en-insan"], "en-karsi"), "tr": (["insan", "insan2"], "karsi")}


def load():
    global _H, _K
    if _H is None:
        hum, kar = SOURCES[LANG]
        _H = [r for d in hum for r in calibrate.read_manifest("/home/senrecep/yontu-derlem/" + d) if r["part"] == "gelistirme"]
        _K = [r for r in calibrate.read_manifest("/home/senrecep/yontu-derlem/" + kar, karsi=True)
              if int(hashlib.sha256(r["prompt"].encode()).hexdigest(), 16) % 10 >= 3]
    return _H, _K


def findings(text, rx, per, mn):
    units = re.split(r"\n\s*\n", text) if per == "paragraph" else [text]
    return sum(1 for u in units if len(rx.findall(u)) >= mn)


def auc(pos, neg):
    if not pos or not neg:
        return None
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    ranks, i = {}, 0
    rs = [0.0] * len(allv)
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]:
            j += 1
        for k in range(i, j):
            rs[k] = (i + j + 1) / 2.0
        i = j
    rp = sum(r for r, (_, lab) in zip(rs, allv) if lab)
    return round((rp - len(pos) * (len(pos) + 1) / 2.0) / (len(pos) * len(neg)), 4)


def score(reg, pattern, per="text", mn=1, flags=""):
    H, K = load()
    rx = re.compile(pattern, re.I if "i" in flags else 0)
    hs = [r for r in H if r["register"] == reg]
    ks = [r for r in K if r["register"] == reg]
    def side(rows):
        raw = words = 0
        rates = []
        for r in rows:
            w = max(1, len(r["text"].split()))
            f = findings(r["text"], rx, per, mn)
            raw += f; words += w; rates.append(1000.0 * f / w)
        return raw, words, rates
    hr, hw, hrates = side(hs)
    kr, kw, krates = side(ks)
    h1k = 1000.0 * hr / hw if hw else 0.0
    k1k = 1000.0 * kr / kw if kw else 0.0
    fam = collections.defaultdict(lambda: [0, 0])
    for r in ks:
        fam[r["model"]][0] += findings(r["text"], rx, per, mn); fam[r["model"]][1] += max(1, len(r["text"].split()))
    fam1k = {m: round(1000.0 * a / b, 3) for m, (a, b) in sorted(fam.items())}
    nat = {}
    for n in (("yes", "no") if LANG == "en" else ()):
        rr, ww, _ = side([r for r in hs if r["native"] == n])
        nat[n] = round(1000.0 * rr / ww, 3) if ww else None
    return {
        "register": reg, "pattern": pattern, "per": per, "min": mn,
        "counter_raw": kr, "counter_1k": round(k1k, 3), "counter_texts": len(ks),
        "human_raw": hr, "human_1k": round(h1k, 3), "human_texts": len(hs), "human_native_1k": nat,
        "ratio": round(k1k / h1k, 2) if h1k else None,
        "families_firing": sum(1 for v in fam1k.values() if v > 0),
        "families_2x_human": sum(1 for v in fam1k.values() if v > 0 and v >= 2 * h1k),
        "family_1k": fam1k, "auc": auc(krates, hrates),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("register")
    ap.add_argument("--lang", default="en", choices=("en", "tr"))
    ap.add_argument("pattern")
    ap.add_argument("--per", default="text", choices=("text", "paragraph"))
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--flags", default="")
    a = ap.parse_args()
    LANG = a.lang
    print(json.dumps(score(a.register, a.pattern, a.per, a.min, a.flags), indent=1))
