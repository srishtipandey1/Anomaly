# Hyphenated range hunt: spoken ranges

Run (UTC): 20261227T071518Z. Models: sarvam-latest-tts and bulbul:v4-flash. Speaker on both models: simran_hi_narration. Language: hi-IN.
Inputs: 8 (seven range forms and one spelled-out control). Repeats per input per model: 3.

Status: all 16 repeat-1 clips in `data/raw/listen/ranges/` are confirmed by ear. All 32 repeat-2/3 clips are SUSPECT: no person has listened to them. A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to all 16 clips in `data/raw/listen/ranges/` (repeat 1 of every input on both models). On both models:
  - `range_5_10` (`खुराक 5-10 गोलियां हैं।`): heard "पाँच एक शून्य" (five one zero).
  - `range_5_sp_10` (`खुराक 5 - 10 गोलियां हैं।`): heard "पाँच दस".
  - `range_5_ndash_10` (`खुराक 5–10 गोलियां हैं।`): heard "पाँच दस".
  - `range_2_3_days` (`इलाज 2-3 दिन चलेगा।`): sounded fine.
  - `range_rupee_500_1000` (`कीमत ₹500-1000 है।`): heard "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero".
  - `range_10_15_mg` (`दवा 10-15 mg है।`): heard "एक शून्य एक पाँच mg" (one zero one five mg).
  - `range_3_0` (`स्कोर 3-0 है।`): sounded fine.
  - `control_5_se_10` (`खुराक 5 से 10 गोलियां हैं।`): sounded fine.

## Method

- Each input is a short Hindi sentence with a range written in symbols, plus one control where the range is spelled out with `से` (`खुराक 5 से 10 गोलियां हैं।`).
- Each input runs 3 times on each model: sarvam-latest-tts (model from `TTS_MODEL_ID`) and bulbul:v4-flash. Both use the Hindi voice `simran_hi_narration`; on bulbul:v4-flash that persona ID matches the same Simran/Hindi/narration voice.
- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. All responses are cached by the full request and repeat number.
- The detector parses the written input for its digit tokens (for example `5-10` -> tokens `5`, `10`; signature `510`) and parses each transcript the same way. A range separator is treated as a separator, not as a minus sign (also for `5 - 10`). Flags: `lost_digit` (transcript digit signature is shorter than the input's), `changed_amount` (digit signature differs in another way, or the same digits are grouped differently, for example `5-10` written as `510`). A transcript that says the two numbers separately in any format (digits or number words) is not flagged. The control row (`control_5_se_10`) is a reference and is never flagged.
- Warnings from the TTS response are recorded for every clip.
- One clip per input per model (repeat 1) is copied to `data/raw/listen/ranges/`.

## Summary

| model | case | input | clips flagged | flags seen | warnings (per clip) | confirmed by ear |
|---|---|---|---|---|---|---|
| latest (sarvam-latest-tts) | range_5_10 | `खुराक 5-10 गोलियां हैं।` | 3 of 3 | changed_amount | `null` x3 | 1 of 3 (repeat 1: heard "पाँच एक शून्य" (five one zero)) |
| latest (sarvam-latest-tts) | range_5_sp_10 | `खुराक 5 - 10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच दस") |
| latest (sarvam-latest-tts) | range_5_ndash_10 | `खुराक 5–10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच दस") |
| latest (sarvam-latest-tts) | range_2_3_days | `इलाज 2-3 दिन चलेगा।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |
| latest (sarvam-latest-tts) | range_rupee_500_1000 | `कीमत ₹500-1000 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero") |
| latest (sarvam-latest-tts) | range_10_15_mg | `दवा 10-15 mg है।` | 3 of 3 | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` x3 | 1 of 3 (repeat 1: heard "एक शून्य एक पाँच mg" (one zero one five mg)) |
| latest (sarvam-latest-tts) | range_3_0 | `स्कोर 3-0 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |
| latest (sarvam-latest-tts) | control_5_se_10 | `खुराक 5 से 10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |
| bulbul:v4-flash | range_5_10 | `खुराक 5-10 गोलियां हैं।` | 3 of 3 | changed_amount | `null` x3 | 1 of 3 (repeat 1: heard "पाँच एक शून्य" (five one zero)) |
| bulbul:v4-flash | range_5_sp_10 | `खुराक 5 - 10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच दस") |
| bulbul:v4-flash | range_5_ndash_10 | `खुराक 5–10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच दस") |
| bulbul:v4-flash | range_2_3_days | `इलाज 2-3 दिन चलेगा।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |
| bulbul:v4-flash | range_rupee_500_1000 | `कीमत ₹500-1000 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: heard "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero") |
| bulbul:v4-flash | range_10_15_mg | `दवा 10-15 mg है।` | 3 of 3 | changed_amount | `null` x3 | 1 of 3 (repeat 1: heard "एक शून्य एक पाँच mg" (one zero one five mg)) |
| bulbul:v4-flash | range_3_0 | `स्कोर 3-0 है।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |
| bulbul:v4-flash | control_5_se_10 | `खुराक 5 से 10 गोलियां हैं।` | 0 of 3 | (none) | `null` x3 | 1 of 3 (repeat 1: sounded fine) |

## latest (sarvam-latest-tts) (simran_hi_narration)

### range_5_10 (plain hyphen, tablets)

Input: `खुराक 5-10 गोलियां हैं।` (23 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 3 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | `510` | changed_amount | `null` | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5 | 20261227_2370e36c-8170-4c52-8283-b66ae7460f2a | `data/raw/ranges_20261227T071518Z_001_latest_range_5_10_20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5_r1.wav` | `data/raw/listen/ranges/latest_range_5_10_r1.wav` |
| 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | `510` | changed_amount | `null` | not listened (suspect) | 20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d | 20261227_2d5b9a3d-e157-4673-a612-4ec5fd932bc0 | `data/raw/ranges_20261227T071518Z_002_latest_range_5_10_20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d_r2.wav` | - |
| 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियां हैं।` | `510` | `510` | changed_amount | `null` | not listened (suspect) | 20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b | 20261227_dca7bd8e-a99b-4063-86d4-4abbc49ee57a | `data/raw/ranges_20261227T071518Z_003_latest_range_5_10_20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b_r3.wav` | - |

### range_5_sp_10 (spaced hyphen)

Input: `खुराक 5 - 10 गोलियां हैं।` (25 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5, 10 गोलियां है।` | `510` | `510` | (none) | `null` | confirmed by ear: heard "पाँच दस" | 20261227_4156fdb0-d5a3-4122-898c-dd761a651de4 | 20261227_0927497e-b7ca-495d-b7a0-847b7f039e61 | `data/raw/ranges_20261227T071518Z_004_latest_range_5_sp_10_20261227_4156fdb0-d5a3-4122-898c-dd761a651de4_r1.wav` | `data/raw/listen/ranges/latest_range_5_sp_10_r1.wav` |
| 2 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5, 10 गोलियां है।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_b6155ac7-a36e-4ceb-8364-20d7b5b46bab | 20261227_7f788856-e89f-4644-9def-903e60965d29 | `data/raw/ranges_20261227T071518Z_005_latest_range_5_sp_10_20261227_b6155ac7-a36e-4ceb-8364-20d7b5b46bab_r2.wav` | - |
| 3 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5, 10 गोलियां हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_e59b3dc7-22c0-412a-a484-43d8fefad634 | 20261227_59af278c-8e30-413a-b53e-870347a6d1bb | `data/raw/ranges_20261227T071518Z_006_latest_range_5_sp_10_20261227_e59b3dc7-22c0-412a-a484-43d8fefad634_r3.wav` | - |

### range_5_ndash_10 (en dash)

Input: `खुराक 5–10 गोलियां हैं।` (23 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5, 10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | confirmed by ear: heard "पाँच दस" | 20261227_80c065c9-c583-4d05-903a-169b07830b0a | 20261227_ed17ca78-492f-4c8b-843f-a9c772cb0802 | `data/raw/ranges_20261227T071518Z_007_latest_range_5_ndash_10_20261227_80c065c9-c583-4d05-903a-169b07830b0a_r1.wav` | `data/raw/listen/ranges/latest_range_5_ndash_10_r1.wav` |
| 2 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5 10 गोलियां हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_c0f1240f-6862-45c2-89ff-4223ceb02682 | 20261227_5737720c-7e36-43af-9e4b-22431c6956de | `data/raw/ranges_20261227T071518Z_008_latest_range_5_ndash_10_20261227_c0f1240f-6862-45c2-89ff-4223ceb02682_r2.wav` | - |
| 3 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5, 10 गोलियां हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_e8435917-a6b1-4810-8cde-5f07ac2c9482 | 20261227_93084a57-5b77-4da3-b2d4-cc1e1f1759d1 | `data/raw/ranges_20261227T071518Z_009_latest_range_5_ndash_10_20261227_e8435917-a6b1-4810-8cde-5f07ac2c9482_r3.wav` | - |

### range_2_3_days (2-3 days)

Input: `इलाज 2-3 दिन चलेगा।` (19 chars). Expected digit tokens: `2, 3`; signature `23`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | confirmed by ear: sounded fine | 20261227_2ea8329a-5e23-4608-b4d7-7ba45a3bb451 | 20261227_73779ab8-355a-4ed9-a815-10c4942e6625 | `data/raw/ranges_20261227T071518Z_010_latest_range_2_3_days_20261227_2ea8329a-5e23-4608-b4d7-7ba45a3bb451_r1.wav` | `data/raw/listen/ranges/latest_range_2_3_days_r1.wav` |
| 2 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | not listened (suspect) | 20261227_198593be-fbdd-49bc-8c39-0a913ec7c88f | 20261227_68fb817f-49a2-4be0-b774-1c1fa7c84579 | `data/raw/ranges_20261227T071518Z_011_latest_range_2_3_days_20261227_198593be-fbdd-49bc-8c39-0a913ec7c88f_r2.wav` | - |
| 3 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | not listened (suspect) | 20261227_f2f2ea79-a797-4b44-868a-527615109834 | 20261227_5accd438-e86a-424b-a738-11a9790ac64b | `data/raw/ranges_20261227T071518Z_012_latest_range_2_3_days_20261227_f2f2ea79-a797-4b44-868a-527615109834_r3.wav` | - |

### range_rupee_500_1000 (rupee range)

Input: `कीमत ₹500-1000 है।` (18 chars). Expected digit tokens: `500, 1000`; signature `5001000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई पी ई ई ए एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | confirmed by ear: heard "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero" | 20261227_c31261d4-f11d-4461-b2cb-027d81d4868d | 20261227_3ef477b7-6523-4866-b7a2-9c0d76e45680 | `data/raw/ranges_20261227T071518Z_013_latest_range_rupee_500_1000_20261227_c31261d4-f11d-4461-b2cb-027d81d4868d_r1.wav` | `data/raw/listen/ranges/latest_range_rupee_500_1000_r1.wav` |
| 2 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई ई एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_90a60f33-0caa-47a0-8b99-3695723a1990 | 20261227_af547093-2f69-4858-8d8f-93e7524480bd | `data/raw/ranges_20261227T071518Z_014_latest_range_rupee_500_1000_20261227_90a60f33-0caa-47a0-8b99-3695723a1990_r2.wav` | - |
| 3 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_a35f2139-b7ba-47ac-96dd-aae0ac9a9e0f | 20261227_ae834bc4-c8a0-49e1-8437-1af6721cfbee | `data/raw/ranges_20261227T071518Z_015_latest_range_rupee_500_1000_20261227_a35f2139-b7ba-47ac-96dd-aae0ac9a9e0f_r3.wav` | - |

### range_10_15_mg (10-15 mg dose)

Input: `दवा 10-15 mg है।` (16 chars). Expected digit tokens: `10, 15`; signature `1015`.
Flagged: 3 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | confirmed by ear: heard "एक शून्य एक पाँच mg" (one zero one five mg) | 20261227_a665565d-ba54-4fea-9253-f5385197a731 | 20261227_eeecb598-dd20-4e9a-80bb-7f59e6544d44 | `data/raw/ranges_20261227T071518Z_016_latest_range_10_15_mg_20261227_a665565d-ba54-4fea-9253-f5385197a731_r1.wav` | `data/raw/listen/ranges/latest_range_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | not listened (suspect) | 20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a | 20261227_3aaa219e-a3f8-49aa-bd82-1e36395d5a3e | `data/raw/ranges_20261227T071518Z_017_latest_range_10_15_mg_20261227_be19501b-0d82-45f8-b0a6-8aa4162a328a_r2.wav` | - |
| 3 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | not listened (suspect) | 20261227_198d5843-3c59-4a75-8a47-f95ea0fa09dd | 20261227_60820faf-873f-4ef3-84d1-49149bf25c88 | `data/raw/ranges_20261227T071518Z_018_latest_range_10_15_mg_20261227_198d5843-3c59-4a75-8a47-f95ea0fa09dd_r3.wav` | - |

### range_3_0 (score 3-0)

Input: `स्कोर 3-0 है।` (13 chars). Expected digit tokens: `3, 0`; signature `30`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | confirmed by ear: sounded fine | 20261227_ed243821-26f0-49aa-a449-1cb7f9bcf0ad | 20261227_c72410a5-88ac-4227-a06d-7ca1e4a06bd7 | `data/raw/ranges_20261227T071518Z_019_latest_range_3_0_20261227_ed243821-26f0-49aa-a449-1cb7f9bcf0ad_r1.wav` | `data/raw/listen/ranges/latest_range_3_0_r1.wav` |
| 2 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | not listened (suspect) | 20261227_38354f4b-e7e8-4daa-92de-2b8f05ba41e8 | 20261227_f687b3a1-5b3e-4302-8f39-e28deb6c0219 | `data/raw/ranges_20261227T071518Z_020_latest_range_3_0_20261227_38354f4b-e7e8-4daa-92de-2b8f05ba41e8_r2.wav` | - |
| 3 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | not listened (suspect) | 20261227_dabca3ac-874f-4058-868b-22d8e58159d8 | 20261227_93735b3f-1160-4fda-8b81-e25016ddee78 | `data/raw/ranges_20261227T071518Z_021_latest_range_3_0_20261227_dabca3ac-874f-4058-868b-22d8e58159d8_r3.wav` | - |

### control_5_se_10 (spelled-out control with से)

Input: `खुराक 5 से 10 गोलियां हैं।` (26 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | confirmed by ear: sounded fine | 20261227_d7c3795b-2582-4513-b8a4-c28336fa1344 | 20261227_4dfc2666-5440-4dcc-aafd-e7f719483b78 | `data/raw/ranges_20261227T071518Z_022_latest_control_5_se_10_20261227_d7c3795b-2582-4513-b8a4-c28336fa1344_r1.wav` | `data/raw/listen/ranges/latest_control_5_se_10_r1.wav` |
| 2 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | not listened (suspect) | 20261227_28d5b4e4-e7f3-4a08-ab53-3522c471a99d | 20261227_c4fc1c91-462a-41aa-983d-4315270ac350 | `data/raw/ranges_20261227T071518Z_023_latest_control_5_se_10_20261227_28d5b4e4-e7f3-4a08-ab53-3522c471a99d_r2.wav` | - |
| 3 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | not listened (suspect) | 20261227_748007cf-0046-483c-ac9e-566351b1287f | 20261227_03308d17-e616-40b9-bfd2-be09b87ab1da | `data/raw/ranges_20261227T071518Z_024_latest_control_5_se_10_20261227_748007cf-0046-483c-ac9e-566351b1287f_r3.wav` | - |

## bulbul:v4-flash (simran_hi_narration)

### range_5_10 (plain hyphen, tablets)

Input: `खुराक 5-10 गोलियां हैं।` (23 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 3 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | `510` | changed_amount | `null` | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_93690995-ef32-40b6-a356-f565bacce2dd | 20261227_c49ce227-dd7a-43bd-b70d-1b4051365b8a | `data/raw/ranges_20261227T071518Z_025_bulbul_range_5_10_20261227_93690995-ef32-40b6-a356-f565bacce2dd_r1.wav` | `data/raw/listen/ranges/bulbul_range_5_10_r1.wav` |
| 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | `510` | changed_amount | `null` | not listened (suspect) | 20261227_6ad0e011-f1a2-4d6c-9e25-3d1b7657c1aa | 20261227_d5110faa-7b84-4cbd-abcf-d0954708fb4c | `data/raw/ranges_20261227T071518Z_026_bulbul_range_5_10_20261227_6ad0e011-f1a2-4d6c-9e25-3d1b7657c1aa_r2.wav` | - |
| 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | `510` | `510` | changed_amount | `null` | not listened (suspect) | 20261227_b00f10fe-8064-4166-b50e-b7b0aa5e0f48 | 20261227_6a70109c-d88e-44c0-9284-5572390df934 | `data/raw/ranges_20261227T071518Z_027_bulbul_range_5_10_20261227_b00f10fe-8064-4166-b50e-b7b0aa5e0f48_r3.wav` | - |

### range_5_sp_10 (spaced hyphen)

Input: `खुराक 5 - 10 गोलियां हैं।` (25 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5 10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | confirmed by ear: heard "पाँच दस" | 20261227_07bfcfdc-754b-43a0-8db9-5250793d4eb1 | 20261227_bef69457-cbb2-4016-bbe5-4cfe19be8367 | `data/raw/ranges_20261227T071518Z_028_bulbul_range_5_sp_10_20261227_07bfcfdc-754b-43a0-8db9-5250793d4eb1_r1.wav` | `data/raw/listen/ranges/bulbul_range_5_sp_10_r1.wav` |
| 2 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5, 10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_4fa9d7c2-4b18-41fa-9248-f7c07f89cd18 | 20261227_88fe5440-3d79-4db1-bb79-9d7d1f772bfa | `data/raw/ranges_20261227T071518Z_029_bulbul_range_5_sp_10_20261227_4fa9d7c2-4b18-41fa-9248-f7c07f89cd18_r2.wav` | - |
| 3 | `खुराक 5 - 10 गोलियां हैं।` | `खुराक 5-10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_997787e9-b476-4a03-8e45-d8877a0cd248 | 20261227_96d10a83-1bab-4f89-98bc-4577bc4ae8c7 | `data/raw/ranges_20261227T071518Z_030_bulbul_range_5_sp_10_20261227_997787e9-b476-4a03-8e45-d8877a0cd248_r3.wav` | - |

### range_5_ndash_10 (en dash)

Input: `खुराक 5–10 गोलियां हैं।` (23 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5, 10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | confirmed by ear: heard "पाँच दस" | 20261227_582bb8cf-47f7-4d7d-b8cd-15fe0d9f22e5 | 20261227_ba496c94-0447-4f3d-b053-5311598c9ba0 | `data/raw/ranges_20261227T071518Z_031_bulbul_range_5_ndash_10_20261227_582bb8cf-47f7-4d7d-b8cd-15fe0d9f22e5_r1.wav` | `data/raw/listen/ranges/bulbul_range_5_ndash_10_r1.wav` |
| 2 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5-10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_43b07899-ff3b-4755-b1be-57527d56fb2c | 20261227_02b4291a-f281-43f1-b56d-7bcaf5c2248b | `data/raw/ranges_20261227T071518Z_032_bulbul_range_5_ndash_10_20261227_43b07899-ff3b-4755-b1be-57527d56fb2c_r2.wav` | - |
| 3 | `खुराक 5–10 गोलियां हैं।` | `खुराक 5, 10 गोलियाँ हैं।` | `510` | `510` | (none) | `null` | not listened (suspect) | 20261227_f186ef23-1760-4be3-831e-3275d1ae3415 | 20261227_f22101a4-2923-4d26-a127-87f354af47a9 | `data/raw/ranges_20261227T071518Z_033_bulbul_range_5_ndash_10_20261227_f186ef23-1760-4be3-831e-3275d1ae3415_r3.wav` | - |

### range_2_3_days (2-3 days)

Input: `इलाज 2-3 दिन चलेगा।` (19 chars). Expected digit tokens: `2, 3`; signature `23`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | confirmed by ear: sounded fine | 20261227_e30604d5-92bc-4088-a52b-074f4396a0b4 | 20261227_35d74586-0fc6-401a-83fc-570ccd78682d | `data/raw/ranges_20261227T071518Z_034_bulbul_range_2_3_days_20261227_e30604d5-92bc-4088-a52b-074f4396a0b4_r1.wav` | `data/raw/listen/ranges/bulbul_range_2_3_days_r1.wav` |
| 2 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | not listened (suspect) | 20261227_b2e02a0c-fc3b-4651-b7cc-a06dfc8499fe | 20261227_0d25b30f-7d13-4631-aa1c-e052ffe90fc1 | `data/raw/ranges_20261227T071518Z_035_bulbul_range_2_3_days_20261227_b2e02a0c-fc3b-4651-b7cc-a06dfc8499fe_r2.wav` | - |
| 3 | `इलाज 2-3 दिन चलेगा।` | `इलाज 2-3 दिन चलेगा।` | `23` | `23` | (none) | `null` | not listened (suspect) | 20261227_47b8652a-b690-495c-ab26-c5941dd21754 | 20261227_5f5ae7e8-d266-49d9-b3d4-59907270111a | `data/raw/ranges_20261227T071518Z_036_bulbul_range_2_3_days_20261227_47b8652a-b690-495c-ab26-c5941dd21754_r3.wav` | - |

### range_rupee_500_1000 (rupee range)

Input: `कीमत ₹500-1000 है।` (18 chars). Expected digit tokens: `500, 1000`; signature `5001000`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | confirmed by ear: heard "पाँच सौ", then "rupees" spelled letter by letter, then "one zero zero zero" | 20261227_586af6fd-fd1f-432a-b279-a3d5b40266b3 | 20261227_8e935630-c1ed-4f40-b44d-185642d05013 | `data/raw/ranges_20261227T071518Z_037_bulbul_range_rupee_500_1000_20261227_586af6fd-fd1f-432a-b279-a3d5b40266b3_r1.wav` | `data/raw/listen/ranges/bulbul_range_rupee_500_1000_r1.wav` |
| 2 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई ई एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_89a46a89-c912-4fa9-9f39-1580828aad7f | 20261227_21fa3423-62f1-42cb-9e4e-13cb3f8ccc78 | `data/raw/ranges_20261227T071518Z_038_bulbul_range_rupee_500_1000_20261227_89a46a89-c912-4fa9-9f39-1580828aad7f_r2.wav` | - |
| 3 | `कीमत ₹500-1000 है।` | `कीमत 500 आर यू पी ई एस 1000 है।` | `5001000` | `5001000` | (none) | `null` | not listened (suspect) | 20261227_2b27373a-c7d7-4a16-93be-01e7e566a074 | 20261227_16ab85e8-91a2-40a1-856a-f7181c561561 | `data/raw/ranges_20261227T071518Z_039_bulbul_range_rupee_500_1000_20261227_2b27373a-c7d7-4a16-93be-01e7e566a074_r3.wav` | - |

### range_10_15_mg (10-15 mg dose)

Input: `दवा 10-15 mg है।` (16 chars). Expected digit tokens: `10, 15`; signature `1015`.
Flagged: 3 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `null` | confirmed by ear: heard "एक शून्य एक पाँच mg" (one zero one five mg) | 20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba | 20261227_cd8466b2-3a42-484a-9b26-d23a35c81981 | `data/raw/ranges_20261227T071518Z_040_bulbul_range_10_15_mg_20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba_r1.wav` | `data/raw/listen/ranges/bulbul_range_10_15_mg_r1.wav` |
| 2 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `null` | not listened (suspect) | 20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa | 20261227_c17318cf-9658-4526-8691-1a87a7858218 | `data/raw/ranges_20261227T071518Z_041_bulbul_range_10_15_mg_20261227_3887bbf7-b601-46ce-9dd6-7070dc97aeaa_r2.wav` | - |
| 3 | `दवा 10-15 mg है।` | `दवा 1015 एम जी है।` | `1015` | `1015` | changed_amount | `null` | not listened (suspect) | 20261227_708b483a-f2e1-4adb-b3f4-2334c7cdb4f4 | 20261227_e01200e5-849d-40ea-bf3a-3803ae2cd87d | `data/raw/ranges_20261227T071518Z_042_bulbul_range_10_15_mg_20261227_708b483a-f2e1-4adb-b3f4-2334c7cdb4f4_r3.wav` | - |

### range_3_0 (score 3-0)

Input: `स्कोर 3-0 है।` (13 chars). Expected digit tokens: `3, 0`; signature `30`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | confirmed by ear: sounded fine | 20261227_50cfe9ac-b764-4d72-a99d-e42332a2a8f3 | 20261227_246f1ee2-1fd1-47e6-a526-1377ed8b29f1 | `data/raw/ranges_20261227T071518Z_043_bulbul_range_3_0_20261227_50cfe9ac-b764-4d72-a99d-e42332a2a8f3_r1.wav` | `data/raw/listen/ranges/bulbul_range_3_0_r1.wav` |
| 2 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | not listened (suspect) | 20261227_d6ed928b-3243-4a3f-bcd1-a821a202d2e9 | 20261227_a95a49d7-a36f-4cbe-bc7c-e8d24d915db9 | `data/raw/ranges_20261227T071518Z_044_bulbul_range_3_0_20261227_d6ed928b-3243-4a3f-bcd1-a821a202d2e9_r2.wav` | - |
| 3 | `स्कोर 3-0 है।` | `स्कोर 3-0 है।` | `30` | `30` | (none) | `null` | not listened (suspect) | 20261227_dd00f752-4424-4151-a9c0-3692bdc50a61 | 20261227_e89e46c3-e957-412d-ac4c-c14e66d190ec | `data/raw/ranges_20261227T071518Z_045_bulbul_range_3_0_20261227_dd00f752-4424-4151-a9c0-3692bdc50a61_r3.wav` | - |

### control_5_se_10 (spelled-out control with से)

Input: `खुराक 5 से 10 गोलियां हैं।` (26 chars). Expected digit tokens: `5, 10`; signature `510`.
Flagged: 0 of 3.

| repeat | input | transcript | digits expected | digits got | flags | warnings | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | confirmed by ear: sounded fine | 20261227_deb87f7e-153d-4a9a-81ca-0737a046f4e4 | 20261227_b6571992-0e20-4979-b348-a57bf20db5b9 | `data/raw/ranges_20261227T071518Z_046_bulbul_control_5_se_10_20261227_deb87f7e-153d-4a9a-81ca-0737a046f4e4_r1.wav` | `data/raw/listen/ranges/bulbul_control_5_se_10_r1.wav` |
| 2 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | not listened (suspect) | 20261227_5eed5659-6518-4a60-baa3-c2c2c0deb81f | 20261227_f32e8b41-1fad-45e1-b365-3bfdc6d6feda | `data/raw/ranges_20261227T071518Z_047_bulbul_control_5_se_10_20261227_5eed5659-6518-4a60-baa3-c2c2c0deb81f_r2.wav` | - |
| 3 | `खुराक 5 से 10 गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | `510` | `510` | control (not flagged) | `null` | not listened (suspect) | 20261227_115380f9-98d1-4600-95d2-cb85214abc6c | 20261227_aca283ea-3360-42c2-b86c-f864af5792b1 | `data/raw/ranges_20261227T071518Z_048_bulbul_control_5_se_10_20261227_115380f9-98d1-4600-95d2-cb85214abc6c_r3.wav` | - |

## Calls

- New TTS calls this run: 45. TTS input chars: 909. Cached TTS calls reused: 3.
- Saaras calls: one per transcribed clip, up to 48.

## Open questions

- The 16 repeat-1 clips are confirmed by ear. Repeats 2 and 3 (32 clips) are suspects; no person has listened to them.
- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.
- The detector compares against the written input's digit tokens; it does not know spoken range words other than the number words parsed by the shared parser.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
