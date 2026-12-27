"""Agtay LF: suggest the next Sindhi word.

Usage:  python examples/predict_next_word.py "اسان پاڻي"
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent.parent / "agtay-lf"
CONTEXT = 32
SENTENCE_ENDS = {"۔", ".", "؟", "?", "!"}
PUNCT = re.compile(r'([۔،؟!?,.؛:;"«»()\[\]{}…])')
SKIP = {"<PAD>", "<UNK>", "<BOS>", "<EOS>", "<S>"}

session = ort.InferenceSession(str(HERE / "agtay_lf_int8.onnx"))
vocab = json.loads((HERE / "vocab.json").read_text(encoding="utf-8"))
id_to_word = json.loads((HERE / "id_to_word.json").read_text(encoding="utf-8"))
word_of = (lambda i: id_to_word[str(i)]) if isinstance(id_to_word, dict) else (lambda i: id_to_word[i])

# Sindhi text mixes ه، ھ and ہ, and ی with ي. The vocabulary keeps one spelling per word,
# so look words up with these letters treated as the same.
VOWEL_MARKS = re.compile(r"(?<!ء)[\u064e-\u0650]")


def fold(word: str) -> str:
    word = VOWEL_MARKS.sub("", word).replace("ی", "ي").replace("ې", "ي")
    return word.replace("ھ", "ه").replace("ہ", "ه")


folded = {}
for w, i in vocab.items():
    folded.setdefault(fold(w), i)


def word_id(word: str) -> int:
    if word in vocab:
        return vocab[word]
    return folded.get(fold(word), vocab["<UNK>"])


def encode(text: str) -> list[int]:
    ids = [vocab["<BOS>"]]
    for token in PUNCT.sub(r" \1 ", text).split():
        if token in SENTENCE_ENDS:
            ids.append(vocab["<S>"])
        elif PUNCT.fullmatch(token) or token.replace(".", "").isdigit():
            continue
        else:
            ids.append(word_id(token))
    return ids[-CONTEXT:]


def next_words(text: str, top: int = 5) -> list[tuple[str, float]]:
    ids = np.array([encode(text)], dtype=np.int64)
    logits = session.run(None, {"input_ids": ids})[0][-1]
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()
    out = []
    for i in np.argsort(-probs):
        word = word_of(int(i))
        if word not in SKIP:
            out.append((word, float(probs[i])))
        if len(out) == top:
            break
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    text = sys.argv[1] if len(sys.argv) > 1 else "سنڌ جي"
    for word, p in next_words(text):
        print(f"{word}\t{p:.1%}")
