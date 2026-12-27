"""Agtay AK: guess the next Sindhi letter.

Usage:  python examples/predict_next_letter.py "سڀا"
"""
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent.parent / "agtay-ak"
CONTEXT = 128
START, WORD_BREAK = 0, 1

session = ort.InferenceSession(str(HERE / "agtay_ak_int8.onnx"))
chars = json.loads((HERE / "vocab.json").read_text(encoding="utf-8"))
ids_of = {c: i for i, c in enumerate(chars)}
MARKS = {"\u064e", "\u064f", "\u0650"}  # zabar, pesh, zer
LETTERS = [i for i, c in enumerate(chars) if i > WORD_BREAK and c not in MARKS]


def encode(text: str) -> list[int]:
    ids, gap = [START], False
    for ch in text:
        i = ids_of.get(ch)
        if i is not None and i > WORD_BREAK:
            if gap and len(ids) > 1:
                ids.append(WORD_BREAK)
            gap = False
            ids.append(i)
        else:
            gap = True
    if gap and len(ids) > 1:
        ids.append(WORD_BREAK)
    return ids[-CONTEXT:]


def next_letters(text: str, top: int = 5) -> list[tuple[str, float]]:
    ids = np.array([encode(text)], dtype=np.int64)
    logits = session.run(None, {"input_ids": ids})[0][0, -1]
    scores = logits[LETTERS]
    probs = np.exp(scores - scores.max())
    probs /= probs.sum()
    order = np.argsort(-probs)[:top]
    return [(chars[LETTERS[j]], float(probs[j])) for j in order]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    text = sys.argv[1] if len(sys.argv) > 1 else "سڀا"
    for letter, p in next_letters(text):
        print(f"{letter}\t{p:.1%}")
