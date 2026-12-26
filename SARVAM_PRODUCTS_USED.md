# Sarvam products used

Anomaly tests one TTS model and uses two other Sarvam products as load-bearing tools. No fourth product is added. Sarvam Translate appears only as an auxiliary for the language test (noted at the end).

## 1. TTS model: the subject under test

- Sarvam's latest TTS model (`sarvam-latest-tts`, `POST /text-to-speech`; streaming used once in the probes).
- Every finding in `findings.json` is about this model. Test inputs, speakers, repeats and request IDs are in `README.md`, `docs/index.html` and `findings/*.md`.
- The tag typo run, the stray bracket run, the language run, the 105B adversarial sweep and the shrinker all call this one model.

## 2. Saaras (`saaras:v4`): the transcript-only verifier (round trip)

- Role: every TTS clip is transcribed with `POST /speech-to-text` (multipart, mode `transcribe`, 30 s limit). About 237 clip records were transcribed (some reused from the cache), across Hindi, 10 other languages, and the adversarial/shrink runs.
- Load-bearing use: Saaras, the API's own speech-to-text, writes the leaked markup as spoken words inside the sentence. Most of these results are transcript only: no person listened to those clips, and they are not confirmed by ear. Fourteen clips were confirmed by ear (see `findings.json`). Examples:
  - `<` → `लेस देन` ("less than") in 20 of 20 Hindi clips and 3 of 3 per language.
  - `>` → `ग्रेटर दैन` ("greater than") in 10 of 10 Hindi clips and 3 of 3 in English and Bengali.
  - `_italic_` → `अंडरस्कोर इटैलिक अंडरस्कोर` ("underscore italic underscore").
  - `<break time="200ms"/>` → `लेस देन ब्रेक टाइम इक्वाल्स टू 00 एम एस बाय ग्रेटर देन`.
- Detector: `roundtrip_leak` in `src/detectors.py` records the structured suspect record `{input, request_id, warnings, transcript, detector_name, detector_reason, status: suspect}`. `scripts/build_findings_json.py` labels a record `transcript_only` when the Saaras round-trip transcript shows a markup literal (not confirmed by ear), or `confirmed_by_ear` when a person listened to that clip.
- The acoustic check (`scripts/acoustic_check.py`) is a second, orthogonal detector for sound tags so that a clean transcript alone is not taken as success.

## 3. Sarvam 105B (`sarvam-105b`): adversarial input generator and warning summary writer

### Adversarial input generator

- Prompt: one chat call (`POST /v2/chat/completions`, `response_format: json_object`, temperature 0.7) gives 105B the documented tag grammar and asks for 2 malformed but plausible inputs in each of 5 categories: leaked Markdown, leaked SSML, Hinglish tag adjacency, currency next to a tag, acronym followed by a stray bracket.
- Real call: response id `20261226_cffbee21-9027-4691-b390-c2dad7423321`, prompt 1597 chars, 10 inputs returned. 10 TTS calls (513 input chars) and 10 Saaras calls followed.
- Result: 3 inputs leaked in the Saaras transcript (Markdown underscore, SSML `<break .../>`, `API<`); repeat 1 of each was listened to and confirmed by ear. `API<` may be a correct reading: a lone `<` can mean "less than". 7 showed no markup literal. All are reported in `findings/adversarial.md`; the input text and the transcript are recorded verbatim. The 10 inputs are marked unreviewed; a finding is called confirmed only for the clip that was heard.
- It was also used earlier to propose 5 hostile TTS inputs (`src/llm.py`, all saved as `unreviewed`, never sent to TTS).

### Warning summary writer

- Prompt: one chat call asking 105B to turn 4 warning strings seen verbatim in responses into plain-language sentences for a non-engineer (what it means / what it leaves out). No new API call: the cached response id is `20261226_c291aba1-e039-4e18-b23e-909ab1b2c462` (1014 prompt chars, 4 warnings).
- Output (reviewed before use): for "Some of the audio could not be quality-checked, so it may contain mistakes." 105B wrote: *"The listener may hear audio that contains mistakes."* and noted that the warning does not say which part of the audio failed or what kind of mistakes are present. This summary is used in `findings/typos.md` context (the warning is generic and does not name the leaked words).
- Review notes: 105B also returned that the tag-resolution warnings (`'hapy' tag was resolved to '<happy>'`, etc.) mean the listener "may hear the word 'happy'/'sad' spoken aloud". The probes do not show that, so those three summaries were **not** used. 105B also misnamed one JSON key (`does_does_not_say`); the tool accepts that key typo. The raw output stays local in `data/raw/llm_summary_20261226T054556Z.json` (ignored).

## Why three products, not more

The TTS model is what we measure. Saaras writes the leaked markup in its own transcription (transcript only, except 14 clips confirmed by ear). 105B supplies targeted malformed inputs and plain-language warning summaries. That is one subject and two load-bearing roles.

## Auxiliary: Sarvam Translate (`sarvam-translate:v1`)

Used only to translate the single test sentence from Hindi into 10 languages for the stray `<` language test (`POST /translate`, formal, source `hi-IN`). Translations are unreviewed and are not the subject of any finding. Details: `findings/languages.md`.
