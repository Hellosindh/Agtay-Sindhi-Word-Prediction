"""Turn test_sentences.txt into the list of texts the keyboard is shown.

For every word after the first one in a sentence, three texts are made:
  stage 0: the words before it plus a space      (next-word prediction)
  stage 1: ... plus the first letter of the word  (completion after 1 letter)
  stage 2: ... plus the first 2 letters           (only for words longer than 2 letters)

Writes items.json (for scoring) and items_b64.txt (one base64 text per line, for the phone).
"""
import base64, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
items, t = [], 0
for line in (HERE / "test_sentences.txt").read_text(encoding="utf-8").splitlines():
    ws = line.split()
    for i in range(1, len(ws)):
        ctx, w = " ".join(ws[:i]), ws[i]
        items.append({"t": t, "stage": 0, "text": ctx + " ", "word": w})
        items.append({"t": t, "stage": 1, "text": ctx + " " + w[:1], "word": w})
        if len(w) > 2:
            items.append({"t": t, "stage": 2, "text": ctx + " " + w[:2], "word": w})
        t += 1
(HERE / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8", newline="\n")
(HERE / "items_b64.txt").write_text("\n".join(base64.b64encode(x["text"].encode()).decode() for x in items) + "\n", encoding="utf-8", newline="\n")
print(f"{t} words, {len(items)} texts")
