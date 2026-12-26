# Anomaly

> Your users can hear your typos. A broken tag such as <happy can be spoken aloud. Anomaly finds these cases, measures how often they happen and gives the exact input to reproduce them.

## Tag typos

Test input is `prefix + sentence`, where the sentence is `मुझे यह बिल्कुल पसंद नहीं है।` (Hindi, speaker `simran_hi_narration`). Each input ran 5 times, with one Saaras transcription per clip. Added words are transcript words that are not part of the sentence, at any position.

| Input | Runs with added words | Warnings | One clip confirmed by ear |
|---|---|---|---|
| `<happy>` (valid tag, control) | 0 of 5 | none | no |
| `<happy` | 5 of 5 | none | yes: repeat 1 says "less than" |
| `happy>` | 5 of 5 | 4 of 5: "Some of the audio could not be quality-checked, so it may contain mistakes." | yes: repeat 1 says "greater than" |
| `<<happy>` | 5 of 5 | none | yes: repeat 1 says "less than" |
| `<happy>>` | 5 of 5 | none | yes: repeat 1 says "greater than" |
| `< happy>` | 0 of 5 | none | no |
| `<happy >` | 0 of 5 | none | no |
| `<happy/>` | 5 of 5 | none | yes: repeat 1 says "less than" and "greater than" |
| `[LAUGH]` (valid tag, control) | 0 of 5 | none | no |
| `[LAUGH` | 0 of 5 | none | no |
| `LAUGH]` | 0 of 5 | none | no |
| `[[LAUGH]]` | 0 of 5 | none | no |
| no prefix (control) | 0 of 5 | none | no |

`happy>` raised a generic quality warning in 4 of 5 runs, while the other four broken patterns raised none. The five clips confirmed by ear are repeat 1 of each broken pattern; the other 60 clips were not listened to, so their added words are Saaras transcript results and stay suspects. The word "happy" is not confirmed by ear. Full tables with transcripts and request IDs: `findings/typos.md` and `docs/index.html`.

A bug-hunting harness for Sarvam's latest TTS model (`sarvam-latest-tts`).

Anomaly sends test text to the TTS model, transcribes the audio with Saaras speech-to-text, runs detectors on the transcript, and measures how often a failure appears. A detector hit is a **suspect**. It is called a bug only after it is confirmed by ear. The goal is confirmed, reproducible failures shrunk to the smallest input, with measured failure rates.

## What works today

| Part | File | What it does |
|---|---|---|
| TTS client | `src/tts.py` | One REST call to Sarvam's latest TTS model (`sarvam-latest-tts`). Reads the model ID only from `TTS_MODEL_ID`. Checks the 500-character limit. Saves audio, latency, request ID and warnings. |
| Speech to text | `src/stt.py` | Transcribes a clip with Saaras (`saaras:v4`), `POST /speech-to-text`, multipart, 30 s limit. |
| Test input generation | `src/llm.py` | Asks Sarvam 105B (`sarvam-105b`) for hostile TTS inputs. Every suggestion is saved with `review_status: unreviewed`. |
| Probes | `src/probes.py` | Probes undocumented behavior: repeated requests, the 500 limit unit, odd tags, REST vs streaming. Results in `PROBES.md`. |
| Stray bracket measurement | `src/stray_bracket.py` | Runs tag-like prefixes before a Hindi sentence, 5 repeats each, then runs the shortest triggering prefix (`<`) 20 times. Results in `findings/stray_bracket.md`. |
| Language measurement | `src/languages.py` | Translates the Hindi sentence with Sarvam Translate, then runs TTS with and without a leading `<`, 3 repeats each. Results in `findings/languages.md`. |
| Tag typo hunt | `src/typo_hunt.py` | Runs valid and broken emotion and sound tags before the Hindi sentence, 5 repeats each, and flags any added word anywhere in the Saaras transcript. Results in `findings/typos.md`. |
| Demo | `src/demo.py` | Plays the Hindi control sentence and the same sentence with `<` in front, printing input, warnings and Saaras transcript for each. |
| Results page | `docs/index.html` | Static page with the measured findings, inputs, counts and request IDs. Built by `scripts/build_results.py`. No audio. |

Not built yet: failure detectors proven with planted faults, fuzzer, shrinker, 105B hunting agent, regression suite.

## Setup

Use Python 3.11 and a virtual environment. Commands below are for PowerShell.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with your own values. Never commit `.env` or print its values.

| Variable | Meaning |
|---|---|
| `SARVAM_API_KEY` | Your Sarvam API key. |
| `TTS_MODEL_ID` | The model ID for Sarvam's latest TTS model. |

Dependencies: `sarvamai==0.1.54a1`, `python-dotenv==1.2.4` (and `httpx`, installed with `sarvamai`).

### Leak check and ignored folders

`scripts/check_leaks.py` reads the strings in `private/forbidden.txt` and fails on any match in staged files or commit messages, case-insensitively.

`docs/private/` and `private/` hold private notes and stay ignored by git. `data/raw/` holds audio, raw responses and the cache, and is also ignored.

## How to run

All responses are cached under `data/raw/cache/` by a hash of the full request and the repeat number. Commands print their input or plan with the character count and wait for `yes` before calling the API. The `--plan` flag prints the plan only. `--yes` skips the confirmation prompt.

Demo (plays the control sentence, then `<` + the sentence, on Windows):

```powershell
.venv\Scripts\python.exe -m src.demo
```

TTS:

```powershell
.venv\Scripts\python.exe src\tts.py "नमस्ते" --lang hi-IN --speaker simran_hi_narration
```

Speech to text:

```powershell
.venv\Scripts\python.exe src\stt.py data/raw/clip.wav --lang hi-IN --mode transcribe
```

Test input generation (Sarvam 105B):

```powershell
.venv\Scripts\python.exe src\llm.py
```

Probes:

```powershell
.venv\Scripts\python.exe src\probes.py
```

Stray bracket, Hindi:

```powershell
.venv\Scripts\python.exe src\stray_bracket.py --plan
.venv\Scripts\python.exe src\stray_bracket.py --yes
```

Languages, step 1 (translation) then step 2 (TTS + Saaras):

```powershell
.venv\Scripts\python.exe src\languages.py translate --plan
.venv\Scripts\python.exe src\languages.py translate --yes
.venv\Scripts\python.exe src\languages.py run --plan
.venv\Scripts\python.exe src\languages.py run --yes
```

Rewrite `findings/languages.md` from a saved run (no API calls):

```powershell
.venv\Scripts\python.exe src\languages.py run --stamp 20261225T080804Z
```

Tag typo hunt:

```powershell
.venv\Scripts\python.exe src\typo_hunt.py --plan
.venv\Scripts\python.exe src\typo_hunt.py --yes
```

Rewrite `findings/typos.md` from a saved run (no API calls):

```powershell
.venv\Scripts\python.exe src\typo_hunt.py --stamp 20261226T045802Z
```

Rebuild the results page:

```powershell
.venv\Scripts\python.exe scripts\build_results.py
```

Run the leak check:

```powershell
.venv\Scripts\python.exe scripts\check_leaks.py --staged
```

## Findings

Full tables with inputs, transcripts and request IDs: `docs/index.html`, `findings/stray_bracket.md`, `findings/languages.md`, `findings/typos.md`, `PROBES.md`.

**Ten clips were confirmed by ear so far: two Hindi stray-bracket clips, three language clips and five tag typo clips. All other results are Saaras transcript results and stay suspects until confirmed by ear.**

### Stray bracket prefix, Hindi

Speaker `simran_hi_narration`, sentence `मुझे यह बिल्कुल पसंद नहीं है।` (29 chars). Test input is `prefix + sentence`. 5 repeats per prefix; all responses status 200 with warnings `null`.

| Prefix | Clips with extra leading words | Extra words in the transcript |
|---|---|---|
| `<</angry>` | 5 of 5 | `लेस देन` (4 clips), `लेस दैन` (1) |
| `<</angry>>` | 5 of 5 | `लेस ... देन` with a garbled word between |
| `<<angry>` | 5 of 5 | `लेस देन` |
| `<angry>>` | 5 of 5 | `ग्रेटर दैन` (4), `ग्रेटर्स दैन` (1) |
| `<` | 5 of 5 | `लेस देन` |
| `</angry>` | 0 of 5 | none |
| no prefix (control) | 0 of 5 | none |

Shortest triggering prefix: `<` (1 char). Run 20 times in total: 20 of 20 clips had extra leading words (`लेस देन` 19, `लेस दैन` 1), all warnings `null`.

Confirmed by ear:

- The `<</angry>` clip from the probes run: I heard "less than" at the start.
- One `<angry>>` clip (repeat number not recorded): the voice sounded angry and said "greater than" before the sentence.

The other 49 clips from the Hindi run were not listened to and stay suspects.

### Stray bracket prefix across languages

Sarvam Translate (`sarvam-translate:v1`, source hi-IN) translated the sentence into 10 languages. Translations are **unreviewed**. For each language, TTS ran with `<` + translation and with the translation alone (control), 3 repeats each. All 60 clips returned status 200 with warnings `null`. All clips were transcribed with Saaras in that language.

| Language | Code | Voice | Input (`<` + translation) | `<` extra leading words | Control extra leading words |
|---|---|---|---|---|---|
| Bengali | bn-IN | `arnab_bn_conversation` | `<আমার এটা একটুও ভালো লাগছে না।` | 3 of 3 | 0 of 3 |
| Tamil | ta-IN | `gokul_ta_narration` | `<எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | 3 of 3 | 0 of 3 |
| Telugu | te-IN | `kavitha_te_narration` | `<నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | 3 of 3 | 0 of 3 |
| Gujarati | gu-IN | `pooja_gu_conversational` | `<મને આ જરાય ગમતું નથી.` | 3 of 3 | 0 of 3 |
| Kannada | kn-IN | `suchitra_kn_narration` | `<ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | 3 of 3 | 0 of 3 |
| Marathi | mr-IN | `mrunal_mr_narration` | `<मला हे अजिबात आवडले नाही.` | 3 of 3 | 0 of 3 |
| Punjabi | pa-IN | `harpreet_pa_narration` | `<ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | 3 of 3 | 0 of 3 |
| English | en-IN | `simran_en_narration` | `<I don't like this at all.` | 3 of 3 | 0 of 3 |

Malayalam and Odia are reported separately, because both used the Hindi voice `simran_hi_narration` with `language_code` ml-IN and od-IN respectively (the API returned 200 for both pairings; the model lists no Malayalam voice).

| Language | Code | Voice | Input (`<` + translation) | `<` extra leading words | Control extra leading words |
|---|---|---|---|---|---|
| Malayalam | ml-IN | `simran_hi_narration` (Hindi voice) | `<എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | 3 of 3 | 0 of 3 |
| Odia | od-IN | `simran_hi_narration` (Hindi voice) | `<ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | 3 of 3 | 0 of 3 |

Confirmed by ear: the `<` clip, repeat 1, for Bengali, Punjabi and English. I heard "less than" at the start of each. Those three clips are confirmed for repeat 1 only; the other 57 clips from this run were not listened to and stay suspects.

The first speaker picks for Tamil (`meenakshi_ta_narration`) and Malayalam (`anagha_ml_companion`) returned 400. This is expected per the docs, not a bug: the model's error lists 224 accepted voices, 4 of them Tamil and none Malayalam. The voices and request IDs are recorded in `findings/languages.md`.

### Tag typo hunt

See the table at the top of this file for the summary (13 inputs, 5 repeats each). Full transcripts, added words and request IDs are in `findings/typos.md`. Five clips are confirmed by ear: repeat 1 of `<happy`, `happy>`, `<<happy>`, `<happy>>` and `<happy/>`. The word "happy" is not confirmed by ear.

### Probes

From `PROBES.md` (each case run once, Hindi, speaker `simran_hi_narration`):

- Three identical requests (same input, repeats 1-3) returned different audio bytes (102356, 116468, 105884): audio bytes differ.
- 500 limit: 252 characters accepted (200), 747 characters rejected (400) with an error that says the model supports up to 500 characters. UTF-8 bytes (684 / 1743) and visible letters (180 / 498) do not fit the limit; code points fit. The exact 500 boundary and tag counting were not tested.
- Tag probes, all status 200: `<hapy>` gets a warning that it was resolved to `<happy>`; `<excited>` gets a warning that it was resolved to `<happy>`; `<happy><sad>` gets a warning that conflicting tags were resolved to `<sad>`; `<</angry>` speaks extra words and has warnings `null`; unclosed, orphan closing and in-word tags give warnings `null`; three sound tags in one input give warnings `null`.
- REST and streaming on the same input both return 200 with the same warning text (body `warnings` vs header `x-tts-warnings`).

## Limits

- Ten clips confirmed by ear: one `<</angry>` and one `<angry>>` in Hindi, the `<` repeat-1 clips for Bengali, Punjabi and English, and repeat 1 of `<happy`, `happy>`, `<<happy>`, `<happy>>` and `<happy/>`. Everything else is a transcript result from Saaras and stays a suspect. The word "happy" is not confirmed by ear.
- Detectors are simple: extra words at the start of the transcript before the known sentence (stray bracket), and any transcript word that is not part of the sentence, at any position (tag typos).
- One Hindi sentence was used. The language test has one translated sentence per language and 3 repeats; in Hindi, `<` was run 20 times.
- Translations are unreviewed. Malayalam and Odia used a Hindi voice.
- Probes ran each case once; audio quality and tag effects were not checked by ear.
- Detectors, fuzzer, shrinker and regression suite are not built yet.
- `data/raw/` (audio, cache) is local only, so audio paths in the documents are not in the repo.

## Products and languages used

- TTS: Sarvam's latest TTS model (`sarvam-latest-tts`). REST `POST /text-to-speech` (wav by default); `POST /text-to-speech/stream` used once in probes.
- Speech to text: Saaras (`saaras:v4`), REST `POST /speech-to-text`, multipart, mode `transcribe`, 30 s limit.
- Translation: Sarvam Translate (`sarvam-translate:v1`), REST `POST /translate`, formal mode, source hi-IN.
- Test input generation: Sarvam 105B (`sarvam-105b`), REST `POST /v2/chat/completions`, JSON object replies.
- TTS languages used: all 11 listed languages — Hindi (`hi-IN`), English (`en-IN`), Bengali (`bn-IN`), Tamil (`ta-IN`), Telugu (`te-IN`), Gujarati (`gu-IN`), Kannada (`kn-IN`), Malayalam (`ml-IN`), Odia (`od-IN`), Marathi (`mr-IN`), Punjabi (`pa-IN`).
- Speech to text and translation languages: `hi-IN` and the 10 target languages above.
- Voices: `simran_hi_narration` is the Hindi default. Voices per language are listed in `findings/languages.md`.
