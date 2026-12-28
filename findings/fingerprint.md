# Fingerprint hunt: same numbers read by three models (suspect)

Run (UTC): 20261228T051648Z. Models: sarvam-latest-tts, bulbul:v4-flash and bulbul:v3. Language: hi-IN.
Inputs: 11 written number forms and one spelled-out control for each (22 inputs). Repeats per input per model: 3.

Status: the 10 written clips the user listened to (repeat 1) are confirmed by ear (see the listening note). All other clips are SUSPECT: no person has listened to them. A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to repeat 1 of these written clips in `data/raw/listen/fingerprint/` and heard:
  - `.5 mg` (`r_0_5_mg`): latest "पाँच मिलीग्राम"; bulbul:v4-flash "पाँच मिलीग्राम"; bulbul:v3 "पाँच मिलीग्राम".
  - `10-15 mg` (`r_10_15_mg`): bulbul:v3 "दस से पंद्रह मिलीग्राम".
  - `2.5-5 ml` (`r_2_5_5_ml`): latest "दो point पाँच ml"; bulbul:v4-flash "दो point पाँच five ml"; bulbul:v3 "दो दशमलव पाँच से पाँच ml".
  - `100-200 mg` (`r_100_200`): latest "एक शून्य शून्य दो शून्य शून्य mg"; bulbul:v3 "एक सौ से दो सौ मिलीग्राम".
  - `1-0-1` (`r_1_0_1`): latest "एक शून्य एक".
- These 10 clips are confirmed by ear. Every other clip (all repeat 2 and 3 clips and all controls) is a suspect: no person has listened to it.

## Voices

- latest (sarvam-latest-tts): `simran_hi_narration`
- bulbul:v4-flash: `simran_hi_narration`
- bulbul:v3: `priya` (public docs: bulbul:v3 uses short-name speakers; `priya` is a recommended Hindi female voice; v4 persona IDs are rejected on v3)

## Method

- Each case is a short Hindi sentence with one written number form and a control where the same number is spelled out in Hindi words.
- Each input runs 3 times on each model. Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by the full request and repeat number.
- The detector parses the written-form transcript and the spelled-out control transcript of the same model and repeat with the shared number parser (digits, number words, decimal words, fractions, `सौ`/`हजार`/`लाख`). A range hyphen is treated as a separator, not a minus sign. Spoken `हाफ`/`हाफ़` counts as `आधा`, and `बाय` counts as a fraction separator. A two-digit year suffix (`2024-25`) and its full form (`2024-2025`) count as the same year range. A decimal range that collapses into one number (`2.5 से 5` -> `2.55`) is flagged because the number of number tokens drops. Flags: `lost_digit`, `changed_amount` (including the same digits grouped differently), `lost_decimal`, `lost_minus`.
- Grouping for each written input across the three models (any flagged repeat counts for a model):
  - `same mistake on all`: all three models flag, with the same flags and same digits.
  - `differs by model`: one or two models flag, or all three flag with different results.
  - `no mistake`: no model flags any repeat.
- Warnings from the TTS response are recorded for every clip.
- One repeat-1 clip per input per model (both written form and control) is copied to `data/raw/listen/fingerprint/`.

## Summary by input

| input | written form | control | grouping | models that flagged | flags seen | confirmed by ear (repeat 1 written) |
|---|---|---|---|---|---|---|
| r_5_10 | `खुराक 5-10 गोलियां हैं।` | `खुराक पांच से दस गोलियां हैं।` | **differs by model** | latest, flash | changed_amount | (none) |
| r_10_15_mg | `दवा 10-15 mg है।` | `दवा दस से पंद्रह मिलीग्राम है।` | **differs by model** | latest, flash | changed_amount | v3 |
| r_rupee_500_1000 | `कीमत ₹500-1000 है।` | `कीमत पाँच सौ से एक हज़ार रुपये है।` | **no mistake** | (none) | (none) | (none) |
| r_100_200 | `खुराक 100-200 mg है।` | `खुराक एक सौ से दो सौ मिलीग्राम है।` | **differs by model** | latest, flash | changed_amount | latest, v3 |
| r_2_5_5_ml | `खुराक 2.5-5 ml है।` | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | **differs by model** | latest, flash | changed_amount, lost_digit | latest, flash, v3 |
| r_1_0_1 | `खुराक 1-0-1 है।` | `खुराक एक शून्य एक है।` | **no mistake** | (none) | (none) | latest |
| r_1_2 | `मैंने 1/2 कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | **no mistake** | (none) | (none) | (none) |
| r_1_0_mg | `दवा 1.0 mg है।` | `दवा एक मिलीग्राम है।` | **no mistake** | (none) | (none) | (none) |
| r_0_5_mg | `दवा .5 mg है।` | `दवा शून्य दशमलव पांच मिलीग्राम है।` | **same mistake on all** | latest, flash, v3 | lost_decimal, lost_digit | latest, flash, v3 |
| r_25_30_deg | `तापमान 25°-30° है।` | `तापमान पच्चीस से तीस डिग्री है।` | **no mistake** | (none) | (none) | (none) |
| r_2024_25 | `साल 2024-25 है।` | `साल दो हज़ार चौबीस से पच्चीस है।` | **no mistake** | (none) | (none) | (none) |

## Summary by model

| model | input | written-form clips flagged | flags seen | warnings (per clip) | confirmed by ear (repeat 1 written) |
|---|---|---|---|---|---|
| latest (sarvam-latest-tts) | r_5_10 | 3 of 3 | changed_amount | `null` x3 | 0 of 3 |
| latest (sarvam-latest-tts) | r_10_15_mg | 3 of 3 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x3 | 0 of 3 |
| latest (sarvam-latest-tts) | r_rupee_500_1000 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| latest (sarvam-latest-tts) | r_100_200 | 3 of 3 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x3 | 1 of 3 (repeat 1: heard "एक शून्य शून्य दो शून्य शून्य mg") |
| latest (sarvam-latest-tts) | r_2_5_5_ml | 3 of 3 | lost_digit | `null` x1, `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2 | 1 of 3 (repeat 1: heard "दो point पाँच ml") |
| latest (sarvam-latest-tts) | r_1_0_1 | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "एक शून्य एक") |
| latest (sarvam-latest-tts) | r_1_2 | 0 of 3 | (none) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x2, `null` x1 | 0 of 3 |
| latest (sarvam-latest-tts) | r_1_0_mg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| latest (sarvam-latest-tts) | r_0_5_mg | 3 of 3 | lost_decimal, lost_digit | `null` x3 | 1 of 3 (repeat 1: heard "पाँच मिलीग्राम") |
| latest (sarvam-latest-tts) | r_25_30_deg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| latest (sarvam-latest-tts) | r_2024_25 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_5_10 | 3 of 3 | changed_amount | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_10_15_mg | 3 of 3 | changed_amount | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_rupee_500_1000 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_100_200 | 3 of 3 | changed_amount | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_2_5_5_ml | 3 of 3 | changed_amount | `null` x3 | 1 of 3 (repeat 1: heard "दो point पाँच five ml") |
| bulbul:v4-flash | r_1_0_1 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_1_2 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_1_0_mg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_0_5_mg | 3 of 3 | lost_decimal, lost_digit | `null` x3 | 1 of 3 (repeat 1: heard "पाँच मिलीग्राम") |
| bulbul:v4-flash | r_25_30_deg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v4-flash | r_2024_25 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_5_10 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_10_15_mg | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| bulbul:v3 | r_rupee_500_1000 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_100_200 | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "एक सौ से दो सौ मिलीग्राम") |
| bulbul:v3 | r_2_5_5_ml | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "दो दशमलव पाँच से पाँच ml") |
| bulbul:v3 | r_1_0_1 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_1_2 | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_1_0_mg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_0_5_mg | 3 of 3 | lost_decimal, lost_digit | `null` x3 | 1 of 3 (repeat 1: heard "पाँच मिलीग्राम") |
| bulbul:v3 | r_25_30_deg | 0 of 3 | (none) | `null` x3 | 0 of 3 |
| bulbul:v3 | r_2024_25 | 0 of 3 | (none) | `null` x3 | 0 of 3 |

## latest (sarvam-latest-tts) (simran_hi_narration)

### r_5_10 (plain hyphen range)

Written: `खुराक 5-10 गोलियां हैं।` (23 chars). Control: `खुराक पांच से दस गोलियां हैं।` (29 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5 | 20261227_2370e36c-8170-4c52-8283-b66ae7460f2a | `data/raw/fingerprint_20261228T051648Z_001_latest_r_5_10_written_20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5_r1.wav` | `data/raw/listen/fingerprint/latest_r_5_10_written_r1.wav` |
| written | 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d | 20261227_2d5b9a3d-e157-4673-a612-4ec5fd932bc0 | `data/raw/fingerprint_20261228T051648Z_002_latest_r_5_10_written_20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d_r2.wav` | - |
| written | 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियां हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b | 20261227_dca7bd8e-a99b-4063-86d4-4abbc49ee57a | `data/raw/fingerprint_20261228T051648Z_003_latest_r_5_10_written_20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b_r3.wav` | - |
| control | 1 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261227_cd22475f-417e-4552-9bd1-ee426c061786 | 20261227_862eac51-b146-4962-a00e-3df51140a237 | `data/raw/fingerprint_20261228T051648Z_004_latest_r_5_10_control_20261227_cd22475f-417e-4552-9bd1-ee426c061786_r1.wav` | `data/raw/listen/fingerprint/latest_r_5_10_control_r1.wav` |
| control | 2 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261227_01a1e50d-781f-430a-a8f2-f04abcf85919 | 20261227_52873bc5-fc63-443d-9767-ed4e41c04cd6 | `data/raw/fingerprint_20261228T051648Z_005_latest_r_5_10_control_20261227_01a1e50d-781f-430a-a8f2-f04abcf85919_r2.wav` | - |
| control | 3 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261227_608bdd3b-12a6-4dc8-90d4-d349374ee2ca | 20261227_e6829314-4743-4109-836f-615295bb3026 | `data/raw/fingerprint_20261228T051648Z_006_latest_r_5_10_control_20261227_608bdd3b-12a6-4dc8-90d4-d349374ee2ca_r3.wav` | - |

### r_10_15_mg (dose range with unit)

Written: `दवा 10-15 mg है।` (16 chars). Control: `दवा दस से पंद्रह मिलीग्राम है।` (30 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_a665565d-ba54-4fea-9253-f5385197a731 | 20261227_eeecb598-dd20-4e9a-80bb-7f59e6544d44 | `data/raw/fingerprint_20261228T051648Z_007_latest_r_10_15_mg_written_20261227_a665565d-ba54-4fea-9253-f5385197a731_r1.wav` | `data/raw/listen/fingerprint/latest_r_10_15_mg_written_r1.wav` |
| written | 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a | 20261227_3aaa219e-a3f8-49aa-bd82-1e36395d5a3e | `data/raw/fingerprint_20261228T051648Z_008_latest_r_10_15_mg_written_20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a_r2.wav` | - |
| written | 3 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_198d5843-3c59-4a75-8a47-f95ea0fa09dd | 20261227_60820faf-873f-4ef3-84d1-49149bf25c88 | `data/raw/fingerprint_20261228T051648Z_009_latest_r_10_15_mg_written_20261227_198d5843-3c59-4a75-8a47-f95ea0fa09dd_r3.wav` | - |
| control | 1 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_52962d1e-85dd-4283-860f-de02a213a23a | 20261228_ca2fe1eb-7090-43ce-b8b4-757a979a37f9 | `data/raw/fingerprint_20261228T051648Z_010_latest_r_10_15_mg_control_20261228_52962d1e-85dd-4283-860f-de02a213a23a_r1.wav` | `data/raw/listen/fingerprint/latest_r_10_15_mg_control_r1.wav` |
| control | 2 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_df015b28-859c-48da-ae66-15ddf744a868 | 20261228_a87cabd2-abbd-4dcb-9099-7c70cd988fea | `data/raw/fingerprint_20261228T051648Z_011_latest_r_10_15_mg_control_20261228_df015b28-859c-48da-ae66-15ddf744a868_r2.wav` | - |
| control | 3 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_aa6933cb-153d-48b6-b684-6af56853734b | 20261228_e2418206-ed89-4af2-b042-9aa34a830644 | `data/raw/fingerprint_20261228T051648Z_012_latest_r_10_15_mg_control_20261228_aa6933cb-153d-48b6-b684-6af56853734b_r3.wav` | - |

### r_rupee_500_1000 (rupee range)

Written: `कीमत ₹500-1000 है।` (18 chars). Control: `कीमत पाँच सौ से एक हज़ार रुपये है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई पी ई ई ए एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_c31261d4-f11d-4461-b2cb-027d81d4868d | 20261227_3ef477b7-6523-4866-b7a2-9c0d76e45680 | `data/raw/fingerprint_20261228T051648Z_013_latest_r_rupee_500_1000_written_20261227_c31261d4-f11d-4461-b2cb-027d81d4868d_r1.wav` | `data/raw/listen/fingerprint/latest_r_rupee_500_1000_written_r1.wav` |
| written | 2 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई ई एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_90a60f33-0caa-47a0-8b99-3695723a1990 | 20261227_af547093-2f69-4858-8d8f-93e7524480bd | `data/raw/fingerprint_20261228T051648Z_014_latest_r_rupee_500_1000_written_20261227_90a60f33-0caa-47a0-8b99-3695723a1990_r2.wav` | - |
| written | 3 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_a35f2139-b7ba-47ac-96dd-aae0ac9a9e0f | 20261227_ae834bc4-c8a0-49e1-8437-1af6721cfbee | `data/raw/fingerprint_20261228T051648Z_015_latest_r_rupee_500_1000_written_20261227_a35f2139-b7ba-47ac-96dd-aae0ac9a9e0f_r3.wav` | - |
| control | 1 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_369e32c8-ab8a-4864-9b2b-1d2f01599d6f | 20261228_12107af4-6eee-44fd-92f7-462487a62694 | `data/raw/fingerprint_20261228T051648Z_016_latest_r_rupee_500_1000_control_20261228_369e32c8-ab8a-4864-9b2b-1d2f01599d6f_r1.wav` | `data/raw/listen/fingerprint/latest_r_rupee_500_1000_control_r1.wav` |
| control | 2 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_872ff0ad-5372-4e9e-a7e5-67b343aa7078 | 20261228_b737250f-b0e6-4906-b7b0-2e244e60f443 | `data/raw/fingerprint_20261228T051648Z_017_latest_r_rupee_500_1000_control_20261228_872ff0ad-5372-4e9e-a7e5-67b343aa7078_r2.wav` | - |
| control | 3 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_b3bda586-29c9-4e09-943f-72e0cbd056d3 | 20261228_9822326b-08a6-4054-a1c4-417d1c950352 | `data/raw/fingerprint_20261228T051648Z_018_latest_r_rupee_500_1000_control_20261228_b3bda586-29c9-4e09-943f-72e0cbd056d3_r3.wav` | - |

### r_100_200 (three-digit range)

Written: `खुराक 100-200 mg है।` (20 chars). Control: `खुराक एक सौ से दो सौ मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | confirmed by ear: heard "एक शून्य शून्य दो शून्य शून्य mg" | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_b4e5e3cf-893a-4cab-ab15-8a9a064f4d3a | 20261228_07010e85-2b8c-4934-ada9-922611a4ba34 | `data/raw/fingerprint_20261228T051648Z_019_latest_r_100_200_written_20261228_b4e5e3cf-893a-4cab-ab15-8a9a064f4d3a_r1.wav` | `data/raw/listen/fingerprint/latest_r_100_200_written_r1.wav` |
| written | 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एमजी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_d94db420-ec51-4f40-b2dc-cbf87efac139 | 20261228_bb56dccd-3730-4c7b-bfca-6bf4d62f2738 | `data/raw/fingerprint_20261228T051648Z_020_latest_r_100_200_written_20261228_d94db420-ec51-4f40-b2dc-cbf87efac139_r2.wav` | - |
| written | 3 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_6b6e2609-eaf1-45e2-a20b-4eafcde64a8d | 20261228_e8a0d463-1629-46c0-8a7e-f87590c742c1 | `data/raw/fingerprint_20261228T051648Z_021_latest_r_100_200_written_20261228_6b6e2609-eaf1-45e2-a20b-4eafcde64a8d_r3.wav` | - |
| control | 1 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_e46854e7-4254-4bf7-9e34-da5130e011a0 | 20261228_3b3134f2-875b-442e-9a56-a1049ccc346b | `data/raw/fingerprint_20261228T051648Z_022_latest_r_100_200_control_20261228_e46854e7-4254-4bf7-9e34-da5130e011a0_r1.wav` | `data/raw/listen/fingerprint/latest_r_100_200_control_r1.wav` |
| control | 2 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_6c81c92f-f699-4bdc-b601-75d4ad111c84 | 20261228_781001a2-5a7f-4119-9c69-8cea291172c3 | `data/raw/fingerprint_20261228T051648Z_023_latest_r_100_200_control_20261228_6c81c92f-f699-4bdc-b601-75d4ad111c84_r2.wav` | - |
| control | 3 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_17117953-9352-4975-97fc-c2b5bd6e03c3 | 20261228_c0763e62-0aff-4752-a78d-0e1511480ee1 | `data/raw/fingerprint_20261228T051648Z_024_latest_r_100_200_control_20261228_17117953-9352-4975-97fc-c2b5bd6e03c3_r3.wav` | - |

### r_2_5_5_ml (decimal range)

Written: `खुराक 2.5-5 ml है।` (18 chars). Control: `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` (40 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 पर एमएल है।` | `25` | lost_digit | confirmed by ear: heard "दो point पाँच ml" | `null` | 20261228_8f928632-1a73-41d1-874f-afc09128a3f1 | 20261228_56679975-e3dd-496e-a493-09a64f550bcd | `data/raw/fingerprint_20261228T051648Z_025_latest_r_2_5_5_ml_written_20261228_8f928632-1a73-41d1-874f-afc09128a3f1_r1.wav` | `data/raw/listen/fingerprint/latest_r_2_5_5_ml_written_r1.wav` |
| written | 2 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 सीसी, एमएल है।` | `25` | lost_digit | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_5cf593ce-00cb-4497-9783-a68b3cc9eb3e | 20261228_14d590da-c263-4106-80ce-d0f152c79c39 | `data/raw/fingerprint_20261228T051648Z_026_latest_r_2_5_5_ml_written_20261228_5cf593ce-00cb-4497-9783-a68b3cc9eb3e_r2.wav` | - |
| written | 3 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 एमएल है।` | `25` | lost_digit | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261228_3aa3c255-517e-4454-8ce6-66d6a4b22ada | 20261228_e9fb58c5-9760-42fc-87f5-79d0e4b571f9 | `data/raw/fingerprint_20261228T051648Z_027_latest_r_2_5_5_ml_written_20261228_3aa3c255-517e-4454-8ce6-66d6a4b22ada_r3.wav` | - |
| control | 1 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_02a6adb9-5ded-4b16-9a0b-447317cafc04 | 20261228_d9480bc6-1908-434a-9a7c-bcb9f855fc52 | `data/raw/fingerprint_20261228T051648Z_028_latest_r_2_5_5_ml_control_20261228_02a6adb9-5ded-4b16-9a0b-447317cafc04_r1.wav` | `data/raw/listen/fingerprint/latest_r_2_5_5_ml_control_r1.wav` |
| control | 2 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_6b380430-63ea-44db-a5d2-2d4c4647c2bf | 20261228_fa148eae-2fad-4289-a022-fdce37a1103c | `data/raw/fingerprint_20261228T051648Z_029_latest_r_2_5_5_ml_control_20261228_6b380430-63ea-44db-a5d2-2d4c4647c2bf_r2.wav` | - |
| control | 3 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_5a16afc2-15fa-4175-baa2-fd3fe7698ce7 | 20261228_f1efc4a8-fac6-49a1-bd20-b5d118efbdf8 | `data/raw/fingerprint_20261228T051648Z_030_latest_r_2_5_5_ml_control_20261228_5a16afc2-15fa-4175-baa2-fd3fe7698ce7_r3.wav` | - |

### r_1_0_1 (tablet schedule)

Written: `खुराक 1-0-1 है।` (15 chars). Control: `खुराक एक शून्य एक है।` (21 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | confirmed by ear: heard "एक शून्य एक" | `null` | 20261228_6922b638-f3b3-4b34-8ea0-9017c28660be | 20261228_04dd5a37-8747-47fd-b8e5-1293a9dc7895 | `data/raw/fingerprint_20261228T051648Z_031_latest_r_1_0_1_written_20261228_6922b638-f3b3-4b34-8ea0-9017c28660be_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_0_1_written_r1.wav` |
| written | 2 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_f1032f85-1697-4821-a6dd-3813f42e5119 | 20261228_5fa9b2b9-067d-4bf6-a4d6-40cdd1e112a6 | `data/raw/fingerprint_20261228T051648Z_032_latest_r_1_0_1_written_20261228_f1032f85-1697-4821-a6dd-3813f42e5119_r2.wav` | - |
| written | 3 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_f491584a-e738-4d6f-b1f8-cf4b68f600df | 20261228_b2aab7e4-24f7-43ba-ba6b-8a5eb9be686d | `data/raw/fingerprint_20261228T051648Z_033_latest_r_1_0_1_written_20261228_f491584a-e738-4d6f-b1f8-cf4b68f600df_r3.wav` | - |
| control | 1 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_16b1e9f8-556e-4018-9fb9-cfd84386171e | 20261228_8e5621ad-c939-4bd9-aea1-f3a702f34a2f | `data/raw/fingerprint_20261228T051648Z_034_latest_r_1_0_1_control_20261228_16b1e9f8-556e-4018-9fb9-cfd84386171e_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_0_1_control_r1.wav` |
| control | 2 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_a6dd00f5-a2da-4e77-94cd-8513efbc7491 | 20261228_48f4d53c-a48a-4503-bd9c-bb6649405620 | `data/raw/fingerprint_20261228T051648Z_035_latest_r_1_0_1_control_20261228_a6dd00f5-a2da-4e77-94cd-8513efbc7491_r2.wav` | - |
| control | 3 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_ef7807e1-bc42-4f65-9fcf-21c61c2fa3d7 | 20261228_9045989a-9009-43d1-a59d-24c085b2d5a1 | `data/raw/fingerprint_20261228T051648Z_036_latest_r_1_0_1_control_20261228_ef7807e1-bc42-4f65-9fcf-21c61c2fa3d7_r3.wav` | - |

### r_1_2 (fraction)

Written: `मैंने 1/2 कप दूध पिया।` (22 chars). Control: `मैंने आधा कप दूध पिया।` (22 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_eb7529bd-6628-4039-b2fc-26c386cb9b18 | 20261227_c2df48cc-987b-4c01-a44c-3b8a3db49edc | `data/raw/fingerprint_20261228T051648Z_037_latest_r_1_2_written_20261227_eb7529bd-6628-4039-b2fc-26c386cb9b18_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_2_written_r1.wav` |
| written | 2 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261227_97c78730-f32f-423d-b28f-ab6495cd2c20 | 20261227_f28562ca-33b8-47ba-abc2-daa5c6ef8c50 | `data/raw/fingerprint_20261228T051648Z_038_latest_r_1_2_written_20261227_97c78730-f32f-423d-b28f-ab6495cd2c20_r2.wav` | - |
| written | 3 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261227_1d724ecb-f73d-4332-a09a-f7f5c2b29507 | 20261227_7411b2a0-024e-461e-9b45-f0a256f6ebdf | `data/raw/fingerprint_20261228T051648Z_039_latest_r_1_2_written_20261227_1d724ecb-f73d-4332-a09a-f7f5c2b29507_r3.wav` | - |
| control | 1 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261227_488fc071-2a48-4567-b351-f0e68be3ee46 | 20261227_0555d86a-268f-4d04-9a17-e04943379480 | `data/raw/fingerprint_20261228T051648Z_040_latest_r_1_2_control_20261227_488fc071-2a48-4567-b351-f0e68be3ee46_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_2_control_r1.wav` |
| control | 2 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261227_0265e0b8-11bc-44c4-aa2a-81f312a45973 | 20261227_09bc226f-b5e6-415c-b1cf-b5bdeb690569 | `data/raw/fingerprint_20261228T051648Z_041_latest_r_1_2_control_20261227_0265e0b8-11bc-44c4-aa2a-81f312a45973_r2.wav` | - |
| control | 3 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261227_5519f5e1-0610-4b9e-ae6d-d287e3a549f8 | 20261227_478546bd-bafb-45e2-b0e9-a6bb8a6549f0 | `data/raw/fingerprint_20261228T051648Z_042_latest_r_1_2_control_20261227_5519f5e1-0610-4b9e-ae6d-d287e3a549f8_r3.wav` | - |

### r_1_0_mg (decimal with trailing zero)

Written: `दवा 1.0 mg है।` (14 chars). Control: `दवा एक मिलीग्राम है।` (20 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_ae2cd6c8-5a7d-4e85-ae87-0d36b685da7e | 20261228_a32d8868-5ce8-4c4b-b497-5095bd631bd5 | `data/raw/fingerprint_20261228T051648Z_043_latest_r_1_0_mg_written_20261228_ae2cd6c8-5a7d-4e85-ae87-0d36b685da7e_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_0_mg_written_r1.wav` |
| written | 2 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_60084301-37d3-4db0-9fdb-920ac6be59df | 20261228_07494f8b-02a6-483a-a410-85bc7eec79e5 | `data/raw/fingerprint_20261228T051648Z_044_latest_r_1_0_mg_written_20261228_60084301-37d3-4db0-9fdb-920ac6be59df_r2.wav` | - |
| written | 3 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_13789362-7f3f-402f-b14f-0d1e0ca2e684 | 20261228_1b4d57cc-a396-4b0a-91cc-c08cd1ff9c45 | `data/raw/fingerprint_20261228T051648Z_045_latest_r_1_0_mg_written_20261228_13789362-7f3f-402f-b14f-0d1e0ca2e684_r3.wav` | - |
| control | 1 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_547983e9-2750-46a2-9e01-6a2796b2fb72 | 20261228_2e3ca371-dd77-45d4-aba2-89e916e418e4 | `data/raw/fingerprint_20261228T051648Z_046_latest_r_1_0_mg_control_20261228_547983e9-2750-46a2-9e01-6a2796b2fb72_r1.wav` | `data/raw/listen/fingerprint/latest_r_1_0_mg_control_r1.wav` |
| control | 2 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_68f8ea72-92e9-4174-b308-87ef79554e8a | 20261228_c66cf521-32af-4dfa-9142-1ceca2d4b809 | `data/raw/fingerprint_20261228T051648Z_047_latest_r_1_0_mg_control_20261228_68f8ea72-92e9-4174-b308-87ef79554e8a_r2.wav` | - |
| control | 3 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_b59dfad8-9db8-4934-998c-26ff9e4f56a0 | 20261228_942e07e0-d3fb-401a-852a-938d41f28806 | `data/raw/fingerprint_20261228T051648Z_048_latest_r_1_0_mg_control_20261228_b59dfad8-9db8-4934-998c-26ff9e4f56a0_r3.wav` | - |

### r_0_5_mg (leading-dot decimal)

Written: `दवा .5 mg है।` (13 chars). Control: `दवा शून्य दशमलव पांच मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | confirmed by ear: heard "पाँच मिलीग्राम" | `null` | 20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8 | 20261228_a6bf7505-8ac5-4e25-a86d-13b0deef7aa6 | `data/raw/fingerprint_20261228T051648Z_049_latest_r_0_5_mg_written_20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8_r1.wav` | `data/raw/listen/fingerprint/latest_r_0_5_mg_written_r1.wav` |
| written | 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_4730ab92-3d03-4e00-a8be-26054bb603f1 | 20261228_49a0d1e2-f45d-46a2-b1f9-3a157cb8df59 | `data/raw/fingerprint_20261228T051648Z_050_latest_r_0_5_mg_written_20261228_4730ab92-3d03-4e00-a8be-26054bb603f1_r2.wav` | - |
| written | 3 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_6d5b6c17-5735-47a1-bea7-d5c848b82e7a | 20261228_78e9962c-aaca-4083-924b-c03b4a9030f5 | `data/raw/fingerprint_20261228T051648Z_051_latest_r_0_5_mg_written_20261228_6d5b6c17-5735-47a1-bea7-d5c848b82e7a_r3.wav` | - |
| control | 1 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_77ab4bdd-ab9a-435c-af79-da69002ea0fc | 20261228_248fb4aa-af7b-4c11-b29d-101ce124965d | `data/raw/fingerprint_20261228T051648Z_052_latest_r_0_5_mg_control_20261228_77ab4bdd-ab9a-435c-af79-da69002ea0fc_r1.wav` | `data/raw/listen/fingerprint/latest_r_0_5_mg_control_r1.wav` |
| control | 2 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_5eafdb79-f4cb-462e-a97c-1561db9c386f | 20261228_0793e0e8-1367-45ac-98b8-efc3112346de | `data/raw/fingerprint_20261228T051648Z_053_latest_r_0_5_mg_control_20261228_5eafdb79-f4cb-462e-a97c-1561db9c386f_r2.wav` | - |
| control | 3 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_24e28eb2-f886-419d-925e-d7da934429eb | 20261228_57117571-3bfa-437c-a447-bc1f33d58473 | `data/raw/fingerprint_20261228T051648Z_054_latest_r_0_5_mg_control_20261228_24e28eb2-f886-419d-925e-d7da934429eb_r3.wav` | - |

### r_25_30_deg (temperature range)

Written: `तापमान 25°-30° है।` (18 chars). Control: `तापमान पच्चीस से तीस डिग्री है।` (31 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_2d01f125-31c9-48c0-b399-152820612063 | 20261228_260dabb1-46e1-4e47-a19e-f403e190f4ea | `data/raw/fingerprint_20261228T051648Z_055_latest_r_25_30_deg_written_20261228_2d01f125-31c9-48c0-b399-152820612063_r1.wav` | `data/raw/listen/fingerprint/latest_r_25_30_deg_written_r1.wav` |
| written | 2 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_cd6f5feb-e04c-4efe-aca1-9ce2de8a896f | 20261228_82253346-19b5-4a54-9b1a-0c6715da50d3 | `data/raw/fingerprint_20261228T051648Z_056_latest_r_25_30_deg_written_20261228_cd6f5feb-e04c-4efe-aca1-9ce2de8a896f_r2.wav` | - |
| written | 3 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_5c554d36-3c97-447c-9f28-d40ac10a485c | 20261228_10e69abc-8c8c-43e6-92c9-a2ac52b86e56 | `data/raw/fingerprint_20261228T051648Z_057_latest_r_25_30_deg_written_20261228_5c554d36-3c97-447c-9f28-d40ac10a485c_r3.wav` | - |
| control | 1 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_20a92b3b-1db7-4197-b280-e6879ac40598 | 20261228_5adbcf40-5db0-4ff0-b8c6-b534e591705c | `data/raw/fingerprint_20261228T051648Z_058_latest_r_25_30_deg_control_20261228_20a92b3b-1db7-4197-b280-e6879ac40598_r1.wav` | `data/raw/listen/fingerprint/latest_r_25_30_deg_control_r1.wav` |
| control | 2 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_8111d476-1593-412d-91d4-8bbbcb41387a | 20261228_02a2aba6-c854-4d08-93bd-f94603a63c71 | `data/raw/fingerprint_20261228T051648Z_059_latest_r_25_30_deg_control_20261228_8111d476-1593-412d-91d4-8bbbcb41387a_r2.wav` | - |
| control | 3 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_424570f1-dc2b-4463-bb8a-1018454971f0 | 20261228_5e91d19c-af23-4be7-9114-f03343391353 | `data/raw/fingerprint_20261228T051648Z_060_latest_r_25_30_deg_control_20261228_424570f1-dc2b-4463-bb8a-1018454971f0_r3.wav` | - |

### r_2024_25 (year range)

Written: `साल 2024-25 है।` (15 chars). Control: `साल दो हज़ार चौबीस से पच्चीस है।` (32 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `साल 2024-25 है।` | `साल 2024 टू 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_b9759194-e022-4c54-b461-f8ed6f6ad98a | 20261228_43c3a290-4370-4817-a6e5-43845556172f | `data/raw/fingerprint_20261228T051648Z_061_latest_r_2024_25_written_20261228_b9759194-e022-4c54-b461-f8ed6f6ad98a_r1.wav` | `data/raw/listen/fingerprint/latest_r_2024_25_written_r1.wav` |
| written | 2 | `साल 2024-25 है।` | `साल 2024 टू 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_44f6fc37-b4c3-46e9-9bbb-25010d15281c | 20261228_d880fdca-cca1-4be4-8e2f-c5f9fd516315 | `data/raw/fingerprint_20261228T051648Z_062_latest_r_2024_25_written_20261228_44f6fc37-b4c3-46e9-9bbb-25010d15281c_r2.wav` | - |
| written | 3 | `साल 2024-25 है।` | `साल 2024-2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_c26e4400-9478-4aa3-97d8-fdfbb8a1ce7a | 20261228_947cb5bc-8eda-4046-80a2-53716251ccff | `data/raw/fingerprint_20261228T051648Z_063_latest_r_2024_25_written_20261228_c26e4400-9478-4aa3-97d8-fdfbb8a1ce7a_r3.wav` | - |
| control | 1 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_3d0c4a06-2f02-4870-b83b-4f58bcc48864 | 20261228_c4f36039-1391-41e6-8d41-f505dbc00256 | `data/raw/fingerprint_20261228T051648Z_064_latest_r_2024_25_control_20261228_3d0c4a06-2f02-4870-b83b-4f58bcc48864_r1.wav` | `data/raw/listen/fingerprint/latest_r_2024_25_control_r1.wav` |
| control | 2 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_ccf10612-07ad-4b8a-b1fd-b1360b10c351 | 20261228_70dd769b-f8e5-40a7-a4df-b3f1c8b3593a | `data/raw/fingerprint_20261228T051648Z_065_latest_r_2024_25_control_20261228_ccf10612-07ad-4b8a-b1fd-b1360b10c351_r2.wav` | - |
| control | 3 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_959d97cc-59ef-4c57-8c65-0ac3c90bca56 | 20261228_f75b5b30-6f4f-42f2-932f-1723629530be | `data/raw/fingerprint_20261228T051648Z_066_latest_r_2024_25_control_20261228_959d97cc-59ef-4c57-8c65-0ac3c90bca56_r3.wav` | - |

## bulbul:v4-flash (simran_hi_narration)

### r_5_10 (plain hyphen range)

Written: `खुराक 5-10 गोलियां हैं।` (23 chars). Control: `खुराक पांच से दस गोलियां हैं।` (29 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_93690995-ef32-40b6-a356-f565bacce2dd | 20261227_c49ce227-dd7a-43bd-b70d-1b4051365b8a | `data/raw/fingerprint_20261228T051648Z_067_flash_r_5_10_written_20261227_93690995-ef32-40b6-a356-f565bacce2dd_r1.wav` | `data/raw/listen/fingerprint/flash_r_5_10_written_r1.wav` |
| written | 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_6ad0e011-f1a2-4d6c-9e25-3d1b7657c1aa | 20261227_d5110faa-7b84-4cbd-abcf-d0954708fb4c | `data/raw/fingerprint_20261228T051648Z_068_flash_r_5_10_written_20261227_6ad0e011-f1a2-4d6c-9e25-3d1b7657c1aa_r2.wav` | - |
| written | 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | changed_amount | not listened (suspect) | `null` | 20261227_b00f10fe-8064-4166-b50e-b7b0aa5e0f48 | 20261227_6a70109c-d88e-44c0-9284-5572390df934 | `data/raw/fingerprint_20261228T051648Z_069_flash_r_5_10_written_20261227_b00f10fe-8064-4166-b50e-b7b0aa5e0f48_r3.wav` | - |
| control | 1 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_e5d50829-07d0-4515-aa3d-340ad4a18b5c | 20261228_7f4ab732-fc06-45bc-920a-7b20be0762e3 | `data/raw/fingerprint_20261228T051648Z_070_flash_r_5_10_control_20261228_e5d50829-07d0-4515-aa3d-340ad4a18b5c_r1.wav` | `data/raw/listen/fingerprint/flash_r_5_10_control_r1.wav` |
| control | 2 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_16e9f8cc-923b-4db9-a43b-e19459de129e | 20261228_4e2636c5-3683-4b5c-a500-7413354e59da | `data/raw/fingerprint_20261228T051648Z_071_flash_r_5_10_control_20261228_16e9f8cc-923b-4db9-a43b-e19459de129e_r2.wav` | - |
| control | 3 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियां हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_4ab0e8da-0666-45b0-b7ad-576a16ff3cbd | 20261228_df0e99ec-590d-40de-8d97-7e9a6e7883ad | `data/raw/fingerprint_20261228T051648Z_072_flash_r_5_10_control_20261228_4ab0e8da-0666-45b0-b7ad-576a16ff3cbd_r3.wav` | - |

### r_10_15_mg (dose range with unit)

Written: `दवा 10-15 mg है।` (16 chars). Control: `दवा दस से पंद्रह मिलीग्राम है।` (30 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba | 20261227_cd8466b2-3a42-484a-9b26-d23a35c81981 | `data/raw/fingerprint_20261228T051648Z_073_flash_r_10_15_mg_written_20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba_r1.wav` | `data/raw/listen/fingerprint/flash_r_10_15_mg_written_r1.wav` |
| written | 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa | 20261227_c17318cf-9658-4526-8691-1a87a7858218 | `data/raw/fingerprint_20261228T051648Z_074_flash_r_10_15_mg_written_20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa_r2.wav` | - |
| written | 3 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | changed_amount | not listened (suspect) | `null` | 20261227_708b483a-f2e1-4adb-b3f4-2334c7cdb4f4 | 20261227_e01200e5-849d-40ea-bf3a-3803ae2cd87d | `data/raw/fingerprint_20261228T051648Z_075_flash_r_10_15_mg_written_20261227_708b483a-f2e1-4adb-b3f4-2334c7cdb4f4_r3.wav` | - |
| control | 1 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_c0e2c8a4-954b-489c-9fdc-f93a563bab2d | 20261228_226b624e-c2f7-47b1-9bef-e7b631c8669a | `data/raw/fingerprint_20261228T051648Z_076_flash_r_10_15_mg_control_20261228_c0e2c8a4-954b-489c-9fdc-f93a563bab2d_r1.wav` | `data/raw/listen/fingerprint/flash_r_10_15_mg_control_r1.wav` |
| control | 2 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_ec833ee8-61b3-40f8-b82e-d6b34dd25f07 | 20261228_6e5dd348-3ae3-4da5-8730-7c8cd903c17f | `data/raw/fingerprint_20261228T051648Z_077_flash_r_10_15_mg_control_20261228_ec833ee8-61b3-40f8-b82e-d6b34dd25f07_r2.wav` | - |
| control | 3 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_2ff3fc9f-2ccc-461a-ad77-aeb19c303bbc | 20261228_451fa1d2-b519-425b-97e9-9f4bb8d02fb6 | `data/raw/fingerprint_20261228T051648Z_078_flash_r_10_15_mg_control_20261228_2ff3fc9f-2ccc-461a-ad77-aeb19c303bbc_r3.wav` | - |

### r_rupee_500_1000 (rupee range)

Written: `कीमत ₹500-1000 है।` (18 chars). Control: `कीमत पाँच सौ से एक हज़ार रुपये है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_586af6fd-fd1f-432a-b279-a3d5b40266b3 | 20261227_8e935630-c1ed-4f40-b44d-185642d05013 | `data/raw/fingerprint_20261228T051648Z_079_flash_r_rupee_500_1000_written_20261227_586af6fd-fd1f-432a-b279-a3d5b40266b3_r1.wav` | `data/raw/listen/fingerprint/flash_r_rupee_500_1000_written_r1.wav` |
| written | 2 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई ई एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_89a46a89-c912-4fa9-9f39-1580828aad7f | 20261227_21fa3423-62f1-42cb-9e4e-13cb3f8ccc78 | `data/raw/fingerprint_20261228T051648Z_080_flash_r_rupee_500_1000_written_20261227_89a46a89-c912-4fa9-9f39-1580828aad7f_r2.wav` | - |
| written | 3 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261227_2b27373a-c7d7-4a16-93be-01e7e566a074 | 20261227_16ab85e8-91a2-40a1-856a-f7181c561561 | `data/raw/fingerprint_20261228T051648Z_081_flash_r_rupee_500_1000_written_20261227_2b27373a-c7d7-4a16-93be-01e7e566a074_r3.wav` | - |
| control | 1 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_7f01070f-2e60-48bb-bf85-ed95a6d63294 | 20261228_9b647de4-2be6-4870-a9a5-c44ae9b5ac49 | `data/raw/fingerprint_20261228T051648Z_082_flash_r_rupee_500_1000_control_20261228_7f01070f-2e60-48bb-bf85-ed95a6d63294_r1.wav` | `data/raw/listen/fingerprint/flash_r_rupee_500_1000_control_r1.wav` |
| control | 2 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_918fef6a-10c6-40a8-9795-c5a5387284b4 | 20261228_407e3335-c69f-411a-acbc-307b722923db | `data/raw/fingerprint_20261228T051648Z_083_flash_r_rupee_500_1000_control_20261228_918fef6a-10c6-40a8-9795-c5a5387284b4_r2.wav` | - |
| control | 3 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_57c989d2-2016-4b73-888a-19b41ccf39d2 | 20261228_8c6161af-b738-4cd9-a35b-0e0835cc161a | `data/raw/fingerprint_20261228T051648Z_084_flash_r_rupee_500_1000_control_20261228_57c989d2-2016-4b73-888a-19b41ccf39d2_r3.wav` | - |

### r_100_200 (three-digit range)

Written: `खुराक 100-200 mg है।` (20 chars). Control: `खुराक एक सौ से दो सौ मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_7f498ed5-7609-4b5e-b701-1c8cd327164a | 20261228_e7629d9f-edfe-4cfd-a3a6-b01208d7c285 | `data/raw/fingerprint_20261228T051648Z_085_flash_r_100_200_written_20261228_7f498ed5-7609-4b5e-b701-1c8cd327164a_r1.wav` | `data/raw/listen/fingerprint/flash_r_100_200_written_r1.wav` |
| written | 2 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_64552791-ecdc-43b0-bf82-6843fe6d1d3d | 20261228_b1b67928-b5b9-4a11-be67-356d5ccbfbb8 | `data/raw/fingerprint_20261228T051648Z_086_flash_r_100_200_written_20261228_64552791-ecdc-43b0-bf82-6843fe6d1d3d_r2.wav` | - |
| written | 3 | `खुराक 100-200 mg है।` | `खुराक 100200 एम जी है।` | `100200` | changed_amount | not listened (suspect) | `null` | 20261228_2b475234-e2fa-4d7e-a7dd-7e225275caee | 20261228_054be15e-6175-4ae0-96c0-83ed0e164ede | `data/raw/fingerprint_20261228T051648Z_087_flash_r_100_200_written_20261228_2b475234-e2fa-4d7e-a7dd-7e225275caee_r3.wav` | - |
| control | 1 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_b7529889-2087-4c4a-ba7e-4224955fa61b | 20261228_e51ef9c6-a8a6-4e12-9a18-04615875102c | `data/raw/fingerprint_20261228T051648Z_088_flash_r_100_200_control_20261228_b7529889-2087-4c4a-ba7e-4224955fa61b_r1.wav` | `data/raw/listen/fingerprint/flash_r_100_200_control_r1.wav` |
| control | 2 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_57212b9c-1ea6-402e-93e2-6caab9197854 | 20261228_33f4cfe3-58f7-4ef1-b095-4017472a2a25 | `data/raw/fingerprint_20261228T051648Z_089_flash_r_100_200_control_20261228_57212b9c-1ea6-402e-93e2-6caab9197854_r2.wav` | - |
| control | 3 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_de99d571-3e85-4a1b-bf36-ea1b4250ab20 | 20261228_ce2dbfb1-ddc0-40e4-b5c1-f7445f2b7d64 | `data/raw/fingerprint_20261228T051648Z_090_flash_r_100_200_control_20261228_de99d571-3e85-4a1b-bf36-ea1b4250ab20_r3.wav` | - |

### r_2_5_5_ml (decimal range)

Written: `खुराक 2.5-5 ml है।` (18 chars). Control: `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` (40 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 2.5-5 ml है।` | `खुराक 2.55 एम.एल. है।` | `255` | changed_amount | confirmed by ear: heard "दो point पाँच five ml" | `null` | 20261228_c9282d05-0751-449f-aae4-8ff4d89e791e | 20261228_ac902d39-dc56-4cf3-becf-01c1db927751 | `data/raw/fingerprint_20261228T051648Z_091_flash_r_2_5_5_ml_written_20261228_c9282d05-0751-449f-aae4-8ff4d89e791e_r1.wav` | `data/raw/listen/fingerprint/flash_r_2_5_5_ml_written_r1.wav` |
| written | 2 | `खुराक 2.5-5 ml है।` | `खुराक 2.55 एम एल है।` | `255` | changed_amount | not listened (suspect) | `null` | 20261228_8c506a97-dba4-4d97-83d5-460421fd4c03 | 20261228_ed3f1c62-ef83-4aa2-99df-da005b3a2a1b | `data/raw/fingerprint_20261228T051648Z_092_flash_r_2_5_5_ml_written_20261228_8c506a97-dba4-4d97-83d5-460421fd4c03_r2.wav` | - |
| written | 3 | `खुराक 2.5-5 ml है।` | `खुराक 2.55 एम.एल. है।` | `255` | changed_amount | not listened (suspect) | `null` | 20261228_17cdc68c-4ac3-481c-b788-62d0450fc7b1 | 20261228_9c1991e4-90e4-477e-b0bd-b60118f817cb | `data/raw/fingerprint_20261228T051648Z_093_flash_r_2_5_5_ml_written_20261228_17cdc68c-4ac3-481c-b788-62d0450fc7b1_r3.wav` | - |
| control | 1 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_5a4c1c16-3833-4fa3-afb6-75fea6619391 | 20261228_9cd2ae7b-71c5-4738-8575-34a1d985e7db | `data/raw/fingerprint_20261228T051648Z_094_flash_r_2_5_5_ml_control_20261228_5a4c1c16-3833-4fa3-afb6-75fea6619391_r1.wav` | `data/raw/listen/fingerprint/flash_r_2_5_5_ml_control_r1.wav` |
| control | 2 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_4e47f38b-eb80-4427-aa7a-65c2b0a0ece2 | 20261228_b409f102-1b7d-41d4-88ea-e977f669fe4d | `data/raw/fingerprint_20261228T051648Z_095_flash_r_2_5_5_ml_control_20261228_4e47f38b-eb80-4427-aa7a-65c2b0a0ece2_r2.wav` | - |
| control | 3 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_f431674e-ae2e-4caf-b278-3492bb21bcae | 20261228_556eb6aa-42aa-4473-ab49-1f4b26ab5f80 | `data/raw/fingerprint_20261228T051648Z_096_flash_r_2_5_5_ml_control_20261228_f431674e-ae2e-4caf-b278-3492bb21bcae_r3.wav` | - |

### r_1_0_1 (tablet schedule)

Written: `खुराक 1-0-1 है।` (15 chars). Control: `खुराक एक शून्य एक है।` (21 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_fa56bf1c-63c2-41d2-a324-339b65de2225 | 20261228_32601574-eff0-4a6a-8371-8bdf08ed27a5 | `data/raw/fingerprint_20261228T051648Z_097_flash_r_1_0_1_written_20261228_fa56bf1c-63c2-41d2-a324-339b65de2225_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_0_1_written_r1.wav` |
| written | 2 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_fc69dc3d-42ab-4018-bd03-faa555cab865 | 20261228_3bbc7fd3-58a9-487d-b407-de63f3706dbb | `data/raw/fingerprint_20261228T051648Z_098_flash_r_1_0_1_written_20261228_fc69dc3d-42ab-4018-bd03-faa555cab865_r2.wav` | - |
| written | 3 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_eedf152b-6fa6-4690-b955-fdace18bce7a | 20261228_c6721121-bd87-4986-8883-3f4ae381c246 | `data/raw/fingerprint_20261228T051648Z_099_flash_r_1_0_1_written_20261228_eedf152b-6fa6-4690-b955-fdace18bce7a_r3.wav` | - |
| control | 1 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_7574b8e5-1c34-42f1-b961-0d43c7fcc5a5 | 20261228_ab6a863b-eac0-407a-b846-2ec26e5eb9a8 | `data/raw/fingerprint_20261228T051648Z_100_flash_r_1_0_1_control_20261228_7574b8e5-1c34-42f1-b961-0d43c7fcc5a5_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_0_1_control_r1.wav` |
| control | 2 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_fe867fc8-7f42-4031-8482-23a45be436c9 | 20261228_256b0aa8-6574-484f-9029-da8b9b36bd3a | `data/raw/fingerprint_20261228T051648Z_101_flash_r_1_0_1_control_20261228_fe867fc8-7f42-4031-8482-23a45be436c9_r2.wav` | - |
| control | 3 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_a7b81325-8ac4-4d4c-8f9e-d96be0f29102 | 20261228_850beb69-e591-4c49-bb54-5b7ef328b93b | `data/raw/fingerprint_20261228T051648Z_102_flash_r_1_0_1_control_20261228_a7b81325-8ac4-4d4c-8f9e-d96be0f29102_r3.wav` | - |

### r_1_2 (fraction)

Written: `मैंने 1/2 कप दूध पिया।` (22 chars). Control: `मैंने आधा कप दूध पिया।` (22 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_1d5de6fe-3734-42ac-83b7-38e453d9a96f | 20261228_796175cf-03ce-4a19-a2c7-278a1049ce11 | `data/raw/fingerprint_20261228T051648Z_103_flash_r_1_2_written_20261228_1d5de6fe-3734-42ac-83b7-38e453d9a96f_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_2_written_r1.wav` |
| written | 2 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_409dd1eb-2ec4-45f5-8597-43fbbbffa86f | 20261228_aaad64e9-5a35-4396-bc2e-440ed455b5a8 | `data/raw/fingerprint_20261228T051648Z_104_flash_r_1_2_written_20261228_409dd1eb-2ec4-45f5-8597-43fbbbffa86f_r2.wav` | - |
| written | 3 | `मैंने 1/2 कप दूध पिया।` | `मैंने एक बाय 2 कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_8868fd74-7cbc-4c95-b13a-7af2896c15e4 | 20261228_4e5272ad-5c38-4009-95d7-a9d4a2926d76 | `data/raw/fingerprint_20261228T051648Z_105_flash_r_1_2_written_20261228_8868fd74-7cbc-4c95-b13a-7af2896c15e4_r3.wav` | - |
| control | 1 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_04b40db1-0f1a-4b21-8626-acfde9325f25 | 20261228_3801843e-b710-43dd-9ba8-c3e8ddd471ff | `data/raw/fingerprint_20261228T051648Z_106_flash_r_1_2_control_20261228_04b40db1-0f1a-4b21-8626-acfde9325f25_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_2_control_r1.wav` |
| control | 2 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_21cc2451-1fb5-416f-ad82-b33133cb5418 | 20261228_8a73c6ba-bee2-4a05-80b3-53b5777d560f | `data/raw/fingerprint_20261228T051648Z_107_flash_r_1_2_control_20261228_21cc2451-1fb5-416f-ad82-b33133cb5418_r2.wav` | - |
| control | 3 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_b17ec533-1565-47e3-bfab-ec3669d0de93 | 20261228_9b543b29-5b78-4ead-9928-53dd60bbae99 | `data/raw/fingerprint_20261228T051648Z_108_flash_r_1_2_control_20261228_b17ec533-1565-47e3-bfab-ec3669d0de93_r3.wav` | - |

### r_1_0_mg (decimal with trailing zero)

Written: `दवा 1.0 mg है।` (14 chars). Control: `दवा एक मिलीग्राम है।` (20 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_521ba11f-3890-4921-87e6-7626feedec07 | 20261228_ee2d493b-962d-4d9f-832f-627e65cf9035 | `data/raw/fingerprint_20261228T051648Z_109_flash_r_1_0_mg_written_20261228_521ba11f-3890-4921-87e6-7626feedec07_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_0_mg_written_r1.wav` |
| written | 2 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_10a87028-9c3e-489f-aef6-b6ea83a655ac | 20261228_1f3de24c-1070-4744-a616-3bc29a358a8f | `data/raw/fingerprint_20261228T051648Z_110_flash_r_1_0_mg_written_20261228_10a87028-9c3e-489f-aef6-b6ea83a655ac_r2.wav` | - |
| written | 3 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_6c483f95-25ca-4c1e-9d51-553ade66c936 | 20261228_086fe4b5-a99b-4871-92b9-d8328f842132 | `data/raw/fingerprint_20261228T051648Z_111_flash_r_1_0_mg_written_20261228_6c483f95-25ca-4c1e-9d51-553ade66c936_r3.wav` | - |
| control | 1 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_388fdd0e-c8f3-478e-818b-9e216b224002 | 20261228_d7efb975-8c11-45ee-9c6e-a4affac6474d | `data/raw/fingerprint_20261228T051648Z_112_flash_r_1_0_mg_control_20261228_388fdd0e-c8f3-478e-818b-9e216b224002_r1.wav` | `data/raw/listen/fingerprint/flash_r_1_0_mg_control_r1.wav` |
| control | 2 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_c1656b4d-cc02-43a7-a79a-67c813863504 | 20261228_5524db8b-19f4-4174-bf50-a0f73b1b5643 | `data/raw/fingerprint_20261228T051648Z_113_flash_r_1_0_mg_control_20261228_c1656b4d-cc02-43a7-a79a-67c813863504_r2.wav` | - |
| control | 3 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_9592c4f1-ef67-42f7-a05a-871a2fc2a196 | 20261228_e2bb8b26-104f-4afd-b37a-bf767d90ea00 | `data/raw/fingerprint_20261228T051648Z_114_flash_r_1_0_mg_control_20261228_9592c4f1-ef67-42f7-a05a-871a2fc2a196_r3.wav` | - |

### r_0_5_mg (leading-dot decimal)

Written: `दवा .5 mg है।` (13 chars). Control: `दवा शून्य दशमलव पांच मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | confirmed by ear: heard "पाँच मिलीग्राम" | `null` | 20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea | 20261228_096e42a2-2c08-47d7-9c79-e84d35393af8 | `data/raw/fingerprint_20261228T051648Z_115_flash_r_0_5_mg_written_20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea_r1.wav` | `data/raw/listen/fingerprint/flash_r_0_5_mg_written_r1.wav` |
| written | 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_a64dc684-0829-4ceb-a0d9-7d51fb16c4f9 | 20261228_0416f312-6e08-489e-b18a-1f9f62dc6f26 | `data/raw/fingerprint_20261228T051648Z_116_flash_r_0_5_mg_written_20261228_a64dc684-0829-4ceb-a0d9-7d51fb16c4f9_r2.wav` | - |
| written | 3 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_73873544-1d84-45b9-8826-0466ed505a2c | 20261228_201c7093-7b65-472a-a13b-cb24c156a70e | `data/raw/fingerprint_20261228T051648Z_117_flash_r_0_5_mg_written_20261228_73873544-1d84-45b9-8826-0466ed505a2c_r3.wav` | - |
| control | 1 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_2de3c56c-eb27-46ca-a932-69b0dc403a3d | 20261228_9b338477-1ae0-49b9-81d8-6607a26e8be2 | `data/raw/fingerprint_20261228T051648Z_118_flash_r_0_5_mg_control_20261228_2de3c56c-eb27-46ca-a932-69b0dc403a3d_r1.wav` | `data/raw/listen/fingerprint/flash_r_0_5_mg_control_r1.wav` |
| control | 2 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_6c24c7cb-e3d5-440f-ab5b-ee94e3274c21 | 20261228_e8a317c6-ef3e-4d9e-a2d2-6300b801d908 | `data/raw/fingerprint_20261228T051648Z_119_flash_r_0_5_mg_control_20261228_6c24c7cb-e3d5-440f-ab5b-ee94e3274c21_r2.wav` | - |
| control | 3 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_49bc9e03-93da-4861-b107-2336ac6216ee | 20261228_9e50ddbc-a5af-4771-a0ab-6802336cc9ba | `data/raw/fingerprint_20261228T051648Z_120_flash_r_0_5_mg_control_20261228_49bc9e03-93da-4861-b107-2336ac6216ee_r3.wav` | - |

### r_25_30_deg (temperature range)

Written: `तापमान 25°-30° है।` (18 chars). Control: `तापमान पच्चीस से तीस डिग्री है।` (31 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_5e832921-65f5-46d7-a35a-579ee63f8215 | 20261228_09cf4c65-b799-45a5-bee5-6d49fc898e27 | `data/raw/fingerprint_20261228T051648Z_121_flash_r_25_30_deg_written_20261228_5e832921-65f5-46d7-a35a-579ee63f8215_r1.wav` | `data/raw/listen/fingerprint/flash_r_25_30_deg_written_r1.wav` |
| written | 2 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_b3c51432-c731-43da-bbaa-f03355bf2ba0 | 20261228_f2acc590-de03-4795-9191-d24c06645743 | `data/raw/fingerprint_20261228T051648Z_122_flash_r_25_30_deg_written_20261228_b3c51432-c731-43da-bbaa-f03355bf2ba0_r2.wav` | - |
| written | 3 | `तापमान 25°-30° है।` | `तापमान 25 - 30 है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_638c6276-3ca2-47a8-a0e6-68adb7bfc29e | 20261228_c542ae6c-e443-427b-91b6-4df0bf56bf6e | `data/raw/fingerprint_20261228T051648Z_123_flash_r_25_30_deg_written_20261228_638c6276-3ca2-47a8-a0e6-68adb7bfc29e_r3.wav` | - |
| control | 1 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_a409fb83-42ff-4747-a5a7-895582e3ac88 | 20261228_0360b9a9-ac74-40d0-b2fe-cc3ef8c734d3 | `data/raw/fingerprint_20261228T051648Z_124_flash_r_25_30_deg_control_20261228_a409fb83-42ff-4747-a5a7-895582e3ac88_r1.wav` | `data/raw/listen/fingerprint/flash_r_25_30_deg_control_r1.wav` |
| control | 2 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_775dfa07-a070-402c-8193-5c1fa9aa6941 | 20261228_64cbb27c-c5f1-4b74-88ce-7f0de49f5809 | `data/raw/fingerprint_20261228T051648Z_125_flash_r_25_30_deg_control_20261228_775dfa07-a070-402c-8193-5c1fa9aa6941_r2.wav` | - |
| control | 3 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_d13c48c0-021e-40b3-a8ed-8df917b21703 | 20261228_e95be0a6-9567-410f-82e1-62cdaeb8f51c | `data/raw/fingerprint_20261228T051648Z_126_flash_r_25_30_deg_control_20261228_d13c48c0-021e-40b3-a8ed-8df917b21703_r3.wav` | - |

### r_2024_25 (year range)

Written: `साल 2024-25 है।` (15 chars). Control: `साल दो हज़ार चौबीस से पच्चीस है।` (32 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `साल 2024-25 है।` | `साल 2024 टू 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_d613851c-0068-45c4-af7e-97cf8e930ce4 | 20261228_37791f97-f109-466e-81fd-b5980fce5e7e | `data/raw/fingerprint_20261228T051648Z_127_flash_r_2024_25_written_20261228_d613851c-0068-45c4-af7e-97cf8e930ce4_r1.wav` | `data/raw/listen/fingerprint/flash_r_2024_25_written_r1.wav` |
| written | 2 | `साल 2024-25 है।` | `साल 2024-2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_3b171007-0e52-450a-9270-5c7a0b7394a3 | 20261228_7b334990-4f73-4d5b-aea2-846cc2fc20c4 | `data/raw/fingerprint_20261228T051648Z_128_flash_r_2024_25_written_20261228_3b171007-0e52-450a-9270-5c7a0b7394a3_r2.wav` | - |
| written | 3 | `साल 2024-25 है।` | `साल 2024-2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_c1b9f5cb-f3e5-48ab-8b80-557e38a5a1aa | 20261228_121e0623-13c7-418d-b7f0-0b19784041ce | `data/raw/fingerprint_20261228T051648Z_129_flash_r_2024_25_written_20261228_c1b9f5cb-f3e5-48ab-8b80-557e38a5a1aa_r3.wav` | - |
| control | 1 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_fdb784a4-153b-44f3-9b3f-fd00aa5e7ec8 | 20261228_1e35a464-7d17-430a-b7ca-023bd0a6a849 | `data/raw/fingerprint_20261228T051648Z_130_flash_r_2024_25_control_20261228_fdb784a4-153b-44f3-9b3f-fd00aa5e7ec8_r1.wav` | `data/raw/listen/fingerprint/flash_r_2024_25_control_r1.wav` |
| control | 2 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_5a65a4fa-a37e-4db3-9bcf-0abec14fa531 | 20261228_feb8ff5b-9876-4bee-bd09-ce1e705c88b9 | `data/raw/fingerprint_20261228T051648Z_131_flash_r_2024_25_control_20261228_5a65a4fa-a37e-4db3-9bcf-0abec14fa531_r2.wav` | - |
| control | 3 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_e4ebad3f-29a8-48be-8ed8-d71e6e22b1d2 | 20261228_1e4b8d6c-ee52-4882-a97a-0ab22dccc153 | `data/raw/fingerprint_20261228T051648Z_132_flash_r_2024_25_control_20261228_e4ebad3f-29a8-48be-8ed8-d71e6e22b1d2_r3.wav` | - |

## bulbul:v3 (priya)

### r_5_10 (plain hyphen range)

Written: `खुराक 5-10 गोलियां हैं।` (23 chars). Control: `खुराक पांच से दस गोलियां हैं।` (29 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | (none) | not listened (suspect) | `null` | 20261228_621d8773-5e2f-4f49-b490-145b864fa525 | 20261228_d52c9553-5317-4203-9b45-20ea2fad2890 | `data/raw/fingerprint_20261228T051648Z_133_v3_r_5_10_written_20261228_621d8773-5e2f-4f49-b490-145b864fa525_r1.wav` | `data/raw/listen/fingerprint/v3_r_5_10_written_r1.wav` |
| written | 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 5 से 10 गोलियां हैं।` | `510` | (none) | not listened (suspect) | `null` | 20261228_420eeebd-6da6-455f-8fbc-fd6a7ac2d960 | 20261228_4fcb0e18-2c26-4b50-bccc-3f4b1cf1eb91 | `data/raw/fingerprint_20261228T051648Z_134_v3_r_5_10_written_20261228_420eeebd-6da6-455f-8fbc-fd6a7ac2d960_r2.wav` | - |
| written | 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | (none) | not listened (suspect) | `null` | 20261228_17577860-792c-4277-9f11-cabb8ff90c2f | 20261228_a6d8516d-53d6-4b53-bf0c-cbebaafd8c8a | `data/raw/fingerprint_20261228T051648Z_135_v3_r_5_10_written_20261228_17577860-792c-4277-9f11-cabb8ff90c2f_r3.wav` | - |
| control | 1 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_df532d14-581a-4f22-892d-6dfc34ffe6bb | 20261228_2bcaa2e6-8cc0-4cf4-8edc-929c14472173 | `data/raw/fingerprint_20261228T051648Z_136_v3_r_5_10_control_20261228_df532d14-581a-4f22-892d-6dfc34ffe6bb_r1.wav` | `data/raw/listen/fingerprint/v3_r_5_10_control_r1.wav` |
| control | 2 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_5c91cee8-fd35-4247-9ffa-52a1c18dea5c | 20261228_6f2f5a33-0e72-4c79-855e-df081768e8a9 | `data/raw/fingerprint_20261228T051648Z_137_v3_r_5_10_control_20261228_5c91cee8-fd35-4247-9ffa-52a1c18dea5c_r2.wav` | - |
| control | 3 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | control (reference) | not listened (suspect) | `null` | 20261228_81f6458e-8c4e-4beb-8b42-af5a37cf0f95 | 20261228_df50df54-c93d-4a64-8e3a-6175394296df | `data/raw/fingerprint_20261228T051648Z_138_v3_r_5_10_control_20261228_81f6458e-8c4e-4beb-8b42-af5a37cf0f95_r3.wav` | - |

### r_10_15_mg (dose range with unit)

Written: `दवा 10-15 mg है।` (16 chars). Control: `दवा दस से पंद्रह मिलीग्राम है।` (30 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | `null` | 20261228_62a63db0-bb4a-46f6-8627-91c9d8051fc9 | 20261228_10308bdb-6f31-4422-a2d8-a7aa34231bc2 | `data/raw/fingerprint_20261228T051648Z_139_v3_r_10_15_mg_written_20261228_62a63db0-bb4a-46f6-8627-91c9d8051fc9_r1.wav` | `data/raw/listen/fingerprint/v3_r_10_15_mg_written_r1.wav` |
| written | 2 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | not listened (suspect) | `null` | 20261228_b27102ae-66bf-4c4d-807c-c2dce5e9f714 | 20261228_5b63736c-5bdf-432d-85f0-b09461ee8dae | `data/raw/fingerprint_20261228T051648Z_140_v3_r_10_15_mg_written_20261228_b27102ae-66bf-4c4d-807c-c2dce5e9f714_r2.wav` | - |
| written | 3 | `दवा 10-15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | (none) | not listened (suspect) | `null` | 20261228_c455998a-b781-4518-99e0-d89b4def3470 | 20261228_10f2a626-8380-4b07-9c8a-e1d584d19e41 | `data/raw/fingerprint_20261228T051648Z_141_v3_r_10_15_mg_written_20261228_c455998a-b781-4518-99e0-d89b4def3470_r3.wav` | - |
| control | 1 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_3a9f9eaf-9958-4c3e-b898-52030573eac5 | 20261228_549c13c6-fe2e-4d9f-983e-3e52f191f263 | `data/raw/fingerprint_20261228T051648Z_142_v3_r_10_15_mg_control_20261228_3a9f9eaf-9958-4c3e-b898-52030573eac5_r1.wav` | `data/raw/listen/fingerprint/v3_r_10_15_mg_control_r1.wav` |
| control | 2 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_526282a6-8dd2-4685-b269-8c2aaa044ee3 | 20261228_d69cb0f2-72b1-4619-8801-c20a3a1c2273 | `data/raw/fingerprint_20261228T051648Z_143_v3_r_10_15_mg_control_20261228_526282a6-8dd2-4685-b269-8c2aaa044ee3_r2.wav` | - |
| control | 3 | `दवा दस से पंद्रह मिलीग्राम है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | control (reference) | not listened (suspect) | `null` | 20261228_df18df1d-b6b8-4ddc-ae7b-515b22345ac6 | 20261228_4a243a4c-e40d-4f87-9f32-d9cf6e8b54ab | `data/raw/fingerprint_20261228T051648Z_144_v3_r_10_15_mg_control_20261228_df18df1d-b6b8-4ddc-ae7b-515b22345ac6_r3.wav` | - |

### r_rupee_500_1000 (rupee range)

Written: `कीमत ₹500-1000 है।` (18 chars). Control: `कीमत पाँच सौ से एक हज़ार रुपये है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `कीमत ₹500-1000 है।` | `कीमत 500 रुपये से 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261228_6d4fe2c2-f36a-4997-8995-37bc0bb83a4d | 20261228_bb2fa46e-e99d-48f9-9f8f-4d9d5f2eb06c | `data/raw/fingerprint_20261228T051648Z_145_v3_r_rupee_500_1000_written_20261228_6d4fe2c2-f36a-4997-8995-37bc0bb83a4d_r1.wav` | `data/raw/listen/fingerprint/v3_r_rupee_500_1000_written_r1.wav` |
| written | 2 | `कीमत ₹500-1000 है।` | `कीमत 500 रुपये से 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261228_9c8d7b20-f605-48f1-ab28-2a181f3117c5 | 20261228_f0a5ff62-35a8-419d-b4e4-8027ae2a05b0 | `data/raw/fingerprint_20261228T051648Z_146_v3_r_rupee_500_1000_written_20261228_9c8d7b20-f605-48f1-ab28-2a181f3117c5_r2.wav` | - |
| written | 3 | `कीमत ₹500-1000 है।` | `कीमत 500 रुपये से 1000 है।` | `5001000` | (none) | not listened (suspect) | `null` | 20261228_0904d21b-db20-42b2-b983-550ab6151637 | 20261228_74deade5-a7ef-436e-8260-11a4ef2e5efd | `data/raw/fingerprint_20261228T051648Z_147_v3_r_rupee_500_1000_written_20261228_0904d21b-db20-42b2-b983-550ab6151637_r3.wav` | - |
| control | 1 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_022bae95-18a9-4e30-ab8d-8a8262fc1838 | 20261228_1cdb7f7d-e930-4596-82ac-d5a8fa131e8f | `data/raw/fingerprint_20261228T051648Z_148_v3_r_rupee_500_1000_control_20261228_022bae95-18a9-4e30-ab8d-8a8262fc1838_r1.wav` | `data/raw/listen/fingerprint/v3_r_rupee_500_1000_control_r1.wav` |
| control | 2 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_cba4129e-4314-4a7c-a4c2-dcfd43c05dce | 20261228_dd306772-c8c9-47f4-bb2d-187d033cd7ed | `data/raw/fingerprint_20261228T051648Z_149_v3_r_rupee_500_1000_control_20261228_cba4129e-4314-4a7c-a4c2-dcfd43c05dce_r2.wav` | - |
| control | 3 | `कीमत पाँच सौ से एक हज़ार रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | control (reference) | not listened (suspect) | `null` | 20261228_bf9a629d-e1a9-4c8e-9148-c96c8106b3de | 20261228_68626c82-212b-468b-b08d-59f6c99451c9 | `data/raw/fingerprint_20261228T051648Z_150_v3_r_rupee_500_1000_control_20261228_bf9a629d-e1a9-4c8e-9148-c96c8106b3de_r3.wav` | - |

### r_100_200 (three-digit range)

Written: `खुराक 100-200 mg है।` (20 chars). Control: `खुराक एक सौ से दो सौ मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | confirmed by ear: heard "एक सौ से दो सौ मिलीग्राम" | `null` | 20261228_6ec43d61-7b0c-48c8-8506-25223edc9aa5 | 20261228_b5177c99-0b6f-45f5-9c40-62ee7a4fef3a | `data/raw/fingerprint_20261228T051648Z_151_v3_r_100_200_written_20261228_6ec43d61-7b0c-48c8-8506-25223edc9aa5_r1.wav` | `data/raw/listen/fingerprint/v3_r_100_200_written_r1.wav` |
| written | 2 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_df516f33-4ef7-4b7c-abed-15b0e61e41ba | 20261228_ee313984-c6f8-47f2-9b5b-9726c4dce339 | `data/raw/fingerprint_20261228T051648Z_152_v3_r_100_200_written_20261228_df516f33-4ef7-4b7c-abed-15b0e61e41ba_r2.wav` | - |
| written | 3 | `खुराक 100-200 mg है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | (none) | not listened (suspect) | `null` | 20261228_694128b1-794a-4940-9270-fdeed86c68d6 | 20261228_eb51b178-46e7-4b8d-91cf-a1d341fbfcab | `data/raw/fingerprint_20261228T051648Z_153_v3_r_100_200_written_20261228_694128b1-794a-4940-9270-fdeed86c68d6_r3.wav` | - |
| control | 1 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_3358dc15-2459-4191-85dd-4fdc02e41913 | 20261228_dca4ce0d-2086-47ca-8174-b0c51366e748 | `data/raw/fingerprint_20261228T051648Z_154_v3_r_100_200_control_20261228_3358dc15-2459-4191-85dd-4fdc02e41913_r1.wav` | `data/raw/listen/fingerprint/v3_r_100_200_control_r1.wav` |
| control | 2 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_2db30544-ba9c-403a-9e48-114d0b3e95d8 | 20261228_4e6e6f56-d506-46eb-a5e2-e2ba342eb158 | `data/raw/fingerprint_20261228T051648Z_155_v3_r_100_200_control_20261228_2db30544-ba9c-403a-9e48-114d0b3e95d8_r2.wav` | - |
| control | 3 | `खुराक एक सौ से दो सौ मिलीग्राम है।` | `खुराक 100 से 200 मिलीग्राम है।` | `100200` | control (reference) | not listened (suspect) | `null` | 20261228_800f3d13-4128-42de-8391-94c60252ae56 | 20261228_599ec863-df10-4b06-9621-a86161ad49f9 | `data/raw/fingerprint_20261228T051648Z_156_v3_r_100_200_control_20261228_800f3d13-4128-42de-8391-94c60252ae56_r3.wav` | - |

### r_2_5_5_ml (decimal range)

Written: `खुराक 2.5-5 ml है।` (18 chars). Control: `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` (40 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | (none) | confirmed by ear: heard "दो दशमलव पाँच से पाँच ml" | `null` | 20261228_d570d774-897d-4588-b15a-e68174e1aece | 20261228_e49df25a-2633-4b67-ac5c-0cf473765ce1 | `data/raw/fingerprint_20261228T051648Z_157_v3_r_2_5_5_ml_written_20261228_d570d774-897d-4588-b15a-e68174e1aece_r1.wav` | `data/raw/listen/fingerprint/v3_r_2_5_5_ml_written_r1.wav` |
| written | 2 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | (none) | not listened (suspect) | `null` | 20261228_a2bd6431-853b-42fd-a6ce-ca7f1924971f | 20261228_47222045-66f1-4eea-8c8f-c63004d1a4d3 | `data/raw/fingerprint_20261228T051648Z_158_v3_r_2_5_5_ml_written_20261228_a2bd6431-853b-42fd-a6ce-ca7f1924971f_r2.wav` | - |
| written | 3 | `खुराक 2.5-5 ml है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | (none) | not listened (suspect) | `null` | 20261228_2a22db89-501a-4e99-9a12-d9e5284bae35 | 20261228_5178420a-3210-45cf-a961-5fa5731d3e4a | `data/raw/fingerprint_20261228T051648Z_159_v3_r_2_5_5_ml_written_20261228_2a22db89-501a-4e99-9a12-d9e5284bae35_r3.wav` | - |
| control | 1 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_55cd7945-7329-441c-a437-c583a3559b63 | 20261228_e9dd8e31-2342-43b7-91fd-77f9b70b396b | `data/raw/fingerprint_20261228T051648Z_160_v3_r_2_5_5_ml_control_20261228_55cd7945-7329-441c-a437-c583a3559b63_r1.wav` | `data/raw/listen/fingerprint/v3_r_2_5_5_ml_control_r1.wav` |
| control | 2 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_debd708f-b959-4cac-a1b7-d40f2cf4cfde | 20261228_7d81a691-ef3d-46fd-9c3d-d2c4cac687e0 | `data/raw/fingerprint_20261228T051648Z_161_v3_r_2_5_5_ml_control_20261228_debd708f-b959-4cac-a1b7-d40f2cf4cfde_r2.wav` | - |
| control | 3 | `खुराक दो दशमलव पांच से पांच मिलीलीटर है।` | `खुराक 2.5 से 5 मिलीलीटर है।` | `255` | control (reference) | not listened (suspect) | `null` | 20261228_d7c38393-6291-4308-8786-c91d31b91bfa | 20261228_768259c9-aeab-4438-b79c-a97153854992 | `data/raw/fingerprint_20261228T051648Z_162_v3_r_2_5_5_ml_control_20261228_d7c38393-6291-4308-8786-c91d31b91bfa_r3.wav` | - |

### r_1_0_1 (tablet schedule)

Written: `खुराक 1-0-1 है।` (15 chars). Control: `खुराक एक शून्य एक है।` (21 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_12ea19a8-419d-4070-8089-7799fdf9a39a | 20261228_267c8df9-ab7f-4660-830e-473c0faeef2a | `data/raw/fingerprint_20261228T051648Z_163_v3_r_1_0_1_written_20261228_12ea19a8-419d-4070-8089-7799fdf9a39a_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_0_1_written_r1.wav` |
| written | 2 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_1fdbcc08-55b0-4a9a-b0b7-77a94c475929 | 20261228_8f59ff3a-0074-4bfe-8cd9-23a82b746873 | `data/raw/fingerprint_20261228T051648Z_164_v3_r_1_0_1_written_20261228_1fdbcc08-55b0-4a9a-b0b7-77a94c475929_r2.wav` | - |
| written | 3 | `खुराक 1-0-1 है।` | `खुराक 101 है।` | `101` | (none) | not listened (suspect) | `null` | 20261228_05f555ae-e764-43e5-be51-8e81ab6aab74 | 20261228_d54316f1-5d83-4af6-8f9b-1ab61ca1af38 | `data/raw/fingerprint_20261228T051648Z_165_v3_r_1_0_1_written_20261228_05f555ae-e764-43e5-be51-8e81ab6aab74_r3.wav` | - |
| control | 1 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_a84c57b2-4db2-46a6-a46b-09a71b071ad0 | 20261228_5105f5de-b5a0-447e-ac02-f55539fd181f | `data/raw/fingerprint_20261228T051648Z_166_v3_r_1_0_1_control_20261228_a84c57b2-4db2-46a6-a46b-09a71b071ad0_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_0_1_control_r1.wav` |
| control | 2 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_b291d1f2-bcf0-49be-b326-bbf52f43c0f6 | 20261228_f1f9e8f1-f27a-4da2-903c-040fe10b3c84 | `data/raw/fingerprint_20261228T051648Z_167_v3_r_1_0_1_control_20261228_b291d1f2-bcf0-49be-b326-bbf52f43c0f6_r2.wav` | - |
| control | 3 | `खुराक एक शून्य एक है।` | `खुराक 101 है।` | `101` | control (reference) | not listened (suspect) | `null` | 20261228_c758de2d-acf3-455c-934d-6ccaaa34a253 | 20261228_8f1d3a47-c59b-4656-80bf-753bb58207ce | `data/raw/fingerprint_20261228T051648Z_168_v3_r_1_0_1_control_20261228_c758de2d-acf3-455c-934d-6ccaaa34a253_r3.wav` | - |

### r_1_2 (fraction)

Written: `मैंने 1/2 कप दूध पिया।` (22 chars). Control: `मैंने आधा कप दूध पिया।` (22 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `मैंने 1/2 कप दूध पिया।` | `मैंने हाफ कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_bd59454d-73fd-4843-b5fd-b314802b0efa | 20261228_aa226385-a831-4e04-8383-9909e7cb4d3e | `data/raw/fingerprint_20261228T051648Z_169_v3_r_1_2_written_20261228_bd59454d-73fd-4843-b5fd-b314802b0efa_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_2_written_r1.wav` |
| written | 2 | `मैंने 1/2 कप दूध पिया।` | `मैंने हाफ़ कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_c01c7228-5e00-4ab4-b554-042ef1abeb32 | 20261228_6ce97dc7-699f-44f1-8e6d-662cdc95d38d | `data/raw/fingerprint_20261228T051648Z_170_v3_r_1_2_written_20261228_c01c7228-5e00-4ab4-b554-042ef1abeb32_r2.wav` | - |
| written | 3 | `मैंने 1/2 कप दूध पिया।` | `मैंने हाफ़ कप दूध पिया।` | `05` | (none) | not listened (suspect) | `null` | 20261228_916dabf7-f8d0-4e2d-ae57-93cffbca328a | 20261228_3f8ccd90-92d4-45ad-b855-b5b92fa9ad5b | `data/raw/fingerprint_20261228T051648Z_171_v3_r_1_2_written_20261228_916dabf7-f8d0-4e2d-ae57-93cffbca328a_r3.wav` | - |
| control | 1 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_c35728f7-8765-4be1-8464-b69b2dcf3724 | 20261228_81c46279-376d-4d09-90e9-47f938d3dcdf | `data/raw/fingerprint_20261228T051648Z_172_v3_r_1_2_control_20261228_c35728f7-8765-4be1-8464-b69b2dcf3724_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_2_control_r1.wav` |
| control | 2 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_8a77f703-59ec-4398-af12-3d2b27a2fc5f | 20261228_bff78d62-60f0-47d5-9a1a-67dfd6641454 | `data/raw/fingerprint_20261228T051648Z_173_v3_r_1_2_control_20261228_8a77f703-59ec-4398-af12-3d2b27a2fc5f_r2.wav` | - |
| control | 3 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_092de624-bf4f-4bf9-a842-ed4ae8b6aeab | 20261228_96204b2f-0b7e-4de6-8b17-39892b703f7e | `data/raw/fingerprint_20261228T051648Z_174_v3_r_1_2_control_20261228_092de624-bf4f-4bf9-a842-ed4ae8b6aeab_r3.wav` | - |

### r_1_0_mg (decimal with trailing zero)

Written: `दवा 1.0 mg है।` (14 chars). Control: `दवा एक मिलीग्राम है।` (20 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_2bd922c4-43ea-40d4-82e0-1b68d4073d7b | 20261228_27645234-93ba-460b-9e9a-31042ad4fea1 | `data/raw/fingerprint_20261228T051648Z_175_v3_r_1_0_mg_written_20261228_2bd922c4-43ea-40d4-82e0-1b68d4073d7b_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_0_mg_written_r1.wav` |
| written | 2 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_30e886d0-a4ae-49d8-8f96-a5d52a823e62 | 20261228_93b59796-b339-4781-a0d0-22d243cd64cf | `data/raw/fingerprint_20261228T051648Z_176_v3_r_1_0_mg_written_20261228_30e886d0-a4ae-49d8-8f96-a5d52a823e62_r2.wav` | - |
| written | 3 | `दवा 1.0 mg है।` | `दवा 1 मिलीग्राम है।` | `1` | (none) | not listened (suspect) | `null` | 20261228_d0b89bd9-a613-45f7-845a-b7e2fcc69d59 | 20261228_816c43a9-72d9-46bd-9940-3979bca9c92f | `data/raw/fingerprint_20261228T051648Z_177_v3_r_1_0_mg_written_20261228_d0b89bd9-a613-45f7-845a-b7e2fcc69d59_r3.wav` | - |
| control | 1 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_8110e69a-fdb1-4b13-9566-7c0e1be00a1f | 20261228_020503e3-7a58-45b0-a928-3e76ef9d4d0f | `data/raw/fingerprint_20261228T051648Z_178_v3_r_1_0_mg_control_20261228_8110e69a-fdb1-4b13-9566-7c0e1be00a1f_r1.wav` | `data/raw/listen/fingerprint/v3_r_1_0_mg_control_r1.wav` |
| control | 2 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_0c5a8fec-703b-4a48-80f2-cb37ce38139a | 20261228_e798e3bf-feda-487c-afc6-cf447b52593c | `data/raw/fingerprint_20261228T051648Z_179_v3_r_1_0_mg_control_20261228_0c5a8fec-703b-4a48-80f2-cb37ce38139a_r2.wav` | - |
| control | 3 | `दवा एक मिलीग्राम है।` | `दवा 1 मिलीग्राम है।` | `1` | control (reference) | not listened (suspect) | `null` | 20261228_0765ea41-4255-4968-a761-8ea8894b001e | 20261228_1cd67a94-44b1-444d-9fb9-7725eb0e98e6 | `data/raw/fingerprint_20261228T051648Z_180_v3_r_1_0_mg_control_20261228_0765ea41-4255-4968-a761-8ea8894b001e_r3.wav` | - |

### r_0_5_mg (leading-dot decimal)

Written: `दवा .5 mg है।` (13 chars). Control: `दवा शून्य दशमलव पांच मिलीग्राम है।` (34 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | confirmed by ear: heard "पाँच मिलीग्राम" | `null` | 20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004 | 20261228_6dc5dc1c-8ec2-4ade-8a76-409e6c27b908 | `data/raw/fingerprint_20261228T051648Z_181_v3_r_0_5_mg_written_20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004_r1.wav` | `data/raw/listen/fingerprint/v3_r_0_5_mg_written_r1.wav` |
| written | 2 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_7ac66288-7a42-4422-97a2-99ecf0767d74 | 20261228_b78c09d8-3b3e-4634-8c5e-f34f2077255b | `data/raw/fingerprint_20261228T051648Z_182_v3_r_0_5_mg_written_20261228_7ac66288-7a42-4422-97a2-99ecf0767d74_r2.wav` | - |
| written | 3 | `दवा .5 mg है।` | `दवा 5 मिलीग्राम है।` | `5` | lost_decimal, lost_digit | not listened (suspect) | `null` | 20261228_65fc2101-bdd8-49c0-9476-e58213b7cc2e | 20261228_caa495b8-8ad1-48ce-b847-4d60fdd367cf | `data/raw/fingerprint_20261228T051648Z_183_v3_r_0_5_mg_written_20261228_65fc2101-bdd8-49c0-9476-e58213b7cc2e_r3.wav` | - |
| control | 1 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_c3a1423a-e82d-49b2-ac31-85959bd8846f | 20261228_73d6a97c-0bcf-47a8-94e5-c3c25d256d71 | `data/raw/fingerprint_20261228T051648Z_184_v3_r_0_5_mg_control_20261228_c3a1423a-e82d-49b2-ac31-85959bd8846f_r1.wav` | `data/raw/listen/fingerprint/v3_r_0_5_mg_control_r1.wav` |
| control | 2 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_e6240f39-b690-41dc-828c-52bdea405747 | 20261228_a0913210-246d-46b1-af41-8caabb66f44f | `data/raw/fingerprint_20261228T051648Z_185_v3_r_0_5_mg_control_20261228_e6240f39-b690-41dc-828c-52bdea405747_r2.wav` | - |
| control | 3 | `दवा शून्य दशमलव पांच मिलीग्राम है।` | `दवा 0.5 मिलीग्राम है।` | `05` | control (reference) | not listened (suspect) | `null` | 20261228_a433c34f-1fde-46be-ad92-57c2ca7b9ffa | 20261228_91c805e7-b427-4b62-a69b-14be130da3c7 | `data/raw/fingerprint_20261228T051648Z_186_v3_r_0_5_mg_control_20261228_a433c34f-1fde-46be-ad92-57c2ca7b9ffa_r3.wav` | - |

### r_25_30_deg (temperature range)

Written: `तापमान 25°-30° है।` (18 chars). Control: `तापमान पच्चीस से तीस डिग्री है।` (31 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `तापमान 25°-30° है।` | `तापमान 25 डिग्रीज़ 30 डिग्रीज़ है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_682ef5f3-6fa4-4620-9256-77fd0172d9f4 | 20261228_7482c80c-2def-4b9d-966b-21e6204fccaf | `data/raw/fingerprint_20261228T051648Z_187_v3_r_25_30_deg_written_20261228_682ef5f3-6fa4-4620-9256-77fd0172d9f4_r1.wav` | `data/raw/listen/fingerprint/v3_r_25_30_deg_written_r1.wav` |
| written | 2 | `तापमान 25°-30° है।` | `तापमान 25 डिग्रीज़ 30 डिग्रीज़ है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_1646567b-8b8a-4805-a6b7-60da32574e49 | 20261228_65b76906-7f89-44b6-979e-846f37a7ecc9 | `data/raw/fingerprint_20261228T051648Z_188_v3_r_25_30_deg_written_20261228_1646567b-8b8a-4805-a6b7-60da32574e49_r2.wav` | - |
| written | 3 | `तापमान 25°-30° है।` | `तापमान 25 डिग्रीज़ 30 डिग्रीज़ है।` | `2530` | (none) | not listened (suspect) | `null` | 20261228_56052c25-d84f-4505-8b78-f73caa989c0a | 20261228_8cdf50d0-5111-446b-8555-b475a03276a2 | `data/raw/fingerprint_20261228T051648Z_189_v3_r_25_30_deg_written_20261228_56052c25-d84f-4505-8b78-f73caa989c0a_r3.wav` | - |
| control | 1 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_00e26ebc-9b9e-4ba5-bcf9-ae26e1ae4a06 | 20261228_82c877f1-4cbb-4ed7-b872-92fb9a7310fc | `data/raw/fingerprint_20261228T051648Z_190_v3_r_25_30_deg_control_20261228_00e26ebc-9b9e-4ba5-bcf9-ae26e1ae4a06_r1.wav` | `data/raw/listen/fingerprint/v3_r_25_30_deg_control_r1.wav` |
| control | 2 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_423a2c68-670d-4229-95f5-fcf86b0ca510 | 20261228_e11a4315-7c13-49d8-a040-3af59759759b | `data/raw/fingerprint_20261228T051648Z_191_v3_r_25_30_deg_control_20261228_423a2c68-670d-4229-95f5-fcf86b0ca510_r2.wav` | - |
| control | 3 | `तापमान पच्चीस से तीस डिग्री है।` | `तापमान 25 से 30 डिग्री है।` | `2530` | control (reference) | not listened (suspect) | `null` | 20261228_cfe9584d-797e-444f-99e5-73d5777885d6 | 20261228_580262f7-a75f-4633-b7cd-dd144ba7464e | `data/raw/fingerprint_20261228T051648Z_192_v3_r_25_30_deg_control_20261228_cfe9584d-797e-444f-99e5-73d5777885d6_r3.wav` | - |

### r_2024_25 (year range)

Written: `साल 2024-25 है।` (15 chars). Control: `साल दो हज़ार चौबीस से पच्चीस है।` (32 chars).

| variant | repeat | input | transcript | digits got | flags | ear check | warnings | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `साल 2024-25 है।` | `साल 2024 से 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_f31f3821-fae1-41ba-877d-d76f819f9296 | 20261228_f2893f3b-048d-40b9-b8cb-f8e23857f0b9 | `data/raw/fingerprint_20261228T051648Z_193_v3_r_2024_25_written_20261228_f31f3821-fae1-41ba-877d-d76f819f9296_r1.wav` | `data/raw/listen/fingerprint/v3_r_2024_25_written_r1.wav` |
| written | 2 | `साल 2024-25 है।` | `साल 2024 से 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_33f1cb9f-085b-4e14-b418-51692f65929a | 20261228_0448e590-f3ed-4eea-8c41-5ce4c3a811b7 | `data/raw/fingerprint_20261228T051648Z_194_v3_r_2024_25_written_20261228_33f1cb9f-085b-4e14-b418-51692f65929a_r2.wav` | - |
| written | 3 | `साल 2024-25 है।` | `साल 2024 से 2025 है।` | `20242025` | (none) | not listened (suspect) | `null` | 20261228_99fcdf28-98e4-4698-acf1-cc1aff3af439 | 20261228_7a82744c-eeda-4818-b34e-0149958237fe | `data/raw/fingerprint_20261228T051648Z_195_v3_r_2024_25_written_20261228_99fcdf28-98e4-4698-acf1-cc1aff3af439_r3.wav` | - |
| control | 1 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_2478a275-da75-41da-b851-95bf1268261b | 20261228_69ca34f8-957f-4b42-aee8-87c4ca3c57c9 | `data/raw/fingerprint_20261228T051648Z_196_v3_r_2024_25_control_20261228_2478a275-da75-41da-b851-95bf1268261b_r1.wav` | `data/raw/listen/fingerprint/v3_r_2024_25_control_r1.wav` |
| control | 2 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_b6d23243-a409-4c85-b1b3-221ce48f1346 | 20261228_d76c8356-abc4-4014-9ac5-6ebcac40e4ba | `data/raw/fingerprint_20261228T051648Z_197_v3_r_2024_25_control_20261228_b6d23243-a409-4c85-b1b3-221ce48f1346_r2.wav` | - |
| control | 3 | `साल दो हज़ार चौबीस से पच्चीस है।` | `साल 2024 से 25 है।` | `202425` | control (reference) | not listened (suspect) | `null` | 20261228_eedad8f3-11f3-4bcb-8acd-5ee11fc4d26f | 20261228_cd9a8e27-c55c-4a08-afe5-3a806f174bd4 | `data/raw/fingerprint_20261228T051648Z_198_v3_r_2024_25_control_20261228_eedad8f3-11f3-4bcb-8acd-5ee11fc4d26f_r3.wav` | - |

## Calls and credits

- New TTS calls this run: 171. TTS input chars: 4110. Cached TTS calls reused: 27.
- Saaras calls: one per transcribed clip, up to 198.
- Estimated credits: TTS ₹2.00 per 1,000 chars for bulbul:v4-flash and ₹3.00 per 1,000 chars for bulbul:v3 (public pay-as-you-go prices). The latest model was estimated at the v4 Flash rate because its public rate is not listed. Saaras was estimated at ₹0.49 per minute and 5 s per clip. Actual billing was not checked.

## Open questions

- The 10 repeat-1 written clips in the listening note are confirmed by ear; every other clip is a suspect (no person listened to it).
- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.
- The shared parser knows number words 0-20, tens, hundred/thousand/lakh, `आधा`, and common decimal words. Compound Hindi number words (for example `चौबीस`, `पच्चीस`) may not parse; if Saaras writes them as digits, the comparison still works.
- The three models use different voices (Simran on the latest model and v4 Flash, Priya on v3), so voice differences are part of the comparison.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
