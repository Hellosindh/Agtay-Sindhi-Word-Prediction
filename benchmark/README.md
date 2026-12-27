# Keyboard benchmark: Sindhi Keyboard vs SwiftKey vs Gboard

A test of how well three Android keyboards suggest Sindhi words, on the same phone and the same text.

## Results

1,001 words from 159 Sindhi sentences. Each number is how often the right word was **one of the 3 suggestions**.

| Keyboard | Version | Next word (after space) | After 1 letter | After 2 letters | Keys saved |
|---|---|---:|---:|---:|---:|
| **Sindhi Keyboard** (Agtay LF) | 1.4.5 | 12.0% | 28.6% | **41.1%** | **20.0%** |
| Microsoft SwiftKey | 9.13.21.4 | 11.3% | 25.4% | 32.8% | 16.7% |
| Gboard | 18.8.4 | **12.1%** | **31.3%** | 31.2% | 18.1% |

Tested on December 27–28, 2026, on a Pixel 7 with Android 17, in each keyboard's Sindhi layout.

## Rules

1. **Same text for every keyboard.** Every keyboard is shown exactly the same texts, in the same order.
2. **Three moments per word.** For each word after the first one in a sentence, the keyboard is shown:
   - the words before it and a space (next-word prediction),
   - plus the first letter of the word,
   - plus the first 2 letters (only for words longer than 2 letters).
3. **A hit** means the right word is one of the 3 words in the suggestion bar.
   - ه، ھ and ہ count as the same letter, ی = ي, ك = ڪ, and vowel marks are ignored.
   - For a suggestion of two words (like جي مواد), only the first word counts.
4. **Keys saved** is the share of key presses saved if the user picks the right word as soon as it shows (after 0, 1 or 2 letters). Picking a word costs one tap and adds the space.
5. **No typing.** A small test app (`kbprobe`) puts the text in its own text box and reads the suggestion bar through Android accessibility, the same way a screen reader does. This avoids differences between keyboard layouts and typing mistakes.
6. **Wait until the bar settles.** After each text, the app reads the bar every 70 ms and saves it once it has not changed for 3 reads in a row. It waits at least 250 ms and at most 3 s.
7. **Sentences the model never saw.** The test sentences come from the held-out part of Agtay LF's text. They were not used for training. Sentences with numbers, punctuation inside, or Urdu letters were left out.

## Limits

- SwiftKey and Gboard learn from the phone owner's typing. They were used as installed on the test phone, not as fresh installs.
- The sentences include poetry and rare words, so next-word scores are lower than on everyday chat text.
- One phone, one set of 159 sentences. Small differences (about 1 point) are within noise.

## Files

```
test_sentences.txt    159 test sentences, one per line
make_items.py         builds the texts shown to the keyboard (items.json, items_b64.txt)
score.py              scores the results
results/              raw results from each keyboard
kbprobe/              source of the test app
```

## Run it yourself

1. Build the texts:
   ```bash
   python make_items.py
   ```
2. Build and install the test app (Android Studio or Gradle 9.x), then copy the texts to the phone:
   ```bash
   adb install kbprobe-debug.apk
   adb push items_b64.txt /data/local/tmp/kbprobe_items.txt
   ```
3. Choose the keyboard to test, set it to Sindhi, and find the screen height (y) of its suggestion bar. Then run:
   ```bash
   adb shell am instrument -w -e items /data/local/tmp/kbprobe_items.txt -e out mykb.txt -e ylo 1590 -e yhi 1650 com.hellosindh.kbprobe/.Probe
   adb shell run-as com.hellosindh.kbprobe cat files/mykb.txt > results/mykb.txt
   ```
   `ylo` and `yhi` are the top and bottom of the suggestion bar in pixels. They are different for each keyboard and phone.
4. Score:
   ```bash
   python score.py results/sindhi_keyboard.txt results/swiftkey.txt results/gboard.txt results/mykb.txt
   ```
