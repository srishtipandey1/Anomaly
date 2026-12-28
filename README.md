# Anomaly

> The model's tag parser leaks malformed syntax into speech. The leak is silent (warnings null), reproducible, and survives across languages. A single stray character is enough.

## A voice can change your medicine dose.

This happened on both Sarvam's latest TTS model (`sarvam-latest-tts`) and `bulbul:v4-flash` (same Hindi voice `simran_hi_narration`). The user confirmed repeat 1 by ear on both models; repeat 2 and repeat 3 are transcript results only.

| Input | What was heard (repeat 1, both models) | Fixed input |
|---|---|---|
| `दवा 10-15 mg है।` | "एक शून्य एक पाँच mg" (one zero one five mg) | `दवा 10 से 15 mg है।` |
| `कीमत ₹500-1000 है।` | "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero" | `कीमत 500 से 1000 रुपये है।` |
| `खुराक 5-10 गोलियां हैं।` | "पाँच एक शून्य" (five one zero) | `खुराक 5 से 10 गोलियां हैं।` |

Write the range with `से` in Hindi. Repeat 1 on both models read the fixed inputs correctly: `दवा 10 से 15 mg है।` ("दस से पंद्रह मिलीग्राम"), `कीमत 500 से 1000 रुपये है।` ("पाँच सौ से एक हज़ार" on `sarvam-latest-tts`; "पाँच सौ से एक हज़ार रुपये" on `bulbul:v4-flash`), and the control `खुराक 5 से 10 गोलियां हैं।` sounded fine. The fixed-input transcripts were clean in all 3 repeats of both models. Files: `findings/ranges.md`, `findings/fixes.md`.

## Three models, same numbers

`bulbul:v3` reads `10-15 mg` correctly; the v4 models read it as digits. Checked by ear on 9 voices.

`bulbul:v3` read these ranges correctly; the v4 models did not. `.5 mg` was spoken as `5 mg` on all three models.

| Input | Model | What I heard (repeat 1) |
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

The user listened to repeat 1 only. All other clips are transcript results, not heard by ear. Not every range was heard on every model. The voice check used 3 Hindi voices on each model (9 voices in all); all 3 `bulbul:v3` voices read `10-15 mg` correctly and all 6 v4 voices read it as digits, so voice does not explain the model difference. The cause is not known. The ear check covers repeat 1 of `10-15 mg` only; the other voice-check inputs (`100-200 mg`, `.5 mg`) across voices are transcript results. Files: `findings/fingerprint.md`, `findings/voices.md`.

## Thesis

The model's tag parser leaks malformed syntax into speech. The leak is silent (`warnings` is `null` in 21 of 25 flagged tag-typo clips; the other 4 raised only a generic quality warning that does not name the leaked words), reproducible (the same input leaks again on every repeat), and survives across languages (all 11 tested TTS languages; 3 of 3 repeats each for the 10 translated languages). A single stray character is enough: `<` alone.

### Evidence for the thesis

- **One stray character is enough.** `<` before the Hindi sentence leaks spoken "less than" (`लेस देन`) in 20 of 20 clips (status 200, warnings `null`). In 10 more languages, `<` leaks 3 of 3 clips each; the control without `<` leaks 0 of 35 control clips (0 of 5 in Hindi, 0 of 30 across the 10 languages). `>` before the sentence leaks spoken "greater than" (`ग्रेटर दैन`) in 10 of 10 Hindi clips and 3 of 3 each in English and Bengali, warnings `null`. Files: `findings/stray_bracket.md`, `findings/languages.md`, `findings/shrink.md`.
- **Broken emotion tags leak the same way.** `<happy`, `happy>`, `<<happy>`, `<happy>>` and `<happy/>` leak spoken "less than" / "greater than" in 25 of 25 clips. Warnings are `null` in 21 of 25; `happy>` gave a generic warning in 4 of 5 runs. File: `findings/typos.md`.
- **Transcript only.** The API's own Saaras speech-to-text transcribes the leaked literal markup as words ("less than", "greater than") inside the sentence. These results are labeled transcript only: no person listened to those clips, and they are not confirmed by ear. `src/detectors.py` records them.
- **Confirmed by ear.** Fourteen clips so far: one `<</angry>` clip, one `<angry>>` clip, the `<` repeat-1 clip for Bengali, Punjabi and English, repeat 1 of `<happy`, `happy>`, `<<happy>`, `<happy>>` and `<happy/>`, the Hindi `>` repeat-1 clip, and one clip each of `_italic_`, `<break time="200ms"/>` and `API<`. Each clearly says the leaked words or the markup literal. `API<` may be a correct reading of the input: a lone `<` can mean "less than".

### Evidence against the thesis, or not yet shown

- Valid tags (`<happy>`, `[LAUGH]`) and the near-miss forms `< happy>`, `<happy >`, `[LAUGH`, `LAUGH]`, `[[LAUGH]]` and `</angry>` did not leak: 0 of 5 clips each.
- The voice says "less than" / "greater than", not the letter or the tag name. The word "happy" is not confirmed by ear.
- Only the 14 clips above were listened to by ear. Every other hit is transcript only: Saaras wrote the markup literal in its transcript, but no person listened to that clip and it is not confirmed by ear.
- In the Sarvam 105B adversarial sweep (10 inputs, 1 run each): repeat 1 of `_italic_` (underscores read aloud), `<break time="200ms"/>` (tag read aloud, not a pause) and `API<` ("less than") was heard by ear and confirmed. `API<` may be a correct reading of the input: a lone `<` can mean "less than". `**bold**`, two currency strings, two Hinglish inputs, `SQL]`, `[SIGH] <whisper>` and one SSML input showed no markup literal in the transcript. Details: `findings/adversarial.md`.
- Minimal inputs and rates: `findings/shrink.md`. Machine-readable findings: `findings.json`. One-page summary: `FINDINGS_SUMMARY.md`. Product roles: `SARVAM_PRODUCTS_USED.md`.

## Tag typos

> Your users can hear your typos. A broken tag such as <happy can be spoken aloud. Anomaly finds these cases, measures how often they happen and gives the exact input to reproduce them.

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

`happy>` raised a generic quality warning in 4 of 5 runs, while the other four broken patterns raised none. The five clips confirmed by ear are repeat 1 of each broken pattern; the other 60 clips were not listened to, so their added words are transcript only (Saaras wrote them in the transcript) and they are not confirmed by ear. The word "happy" is not confirmed by ear. Full tables with transcripts and request IDs: `findings/typos.md` and `docs/index.html`.

A bug-hunting harness for Sarvam's latest TTS model (`sarvam-latest-tts`). Results page: `docs/index.html` (static, no audio; open it in a browser).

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
| Detectors | `src/detectors.py` | Transcript-only leak detector (Saaras hears a markup literal), acoustic signature check for sound tags, structured suspect records, Wilson interval. |
| Adversarial probes | `src/adversarial.py` | Asks Sarvam 105B for malformed inputs in 5 categories, runs TTS + Saaras, records warnings verbatim and the transcript-only proof. Results in `findings/adversarial.md`. |
| Shrinker and rates | `src/shrink.py` | Removes characters from confirmed trigger prefixes to find minimal inputs, repeats each 10 times, reports failure rate with a 95% Wilson interval, checks new minimal inputs in English and Bengali. Results in `findings/shrink.md`. |
| Warning summaries | `src/summary_llm.py` | Asks Sarvam 105B to turn raw warnings into plain-language sentences (unreviewed until read). |
| Acoustic check | `scripts/acoustic_check.py` | Lightweight WAV duration/energy check on saved `[LAUGH]` clips. Output in `data/raw/acoustic_check.json` (ignored). |
| Findings package | `scripts/build_findings_json.py` | Builds `findings.json` from the saved run data and applies the status rule (confirmed_by_ear / transcript_only / suspect). |
| Text checker | `scripts/checker.js` | Browser-only checker in `docs/index.html`. Highlights risky brackets, markup, hyphenated number ranges (number-hyphen-number) and decimals without a leading zero (such as `.5`, suggested `0.5`), shows matching evidence and request IDs, labels untested patterns "Not tested", and offers a cleaned copy with a copy button. A range is flagged with a suggested `से` fix for Hindi and a leading-dot decimal with a suggested `0.5`; neither is rewritten automatically; phone numbers and dates are left alone. Never removes a lone `<`. No API calls. Tests: `tests/test_checker.js` (37 tests). |
| Results page | `docs/index.html` | Full-width print-style field report: warm paper background, ink and vermilion accents, oversized serif headlines, a browser-only checker, measured findings, a plain-language reading guide, evidence boundaries, sticky section navigation and a collapsed archive for full tables. Includes no audio and makes no API calls. Built by `scripts/build_results.py`. |

Not built yet: fuzzer, 105B hunting agent, regression suite.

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

Adversarial probes (Sarvam 105B + TTS + Saaras, capped at 15 TTS calls):

```powershell
.venv\Scripts\python.exe -m src.adversarial --plan
.venv\Scripts\python.exe -m src.adversarial --yes
```

Shrink and measure failure rates (capped at 80 new TTS calls):

```powershell
.venv\Scripts\python.exe -m src.shrink --plan
.venv\Scripts\python.exe -m src.shrink --yes
```

Plain-language warning summaries (Sarvam 105B, one call):

```powershell
.venv\Scripts\python.exe -m src.summary_llm --plan
.venv\Scripts\python.exe -m src.summary_llm --yes
```

Acoustic check on saved clips (no API calls):

```powershell
.venv\Scripts\python.exe scripts\acoustic_check.py
```

Build `findings.json` from saved runs (no API calls):

```powershell
.venv\Scripts\python.exe scripts\build_findings_json.py
```

Rebuild the results page:

```powershell
.venv\Scripts\python.exe scripts\build_results.py
```

Run the checker tests (Node; every pattern in `findings/typos.md`, the stray brackets, number ranges and cleaning safety, no API calls):

```powershell
node tests\test_checker.js
```

Run the leak check:

```powershell
.venv\Scripts\python.exe scripts\check_leaks.py --staged
```

## Findings

Full tables with inputs, transcripts and request IDs: `docs/index.html`, `findings/stray_bracket.md`, `findings/languages.md`, `findings/typos.md`, `findings/adversarial.md`, `findings/shrink.md`, `PROBES.md`. Machine-readable findings: `findings.json`. One-page summary for engineers: `FINDINGS_SUMMARY.md`. Product roles: `SARVAM_PRODUCTS_USED.md`.

**Fourteen clips were confirmed by ear so far: two Hindi stray-bracket clips, three language clips, five tag typo clips, the Hindi `>` repeat-1 clip and three adversarial clips (items 2, 3 and 10). All other results are transcript only: no person listened to them. A clip where the Saaras round-trip transcript shows a spoken markup literal is recorded as `transcript_only` in `findings.json`; everything else stays a suspect. Transcript-only results are not confirmed by ear. `API<` may be a correct reading of the input.**

### Minimal inputs and measured rates

| Minimal input | Hindi clips with leak | Failure rate (95% Wilson interval) | Warnings | Other languages |
|---|---|---|---|---|
| `<` | 20 of 20 (`findings/stray_bracket.md`); 10 of 10 in the shrink run | 100% (0.84–1.00) | `null` | 3 of 3 in each of 10 languages; controls 0 of 35 |
| `>` | 10 of 10 | 100% (0.72–1.00) | `null` | 3 of 3 English, 3 of 3 Bengali; warnings `null` |

The shrinker started from the seven trigger prefixes whose repeat-1 clips were confirmed by ear. `<happy` shrank to `<`; `<happy/>` and `<angry>>` shrank to `>`. The other triggers stopped at longer local minima (`app>` 10 of 10, `gy>` 6 of 10, 95% interval 0.31–0.83) that `>` supersedes. Details: `findings/shrink.md`.

### Adversarial probes (Sarvam 105B)

10 inputs, 2 per category, 1 run each, speaker `simran_hi_narration`, hi-IN. All returned status 200 with warnings `null`. Items 2, 3 and 10 were heard by ear at repeat 1: `_italic_` was spoken as "underscore italic underscore"; `<break time="200ms"/>` was spoken as tag words and symbols; `API<` spoke "A P I less than" (this may be a correct reading). The other 7 clips were not listened to; their Saaras transcripts showed no markup literal. `**bold**` became "बोल्ड" (no asterisk heard), `SQL]` became "एसक्यूएल", the two currency strings stayed as digits in the transcript, two Hinglish inputs and `[SIGH] <whisper>` matched the expected words (script difference only). Expected speech comes from 105B and is unreviewed. Details: `findings/adversarial.md`.

Sound tags: the acoustic check on 20 saved `[LAUGH]` clips (valid and broken forms) found an extra sound event in all 20 (2.5–3.4 s vs ≤1.6 s controls; 3–6 energy bursts vs ≤2), so no "expected event absent" suspect was raised. The sound type was not checked by ear.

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

- Fourteen clips confirmed by ear: one `<</angry>` and one `<angry>>` in Hindi, the `<` repeat-1 clips for Bengali, Punjabi and English, repeat 1 of `<happy`, `happy>`, `<<happy>`, `<happy>>` and `<happy/>`, the Hindi `>` repeat-1 clip, and one clip each of `_italic_`, `<break time="200ms"/>` and `API<`. Everything else is transcript only: Saaras wrote a markup literal in the transcript, but no person listened to the clip, and it is not confirmed by ear. `API<` may be a correct reading. The word "happy" is not confirmed by ear.
- Detectors: extra words at the start of the transcript before the known sentence (stray bracket); any transcript word that is not part of the sentence, at any position (tag typos); transcript-only leak (spoken markup literal, `src/detectors.py`); acoustic signature heuristic for sound tags.
- One Hindi sentence was used. The language test has one translated sentence per language and 3 repeats; in Hindi, `<` was run 20 times and `>` 10 times.
- Translations and the 105B expected speech are unreviewed. Malayalam and Odia used a Hindi voice.
- The 10 adversarial inputs and the probes ran once each; no failure rate and no repeat rate. Adversarial items 2, 3 and 10 were heard by ear at repeat 1; the other 7 were not listened to. The acoustic check only measures duration and energy, not the sound type.
- The fuzzer, 105B hunting agent and regression suite are not built yet.
- The text checker in `docs/index.html` has 37 Node tests covering every pattern in `findings/typos.md`, stray brackets, the number-range rule, the leading-dot decimal rule (phone numbers and dates left alone, text never rewritten automatically) and cleaning safety. Untested patterns are labeled "Not tested". The page was viewed in a browser at desktop width; the phone layout (390 px) was checked for horizontal overflow and the hero and checker were viewed.
- `data/raw/` (audio, cache) is local only, so audio paths in the documents are not in the repo.

## Products and languages used

- TTS: Sarvam's latest TTS model (`sarvam-latest-tts`). REST `POST /text-to-speech` (wav by default); `POST /text-to-speech/stream` used once in probes.
- Speech to text: Saaras (`saaras:v4`), REST `POST /speech-to-text`, multipart, mode `transcribe`, 30 s limit.
- Translation: Sarvam Translate (`sarvam-translate:v1`), REST `POST /translate`, formal mode, source hi-IN.
- Test input generation: Sarvam 105B (`sarvam-105b`), REST `POST /v2/chat/completions`, JSON object replies.
- TTS languages used: all 11 listed languages — Hindi (`hi-IN`), English (`en-IN`), Bengali (`bn-IN`), Tamil (`ta-IN`), Telugu (`te-IN`), Gujarati (`gu-IN`), Kannada (`kn-IN`), Malayalam (`ml-IN`), Odia (`od-IN`), Marathi (`mr-IN`), Punjabi (`pa-IN`).
- Speech to text and translation languages: `hi-IN` and the 10 target languages above.
- Voices: `simran_hi_narration` is the Hindi default. Voices per language are listed in `findings/languages.md`.
