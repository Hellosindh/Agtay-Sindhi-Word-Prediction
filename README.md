# Agtay — Sindhi Word Prediction

**Agtay** is a family of small Sindhi language models made by **Hello Sindh** for mobile keyboards. They run fully on the device, with no internet and no server.

| Model | What it does | File | Size |
|---|---|---|---:|
| **Agtay LF** | Suggests the **next word** | `agtay-lf/agtay_lf_int8.onnx` | 13.3 MB |
| **Agtay AK** | Guesses the **next letter** | `agtay-ak/agtay_ak_int8.onnx` | 5.0 MB |

Both models power the [Sindhi Keyboard](https://play.google.com/store/apps/details?id=com.hellosindh.sindhikeyboard) for Android.

> **Designed only for keyboards.**
> Agtay is built to suggest the next word or letter while someone types. It is **not** a chatbot and does not write long text, answer questions or translate. It should not be used to make decisions about people.

---

## What is in this repository

Only the ready-to-run models (ONNX, INT8) and their vocabularies. **Training data, training code and training checkpoints are not included.**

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
اسان پاڻي →  جي 21.0% · جو 4.9% · پاڻي 3.4% · کي 3.0% · پيئڻ 2.8%
سنڌ جي    →  ڪنھن 5.0% · تاريخ 3.4% · وڏي 1.7% · مشھور 1.7%
```

Example output from Agtay AK:

```
سڀا →  ڻ 61.7% · ڳ 13.2% · ء 10.3% · و 7.4% · ن 2.5%
```

---

## Agtay LF — next word

- **Type:** word-level language model, 50,000-word Sindhi vocabulary
- **Trained on:** more than 55 million words of Sindhi text
- **Context:** the last 32 words
- **Keeps hamza marks:** suggests پيءُ and ماءُ, not bare پيء

**Input:** `input_ids`, int64, shape `[1, n]`
1. Start with `<BOS>`.
2. Split punctuation off words (`سنڌ،` → `سنڌ` `،`).
3. Turn `۔ . ؟ ? !` into `<S>` (end of sentence). Drop other punctuation and numbers.
4. Look each word up in `vocab.json`. Unknown words become `<UNK>`.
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

## Limits

- The models only know Sindhi in Arabic script.
- Names, new words and foreign words may be missing from the vocabulary.
- Suggestions reflect the text the models learned from, which can include bias.

## Credit

Made by **Hello Sindh**. If you use Agtay in your app or research, please mention "Agtay by Hello Sindh" and link to this repository.

Related: [sindhi-wordlist](https://github.com/Hellosindh/sindhi-wordlist), a Sindhi word list with frequencies.

## License

[MIT](LICENSE)
