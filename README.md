# Agtay — Sindhi Word Prediction

**Agtay** is a family of small Sindhi language models made by **Hello Sindh** for mobile keyboards. They run fully on the device, with no internet and no server.

| Model | What it does | File | Size |
|---|---|---|---:|
| **Agtay LF** | Suggests the **next word** | `agtay-lf/agtay_lf_int8.onnx` | 13.3 MB |
| **Agtay AK** | Guesses the **next letter** | `agtay-ak/agtay_ak_int8.onnx` | 5.0 MB |

Both models power the [Sindhi Keyboard](https://play.google.com/store/apps/details?id=com.hellosindh.sindhikeyboard) for Android.

> **Designed only for keyboards.**
> Agtay is built to suggest the next word or letter while someone types. It is **not** a chatbot and does not write long text, answer questions or translate.

---

## What is in this repository

Only the ready-to-run models (ONNX, INT8) and their vocabularies.

```
agtay-lf/
  agtay_lf_int8.onnx     next-word model
  vocab.json             word → id
  id_to_word.json        id → word
agtay-ak/
  agtay_ak_int8.onnx     next-letter model
  vocab.json             list of letters (index = id)
examples/
  predict_next_word.py
  predict_next_letter.py
```

## Run it on your computer

```bash
pip install -r requirements.txt
python examples/predict_next_word.py "اسان پاڻي"
python examples/predict_next_letter.py "سڀا"
```

Example output from Agtay LF:

```
اسان پاڻي →  ۾ 4.1% · نہ 3.5% · کي 3.4% · ۽ 1.6% · کڻڻ 1.5%
سنڌ جي    →  تاريخ 9.9% · شاعر 4.6% · ھڪ 4.0% · ڌرتيءَ 2.6% · قديم 1.6%
```

Example output from Agtay AK:

```
سڀا →  ڻ 61.7% · ڳ 13.2% · ء 10.3% · و 7.4% · ن 2.5%
```

---

## Agtay LF — next word

- **Type:** word-level language model, 50,000-word Sindhi vocabulary
- **Trained on:** about 139 million words of cleaned Sindhi text
- **One spelling per word:** ه، ھ and ہ forms of the same word are merged into one (آهي and آھي are one word)
- **Context:** the last 32 words
- **Keeps hamza marks:** suggests پيءُ and ماءُ, not bare پيء

**Input:** `input_ids`, int64, shape `[1, n]`
1. Start with `<BOS>`.
2. Split punctuation off words (`سنڌ،` → `سنڌ` `،`).
3. Turn `۔ . ؟ ? !` into `<S>` (end of sentence). Drop other punctuation and numbers.
4. Look each word up in `vocab.json`, treating ه، ھ، ہ as the same letter (see `examples/predict_next_word.py`). Unknown words become `<UNK>`.
5. Keep only the last 32 ids.

**Output:** `logits`, shape `[1, 50000]`. Apply softmax for word chances. Never show `<PAD> <UNK> <BOS> <EOS> <S>` as suggestions.

## Agtay AK — next letter

- **Type:** character-level language model, 61 symbols (Sindhi letters, zer/zabar/pesh, word break)
- **Context:** the last 128 symbols
- **Use in a keyboard:** make likely keys easier to hit, or show the most likely letter on a key

**Input:** `input_ids`, int64, shape `[1, n]`
- id `0` = start, id `1` = word break (space), other ids = position in `vocab.json`.
- Start with `0`. Write `1` once between words.

**Output:** `logits`, shape `[1, n, 61]`. Use the last position and apply softmax over the letters.

---

## Use it with a word list (recommended)

For the most accurate suggestions, plug Agtay LF in **together with a checked word list**, such as [sindhi-wordlist](https://github.com/Hellosindh/sindhi-wordlist):

- Show a suggestion only if it is in your word list.
- Use the word list for the letters being typed, and Agtay LF to rank those words by what fits the sentence.

Without a word list, some rare or wrong words can show up in suggestions. The model's 50,000 words were learned from real text, so they include rare spellings, names and some typos alongside the checked words.

## Use in an Android keyboard

Both files load with [ONNX Runtime for Android](https://onnxruntime.ai/docs/install/#install-on-android):

```kotlin
val env = OrtEnvironment.getEnvironment()
val session = env.createSession(assets.open("agtay_lf_int8.onnx").readBytes())
```

Run the model off the main thread and cache the last result, because the same context is often asked for more than once.

**Tips from the Sindhi Keyboard:**
- Filter the suggestions through your own blocked-word list.
- Don't suggest the word that was just typed, unless it is a real Sindhi double word like آهستي آهستي.
- Sindhi text mixes ه، ھ and ہ. Match words with the heh letters treated as the same.

## Benchmark

On a Pixel 7, the Sindhi Keyboard with Agtay LF had the right word in its 3 suggestions **54.4%** of the time after 2 typed letters, against 41.8% for both Gboard and SwiftKey, and saved the most key presses (26.6%). See [benchmark/](benchmark/) for the full results, rules and test sentences.

![Benchmark results](benchmark/agtay_benchmark_bar.png)

## Limits

- The models only know Sindhi in Arabic script.
- Names, new words and foreign words may be missing from the vocabulary.
- Suggestions reflect the text the models learned from, which can include bias.

## Related

[sindhi-wordlist](https://github.com/Hellosindh/sindhi-wordlist), a Sindhi word list with frequencies.

## License

[MIT](LICENSE)
