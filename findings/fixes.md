# Range fix test: spelled-out ranges and single rupee amounts

Run (UTC): 20261227T073224Z. Models: sarvam-latest-tts and bulbul:v4-flash. Speaker on both models: simran_hi_narration. Language: hi-IN.
Inputs: 4 (spelled-out ranges and single rupee amounts). Repeats per input per model: 3.

Status: all 8 repeat-1 clips in `data/raw/listen/fixes/` are confirmed by ear. All 16 repeat-2/3 clips are SUSPECT: no person has listened to them. A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to all 8 clips in `data/raw/listen/fixes/` (repeat 1 of every input on both models) and heard:
  - latest (sarvam-latest-tts): `दस से पंद्रह मिलीग्राम`; `पाँच सौ से एक हज़ार`; `पाँच सौ रुपये`; `एक हज़ार रुपये`.
  - bulbul:v4-flash: `दस से पंद्रह मिलीग्राम`; `पाँच सौ से एक हज़ार रुपये`; `पाँच सौ रुपये`; `एक हज़ार रुपये`.

## Method

- Each input is a short Hindi sentence with the same shape as in `findings/ranges.md`, with a candidate fix: `10 से 15 mg`, `500 से 1000 रुपये`, or a single `₹500` or `₹1000`.
- Each input runs 3 times on each model: sarvam-latest-tts (model from `TTS_MODEL_ID`) and bulbul:v4-flash. Both use the Hindi voice `simran_hi_narration`; on bulbul:v4-flash that persona ID matches the same Simran/Hindi/narration voice.
- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by the full request and repeat number.
- The detector parses the written input for its digit tokens (for example `10 से 15` -> tokens `10`, `15`; signature `1015`; `₹500` -> token `500`) and parses each transcript the same way. A range separator is treated as a separator, not as a minus sign. Flags: `lost_digit` (transcript digit signature is shorter than the input's), `changed_amount` (digit signature differs in another way, or the same digits are grouped differently, for example `10 से 15` written as `1015`). These inputs are candidate fixes, so a flag is also a suspect to check.
- Warnings from the TTS response are recorded for every clip.
- One clip per input per model (repeat 1) is copied to `data/raw/listen/fixes/`.

## Summary

| model | case | input | clips flagged | flags seen | warnings (per clip) | confirmed by ear |
|---|---|---|---|---|---|---|
| latest (sarvam-latest-tts) | fix_10_se_15_mg | `दवा 10 से 15 mg है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| latest (sarvam-latest-tts) | fix_500_se_1000_rupees | `कीमत 500 से 1000 रुपये है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ से एक हज़ार") |
| latest (sarvam-latest-tts) | fix_rupee_500 | `कीमत ₹500 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ रुपये") |
| latest (sarvam-latest-tts) | fix_rupee_1000 | `कीमत ₹1000 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "एक हज़ार रुपये") |
| bulbul:v4-flash | fix_10_se_15_mg | `दवा 10 से 15 mg है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "दस से पंद्रह मिलीग्राम") |
| bulbul:v4-flash | fix_500_se_1000_rupees | `कीमत 500 से 1000 रुपये है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ से एक हज़ार रुपये") |
| bulbul:v4-flash | fix_rupee_500 | `कीमत ₹500 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ रुपये") |
| bulbul:v4-flash | fix_rupee_1000 | `कीमत ₹1000 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "एक हज़ार रुपये") |

## latest (sarvam-latest-tts) (simran_hi_narration)

### fix_10_se_15_mg (10 से 15 mg)

Input: `दवा 10 से 15 mg है।` (19 chars). Expected digit tokens: `10, 15`; signature `1015`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | 20261227_509199f2-a385-4aba-96a4-f034a090efb9 | 20261227_fb0d071c-b9f0-4dd0-868e-14b46fe26a87 | `data/raw/fixes_20261227T073224Z_001_latest_fix_10_se_15_mg_20261227_509199f2-a385-4aba-96a4-f034a090efb9_r1.wav` | `data/raw/listen/fixes/latest_fix_10_se_15_mg_r1.wav` |
| 2 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | not listened (suspect) | 20261227_51a27d64-7a88-4b24-83e0-d75c935a5a02 | 20261227_1be6acf5-5205-476a-98d7-b94748776491 | `data/raw/fixes_20261227T073224Z_002_latest_fix_10_se_15_mg_20261227_51a27d64-7a88-4b24-83e0-d75c935a5a02_r2.wav` | - |
| 3 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | not listened (suspect) | 20261227_feeef2bc-25c2-4c93-81c7-e020ec519d78 | 20261227_0f0d2c21-835e-4601-8319-4790a5cd1866 | `data/raw/fixes_20261227T073224Z_003_latest_fix_10_se_15_mg_20261227_feeef2bc-25c2-4c93-81c7-e020ec519d78_r3.wav` | - |

### fix_500_se_1000_rupees (500 से 1000 रुपये)

Input: `कीमत 500 से 1000 रुपये है।` (26 chars). Expected digit tokens: `500, 1000`; signature `5001000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | confirmed by ear: heard "पाँच सौ से एक हज़ार" | 20261227_a169c4f9-c2ca-4c66-bb81-cba4c4a31c52 | 20261227_9bb6f657-905c-4538-85dd-104877f132a9 | `data/raw/fixes_20261227T073224Z_004_latest_fix_500_se_1000_rupees_20261227_a169c4f9-c2ca-4c66-bb81-cba4c4a31c52_r1.wav` | `data/raw/listen/fixes/latest_fix_500_se_1000_rupees_r1.wav` |
| 2 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_aa538d72-3a55-4135-ae7f-ee1a48dcfb83 | 20261227_c9255cf2-4827-4826-973b-168d5b0f1e64 | `data/raw/fixes_20261227T073224Z_005_latest_fix_500_se_1000_rupees_20261227_aa538d72-3a55-4135-ae7f-ee1a48dcfb83_r2.wav` | - |
| 3 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_cd7b1a35-55cc-4893-b4f6-fea928194fbf | 20261227_ec8ac7f2-b9cc-439a-99b8-dd6f2d2cf6f4 | `data/raw/fixes_20261227T073224Z_006_latest_fix_500_se_1000_rupees_20261227_cd7b1a35-55cc-4893-b4f6-fea928194fbf_r3.wav` | - |

### fix_rupee_500 (₹500 alone)

Input: `कीमत ₹500 है।` (13 chars). Expected digit tokens: `500`; signature `500`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | confirmed by ear: heard "पाँच सौ रुपये" | 20261227_da62e802-5a7b-456c-adc2-55f8f65292c2 | 20261227_7d465850-72ce-454b-ac82-4fe214d48f8d | `data/raw/fixes_20261227T073224Z_007_latest_fix_rupee_500_20261227_da62e802-5a7b-456c-adc2-55f8f65292c2_r1.wav` | `data/raw/listen/fixes/latest_fix_rupee_500_r1.wav` |
| 2 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | not listened (suspect) | 20261227_3a5d7357-1b81-4a6b-be83-087b9016b78a | 20261227_798cc31e-476e-4e17-b454-82362a74cc6b | `data/raw/fixes_20261227T073224Z_008_latest_fix_rupee_500_20261227_3a5d7357-1b81-4a6b-be83-087b9016b78a_r2.wav` | - |
| 3 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | not listened (suspect) | 20261227_d3193028-9244-4f5d-a0bb-52014939837e | 20261227_dc6bb337-3808-43a9-85cd-290fe854b03a | `data/raw/fixes_20261227T073224Z_009_latest_fix_rupee_500_20261227_d3193028-9244-4f5d-a0bb-52014939837e_r3.wav` | - |

### fix_rupee_1000 (₹1000 alone)

Input: `कीमत ₹1000 है।` (14 chars). Expected digit tokens: `1000`; signature `1000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | confirmed by ear: heard "एक हज़ार रुपये" | 20261227_1654f8ee-85e1-47dd-878d-164e387932c7 | 20261227_e402bf3d-b6c2-4709-85f7-86760e24f1cf | `data/raw/fixes_20261227T073224Z_010_latest_fix_rupee_1000_20261227_1654f8ee-85e1-47dd-878d-164e387932c7_r1.wav` | `data/raw/listen/fixes/latest_fix_rupee_1000_r1.wav` |
| 2 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | not listened (suspect) | 20261227_2956bcd5-0234-4cfd-9147-2611434c1cca | 20261227_8277df1c-13b9-49ee-8536-31e6763a603f | `data/raw/fixes_20261227T073224Z_011_latest_fix_rupee_1000_20261227_2956bcd5-0234-4cfd-9147-2611434c1cca_r2.wav` | - |
| 3 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | not listened (suspect) | 20261227_a3c52416-9646-4b65-ac9c-79b3633a9df1 | 20261227_d96d44b9-67db-4b0d-a1be-f9e9ca1028cd | `data/raw/fixes_20261227T073224Z_012_latest_fix_rupee_1000_20261227_a3c52416-9646-4b65-ac9c-79b3633a9df1_r3.wav` | - |

## bulbul:v4-flash (simran_hi_narration)

### fix_10_se_15_mg (10 से 15 mg)

Input: `दवा 10 से 15 mg है।` (19 chars). Expected digit tokens: `10, 15`; signature `1015`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | confirmed by ear: heard "दस से पंद्रह मिलीग्राम" | 20261227_131606a4-a4df-419b-b0da-c365de50462d | 20261227_246976cd-bffe-436c-bb57-13ee0d63f55e | `data/raw/fixes_20261227T073224Z_013_bulbul_fix_10_se_15_mg_20261227_131606a4-a4df-419b-b0da-c365de50462d_r1.wav` | `data/raw/listen/fixes/bulbul_fix_10_se_15_mg_r1.wav` |
| 2 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | not listened (suspect) | 20261227_ce9dd07c-d125-4049-ab35-d083ec22d997 | 20261227_69437d6c-ffcd-4be8-9abe-cfcf40286fef | `data/raw/fixes_20261227T073224Z_014_bulbul_fix_10_se_15_mg_20261227_ce9dd07c-d125-4049-ab35-d083ec22d997_r2.wav` | - |
| 3 | `दवा 10 से 15 mg है।` | `दवा 10 से 15 मिलीग्राम है।` | `1015` | `1015` | (none) | `null` | not listened (suspect) | 20261227_40dac20d-ec91-4d95-b693-006415837a2f | 20261227_e4f89eec-4ecd-4cfb-a437-e86503d5a0f2 | `data/raw/fixes_20261227T073224Z_015_bulbul_fix_10_se_15_mg_20261227_40dac20d-ec91-4d95-b693-006415837a2f_r3.wav` | - |

### fix_500_se_1000_rupees (500 से 1000 रुपये)

Input: `कीमत 500 से 1000 रुपये है।` (26 chars). Expected digit tokens: `500, 1000`; signature `5001000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | confirmed by ear: heard "पाँच सौ से एक हज़ार रुपये" | 20261227_33bbe39f-7ab5-4d00-b334-ea849e565ce6 | 20261227_2d868261-89ca-45a4-af8c-6702df4cceb4 | `data/raw/fixes_20261227T073224Z_016_bulbul_fix_500_se_1000_rupees_20261227_33bbe39f-7ab5-4d00-b334-ea849e565ce6_r1.wav` | `data/raw/listen/fixes/bulbul_fix_500_se_1000_rupees_r1.wav` |
| 2 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_e79388e5-9420-434a-b905-5e8ef988995c | 20261227_f1f9ce58-d37e-499e-9fc9-ccc6879161b3 | `data/raw/fixes_20261227T073224Z_017_bulbul_fix_500_se_1000_rupees_20261227_e79388e5-9420-434a-b905-5e8ef988995c_r2.wav` | - |
| 3 | `कीमत 500 से 1000 रुपये है।` | `कीमत 500 से 1000 रुपये है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_8d84525c-268b-450e-9a18-73104c03f651 | 20261227_d431d0c4-acc7-40c6-9856-8bbac2282b79 | `data/raw/fixes_20261227T073224Z_018_bulbul_fix_500_se_1000_rupees_20261227_8d84525c-268b-450e-9a18-73104c03f651_r3.wav` | - |

### fix_rupee_500 (₹500 alone)

Input: `कीमत ₹500 है।` (13 chars). Expected digit tokens: `500`; signature `500`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | confirmed by ear: heard "पाँच सौ रुपये" | 20261227_c20f793f-a3cb-4e49-81e7-c66408f86d2f | 20261227_edefec73-2127-46ef-841a-38d6e67249a2 | `data/raw/fixes_20261227T073224Z_019_bulbul_fix_rupee_500_20261227_c20f793f-a3cb-4e49-81e7-c66408f86d2f_r1.wav` | `data/raw/listen/fixes/bulbul_fix_rupee_500_r1.wav` |
| 2 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | not listened (suspect) | 20261227_19c092f3-bcfc-49d7-a2b5-4c49e27772eb | 20261227_3802d25b-f6cd-4738-bda2-845e124960a5 | `data/raw/fixes_20261227T073224Z_020_bulbul_fix_rupee_500_20261227_19c092f3-bcfc-49d7-a2b5-4c49e27772eb_r2.wav` | - |
| 3 | `कीमत ₹500 है।` | `कीमत ₹500 है।` | `500` | `500` | (none) | `null` | not listened (suspect) | 20261227_a9002c28-cdcc-418c-ab8f-2ec299231cdc | 20261227_a4fd0210-1939-4d73-97e0-b998fb44ecfc | `data/raw/fixes_20261227T073224Z_021_bulbul_fix_rupee_500_20261227_a9002c28-cdcc-418c-ab8f-2ec299231cdc_r3.wav` | - |

### fix_rupee_1000 (₹1000 alone)

Input: `कीमत ₹1000 है।` (14 chars). Expected digit tokens: `1000`; signature `1000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | confirmed by ear: heard "एक हज़ार रुपये" | 20261227_492c073a-10cc-4de4-ad26-28c82b074959 | 20261227_0424c8bd-5098-4bee-9e6c-d32b1f556a48 | `data/raw/fixes_20261227T073224Z_022_bulbul_fix_rupee_1000_20261227_492c073a-10cc-4de4-ad26-28c82b074959_r1.wav` | `data/raw/listen/fixes/bulbul_fix_rupee_1000_r1.wav` |
| 2 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | not listened (suspect) | 20261227_f8bdfe49-f1e2-437e-a188-f4b53fff19f7 | 20261227_71b3d6c4-485c-49f6-baf0-e39d10dd45be | `data/raw/fixes_20261227T073224Z_023_bulbul_fix_rupee_1000_20261227_f8bdfe49-f1e2-437e-a188-f4b53fff19f7_r2.wav` | - |
| 3 | `कीमत ₹1000 है।` | `कीमत ₹1000 है।` | `1000` | `1000` | (none) | `null` | not listened (suspect) | 20261227_20cb3503-f052-438e-8e6d-73670a9767db | 20261227_c17e792e-5c80-4501-9ec5-c31f53da5050 | `data/raw/fixes_20261227T073224Z_024_bulbul_fix_rupee_1000_20261227_20cb3503-f052-438e-8e6d-73670a9767db_r3.wav` | - |

## Calls

- New TTS calls this run: 24. TTS input chars: 432. Cached TTS calls reused: 0.
- Saaras calls: one per transcribed clip, up to 24.

## Open questions

- The 8 repeat-1 clips are confirmed by ear. Repeats 2 and 3 (16 clips) are suspects; no person has listened to them.
- These inputs are candidate fixes for the range forms in `findings/ranges.md`; they do not change those findings.
- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.
- The detector compares against the written input's digit tokens; it does not know spoken range words other than the number words parsed by the shared parser.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
