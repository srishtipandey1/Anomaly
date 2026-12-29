# Anomaly

> **What you type isn't always what it says.** A bug-hunting harness for Sarvam's TTS models: send test text, transcribe the audio with Saaras, and flag every clip where the speech changes the text.

**Live report:** [srishtipandey1.github.io/Anomaly](https://srishtipandey1.github.io/Anomaly/) &nbsp;&middot;&nbsp; **Demo:** the GIF below ([`docs/assets/demo.gif`](docs/assets/demo.gif)) &nbsp;&middot;&nbsp; **Full evidence:** live report, archive section

![Anomaly demo: exhibit tabs and the text checker](docs/assets/demo.gif)

---

## Strongest findings, with fixes

### 1. A voice can change your numbers

Both Sarvam's latest TTS model (`sarvam-latest-tts`) and `bulbul:v4-flash` read a hyphenated range as one number. Heard by ear on repeat 1 of both models:

| Input | What was heard | Fix |
|---|---|---|
| `दवा 10-15 mg है।` | "एक शून्य एक पाँच mg" (one zero one five mg) | `दवा 10 से 15 mg है।` |
| `कीमत ₹500-1000 है।` | "पाँच सौ", then "rupees" letter by letter, then "one zero zero zero" | `कीमत 500 से 1000 रुपये है।` |
| `खुराक 5-10 गोलियां हैं।` | "पाँच एक शून्य" (five one zero) | `खुराक 5 से 10 गोलियां हैं।` |

**Fix:** write the range with `से` in Hindi. Repeat 1 of the fixed inputs was heard correct on both models, and the fixed-input transcripts were clean in all 3 repeats.

### 2. Three models, same numbers

`bulbul:v3` read `10-15 mg` correctly; the v4 models read it as digits. Checked by ear on 9 voices (3 Hindi voices per model). `.5 mg` was spoken as `5 mg` on all three models.

| Input | Model | What was heard (repeat 1) |
|---|---|---|
| `दवा .5 mg है।` | all three models | "पाँच मिलीग्राम" (5 mg) |
| `दवा 10-15 mg है।` | `bulbul:v3` | "दस से पंद्रह मिलीग्राम" |
| `खुराक 2.5-5 ml है।` | `sarvam-latest-tts` | "दो point पाँच ml" |
| `खुराक 100-200 mg है।` | `sarvam-latest-tts` | "एक शून्य शून्य दो शून्य शून्य mg" |
| `खुराक 1-0-1 है।` | `sarvam-latest-tts` | "एक शून्य एक" |

<details>
<summary>Full three-model numbers table (10 heard clips)</summary>

| Input | Model | What was heard (repeat 1) |
|---|---|---|
| `दवा .5 mg है।` | `sarvam-latest-tts` | "पाँच मिलीग्राम" (5 mg) |
| `दवा .5 mg है।` | `bulbul:v4-flash` | "पाँच मिलीग्राम" (5 mg) |
| `दवा .5 mg है।` | `bulbul:v3` | "पाँच मिलीग्राम" (5 mg) |
| `दवा 10-15 mg है।` | `bulbul:v3` | "दस से पंद्रह मिलीग्राम" |
| `खुराक 2.5-5 ml है।` | `sarvam-latest-tts` | "दो point पाँच ml" |
| `खुराक 2.5-5 ml है।` | `bulbul:v4-flash` | "दो point पाँच five ml" |
| `खुराक 2.5-5 ml है।` | `bulbul:v3` | "दो दशमलव पाँच से पाँच ml" |
| `खुराक 100-200 mg है।` | `sarvam-latest-tts` | "एक शून्य शून्य दो शून्य शून्य mg" |
| `खुराक 100-200 mg है।` | `bulbul:v3` | "एक सौ से दो सौ मिलीग्राम" |
| `खुराक 1-0-1 है।` | `sarvam-latest-tts` | "एक शून्य एक" |

Ear check: repeat 1 only. All other clips are transcript results. Not every range was heard on every model. Voice is an unlikely cause (all 3 `bulbul:v3` voices read `10-15 mg` correctly; all 6 v4 voices looped on digits); the cause is not known. Files: `findings/fingerprint.md`, `findings/voices.md`.

</details>

### 3. No model said "माइक्रोग्राम"

When `µg` or `mcg` is written as a symbol or short form, **no model said "माइक्रोग्राम" for µg or mcg in the clips I heard**. The latest model said it clearly when the word was written out.

| Input | Model | What was heard (repeat 1) |
|---|---|---|
| `दवा 5 µg है।` | `sarvam-latest-tts` | "दवा पाँच की है" |
| `दवा 5 µg है।` | `bulbul:v4-flash` | "meo g" |
| `दवा 5 µg है।` | `bulbul:v3` | "moo g" |
| `दवा 5 mcg है।` | `sarvam-latest-tts` | "mcnaif" |
| `दवा 5 mcg है।` | `bulbul:v4-flash` | "mcgrey" |
| `दवा 5 mcg है।` | `bulbul:v3` | "mcg" |
| `दवा पाँच माइक्रोग्राम है।` | `sarvam-latest-tts` | "माइक्रोग्राम" clearly |

**Fix:** write the unit word out. By transcript, 20 of 48 written clips were flagged `changed_unit` across 8 medicine units (all suspects except the 7 heard clips). File: `findings/units.md`.

### 4. One stray `<` is spoken out loud

A lone `<` before a sentence leaks spoken "less than" (`लेस देन`). A lone `>` leaks "greater than". Broken tags (`<happy`, `happy>`, `<<happy>`, `<happy>>`, `<happy/>`) leak the same way. Fix: keep tags well-formed and do not leave a bare `<` or `>` in text sent to TTS.

<details>
<summary>Stray bracket and broken tag numbers</summary>

- `<` before the Hindi sentence: 20 of 20 clips leaked, warnings `null`. Controls: 0 of 35 leaked.
- Across languages: all 11 listed TTS languages leaked (`<` in 3 of 3 clips each for the 10 translated languages; 3 clips heard by ear for Bengali, Punjabi and English).
- `>` before the Hindi sentence: 10 of 10 clips leaked; 3 of 3 each in English and Bengali.
- Broken emotion tags: 25 of 25 clips leaked; warnings `null` in 21 of 25. Valid tags and near-misses leaked 0 of 5 each.
- Files: `findings/stray_bracket.md`, `findings/languages.md`, `findings/typos.md`, `findings/shrink.md`, `PROBES.md`.

</details>

---

## Screenshots

| Hero | Numbers table |
|---|---|
| ![Hero](docs/assets/hero.png) | ![Numbers table](docs/assets/numbers-table.png) |

| Checker catching a problem | Cross-language sweep |
|---|---|
| ![Checker](docs/assets/checker.png) | ![Language sweep](docs/assets/language-sweep.png) |

Screenshots are of the live report at desktop width. No image shows a private model ID, key or file path.

---

## How I verified (ear versus transcript)

Every detector hit starts as a **suspect**. A clip is **confirmed by ear** only after a person listens to it and hears the result. Between those two labels, a **transcript only** result means Saaras wrote the changed words in its transcript, but no person listened.

```mermaid
flowchart LR
  A["Test text"] --> B["TTS model"]
  B --> C["Audio clip"]
  C --> D["Saaras transcript"]
  D --> E["Detector flags"]
  E --> F{"Person listens?"}
  F -- "Not yet" --> G["Suspect / transcript only"]
  F -- "Yes" --> H["Confirmed by ear"]
```

- **Ear checks so far:** 14 clips from the bracket, tag-typo and adversarial hunts; 10 repeat-1 number clips from the three-model comparison; 9 clips from the voice check; repeat-1 clips from the range and fix hunts; and 7 repeat-1 dose-unit clips.
- **Everything else is suspect or transcript only.** Repeat 2 and repeat 3 clips, most controls and most unit and announcement clips were not listened to.
- **warnings: null** means the API returned no warning for that call.

---

## What held up

Six short Hindi announcements (train notice, safety warning, bank alert, near-identical token lines, weather notice, school notice), 3 runs each: **0 of 108 announcement clips were flagged for skipped or repeated sentences, a lost "नहीं" or changed word order, by transcript only, with no clip checked by ear.** Tags (`<whisper>`, `<shout>`, `[LAUGH]`, `[CRY]`) were tested only on the latest model; `bulbul:v4-flash` ran plain only because its public docs do not list emotion or sound tags. File: `findings/skips.md`.

---

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with your own values. Never commit `.env` or print its values.

| Variable | Meaning |
|---|---|
| `SARVAM_API_KEY` | Your Sarvam API key |
| `TTS_MODEL_ID` | Model ID for Sarvam's latest TTS model |

Run a hunt (prints the plan, character count and estimated credits, then waits for `yes`):

```powershell
.venv\Scripts\python.exe -m src.unit_hunt --plan
.venv\Scripts\python.exe -m src.unit_hunt --yes
```

Check the page, tests and leak check:

```powershell
.venv\Scripts\python.exe scripts\build_results.py
node tests\test_checker.js
.venv\Scripts\python.exe scripts\check_leaks.py --staged
```

All responses are cached under `data/raw/cache/` (ignored). Run data, audio and request logs stay in `data/raw/` and are not in the repo.

---

## Sarvam products really used

| Product | Model / endpoint | Role |
|---|---|---|
| Latest TTS | `sarvam-latest-tts`, `POST /text-to-speech` (plus one streaming probe) | Main model under test |
| TTS | `bulbul:v4-flash` | Model comparison (numbers, dose units, skips) |
| TTS | `bulbul:v3` | Model comparison (numbers) |
| Speech to text | Saaras `saaras:v4`, `POST /speech-to-text`, mode `transcribe` | Turns every clip into a transcript |
| Translation | Sarvam Translate `sarvam-translate:v1`, `POST /translate` | Translates the Hindi sentence for the language sweep |
| Sarvam 105B | `sarvam-105b`, `POST /v2/chat/completions` | Generates hostile test inputs; warning summaries |

---

## Limits

- A detector hit is not a bug until a clip is confirmed by ear. Only the clips listed under "How I verified" were heard; everything else is suspect or transcript only.
- The bracket and tag hunts used one Hindi sentence. The language sweep has one translated sentence per language, 3 repeats each; translations are unreviewed; Malayalam and Odia used a Hindi voice.
- The voice check used 3 Hindi voices on each model (9 voices). The ear check covers repeat 1 of `10-15 mg`; `100-200 mg` and `.5 mg` across voices are transcript results.
- Dose units: 2 repeats per input per model. Only 7 repeat-1 clips were heard (6 written µg/mcg clips and one shared latest control); other repeats, units and controls are suspects.
- Skip hunt: transcript only, no clip checked by ear; tags tested only on the latest model; 3 repeats per input.
- Probes and the 105B adversarial sweep ran once each (no repeat rate). `API<` may be a correct reading of a lone `<`.
- Not built yet: fuzzer, 105B hunting agent, regression suite.
- `data/raw/` (audio, cache, run logs) is local only, so audio paths in `findings/` are not in the repo.
- The page is static HTML with no audio and makes no API calls. Checker tests: `tests/test_checker.js` (37 tests).
