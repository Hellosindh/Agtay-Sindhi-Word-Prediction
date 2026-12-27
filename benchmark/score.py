"""Score keyboard results from the kbprobe test app.

Usage: python score.py results/ours.txt results/swiftkey.txt results/gboard.txt
Each results line: index <tab> ms <tab> x,y|word <tab> x,y|word ...
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
items = json.loads((HERE / "items.json").read_text(encoding="utf-8"))
MARKS = re.compile(r"[\u064b-\u065f\u0670\u200c\u200d\u200f]")
SINDHI = re.compile(r"[\u0600-\u06ff]")


def fold(w):
    """ه ھ ہ count as one letter, ی = ي, ك = ڪ, vowel marks ignored."""
    w = MARKS.sub("", w.strip())
    for a in "ھہۀ":
        w = w.replace(a, "ه")
    return w.replace("ی", "ي").replace("ى", "ي").replace("ك", "ڪ")


def load(path):
    bars = {}
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 2:
            continue
        words = []
        for cell in p[2:]:
            xy, _, t = cell.partition("|")
            if int(xy.split(",")[0]) < 100 or not SINDHI.search(t):   # skip toolbar buttons and non-Sindhi labels
                continue
            if t not in words:
                words.append(t)
        bars[int(p[0])] = (words, int(p[1]))
    return bars


print(f"{'results':24s} {'next word':>10s} {'1 letter':>9s} {'2 letters':>10s} {'keys saved':>11s} {'words':>6s}")
for path in sys.argv[1:]:
    bars = load(path)
    stage = {0: [0, 0], 1: [0, 0], 2: [0, 0]}
    first = {}
    for i, it in enumerate(items):
        if i not in bars:
            continue
        shown = {fold(x.split()[0]) for x in bars[i][0] if x.split()}
        hit = fold(it["word"]) in shown
        stage[it["stage"]][0] += hit
        stage[it["stage"]][1] += 1
        first.setdefault(it["t"], [it["word"], None])
        if hit and first[it["t"]][1] is None:
            first[it["t"]][1] = it["stage"]
    keys = sum(len(w) + 1 for w, k in first.values())
    saved = sum(len(w) - k for w, k in first.values() if k is not None)
    pct = lambda a: 100 * a[0] / max(a[1], 1)
    print(f"{Path(path).stem:24s} {pct(stage[0]):9.1f}% {pct(stage[1]):8.1f}% {pct(stage[2]):9.1f}% {100*saved/keys:10.1f}% {len(first):6d}")
