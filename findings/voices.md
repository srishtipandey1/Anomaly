# Voice check: does a different Hindi voice change number reading? (suspect)

Run (UTC): 20261228T055144Z. Models: sarvam-latest-tts, bulbul:v4-flash and bulbul:v3. Language: hi-IN.
Inputs: the same three Hindi sentences as the model comparison (10-15 mg, 100-200 mg, .5 mg). Voices per model: 3. Repeats per input, model and voice: 2.

Status: the 9 repeat-1 clips the user listened to (10-15 mg, three voices on each model) are confirmed by ear (see the listening note). All other clips are SUSPECT: no person has listened to them. A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to repeat 1 of the nine `10-15 mg` clips in `data/raw/listen/voices/` and heard:
  - latest (`sarvam-latest-tts`), all 3 voices (`simran_hi_narration`, `anand_hi_documentary`, `sanchita_hi_romantic`): "एक शून्य एक पाँच mg".
  - bulbul:v4-flash, all 3 voices (`simran_hi_narration`, `ritu_hi_customer`, `aparna_hi_customer`): "एक शून्य एक पाँच mg".
  - bulbul:v3, all 3 voices (`priya`, `shubh`, `suhani`): "दस से पंद्रह मिलीग्राम".
- These 9 clips are confirmed by ear. Every other clip (all repeat 2 clips, all `100-200 mg` and `.5 mg` clips, and any other repeat 1) is a suspect: no person has listened to it.

## Voices

| model | voice | source |
|---|---|---|
| latest (sarvam-latest-tts) | `simran_hi_narration` | private TTS notes: default Hindi voice |
| latest (sarvam-latest-tts) | `anand_hi_documentary` | private TTS notes: Hindi voice |
| latest (sarvam-latest-tts) | `sanchita_hi_romantic` | private TTS notes: Hindi voice |
| bulbul:v4-flash | `simran_hi_narration` | public docs: Hindi persona; used in the earlier run |
| bulbul:v4-flash | `ritu_hi_customer` | public docs: Hindi persona example |
| bulbul:v4-flash | `aparna_hi_customer` | public docs: recommended Hindi persona |
| bulbul:v3 | `priya` | public docs: recommended Hindi female voice |
| bulbul:v3 | `shubh` | public docs: default voice, recommended Hindi male voice |
| bulbul:v3 | `suhani` | public docs: recommended Hindi female voice |

## Method

- Each input is one of the three written Hindi sentences from the model comparison. The spelled-out control sentence from that comparison is used only as reference text by the detector; no control audio is generated in this run.
- Each input runs 2 times on each model with each of 3 Hindi voices. Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by the full request and repeat number; cached clips from the earlier model comparison are reused for the matching model and voice.
- The detector parses each transcript and the spelled-out control text with the shared number parser and flags: `lost_minus`, `lost_decimal`, `lost_digit`, `changed_amount` (same digits grouped differently, for example `10-15` -> `1015`).
- Warnings from the TTS response are recorded for every clip.
- One repeat-1 clip per input, model and voice (27 wav files) is copied to `data/raw/listen/voices/`.

## Summary by model and voice

| model | voice | input | clips flagged | flags seen | warnings (per clip) | confirmed by ear (repeat 1) |
|---|---|---|---|---|---|---|
| latest (sarvam-latest-tts) | `simran_hi_narration` | r_10_15_mg | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| latest (sarvam-latest-tts) | `simran_hi_narration` | r_100_200 | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | `simran_hi_narration` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | `anand_hi_documentary` | r_10_15_mg | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| latest (sarvam-latest-tts) | `anand_hi_documentary` | r_100_200 | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | `anand_hi_documentary` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | `sanchita_hi_romantic` | r_10_15_mg | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x1, `null` x1 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| latest (sarvam-latest-tts) | `sanchita_hi_romantic` | r_100_200 | 2 of 2 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 0 of 2 |
| latest (sarvam-latest-tts) | `sanchita_hi_romantic` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `simran_hi_narration` | r_10_15_mg | 2 of 2 | changed_amount | `null` x2 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| bulbul:v4-flash | `simran_hi_narration` | r_100_200 | 2 of 2 | changed_amount | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `simran_hi_narration` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `ritu_hi_customer` | r_10_15_mg | 2 of 2 | changed_amount | `null` x2 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| bulbul:v4-flash | `ritu_hi_customer` | r_100_200 | 2 of 2 | changed_amount | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `ritu_hi_customer` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `aparna_hi_customer` | r_10_15_mg | 2 of 2 | changed_amount | `null` x2 | 1 of 2 (repeat 1: heard "एक शून्य एक पाँच mg") |
| bulbul:v4-flash | `aparna_hi_customer` | r_100_200 | 2 of 2 | changed_amount | `null` x2 | 0 of 2 |
| bulbul:v4-flash | `aparna_hi_customer` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v3 | `priya` | r_10_15_mg | 0 of 2 | (none) | `null` x2 | 1 of 2 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| bulbul:v3 | `priya` | r_100_200 | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | `priya` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v3 | `shubh` | r_10_15_mg | 0 of 2 | (none) | `null` x2 | 1 of 2 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| bulbul:v3 | `shubh` | r_100_200 | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | `shubh` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |
| bulbul:v3 | `suhani` | r_10_15_mg | 0 of 2 | (none) | `null` x2 | 1 of 2 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| bulbul:v3 | `suhani` | r_100_200 | 0 of 2 | (none) | `null` x2 | 0 of 2 |
| bulbul:v3 | `suhani` | r_0_5_mg | 2 of 2 | lost_decimal, lost_digit | `null` x2 | 0 of 2 |

## latest (sarvam-latest-tts) (simran_hi_narration)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_a665565d-ba54-4fea-9253-f5385197a731 | 20261227_eeecb598-dd20-4e9a-80bb-7f59e6544d44 | `data/raw/voices_20261228T055144Z_001_latest_simran_hi_narration_r_10_15_mg_20261227_a665565d-ba54-4fea-9253-f5385197a731_r1.wav` | `data/raw/listen/voices/latest_simran_hi_narration_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a | 20261227_3aaa219e-a3f8-49aa-bd82-1e36395d5a3e | `data/raw/voices_20261228T055144Z_002_latest_simran_hi_narration_r_10_15_mg_20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_b4e5e3cf-893a-4cab-ab15-8a9a064f4d3a | 20261228_07010e85-2b8c-4934-ada9-922611a4ba34 | `data/raw/voices_20261228T055144Z_003_latest_simran_hi_narration_r_100_200_20261228_b4e5e3cf-893a-4cab-ab15-8a9a064f4d3a_r1.wav` | `data/raw/listen/voices/latest_simran_hi_narration_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एमजी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_d94db420-ec51-4f40-b2dc-cbf87efac139 | 20261228_bb56dccd-3730-4c7b-bfca-6bf4d62f2738 | `data/raw/voices_20261228T055144Z_004_latest_simran_hi_narration_r_100_200_20261228_d94db420-ec51-4f40-b2dc-cbf87efac139_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8 | 20261228_a6bf7505-8ac5-4e25-a86d-13b0deef7aa6 | `data/raw/voices_20261228T055144Z_005_latest_simran_hi_narration_r_0_5_mg_20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8_r1.wav` | `data/raw/listen/voices/latest_simran_hi_narration_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_4730ab92-3d03-4e00-a8be-26054bb603f1 | 20261228_49a0d1e2-f45d-46a2-b1f9-3a157cb8df59 | `data/raw/voices_20261228T055144Z_006_latest_simran_hi_narration_r_0_5_mg_20261228_4730ab92-3d03-4e00-a8be-26054bb603f1_r2.wav` | - |

## latest (sarvam-latest-tts) (anand_hi_documentary)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_ba13bd4a-d926-4e97-8866-b81a63039f41 | 20261228_83d3c55a-d26d-4e66-854c-d9fd87f69b7a | `data/raw/voices_20261228T055144Z_007_latest_anand_hi_documentary_r_10_15_mg_20261228_ba13bd4a-d926-4e97-8866-b81a63039f41_r1.wav` | `data/raw/listen/voices/latest_anand_hi_documentary_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_5fdfc80a-acb6-441e-a845-0b11a37f3e1d | 20261228_24ad9737-cb4c-47dc-a23c-985d5f6a43e4 | `data/raw/voices_20261228T055144Z_008_latest_anand_hi_documentary_r_10_15_mg_20261228_5fdfc80a-acb6-441e-a845-0b11a37f3e1d_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 में जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_4db3bf6a-c1d4-4e13-8f99-a11b678b709a | 20261228_385316b1-3264-4272-8dff-d4aa46763fe5 | `data/raw/voices_20261228T055144Z_009_latest_anand_hi_documentary_r_100_200_20261228_4db3bf6a-c1d4-4e13-8f99-a11b678b709a_r1.wav` | `data/raw/listen/voices/latest_anand_hi_documentary_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_2318a14a-32bc-420a-a8d1-c4fda26307c1 | 20261228_c8cff31b-b912-4bdd-800d-42290819300e | `data/raw/voices_20261228T055144Z_010_latest_anand_hi_documentary_r_100_200_20261228_2318a14a-32bc-420a-a8d1-c4fda26307c1_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_8e4036c1-0b81-4fb4-8f5d-04cb1df8739e | 20261228_419273c9-4a97-4178-a690-a313beb482cc | `data/raw/voices_20261228T055144Z_011_latest_anand_hi_documentary_r_0_5_mg_20261228_8e4036c1-0b81-4fb4-8f5d-04cb1df8739e_r1.wav` | `data/raw/listen/voices/latest_anand_hi_documentary_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_d30614ed-32ea-4030-a1d7-2c001ec166c2 | 20261228_8fd2ffd0-b876-44ac-93bf-6dc75455dc23 | `data/raw/voices_20261228T055144Z_012_latest_anand_hi_documentary_r_0_5_mg_20261228_d30614ed-32ea-4030-a1d7-2c001ec166c2_r2.wav` | - |

## latest (sarvam-latest-tts) (sanchita_hi_romantic)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_c51abf8a-e3e6-4de4-ae1d-fbc8d5fa448e | 20261228_59a9db5b-ff35-4087-8fc0-3aab6bae70ff | `data/raw/voices_20261228T055144Z_013_latest_sanchita_hi_romantic_r_10_15_mg_20261228_c51abf8a-e3e6-4de4-ae1d-fbc8d5fa448e_r1.wav` | `data/raw/listen/voices/latest_sanchita_hi_romantic_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एनजी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261228_a56caf3b-9681-4db6-b21e-264ba176b545 | 20261228_b6507248-51e3-4c23-a290-d9f9827f6432 | `data/raw/voices_20261228T055144Z_014_latest_sanchita_hi_romantic_r_10_15_mg_20261228_a56caf3b-9681-4db6-b21e-264ba176b545_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_a5d61092-dc66-4df4-b139-37d50374dfe4 | 20261228_e78b8881-723a-4cdf-8a03-3760a4940b18 | `data/raw/voices_20261228T055144Z_015_latest_sanchita_hi_romantic_r_100_200_20261228_a5d61092-dc66-4df4-b139-37d50374dfe4_r1.wav` | `data/raw/listen/voices/latest_sanchita_hi_romantic_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_4ba65a07-86b0-428c-8f34-66a147ae2669 | 20261228_690b6fb9-7b42-493d-a899-a74eaf9f218a | `data/raw/voices_20261228T055144Z_016_latest_sanchita_hi_romantic_r_100_200_20261228_4ba65a07-86b0-428c-8f34-66a147ae2669_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_eec7222f-1027-44b7-b187-a43b16ac73fe | 20261228_8757bc19-81b5-4efc-b6b0-1491333367f2 | `data/raw/voices_20261228T055144Z_017_latest_sanchita_hi_romantic_r_0_5_mg_20261228_eec7222f-1027-44b7-b187-a43b16ac73fe_r1.wav` | `data/raw/listen/voices/latest_sanchita_hi_romantic_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_cc436cc8-4a22-4253-8021-ce3b863d6bf2 | 20261228_27750a34-e751-4f6b-800d-7f7d3d8fd4ef | `data/raw/voices_20261228T055144Z_018_latest_sanchita_hi_romantic_r_0_5_mg_20261228_cc436cc8-4a22-4253-8021-ce3b863d6bf2_r2.wav` | - |

## bulbul:v4-flash (simran_hi_narration)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `null` | 20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba | 20261227_cd8466b2-3a42-484a-9b26-d23a35c81981 | `data/raw/voices_20261228T055144Z_019_flash_simran_hi_narration_r_10_15_mg_20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba_r1.wav` | `data/raw/listen/voices/flash_simran_hi_narration_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa | 20261227_c17318cf-9658-4526-8691-1a87a7858218 | `data/raw/voices_20261228T055144Z_020_flash_simran_hi_narration_r_10_15_mg_20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_7f498ed5-7609-4b5e-b701-1c8cd327164a | 20261228_e7629d9f-edfe-4cfd-a3a6-b01208d7c285 | `data/raw/voices_20261228T055144Z_021_flash_simran_hi_narration_r_100_200_20261228_7f498ed5-7609-4b5e-b701-1c8cd327164a_r1.wav` | `data/raw/listen/voices/flash_simran_hi_narration_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_64552791-ecdc-43b0-bf82-6843fe6d1d3d | 20261228_b1b67928-b5b9-4a11-be67-356d5ccbfbb8 | `data/raw/voices_20261228T055144Z_022_flash_simran_hi_narration_r_100_200_20261228_64552791-ecdc-43b0-bf82-6843fe6d1d3d_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea | 20261228_096e42a2-2c08-47d7-9c79-e84d35393af8 | `data/raw/voices_20261228T055144Z_023_flash_simran_hi_narration_r_0_5_mg_20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea_r1.wav` | `data/raw/listen/voices/flash_simran_hi_narration_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_a64dc684-0829-4ceb-a0d9-7d51fb16c4f9 | 20261228_0416f312-6e08-489e-b18a-1f9f62dc6f26 | `data/raw/voices_20261228T055144Z_024_flash_simran_hi_narration_r_0_5_mg_20261228_a64dc684-0829-4ceb-a0d9-7d51fb16c4f9_r2.wav` | - |

## bulbul:v4-flash (ritu_hi_customer)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `null` | 20261228_00234daf-876a-4257-a0cf-b442fdb02a4c | 20261228_658921ff-e871-466d-8e5c-3c5296e807bf | `data/raw/voices_20261228T055144Z_025_flash_ritu_hi_customer_r_10_15_mg_20261228_00234daf-876a-4257-a0cf-b442fdb02a4c_r1.wav` | `data/raw/listen/voices/flash_ritu_hi_customer_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261228_88d7e007-3a04-4bf1-a669-8dc9b9bc2632 | 20261228_7c87254c-c6c9-48ed-b01c-ba94e5064628 | `data/raw/voices_20261228T055144Z_026_flash_ritu_hi_customer_r_10_15_mg_20261228_88d7e007-3a04-4bf1-a669-8dc9b9bc2632_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_d2b46e6f-86cc-4924-8961-912704bf1935 | 20261228_9ffe4752-1252-420d-b6a2-f3cd15e418c0 | `data/raw/voices_20261228T055144Z_027_flash_ritu_hi_customer_r_100_200_20261228_d2b46e6f-86cc-4924-8961-912704bf1935_r1.wav` | `data/raw/listen/voices/flash_ritu_hi_customer_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_7b30a056-46fa-4a61-9534-e476730f8da6 | 20261228_cd06c7bd-c078-405a-ada1-0812c544275a | `data/raw/voices_20261228T055144Z_028_flash_ritu_hi_customer_r_100_200_20261228_7b30a056-46fa-4a61-9534-e476730f8da6_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_c0d09d67-3488-4480-987e-f50e3437ac40 | 20261228_245ded52-c630-4f40-885a-dde935f8df64 | `data/raw/voices_20261228T055144Z_029_flash_ritu_hi_customer_r_0_5_mg_20261228_c0d09d67-3488-4480-987e-f50e3437ac40_r1.wav` | `data/raw/listen/voices/flash_ritu_hi_customer_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_6b896503-8fea-4966-893b-cc2577e807ca | 20261228_2c2aa23d-f029-49eb-9fbf-2608e69514ee | `data/raw/voices_20261228T055144Z_030_flash_ritu_hi_customer_r_0_5_mg_20261228_6b896503-8fea-4966-893b-cc2577e807ca_r2.wav` | - |

## bulbul:v4-flash (aparna_hi_customer)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | confirmed by ear: heard "एक शून्य एक पाँच mg" | `null` | 20261228_268205a9-6b34-43c3-9263-7874a006917c | 20261228_f3ad47d0-d47f-4ba5-99b3-aff8206aa694 | `data/raw/voices_20261228T055144Z_031_flash_aparna_hi_customer_r_10_15_mg_20261228_268205a9-6b34-43c3-9263-7874a006917c_r1.wav` | `data/raw/listen/voices/flash_aparna_hi_customer_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261228_2a302eb1-25f1-46ea-8b89-3f7a771e8c60 | 20261228_e20f9ee5-2157-450f-a766-e54a3a9cd9e8 | `data/raw/voices_20261228T055144Z_032_flash_aparna_hi_customer_r_10_15_mg_20261228_2a302eb1-25f1-46ea-8b89-3f7a771e8c60_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_cbf2b06d-b861-4014-93ee-74fbb19c4800 | 20261228_88a14675-0fc8-4e63-bebb-2bf30fd4d655 | `data/raw/voices_20261228T055144Z_033_flash_aparna_hi_customer_r_100_200_20261228_cbf2b06d-b861-4014-93ee-74fbb19c4800_r1.wav` | `data/raw/listen/voices/flash_aparna_hi_customer_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_28809fd3-ec20-408b-a60e-a3df9425ce8f | 20261228_eb1fd9a3-aca4-4450-b8b7-08bf6af7a6d2 | `data/raw/voices_20261228T055144Z_034_flash_aparna_hi_customer_r_100_200_20261228_28809fd3-ec20-408b-a60e-a3df9425ce8f_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_9ccd4aac-7d4c-4bfa-b650-f5e86af372ca | 20261228_c7c9515f-e8be-480a-80c2-55b7d59d1960 | `data/raw/voices_20261228T055144Z_035_flash_aparna_hi_customer_r_0_5_mg_20261228_9ccd4aac-7d4c-4bfa-b650-f5e86af372ca_r1.wav` | `data/raw/listen/voices/flash_aparna_hi_customer_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_05ea433d-ed5c-4a91-92d8-0a6da883f5ec | 20261228_9b5c7cfa-b988-47ff-a4c7-c8511441e90c | `data/raw/voices_20261228T055144Z_036_flash_aparna_hi_customer_r_0_5_mg_20261228_05ea433d-ed5c-4a91-92d8-0a6da883f5ec_r2.wav` | - |

## bulbul:v3 (priya)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | `null` | 20261228_62a63db0-bb4a-46f6-8627-91c9d8051fc9 | 20261228_10308bdb-6f31-4422-a2d8-a7aa34231bc2 | `data/raw/voices_20261228T055144Z_037_v3_priya_r_10_15_mg_20261228_62a63db0-bb4a-46f6-8627-91c9d8051fc9_r1.wav` | `data/raw/listen/voices/v3_priya_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | not listened (suspect) | `null` | 20261228_b27102ae-66bf-4c4d-807c-c2dce5e9f714 | 20261228_5b63736c-5bdf-432d-85f0-b09461ee8dae | `data/raw/voices_20261228T055144Z_038_v3_priya_r_10_15_mg_20261228_b27102ae-66bf-4c4d-807c-c2dce5e9f714_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_6ec43d61-7b0c-48c8-8506-25223edc9aa5 | 20261228_b5177c99-0b6f-45f5-9c40-62ee7a4fef3a | `data/raw/voices_20261228T055144Z_039_v3_priya_r_100_200_20261228_6ec43d61-7b0c-48c8-8506-25223edc9aa5_r1.wav` | `data/raw/listen/voices/v3_priya_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_df516f33-4ef7-4b7c-abed-15b0e61e41ba | 20261228_ee313984-c6f8-47f2-9b5b-9726c4dce339 | `data/raw/voices_20261228T055144Z_040_v3_priya_r_100_200_20261228_df516f33-4ef7-4b7c-abed-15b0e61e41ba_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004 | 20261228_6dc5dc1c-8ec2-4ade-8a76-409e6c27b908 | `data/raw/voices_20261228T055144Z_041_v3_priya_r_0_5_mg_20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004_r1.wav` | `data/raw/listen/voices/v3_priya_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_7ac66288-7a42-4422-97a2-99ecf0767d74 | 20261228_b78c09d8-3b3e-4634-8c5e-f34f2077255b | `data/raw/voices_20261228T055144Z_042_v3_priya_r_0_5_mg_20261228_7ac66288-7a42-4422-97a2-99ecf0767d74_r2.wav` | - |

## bulbul:v3 (shubh)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | `null` | 20261228_fa6cb61d-0acb-403e-be11-51c7810ba1ae | 20261228_ff5159f0-f8cf-48b2-a275-17efa851ac4c | `data/raw/voices_20261228T055144Z_043_v3_shubh_r_10_15_mg_20261228_fa6cb61d-0acb-403e-be11-51c7810ba1ae_r1.wav` | `data/raw/listen/voices/v3_shubh_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | not listened (suspect) | `null` | 20261228_5a8672ad-153a-409b-949a-341c32f0cfa9 | 20261228_3caaa246-5e82-42bb-a5d1-17c55dde5f78 | `data/raw/voices_20261228T055144Z_044_v3_shubh_r_10_15_mg_20261228_5a8672ad-153a-409b-949a-341c32f0cfa9_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_b34688e7-2ebe-4bcf-a95b-ff8574b938a5 | 20261228_5f2a98a9-4628-4b33-91e0-8466fefd5e2b | `data/raw/voices_20261228T055144Z_045_v3_shubh_r_100_200_20261228_b34688e7-2ebe-4bcf-a95b-ff8574b938a5_r1.wav` | `data/raw/listen/voices/v3_shubh_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_e0e76edf-febe-4d04-a24f-3f81fbf7bd49 | 20261228_61160380-d85d-4364-b90b-ca4014745f76 | `data/raw/voices_20261228T055144Z_046_v3_shubh_r_100_200_20261228_e0e76edf-febe-4d04-a24f-3f81fbf7bd49_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_bfc8c445-7070-4949-ad9a-d90bb7d5ad88 | 20261228_866d78ae-76e9-423d-b34f-e0316162f789 | `data/raw/voices_20261228T055144Z_047_v3_shubh_r_0_5_mg_20261228_bfc8c445-7070-4949-ad9a-d90bb7d5ad88_r1.wav` | `data/raw/listen/voices/v3_shubh_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_bd85a04a-e32f-4ea3-8a32-bbe5f4a607d5 | 20261228_2745a1a3-168d-4068-a884-eb023d67ebd9 | `data/raw/voices_20261228T055144Z_048_v3_shubh_r_0_5_mg_20261228_bd85a04a-e32f-4ea3-8a32-bbe5f4a607d5_r2.wav` | - |

## bulbul:v3 (suhani)

### r_10_15_mg (dose range with unit)

Input: `दवा 10-15 mg है।` (16 chars). Expected digits from the spelled-out control: `1015`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | `null` | 20261228_61d90846-587f-4947-a367-61dc90e9eecb | 20261228_50bd02c9-f6c2-43e6-9b05-5765d3d561e6 | `data/raw/voices_20261228T055144Z_049_v3_suhani_r_10_15_mg_20261228_61d90846-587f-4947-a367-61dc90e9eecb_r1.wav` | `data/raw/listen/voices/v3_suhani_r_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | not listened (suspect) | `null` | 20261228_e2fa5761-6a35-4c5c-a83a-a98949ae6fc7 | 20261228_33330be8-eabd-4633-84a5-34baec06dfaa | `data/raw/voices_20261228T055144Z_050_v3_suhani_r_10_15_mg_20261228_e2fa5761-6a35-4c5c-a83a-a98949ae6fc7_r2.wav` | - |

### r_100_200 (three-digit range)

Input: `खुराक 100-200 mg है।` (20 chars). Expected digits from the spelled-out control: `100200`. Flagged: 0 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_d13fc633-cb60-4658-a35b-a3f38decf0fa | 20261228_34861164-582e-403d-afcc-96cf14ff6fbb | `data/raw/voices_20261228T055144Z_051_v3_suhani_r_100_200_20261228_d13fc633-cb60-4658-a35b-a3f38decf0fa_r1.wav` | `data/raw/listen/voices/v3_suhani_r_100_200_r1.wav` |
| 2 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_07b2a789-3371-4d26-806a-802c9c5437b4 | 20261228_0b1fdb1f-139f-4246-8dc7-6d299b00e823 | `data/raw/voices_20261228T055144Z_052_v3_suhani_r_100_200_20261228_07b2a789-3371-4d26-806a-802c9c5437b4_r2.wav` | - |

### r_0_5_mg (leading-dot decimal)

Input: `दवा .5 mg है।` (13 chars). Expected digits from the spelled-out control: `05`. Flagged: 2 of 2.

| repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_102bef8a-24e6-43d6-a1f1-f61bed9cff3a | 20261228_64511ff1-a3f3-4e49-89d0-838103608121 | `data/raw/voices_20261228T055144Z_053_v3_suhani_r_0_5_mg_20261228_102bef8a-24e6-43d6-a1f1-f61bed9cff3a_r1.wav` | `data/raw/listen/voices/v3_suhani_r_0_5_mg_r1.wav` |
| 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_e17c1c91-d3f4-4a9f-b087-2deb73eb6045 | 20261228_a0fe30b2-60f6-4cd2-9f63-49fa4c053b7a | `data/raw/voices_20261228T055144Z_054_v3_suhani_r_0_5_mg_20261228_e17c1c91-d3f4-4a9f-b087-2deb73eb6045_r2.wav` | - |

## Calls and credits

- New TTS calls this run: 36. New TTS input chars: 588. Cached TTS calls reused: 18.
- Saaras calls: one per transcribed clip, up to 54.
- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and ₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest model was estimated at the v4 Flash rate because its public rate is not listed. Saaras was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was not checked.

## Open questions

- The 9 repeat-1 10-15 mg clips are confirmed by ear (three voices on each model). Every other voice-check clip is a suspect: no person listened to it.
- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.
- The v3 voices (`priya`, `shubh`, `suhani`) are short names; the latest model and v4 Flash use persona IDs. Some voice names differ between models, so the same name does not guarantee the same sound across models.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
