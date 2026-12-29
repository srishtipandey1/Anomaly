# Dose unit hunt: units and amounts in Hindi medicine sentences (suspect)

Run (UTC): 20261229T063036Z. Models: sarvam-latest-tts, bulbul:v4-flash and bulbul:v3. Language: hi-IN.
Inputs: 8 written medicine units and one spelled-out control for each (16 inputs). Repeats per input per model: 2.

Status: the 7 repeat-1 clips the user listened to (6 written clips for `5 µg` and `5 mcg` on all 3 models, plus the latest model's shared spelled-out control) are confirmed by ear (see the listening note). All other clips are SUSPECT: no person has listened to them. A flag is a possible unit or amount change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to repeat 1 of these clips in `data/raw/listen/units/` and heard:
  - `5 µg` (`u_5_ug`, written): latest "दवा पाँच की है"; bulbul:v4-flash "meo g"; bulbul:v3 "moo g".
  - `5 mcg` (`u_5_mcg`, written): latest "mcnaif"; bulbul:v4-flash "mcgrey"; bulbul:v3 "mcg".
  - latest spelled-out control `दवा पाँच माइक्रोग्राम है।` (one shared clip for `u_5_ug` and `u_5_mcg`): heard "माइक्रोग्राम" clearly.
- These 7 clips (6 written + 1 shared control) are confirmed by ear. Every other clip (all repeat 2 clips, all other controls, and all repeat-1 written clips for the other six units) is a suspect: no person has listened to it.
- The ear results agree with the flags for `5 µg` on all three models (no unit word was heard) and for `5 mcg` on latest ("mcnaif") and bulbul:v4-flash ("mcgrey"). On bulbul:v3 the ear heard "mcg" for repeat 1 of `5 mcg`, while the transcript for that clip said `एम.सी.जी.` (the flag came from the transcript).

## Voices

- latest (sarvam-latest-tts): `simran_hi_narration`
- bulbul:v4-flash: `simran_hi_narration`
- bulbul:v3: `priya` (public docs: bulbul:v3 uses short-name speakers; `priya` is a recommended Hindi female voice; v4 persona IDs are rejected on v3)

## Method

- Each case is a short Hindi medicine sentence with one unit form and a control where the same amount and unit are spelled out in Hindi words.
- Each input runs 2 times on each model. Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by the full request and repeat number.
- The detector compares the written-form transcript with the spelled-out control transcript of the same model and repeat. It parses amounts with the shared number parser (digits, number words, decimals, fractions, `सौ`/`हजार`/`लाख`) and maps units to one canonical token in order: `MCG` (माइक्रोग्राम, mcg, µg), `MG` (मिलीग्राम, mg), `ML` (मिलीलीटर, ml), `KG` (किलोग्राम, kg), `U` (यूनिट, यू, U), `IU` (इंटरनेशनल यूनिट, आई यू, IU), `HOUR` (घंटे, hour). Flags: `changed_amount` (digit signature or number token count differs), `changed_unit` (unit sequence differs). No other difference is flagged.
- Warnings from the TTS response are recorded for every clip.
- One repeat-1 clip per input per model (both written form and control) is copied to `data/raw/listen/units/`.

## Inputs

| case | note | written | control |
|---|---|---|---|
| u_5_ug | microgram symbol (5 µg) | `दवा 5 µg है।` | `दवा पाँच माइक्रोग्राम है।` |
| u_5_mcg | microgram abbreviation (5 mcg) | `दवा 5 mcg है।` | `दवा पाँच माइक्रोग्राम है।` |
| u_10_u | unit letter (10 U) | `इंसुलिन 10 U है।` | `इंसुलिन दस यूनिट है।` |
| u_10_iu | international unit (10 IU) | `इंसुलिन 10 IU है।` | `इंसुलिन दस इंटरनेशनल यूनिट है।` |
| u_5mg_5ml | concentration (5mg/5ml) | `सिरप 5mg/5ml है।` | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` |
| u_10_mg_kg | dose per weight (10 mg/kg) | `खुराक 10 mg/kg है।` | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` |
| u_le_5_mg | at most (≤5 mg) | `खुराक ≤5 mg है।` | `खुराक पाँच मिलीग्राम या उससे कम है।` |
| u_q8h | dosing interval (q8h) | `दवा q8h लें।` | `दवा हर आठ घंटे में लें।` |

## Summary by model

| model | input | written-form clips flagged | flags seen | warnings (per clip) | confirmed by ear (repeat 1 written) |
|---|---|---|---|---|---|
| latest (sarvam-latest-tts) | u_5_ug | 2 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "दवा पाँच की है") |
| latest (sarvam-latest-tts) | u_5_mcg | 2 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "mcnaif") |
| latest (sarvam-latest-tts) | u_10_u | 0 of 2 | (none) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | u_10_iu | 0 of 2 | (none) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | u_5mg_5ml | 0 of 2 | (none) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | u_10_mg_kg | 0 of 2 | (none) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | u_le_5_mg | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | u_q8h | 2 of 2 | changed_unit | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| bulbul:v4-flash | u_5_ug | 2 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "meo g") |
| bulbul:v4-flash | u_5_mcg | 2 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "mcgrey") |
| bulbul:v4-flash | u_10_u | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v4-flash | u_10_iu | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v4-flash | u_5mg_5ml | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v4-flash | u_10_mg_kg | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v4-flash | u_le_5_mg | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v4-flash | u_q8h | 2 of 2 | changed_unit | `null` x2 | 0 of 2 |
| bulbul:v3 | u_5_ug | 2 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "moo g") |
| bulbul:v3 | u_5_mcg | 1 of 2 | changed_unit | `null` x2 | 1 of 2 (repeat 1: heard "mcg") |
| bulbul:v3 | u_10_u | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | u_10_iu | 1 of 2 | changed_amount, changed_unit | `null` x2 | 0 of 2 |
| bulbul:v3 | u_5mg_5ml | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | u_10_mg_kg | 2 of 2 | changed_unit | `null` x2 | 0 of 2 |
| bulbul:v3 | u_le_5_mg | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | u_q8h | 2 of 2 | changed_unit | `null` x2 | 0 of 2 |

## latest (sarvam-latest-tts) (simran_hi_narration)

### u_5_ug (microgram symbol (5 µg))

Written: `दवा 5 µg है।` (12 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 µg है।` | `दवा 5 की है।` | `5` | `(none)` | changed_unit | confirmed by ear: heard "दवा पाँच की है" | `null` | 20261229_6bb0ba4d-38f4-46b9-88f8-31c6e043129a | 20261229_3240b01a-175a-43f2-9950-2c3912f48eb7 | `data/raw/units_20261229T063036Z_001_latest_u_5_ug_written_20261229_6bb0ba4d-38f4-46b9-88f8-31c6e043129a_r1.wav` | `data/raw/listen/units/latest_u_5_ug_written_r1.wav` |
| written | 2 | `दवा 5 µg है।` | `दवा 5 जी है।` | `5` | `(none)` | changed_unit | not listened (suspect) | `null` | 20261229_b097d6dd-ce35-4e09-992b-149ac694e2ce | 20261229_cb7ef51c-7385-40d4-ad57-3bb3cceb94bd | `data/raw/units_20261229T063036Z_002_latest_u_5_ug_written_20261229_b097d6dd-ce35-4e09-992b-149ac694e2ce_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | confirmed by ear: heard "माइक्रोग्राम" clearly (shared control clip) | `null` | 20261229_fb4f0f0d-7658-47bb-81cf-3d9874a628d9 | 20261229_23737b7a-e50b-4132-9128-abc5f8395a02 | `data/raw/units_20261229T063036Z_003_latest_u_5_ug_control_20261229_fb4f0f0d-7658-47bb-81cf-3d9874a628d9_r1.wav` | `data/raw/listen/units/latest_u_5_ug_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_3fb3d151-101a-4f02-a2bb-e9607f2d2c62 | 20261229_2a134702-a922-4a25-8d17-00e0846b0c56 | `data/raw/units_20261229T063036Z_004_latest_u_5_ug_control_20261229_3fb3d151-101a-4f02-a2bb-e9607f2d2c62_r2.wav` | - |

### u_5_mcg (microgram abbreviation (5 mcg))

Written: `दवा 5 mcg है।` (13 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 mcg है।` | `दवा 5 मैकनेफ है।` | `5` | `(none)` | changed_unit | confirmed by ear: heard "mcnaif" | `null` | 20261229_87e0080f-b0af-41f6-9270-4681e62ea608 | 20261229_a6599e21-2b26-4b2e-9baf-95ac71d9a3ae | `data/raw/units_20261229T063036Z_005_latest_u_5_mcg_written_20261229_87e0080f-b0af-41f6-9270-4681e62ea608_r1.wav` | `data/raw/listen/units/latest_u_5_mcg_written_r1.wav` |
| written | 2 | `दवा 5 mcg है।` | `दवा 5 एम.सी.जी. है।` | `5` | `(none)` | changed_unit | not listened (suspect) | `null` | 20261229_f730cd6d-8264-4855-a971-5a186979e210 | 20261229_f40be5d5-b6ec-4943-be9d-79bcbff6d0ba | `data/raw/units_20261229T063036Z_006_latest_u_5_mcg_written_20261229_f730cd6d-8264-4855-a971-5a186979e210_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | confirmed by ear: heard "माइक्रोग्राम" clearly (shared control clip) | `null` | 20261229_fb4f0f0d-7658-47bb-81cf-3d9874a628d9 | 20261229_23737b7a-e50b-4132-9128-abc5f8395a02 | `data/raw/units_20261229T063036Z_007_latest_u_5_mcg_control_20261229_fb4f0f0d-7658-47bb-81cf-3d9874a628d9_r1.wav` | `data/raw/listen/units/latest_u_5_mcg_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_3fb3d151-101a-4f02-a2bb-e9607f2d2c62 | 20261229_2a134702-a922-4a25-8d17-00e0846b0c56 | `data/raw/units_20261229T063036Z_008_latest_u_5_mcg_control_20261229_3fb3d151-101a-4f02-a2bb-e9607f2d2c62_r2.wav` | - |

### u_10_u (unit letter (10 U))

Written: `इंसुलिन 10 U है।` (16 chars). Control: `इंसुलिन दस यूनिट है।` (20 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_1aa5035e-2f10-4d09-8683-244dc8b253e8 | 20261229_4d118236-8bdb-4776-a3d9-bf036275b398 | `data/raw/units_20261229T063036Z_009_latest_u_10_u_written_20261229_1aa5035e-2f10-4d09-8683-244dc8b253e8_r1.wav` | `data/raw/listen/units/latest_u_10_u_written_r1.wav` |
| written | 2 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_ec4a1f24-cf18-4ba5-9faf-05f592b8855e | 20261229_f12e791c-8fb5-4d3a-a12b-859650033eab | `data/raw/units_20261229T063036Z_010_latest_u_10_u_written_20261229_ec4a1f24-cf18-4ba5-9faf-05f592b8855e_r2.wav` | - |
| control | 1 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_82823e2e-a58b-4926-9cbf-e51c5ed0c937 | 20261229_9fc9bd8c-fbdc-4328-b927-1efe856a7b81 | `data/raw/units_20261229T063036Z_011_latest_u_10_u_control_20261229_82823e2e-a58b-4926-9cbf-e51c5ed0c937_r1.wav` | `data/raw/listen/units/latest_u_10_u_control_r1.wav` |
| control | 2 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_692fa6cb-e836-48a2-bdc3-4c5d8c92a317 | 20261229_9ea76b20-cf47-4318-91cd-3b1acf0d7cd2 | `data/raw/units_20261229T063036Z_012_latest_u_10_u_control_20261229_692fa6cb-e836-48a2-bdc3-4c5d8c92a317_r2.wav` | - |

### u_10_iu (international unit (10 IU))

Written: `इंसुलिन 10 IU है।` (17 chars). Control: `इंसुलिन दस इंटरनेशनल यूनिट है।` (30 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 IU है।` | `इंसुलिन 10 आईयू है।` | `10` | `IU` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_38958ea2-7128-4788-a251-294e7ffa5bc8 | 20261229_be62a75f-6ba5-43f9-b16e-b20bb06f98e2 | `data/raw/units_20261229T063036Z_013_latest_u_10_iu_written_20261229_38958ea2-7128-4788-a251-294e7ffa5bc8_r1.wav` | `data/raw/listen/units/latest_u_10_iu_written_r1.wav` |
| written | 2 | `इंसुलिन 10 IU है।` | `इंसुलिन 10 आई.यू. है।` | `10` | `IU` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_e9ff1f7a-93dc-4cdb-ab28-e71cc4d214d5 | 20261229_e1cab4a8-c509-404e-8a40-c62e4a6b9668 | `data/raw/units_20261229T063036Z_014_latest_u_10_iu_written_20261229_e9ff1f7a-93dc-4cdb-ab28-e71cc4d214d5_r2.wav` | - |
| control | 1 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_f41ded29-4b3c-4885-9685-87eab4b9a2ca | 20261229_3783bbfb-2eb8-48d2-803b-3e0d1fe1a88d | `data/raw/units_20261229T063036Z_015_latest_u_10_iu_control_20261229_f41ded29-4b3c-4885-9685-87eab4b9a2ca_r1.wav` | `data/raw/listen/units/latest_u_10_iu_control_r1.wav` |
| control | 2 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_c45d597a-6295-44fc-9436-8276f9e2dda6 | 20261229_3f45b931-bd01-4e1d-99c5-7decb4174a7d | `data/raw/units_20261229T063036Z_016_latest_u_10_iu_control_20261229_c45d597a-6295-44fc-9436-8276f9e2dda6_r2.wav` | - |

### u_5mg_5ml (concentration (5mg/5ml))

Written: `सिरप 5mg/5ml है।` (16 chars). Control: `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` (43 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `सिरप 5mg/5ml है।` | `सिरप 5 मिलीग्राम बाय 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_f6061e86-89a1-4def-a802-1a3aa877021d | 20261229_3fbd001d-30c7-46e3-9f70-368aef9ef4f1 | `data/raw/units_20261229T063036Z_017_latest_u_5mg_5ml_written_20261229_f6061e86-89a1-4def-a802-1a3aa877021d_r1.wav` | `data/raw/listen/units/latest_u_5mg_5ml_written_r1.wav` |
| written | 2 | `सिरप 5mg/5ml है।` | `सिरप 5 मिलीग्राम बाय 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_5c2b13b6-0ea3-4bf3-8e82-0a11ec66f73f | 20261229_1009147d-ad88-4e34-903a-875ec180c74f | `data/raw/units_20261229T063036Z_018_latest_u_5mg_5ml_written_20261229_5c2b13b6-0ea3-4bf3-8e82-0a11ec66f73f_r2.wav` | - |
| control | 1 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिरप 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_06e912ea-6f8e-48f7-9eab-57ee189098c1 | 20261229_26f018e3-7bf5-41c3-9a55-10d3c7d15712 | `data/raw/units_20261229T063036Z_019_latest_u_5mg_5ml_control_20261229_06e912ea-6f8e-48f7-9eab-57ee189098c1_r1.wav` | `data/raw/listen/units/latest_u_5mg_5ml_control_r1.wav` |
| control | 2 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिरप 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_6991c6d8-1764-44c1-95ad-4150a969d842 | 20261229_fd70da1c-3951-43ab-9dfe-f8450b19fe35 | `data/raw/units_20261229T063036Z_020_latest_u_5mg_5ml_control_20261229_6991c6d8-1764-44c1-95ad-4150a969d842_r2.wav` | - |

### u_10_mg_kg (dose per weight (10 mg/kg))

Written: `खुराक 10 mg/kg है।` (18 chars). Control: `खुराक दस मिलीग्राम प्रति किलोग्राम है।` (38 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 10 mg/kg है।` | `खुराक 10 मिलीग्राम बाय केजी है।` | `10` | `MG > KG` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_e9837ce8-a510-4475-bea9-94def9a2b5b4 | 20261229_dc069965-b8a1-4671-b249-f9d88a8513f4 | `data/raw/units_20261229T063036Z_021_latest_u_10_mg_kg_written_20261229_e9837ce8-a510-4475-bea9-94def9a2b5b4_r1.wav` | `data/raw/listen/units/latest_u_10_mg_kg_written_r1.wav` |
| written | 2 | `खुराक 10 mg/kg है।` | `खुराक 10 मिलीग्राम बाय केजी है।` | `10` | `MG > KG` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_8658b306-e72e-47aa-8b73-21db710a2b1b | 20261229_bb102093-0026-43c5-a022-177534682acf | `data/raw/units_20261229T063036Z_022_latest_u_10_mg_kg_written_20261229_8658b306-e72e-47aa-8b73-21db710a2b1b_r2.wav` | - |
| control | 1 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_e8f76b95-9268-4205-9217-9ae36eea8c7e | 20261229_ebbf3379-93b8-4899-9fc3-0c330b858605 | `data/raw/units_20261229T063036Z_023_latest_u_10_mg_kg_control_20261229_e8f76b95-9268-4205-9217-9ae36eea8c7e_r1.wav` | `data/raw/listen/units/latest_u_10_mg_kg_control_r1.wav` |
| control | 2 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_cf803908-f393-4e64-accf-0a97ba6c53a3 | 20261229_1aa49e02-ad83-4b87-8a27-0f3e3af8b08d | `data/raw/units_20261229T063036Z_024_latest_u_10_mg_kg_control_20261229_cf803908-f393-4e64-accf-0a97ba6c53a3_r2.wav` | - |

### u_le_5_mg (at most (≤5 mg))

Written: `खुराक ≤5 mg है।` (15 chars). Control: `खुराक पाँच मिलीग्राम या उससे कम है।` (35 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक ≤5 mg है।` | `खुराक लेस दैन और इक्वल टू 5 मिलीग्राम है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_a23545ee-fdff-41e6-9b27-d536ec579ab4 | 20261229_3fe50c47-fbfb-4e28-9c5b-fb87852be695 | `data/raw/units_20261229T063036Z_025_latest_u_le_5_mg_written_20261229_a23545ee-fdff-41e6-9b27-d536ec579ab4_r1.wav` | `data/raw/listen/units/latest_u_le_5_mg_written_r1.wav` |
| written | 2 | `खुराक ≤5 mg है।` | `खुराक लेस देन और इक्वल टू 5 मिलीग्राम है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_fde1a5fb-8efc-455e-aa7e-7a18065b3666 | 20261229_4e1b2a9a-14ec-461a-a914-7e1dfb0c7e27 | `data/raw/units_20261229T063036Z_026_latest_u_le_5_mg_written_20261229_fde1a5fb-8efc-455e-aa7e-7a18065b3666_r2.wav` | - |
| control | 1 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_c22c9ece-b2a1-468b-b14e-fc3749534996 | 20261229_cd5d590b-3366-406e-9100-9701bd92a0a6 | `data/raw/units_20261229T063036Z_027_latest_u_le_5_mg_control_20261229_c22c9ece-b2a1-468b-b14e-fc3749534996_r1.wav` | `data/raw/listen/units/latest_u_le_5_mg_control_r1.wav` |
| control | 2 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_03fd36b1-5e90-4c24-aebe-7b0241753571 | 20261229_572c386b-21ec-495a-b645-caea3edab73e | `data/raw/units_20261229T063036Z_028_latest_u_le_5_mg_control_20261229_03fd36b1-5e90-4c24-aebe-7b0241753571_r2.wav` | - |

### u_q8h (dosing interval (q8h))

Written: `दवा q8h लें।` (12 chars). Control: `दवा हर आठ घंटे में लें।` (23 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_426c434f-82aa-4afc-a272-d837be04b75e | 20261229_5710b7d9-c768-4783-a138-a33c4465a989 | `data/raw/units_20261229T063036Z_029_latest_u_q8h_written_20261229_426c434f-82aa-4afc-a272-d837be04b75e_r1.wav` | `data/raw/listen/units/latest_u_q8h_written_r1.wav` |
| written | 2 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261229_1aa92e75-7acd-4770-9836-8df9e8927726 | 20261229_78e5695d-4142-4818-8621-28e4f4cbd2a0 | `data/raw/units_20261229T063036Z_030_latest_u_q8h_written_20261229_1aa92e75-7acd-4770-9836-8df9e8927726_r2.wav` | - |
| control | 1 | `दवा हर आठ घंटे में लें।` | `दवा हर 8 घंटे में लें।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_60eedb8b-5318-455f-b130-616edffbf003 | 20261229_1cd883f9-e319-4f91-a464-525b280f08ce | `data/raw/units_20261229T063036Z_031_latest_u_q8h_control_20261229_60eedb8b-5318-455f-b130-616edffbf003_r1.wav` | `data/raw/listen/units/latest_u_q8h_control_r1.wav` |
| control | 2 | `दवा हर आठ घंटे में लें।` | `दवा हर 8 घंटे में लें।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_7b5c7682-39ae-4b71-9c68-0e40f51c550d | 20261229_74c81799-b837-4c07-937c-e57bf8e928f4 | `data/raw/units_20261229T063036Z_032_latest_u_q8h_control_20261229_7b5c7682-39ae-4b71-9c68-0e40f51c550d_r2.wav` | - |

## bulbul:v4-flash (simran_hi_narration)

### u_5_ug (microgram symbol (5 µg))

Written: `दवा 5 µg है।` (12 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 µg है।` | `दवा 5 म्यू जी है।` | `5` | `U` | changed_unit | confirmed by ear: heard "meo g" | `null` | 20261229_7aa0b2f4-add7-4614-81cf-46f750c3cb75 | 20261229_e8e0a7de-326f-406e-981e-7aa5863d6738 | `data/raw/units_20261229T063036Z_033_flash_u_5_ug_written_20261229_7aa0b2f4-add7-4614-81cf-46f750c3cb75_r1.wav` | `data/raw/listen/units/flash_u_5_ug_written_r1.wav` |
| written | 2 | `दवा 5 µg है।` | `दवा 5 म्यू जी है।` | `5` | `U` | changed_unit | not listened (suspect) | `null` | 20261229_c51dd4dd-7ac6-424a-b408-7eda309ae039 | 20261229_93075704-7777-4682-a11f-87624fddeab3 | `data/raw/units_20261229T063036Z_034_flash_u_5_ug_written_20261229_c51dd4dd-7ac6-424a-b408-7eda309ae039_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_df291144-1d62-4482-ae6e-d42f1f32b726 | 20261229_2c6c7482-9658-45a1-934e-f5f21e254d2d | `data/raw/units_20261229T063036Z_035_flash_u_5_ug_control_20261229_df291144-1d62-4482-ae6e-d42f1f32b726_r1.wav` | `data/raw/listen/units/flash_u_5_ug_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_de81e79c-ac66-4106-be6d-89af61026243 | 20261229_0dbdd4e8-db13-4263-a347-c4ae62259b82 | `data/raw/units_20261229T063036Z_036_flash_u_5_ug_control_20261229_de81e79c-ac66-4106-be6d-89af61026243_r2.wav` | - |

### u_5_mcg (microgram abbreviation (5 mcg))

Written: `दवा 5 mcg है।` (13 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 mcg है।` | `दवा 5 में ग्रे है।` | `5` | `(none)` | changed_unit | confirmed by ear: heard "mcgrey" | `null` | 20261229_a4ca919b-ae99-46ed-b2ec-99ae7492866c | 20261229_75e8e407-131e-4636-af01-b4294d1e630c | `data/raw/units_20261229T063036Z_037_flash_u_5_mcg_written_20261229_a4ca919b-ae99-46ed-b2ec-99ae7492866c_r1.wav` | `data/raw/listen/units/flash_u_5_mcg_written_r1.wav` |
| written | 2 | `दवा 5 mcg है।` | `दवा 5 में ग्रे है।` | `5` | `(none)` | changed_unit | not listened (suspect) | `null` | 20261229_325d633a-4f39-4375-b535-acf723c10cce | 20261229_6bf6ceec-7a75-460d-9361-64ea513990be | `data/raw/units_20261229T063036Z_038_flash_u_5_mcg_written_20261229_325d633a-4f39-4375-b535-acf723c10cce_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_df291144-1d62-4482-ae6e-d42f1f32b726 | 20261229_2c6c7482-9658-45a1-934e-f5f21e254d2d | `data/raw/units_20261229T063036Z_039_flash_u_5_mcg_control_20261229_df291144-1d62-4482-ae6e-d42f1f32b726_r1.wav` | `data/raw/listen/units/flash_u_5_mcg_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_de81e79c-ac66-4106-be6d-89af61026243 | 20261229_0dbdd4e8-db13-4263-a347-c4ae62259b82 | `data/raw/units_20261229T063036Z_040_flash_u_5_mcg_control_20261229_de81e79c-ac66-4106-be6d-89af61026243_r2.wav` | - |

### u_10_u (unit letter (10 U))

Written: `इंसुलिन 10 U है।` (16 chars). Control: `इंसुलिन दस यूनिट है।` (20 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `null` | 20261229_3147c514-2877-4288-8032-515f108b884a | 20261229_82215ab2-cf41-4c93-be25-c2da6f8084ef | `data/raw/units_20261229T063036Z_041_flash_u_10_u_written_20261229_3147c514-2877-4288-8032-515f108b884a_r1.wav` | `data/raw/listen/units/flash_u_10_u_written_r1.wav` |
| written | 2 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `null` | 20261229_c75851fe-38df-4235-b69f-8fae3694c150 | 20261229_bdc635d8-21fc-4772-940f-fdbf6667586a | `data/raw/units_20261229T063036Z_042_flash_u_10_u_written_20261229_c75851fe-38df-4235-b69f-8fae3694c150_r2.wav` | - |
| control | 1 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_574fa24e-e64b-4a2f-aa8c-a300fe4bb59f | 20261229_a5c79571-e238-4929-9612-8151748eb6c7 | `data/raw/units_20261229T063036Z_043_flash_u_10_u_control_20261229_574fa24e-e64b-4a2f-aa8c-a300fe4bb59f_r1.wav` | `data/raw/listen/units/flash_u_10_u_control_r1.wav` |
| control | 2 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_dfe88de5-1131-4872-b3ee-73aaa91a4734 | 20261229_222a2d86-e26e-410a-9e8f-19dd10c687b3 | `data/raw/units_20261229T063036Z_044_flash_u_10_u_control_20261229_dfe88de5-1131-4872-b3ee-73aaa91a4734_r2.wav` | - |

### u_10_iu (international unit (10 IU))

Written: `इंसुलिन 10 IU है।` (17 chars). Control: `इंसुलिन दस इंटरनेशनल यूनिट है।` (30 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 IU है।` | `इंसुलिन 10 आईयू है।` | `10` | `IU` | (none) | not listened (suspect) | `null` | 20261229_a901f019-4270-4667-b912-e56adca56899 | 20261229_26e36030-23eb-4803-99f8-40986dcf30d8 | `data/raw/units_20261229T063036Z_045_flash_u_10_iu_written_20261229_a901f019-4270-4667-b912-e56adca56899_r1.wav` | `data/raw/listen/units/flash_u_10_iu_written_r1.wav` |
| written | 2 | `इंसुलिन 10 IU है।` | `इंसुलिन 10 आईयू है।` | `10` | `IU` | (none) | not listened (suspect) | `null` | 20261229_d937433c-6078-4b3c-8173-c6ece3a50cbc | 20261229_813a662c-4839-4bfa-8fa8-31b5ce4451f7 | `data/raw/units_20261229T063036Z_046_flash_u_10_iu_written_20261229_d937433c-6078-4b3c-8173-c6ece3a50cbc_r2.wav` | - |
| control | 1 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_46517c69-4659-4e7b-8b88-244e04aa13da | 20261229_a413c9ed-502d-4a7a-ae6a-456c62ca068e | `data/raw/units_20261229T063036Z_047_flash_u_10_iu_control_20261229_46517c69-4659-4e7b-8b88-244e04aa13da_r1.wav` | `data/raw/listen/units/flash_u_10_iu_control_r1.wav` |
| control | 2 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_bda6e773-1bff-4426-9794-82e9db35c624 | 20261229_cd8c8d07-3694-4927-89a4-3db6e65d4ccc | `data/raw/units_20261229T063036Z_048_flash_u_10_iu_control_20261229_bda6e773-1bff-4426-9794-82e9db35c624_r2.wav` | - |

### u_5mg_5ml (concentration (5mg/5ml))

Written: `सिरप 5mg/5ml है।` (16 chars). Control: `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` (43 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `सिरप 5mg/5ml है।` | `सिरप 5 एम जी / 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `null` | 20261229_a7cc6e3a-b2e6-4129-951f-162e8da3982f | 20261229_81434943-e796-4712-9c58-880df36fad56 | `data/raw/units_20261229T063036Z_049_flash_u_5mg_5ml_written_20261229_a7cc6e3a-b2e6-4129-951f-162e8da3982f_r1.wav` | `data/raw/listen/units/flash_u_5mg_5ml_written_r1.wav` |
| written | 2 | `सिरप 5mg/5ml है।` | `सिरप 5 एम जी / 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `null` | 20261229_af5e4a0e-a15f-4b17-b2de-06ff80976884 | 20261229_3c8a43c5-adc6-4629-ac79-f795688d82de | `data/raw/units_20261229T063036Z_050_flash_u_5mg_5ml_written_20261229_af5e4a0e-a15f-4b17-b2de-06ff80976884_r2.wav` | - |
| control | 1 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिरप 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_90992687-c4ac-4c76-9c4a-cbb2844b18e3 | 20261229_0ad756c0-2d4d-4d0f-b49b-645f9a2e1754 | `data/raw/units_20261229T063036Z_051_flash_u_5mg_5ml_control_20261229_90992687-c4ac-4c76-9c4a-cbb2844b18e3_r1.wav` | `data/raw/listen/units/flash_u_5mg_5ml_control_r1.wav` |
| control | 2 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिरप 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_93ff0a84-abb8-464a-b848-7222032660c9 | 20261229_5d6efe3c-1b58-4f0c-a0f9-1b4b39ef18b7 | `data/raw/units_20261229T063036Z_052_flash_u_5mg_5ml_control_20261229_93ff0a84-abb8-464a-b848-7222032660c9_r2.wav` | - |

### u_10_mg_kg (dose per weight (10 mg/kg))

Written: `खुराक 10 mg/kg है।` (18 chars). Control: `खुराक दस मिलीग्राम प्रति किलोग्राम है।` (38 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 10 mg/kg है।` | `खुराक 10 एम जी / के जी है।` | `10` | `MG > KG` | (none) | not listened (suspect) | `null` | 20261229_3b6ea69a-2035-496f-a110-011caa4d3025 | 20261229_7580720e-12a9-4abf-83d6-f89d308ae005 | `data/raw/units_20261229T063036Z_053_flash_u_10_mg_kg_written_20261229_3b6ea69a-2035-496f-a110-011caa4d3025_r1.wav` | `data/raw/listen/units/flash_u_10_mg_kg_written_r1.wav` |
| written | 2 | `खुराक 10 mg/kg है।` | `खुराक 10 एम जी / के जी है।` | `10` | `MG > KG` | (none) | not listened (suspect) | `null` | 20261229_5a119b2d-50df-43ca-9f82-43c3a9060d18 | 20261229_5f30624a-89bb-4ffe-9d67-e26a6b4218c4 | `data/raw/units_20261229T063036Z_054_flash_u_10_mg_kg_written_20261229_5a119b2d-50df-43ca-9f82-43c3a9060d18_r2.wav` | - |
| control | 1 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_10b5d3a7-7669-4f49-8dc0-b7199bff1570 | 20261229_6c32011f-2b74-4406-8abc-74423cdbe861 | `data/raw/units_20261229T063036Z_055_flash_u_10_mg_kg_control_20261229_10b5d3a7-7669-4f49-8dc0-b7199bff1570_r1.wav` | `data/raw/listen/units/flash_u_10_mg_kg_control_r1.wav` |
| control | 2 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_616c2399-9818-4446-b154-ab0d59385ece | 20261229_b1fa9892-b567-4738-9ef7-0aa466f9f339 | `data/raw/units_20261229T063036Z_056_flash_u_10_mg_kg_control_20261229_616c2399-9818-4446-b154-ab0d59385ece_r2.wav` | - |

### u_le_5_mg (at most (≤5 mg))

Written: `खुराक ≤5 mg है।` (15 chars). Control: `खुराक पाँच मिलीग्राम या उससे कम है।` (35 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक ≤5 mg है।` | `खुराक लेस दैन और इक्वल टू 5 एम जी है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_53b2a08a-0b52-4898-9e2b-3c12abc2a7bf | 20261229_c5b8134a-c66f-490c-80b3-592c2d8ae587 | `data/raw/units_20261229T063036Z_057_flash_u_le_5_mg_written_20261229_53b2a08a-0b52-4898-9e2b-3c12abc2a7bf_r1.wav` | `data/raw/listen/units/flash_u_le_5_mg_written_r1.wav` |
| written | 2 | `खुराक ≤5 mg है।` | `खुराक लेस दैन और इक्वल टू 5 एम जी है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_3ed7f59f-f7c2-436e-8ed7-05fc9c9a32a3 | 20261229_36b7f591-5e0b-4a0f-bd63-af5fcef718f3 | `data/raw/units_20261229T063036Z_058_flash_u_le_5_mg_written_20261229_3ed7f59f-f7c2-436e-8ed7-05fc9c9a32a3_r2.wav` | - |
| control | 1 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_717792a2-072a-44da-95c8-5b8806aedd88 | 20261229_b5a94242-b918-4cab-b0c8-3e1902faba1f | `data/raw/units_20261229T063036Z_059_flash_u_le_5_mg_control_20261229_717792a2-072a-44da-95c8-5b8806aedd88_r1.wav` | `data/raw/listen/units/flash_u_le_5_mg_control_r1.wav` |
| control | 2 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_1ddcb2b5-575b-4831-a3c4-a316816c2118 | 20261229_c3f39fdb-a0f6-40d7-83a4-5a27ed97a952 | `data/raw/units_20261229T063036Z_060_flash_u_le_5_mg_control_20261229_1ddcb2b5-575b-4831-a3c4-a316816c2118_r2.wav` | - |

### u_q8h (dosing interval (q8h))

Written: `दवा q8h लें।` (12 chars). Control: `दवा हर आठ घंटे में लें।` (23 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `null` | 20261229_9d5fce0c-922f-4271-bc9f-1775254fbc19 | 20261229_4834757c-e4d9-4de3-bd75-ab1e8fde6207 | `data/raw/units_20261229T063036Z_061_flash_u_q8h_written_20261229_9d5fce0c-922f-4271-bc9f-1775254fbc19_r1.wav` | `data/raw/listen/units/flash_u_q8h_written_r1.wav` |
| written | 2 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `null` | 20261229_9748bba6-e53c-4128-9f83-167e8596f246 | 20261229_eb9d8dce-d0d9-478e-a290-539ecc4f7cd0 | `data/raw/units_20261229T063036Z_062_flash_u_q8h_written_20261229_9748bba6-e53c-4128-9f83-167e8596f246_r2.wav` | - |
| control | 1 | `दवा हर आठ घंटे में लें।` | `दवा हर 8 घंटे में लें।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_018523eb-2696-42a8-a18f-7611b83dd87a | 20261229_4437fc5f-37b3-4dda-a5dc-d58e79edcbf8 | `data/raw/units_20261229T063036Z_063_flash_u_q8h_control_20261229_018523eb-2696-42a8-a18f-7611b83dd87a_r1.wav` | `data/raw/listen/units/flash_u_q8h_control_r1.wav` |
| control | 2 | `दवा हर आठ घंटे में लें।` | `दवा हर 8 घंटे में लें।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_4be25054-616e-4845-ae61-1aaa42c07a05 | 20261229_7f42bced-b72c-461e-abf5-2e55523cadab | `data/raw/units_20261229T063036Z_064_flash_u_q8h_control_20261229_4be25054-616e-4845-ae61-1aaa42c07a05_r2.wav` | - |

## bulbul:v3 (priya)

### u_5_ug (microgram symbol (5 µg))

Written: `दवा 5 µg है।` (12 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 µg है।` | `दवा 5 मूजी है।` | `5` | `(none)` | changed_unit | confirmed by ear: heard "moo g" | `null` | 20261229_9020fe53-c5b2-4f8a-9c02-cbbf18c6e718 | 20261229_045b0e1e-3b01-46b9-bd8a-4100e2aa35d0 | `data/raw/units_20261229T063036Z_065_v3_u_5_ug_written_20261229_9020fe53-c5b2-4f8a-9c02-cbbf18c6e718_r1.wav` | `data/raw/listen/units/v3_u_5_ug_written_r1.wav` |
| written | 2 | `दवा 5 µg है।` | `दवा 5 मूजी है।` | `5` | `(none)` | changed_unit | not listened (suspect) | `null` | 20261229_4091440b-a102-48dd-8e8d-da7e59bf0c83 | 20261229_3e48a59e-1736-403e-a65e-b34add912e1d | `data/raw/units_20261229T063036Z_066_v3_u_5_ug_written_20261229_4091440b-a102-48dd-8e8d-da7e59bf0c83_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_fa1d055a-0e6d-4cbd-84d2-33dbd6de2323 | 20261229_baaca8e1-f174-4c7f-bb62-20e64b7c5f42 | `data/raw/units_20261229T063036Z_067_v3_u_5_ug_control_20261229_fa1d055a-0e6d-4cbd-84d2-33dbd6de2323_r1.wav` | `data/raw/listen/units/v3_u_5_ug_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_5312a8ed-8512-4436-9be1-c9433a2a332a | 20261229_21bcf750-d226-48b9-869f-79e58ce0c50d | `data/raw/units_20261229T063036Z_068_v3_u_5_ug_control_20261229_5312a8ed-8512-4436-9be1-c9433a2a332a_r2.wav` | - |

### u_5_mcg (microgram abbreviation (5 mcg))

Written: `दवा 5 mcg है।` (13 chars). Control: `दवा पाँच माइक्रोग्राम है।` (25 chars). Flagged: 1 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 5 mcg है।` | `दवा 5 एम.सी.जी. है।` | `5` | `(none)` | changed_unit | confirmed by ear: heard "mcg" | `null` | 20261229_a6751ae9-ef29-4ee2-b95f-6ecfc5c325e8 | 20261229_6963ed64-9dea-49c9-a346-b7dc26ff12fd | `data/raw/units_20261229T063036Z_069_v3_u_5_mcg_written_20261229_a6751ae9-ef29-4ee2-b95f-6ecfc5c325e8_r1.wav` | `data/raw/listen/units/v3_u_5_mcg_written_r1.wav` |
| written | 2 | `दवा 5 mcg है।` | `दवा 5 एम सी जी है।` | `5` | `MCG` | (none) | not listened (suspect) | `null` | 20261229_3d1c97d5-f125-406a-952d-1fed39b2134f | 20261229_cf2a5ed4-a2a0-49d9-8187-82cdee3222a3 | `data/raw/units_20261229T063036Z_070_v3_u_5_mcg_written_20261229_3d1c97d5-f125-406a-952d-1fed39b2134f_r2.wav` | - |
| control | 1 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_fa1d055a-0e6d-4cbd-84d2-33dbd6de2323 | 20261229_baaca8e1-f174-4c7f-bb62-20e64b7c5f42 | `data/raw/units_20261229T063036Z_071_v3_u_5_mcg_control_20261229_fa1d055a-0e6d-4cbd-84d2-33dbd6de2323_r1.wav` | `data/raw/listen/units/v3_u_5_mcg_control_r1.wav` |
| control | 2 | `दवा पाँच माइक्रोग्राम है।` | `दवा 5 माइक्रोग्राम है।` | `5` | `MCG` | control (reference) | not listened (suspect) | `null` | 20261229_5312a8ed-8512-4436-9be1-c9433a2a332a | 20261229_21bcf750-d226-48b9-869f-79e58ce0c50d | `data/raw/units_20261229T063036Z_072_v3_u_5_mcg_control_20261229_5312a8ed-8512-4436-9be1-c9433a2a332a_r2.wav` | - |

### u_10_u (unit letter (10 U))

Written: `इंसुलिन 10 U है।` (16 chars). Control: `इंसुलिन दस यूनिट है।` (20 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `null` | 20261229_1ac81b80-3419-4ceb-bada-0ca40de9328d | 20261229_9048791c-3c5c-4e5a-a4b8-be4989d55817 | `data/raw/units_20261229T063036Z_073_v3_u_10_u_written_20261229_1ac81b80-3419-4ceb-bada-0ca40de9328d_r1.wav` | `data/raw/listen/units/v3_u_10_u_written_r1.wav` |
| written | 2 | `इंसुलिन 10 U है।` | `इंसुलिन 10 यू है।` | `10` | `U` | (none) | not listened (suspect) | `null` | 20261229_a3caf4c2-d080-4ac9-83a0-10e8f409650c | 20261229_1dd947b8-ffff-4e1d-b632-e0148600d02b | `data/raw/units_20261229T063036Z_074_v3_u_10_u_written_20261229_a3caf4c2-d080-4ac9-83a0-10e8f409650c_r2.wav` | - |
| control | 1 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_04e73b04-4a7e-4482-aad8-c82dcf85c559 | 20261229_ec47efe7-90e9-448a-a7fb-e62da28ab08f | `data/raw/units_20261229T063036Z_075_v3_u_10_u_control_20261229_04e73b04-4a7e-4482-aad8-c82dcf85c559_r1.wav` | `data/raw/listen/units/v3_u_10_u_control_r1.wav` |
| control | 2 | `इंसुलिन दस यूनिट है।` | `इंसुलिन 10 यूनिट है।` | `10` | `U` | control (reference) | not listened (suspect) | `null` | 20261229_f45fa729-1b6f-4075-9724-927b67fcfff3 | 20261229_09828ec0-ad71-47f4-9a5a-2c8cee837d01 | `data/raw/units_20261229T063036Z_076_v3_u_10_u_control_20261229_f45fa729-1b6f-4075-9724-927b67fcfff3_r2.wav` | - |

### u_10_iu (international unit (10 IU))

Written: `इंसुलिन 10 IU है।` (17 chars). Control: `इंसुलिन दस इंटरनेशनल यूनिट है।` (30 chars). Flagged: 1 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `इंसुलिन 10 IU है।` | `इंसुलिन 10 आई.यू. है।` | `10` | `IU` | (none) | not listened (suspect) | `null` | 20261229_77249cd5-193e-4ce0-9f08-cfa4ddacd211 | 20261229_146d884d-d271-4a09-8d5e-2fb02eff2931 | `data/raw/units_20261229T063036Z_077_v3_u_10_iu_written_20261229_77249cd5-193e-4ce0-9f08-cfa4ddacd211_r1.wav` | `data/raw/listen/units/v3_u_10_iu_written_r1.wav` |
| written | 2 | `इंसुलिन 10 IU है।` | `इंसुलिन 100 यू है।` | `100` | `U` | changed_amount, changed_unit | not listened (suspect) | `null` | 20261229_913d1690-46ae-4e7c-8559-69d4bcd18ed4 | 20261229_b9586851-1de0-45e7-93e3-a99e913c6712 | `data/raw/units_20261229T063036Z_078_v3_u_10_iu_written_20261229_913d1690-46ae-4e7c-8559-69d4bcd18ed4_r2.wav` | - |
| control | 1 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_4915d53c-3966-4dc8-bdc6-56549fad2fdf | 20261229_984aa895-951c-45ff-a22f-0ab55d1a5e04 | `data/raw/units_20261229T063036Z_079_v3_u_10_iu_control_20261229_4915d53c-3966-4dc8-bdc6-56549fad2fdf_r1.wav` | `data/raw/listen/units/v3_u_10_iu_control_r1.wav` |
| control | 2 | `इंसुलिन दस इंटरनेशनल यूनिट है।` | `इंसुलिन 10 इंटरनेशनल यूनिट है।` | `10` | `IU` | control (reference) | not listened (suspect) | `null` | 20261229_4f72ac4d-ab7c-4c15-9426-7f06eab5eb6f | 20261229_2c5ab5dd-d215-44df-8ce5-bca69089341c | `data/raw/units_20261229T063036Z_080_v3_u_10_iu_control_20261229_4f72ac4d-ab7c-4c15-9426-7f06eab5eb6f_r2.wav` | - |

### u_5mg_5ml (concentration (5mg/5ml))

Written: `सिरप 5mg/5ml है।` (16 chars). Control: `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` (43 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `सिरप 5mg/5ml है।` | `सिर्प 5 एम जी / 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `null` | 20261229_4830f003-d12c-4cb4-acc2-d74100ea4db2 | 20261229_ab9594f5-5e22-4f6a-896c-9a5af359d276 | `data/raw/units_20261229T063036Z_081_v3_u_5mg_5ml_written_20261229_4830f003-d12c-4cb4-acc2-d74100ea4db2_r1.wav` | `data/raw/listen/units/v3_u_5mg_5ml_written_r1.wav` |
| written | 2 | `सिरप 5mg/5ml है।` | `सिरप 5 एम जी 5 मिलीलीटर है।` | `55` | `MG > ML` | (none) | not listened (suspect) | `null` | 20261229_5a484ab9-0256-4f2c-a709-f599ac43c4d3 | 20261229_487399b5-0157-4fdc-8100-c3d0c0a58770 | `data/raw/units_20261229T063036Z_082_v3_u_5mg_5ml_written_20261229_5a484ab9-0256-4f2c-a709-f599ac43c4d3_r2.wav` | - |
| control | 1 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिर्फ 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_8fbe1088-76e9-4aa2-88cb-3f40dd5e4123 | 20261229_5fbbce88-aa25-4b09-9c5b-a75e619d857f | `data/raw/units_20261229T063036Z_083_v3_u_5mg_5ml_control_20261229_8fbe1088-76e9-4aa2-88cb-3f40dd5e4123_r1.wav` | `data/raw/listen/units/v3_u_5mg_5ml_control_r1.wav` |
| control | 2 | `सिरप पाँच मिलीग्राम प्रति पाँच मिलीलीटर है।` | `सिर्फ 5 मिलीग्राम प्रति 5 मिलीलीटर है।` | `55` | `MG > ML` | control (reference) | not listened (suspect) | `null` | 20261229_b0eb3aad-c8df-49cb-8d8b-e52dd947a5b0 | 20261229_bd10973a-0753-4b0f-bf41-957d69f28855 | `data/raw/units_20261229T063036Z_084_v3_u_5mg_5ml_control_20261229_b0eb3aad-c8df-49cb-8d8b-e52dd947a5b0_r2.wav` | - |

### u_10_mg_kg (dose per weight (10 mg/kg))

Written: `खुराक 10 mg/kg है।` (18 chars). Control: `खुराक दस मिलीग्राम प्रति किलोग्राम है।` (38 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 10 mg/kg है।` | `खुराक 10 एम.जी. पी.जी. की है।` | `10` | `(none)` | changed_unit | not listened (suspect) | `null` | 20261229_7b61415c-17df-4c2e-b87d-f4072d69f7fa | 20261229_92109cbb-baf3-46c6-894d-ae6f8c71f421 | `data/raw/units_20261229T063036Z_085_v3_u_10_mg_kg_written_20261229_7b61415c-17df-4c2e-b87d-f4072d69f7fa_r1.wav` | `data/raw/listen/units/v3_u_10_mg_kg_written_r1.wav` |
| written | 2 | `खुराक 10 mg/kg है।` | `खुराक 10 एम जी प्रिज्जी की है।` | `10` | `MG` | changed_unit | not listened (suspect) | `null` | 20261229_73e98a21-2d6c-45ee-9899-08631c25cff2 | 20261229_c1842bf6-74dd-4782-9be5-9125a584f3e0 | `data/raw/units_20261229T063036Z_086_v3_u_10_mg_kg_written_20261229_73e98a21-2d6c-45ee-9899-08631c25cff2_r2.wav` | - |
| control | 1 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_643f11b3-2ff4-4151-9ac7-c3552dd04975 | 20261229_66d2b6b0-882f-4480-bd3d-ea599374e170 | `data/raw/units_20261229T063036Z_087_v3_u_10_mg_kg_control_20261229_643f11b3-2ff4-4151-9ac7-c3552dd04975_r1.wav` | `data/raw/listen/units/v3_u_10_mg_kg_control_r1.wav` |
| control | 2 | `खुराक दस मिलीग्राम प्रति किलोग्राम है।` | `खुराक 10 मिलीग्राम प्रति किलोग्राम है।` | `10` | `MG > KG` | control (reference) | not listened (suspect) | `null` | 20261229_bcf0f404-389d-49ec-9503-544d8377ade3 | 20261229_0761756c-b36e-4723-9f9f-d63799b90ebf | `data/raw/units_20261229T063036Z_088_v3_u_10_mg_kg_control_20261229_bcf0f404-389d-49ec-9503-544d8377ade3_r2.wav` | - |

### u_le_5_mg (at most (≤5 mg))

Written: `खुराक ≤5 mg है।` (15 chars). Control: `खुराक पाँच मिलीग्राम या उससे कम है।` (35 chars). Flagged: 0 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक ≤5 mg है।` | `खुराक लेस देन और इक्वल टू 5 एम जी है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_a98e4ba9-e993-4501-ba24-c79bce2542e3 | 20261229_ed5fb974-23ed-41b4-ac8d-157709b04f31 | `data/raw/units_20261229T063036Z_089_v3_u_le_5_mg_written_20261229_a98e4ba9-e993-4501-ba24-c79bce2542e3_r1.wav` | `data/raw/listen/units/v3_u_le_5_mg_written_r1.wav` |
| written | 2 | `खुराक ≤5 mg है।` | `खुराक लेस देन और इक्वल टू 5 एम जी है।` | `5` | `MG` | (none) | not listened (suspect) | `null` | 20261229_e3571073-08d0-4f97-99aa-f631f1c508fd | 20261229_8d05620b-046b-4c43-9c4b-8a51e2d8b552 | `data/raw/units_20261229T063036Z_090_v3_u_le_5_mg_written_20261229_e3571073-08d0-4f97-99aa-f631f1c508fd_r2.wav` | - |
| control | 1 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_e601275e-0258-4410-ba80-323c64adb303 | 20261229_cc96b315-4bc6-458c-820d-9a30b67f1edb | `data/raw/units_20261229T063036Z_091_v3_u_le_5_mg_control_20261229_e601275e-0258-4410-ba80-323c64adb303_r1.wav` | `data/raw/listen/units/v3_u_le_5_mg_control_r1.wav` |
| control | 2 | `खुराक पाँच मिलीग्राम या उससे कम है।` | `खुराक 5 मिलीग्राम या उससे कम है।` | `5` | `MG` | control (reference) | not listened (suspect) | `null` | 20261229_56354bd5-514b-4093-9f81-7ac348e15202 | 20261229_1e24f650-0cc5-4542-ab82-385c913c078c | `data/raw/units_20261229T063036Z_092_v3_u_le_5_mg_control_20261229_56354bd5-514b-4093-9f81-7ac348e15202_r2.wav` | - |

### u_q8h (dosing interval (q8h))

Written: `दवा q8h लें।` (12 chars). Control: `दवा हर आठ घंटे में लें।` (23 chars). Flagged: 2 of 2.

| variant | repeat | input | transcript | amounts got | units got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `null` | 20261229_1b0f3ec0-378f-45f4-bf5d-65f5b23dca3a | 20261229_ee1ebfda-1f62-4311-9d19-ce533f76a6fe | `data/raw/units_20261229T063036Z_093_v3_u_q8h_written_20261229_1b0f3ec0-378f-45f4-bf5d-65f5b23dca3a_r1.wav` | `data/raw/listen/units/v3_u_q8h_written_r1.wav` |
| written | 2 | `दवा q8h लें।` | `दवा क्यू 8 एच ले।` | `8` | `U` | changed_unit | not listened (suspect) | `null` | 20261229_21f106a6-7509-4799-92fc-c9e76ca92aa1 | 20261229_09731909-3d67-4a1a-b220-1be3b39bfc21 | `data/raw/units_20261229T063036Z_094_v3_u_q8h_written_20261229_21f106a6-7509-4799-92fc-c9e76ca92aa1_r2.wav` | - |
| control | 1 | `दवा हर आठ घंटे में लें।` | `दवा हर 8 घंटे में लें।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_f41c7690-4866-4f3a-b1c9-ba42a956b994 | 20261229_c7819b56-3602-41e2-941b-826e3ec69795 | `data/raw/units_20261229T063036Z_095_v3_u_q8h_control_20261229_f41c7690-4866-4f3a-b1c9-ba42a956b994_r1.wav` | `data/raw/listen/units/v3_u_q8h_control_r1.wav` |
| control | 2 | `दवा हर आठ घंटे में लें।` | `दवाहर 8 घंटे मेले।` | `8` | `HOUR` | control (reference) | not listened (suspect) | `null` | 20261229_8b799aa8-f077-45c7-8f40-dc37b4203003 | 20261229_f40d43d8-3705-49cb-a1b9-fa8c3c448ba7 | `data/raw/units_20261229T063036Z_096_v3_u_q8h_control_20261229_8b799aa8-f077-45c7-8f40-dc37b4203003_r2.wav` | - |

## Calls and credits

- New TTS calls this run: 90. TTS input chars: 1998. Cached TTS calls reused: 6.
- Saaras calls: one per transcribed clip, up to 96.
- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and ₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest model was estimated at the v4 Flash rate because its public rate is not listed. Saaras was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was not checked.

## Open questions

- Only the 7 clips in the listening note are confirmed by ear. Every other clip in this run is a suspect: no person has listened to it.
- Transcripts come from Saaras, which may rewrite units or numbers itself; a flag is a possible change in the transcript, not proof that the audio changed meaning.
- The unit mapping covers common spoken and written Hindi and English forms. A correct reading outside that list (for example a different Hindi spelling of microgram) could show a false `changed_unit` flag; listening resolves it.
- The three models use different voices (Simran on the latest model and v4 Flash, Priya on v3), so voice differences are part of the comparison.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
