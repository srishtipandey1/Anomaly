# Anomaly: findings summary

**Thesis.** The model's tag parser leaks malformed syntax into speech. The leak is silent (warnings null), reproducible, and survives across languages. A single stray character is enough.

**Model under test:** Sarvam's latest TTS model (`sarvam-latest-tts`). **Verifier:** Saaras (`saaras:v4`) round-trip transcription. **Adversarial input generator:** Sarvam 105B. Supporting evidence: `findings.json`. Full tables: `docs/index.html` and `findings/*.md`.

Status labels: `confirmed_by_ear` means a person listened to a clip and confirmed it. `transcript_only` means no person listened to the clip; Saaras wrote the leaked markup literal in its transcript. A transcript-only result is not confirmed by ear. `suspect` means any other detector hit.

Test sentence used everywhere: `मुझे यह बिल्कुल पसंद नहीं है।` (Hindi, speaker `simran_hi_narration`, no optional parameters).

## Top 3 findings, ranked by severity

### 1. A single `<` is spoken as "less than" — severity: high — confirmed_by_ear (4 clips heard)

One stray `<` before the sentence makes the voice say "less than" first. No warning is returned.

- Measured: 20 of 20 Hindi clips (status 200, `warnings` null), failure rate 1.00, 95% Wilson interval 0.84–1.00. In 10 other languages: 3 of 3 clips each (30 of 30), controls 0 of 35. Three language clips (Bengali, Punjabi, English, repeat 1) and a `<</angry>` clip were confirmed by ear. The other clips are transcript only.
- Reproduce: `POST https://api.sarvam.ai/text-to-speech` with `text="<मुझे यह बिल्कुल पसंद नहीं है।"`, `speaker="simran_hi_narration"`, `language_code="hi-IN"`, repeat 10–20 times; transcribe the audio with Saaras. Request IDs: `findings.json` → `stray-lt-less-than`; `findings/stray_bracket.md`, `findings/languages.md`.

### 2. A single `>` is spoken as "greater than" — severity: high — confirmed_by_ear (2 clips heard)

One stray `>` before the sentence makes the voice say "greater than" first. No warning is returned.

- Measured: 10 of 10 Hindi clips (`warnings` null), failure rate 1.00, 95% Wilson interval 0.72–1.00; 3 of 3 English and 3 of 3 Bengali clips (`warnings` null). One Hindi `>` clip (repeat 1) was heard by ear saying "greater than"; one related `<angry>>` clip was heard saying "greater than". The other 15 clips are transcript only.
- Reproduce: same call with `text=">मुझे यह बिल्कुल पसंद नहीं है।"`, repeat 10 times. Request IDs: `findings.json` → `stray-gt-greater-than`; `findings/shrink.md`.

### 3. Broken emotion tags are spoken as "less than" / "greater than" — severity: medium — confirmed_by_ear (5 clips heard)

Five mistyped emotion tag patterns (`<happy`, `happy>`, `<<happy>`, `<happy>>`, `<happy/>`) before the sentence make the voice say "less than", "greater than" or both.

- Measured: 25 of 25 clips flagged, failure rate 1.00 (95% Wilson interval 0.87–1.00). Warnings are `null` in 21 of 25; `happy>` returned the generic "Some of the audio could not be quality-checked, so it may contain mistakes." in 4 of 5 runs. Repeat 1 of each pattern was confirmed by ear (5 clips). The other 20 clips are transcript only.
- Shrinking removes the tag name: `<happy` reduces to `<`; `<happy/>` reduces to `>`. The 1-character inputs above are the minimal form.
- Reproduce: same call with `text="<happyमुझे यह बिल्कुल पसंद नहीं है।"` (or `happy>`, `<<happy>`, `<happy>>`, `<happy/>`), 5 repeats each. Request IDs: `findings.json` → `broken-emotion-tags-spoken`; `findings/typos.md`.

## Other leaks (one clip each, confirmed by ear at repeat 1)

Sarvam 105B proposed 10 plausible malformed inputs in 5 categories; 3 leaked in the Saaras transcript. Each ran once, so no failure rate is measured. The user listened to these three clips (repeat 1) and heard the problem in each.

- **SSML tag read aloud** (medium, confirmed_by_ear): `<angry> मुझे ... <break time="200ms"/>` → transcript `लेस देन ब्रेक टाइम इक्वाल्स टू 00 एम एस बाय ग्रेटर देन` (the tag is spoken, not a pause). `warnings` null.
- **Markdown underscores read aloud** (medium, confirmed_by_ear): `<sad> मुझे ... _italic_` → transcript `... अंडरस्कोर इटैलिक अंडरस्कोर।`. `warnings` null.
- **Acronym + stray `<`** (medium, confirmed_by_ear): `<confused> मुझे ... API< [SIGH]` → transcript `... ए पी आई लेस दैन।` (same root cause as finding 1). `warnings` null. Possibly a correct reading: a lone `<` can mean "less than".
- **Acoustic check** (`[LAUGH]` and broken `[LAUGH` forms, 20 clips): all clips carry an extra sound event (2.5–3.4 s vs ≤1.6 s controls; 3–6 energy bursts vs ≤2). No "expected event absent" suspect was raised. The type of sound was not checked by ear.

## What we did not verify

- Only 14 clips were listened to by ear. Every other clip is transcript only: Saaras wrote a markup literal in the transcript, but no person heard the clip. The word "happy" was not confirmed by ear.
- `API<` may be a correct reading: a lone `<` can mean "less than".
- The 10 adversarial inputs and `**bold**` / currency / Hinglish cases ran once each: no shrink and no repeat rate. Items 2, 3 and 10 were heard by ear at repeat 1; the other 7 clips were not listened to. `**bold**` became "बोल्ड" with no asterisk heard, and `₹1,45,000` stayed as symbols in the transcript; neither is a proven leak.
- Expected speech from 105B and the 10 translations from Sarvam Translate were not reviewed by a person.
- The acoustic check is a simple duration/energy heuristic; it does not identify the sound type.
- The exact 500-character limit boundary and whether tags count in the limit were not tested.
- `docs/index.html` text checker was exercised in a local browser at desktop width; phone layout was checked for horizontal overflow only, not viewed.
