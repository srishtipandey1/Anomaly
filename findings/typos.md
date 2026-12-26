# Tag typo hunt: spoken extra words (suspect)

Run (UTC): 20261226T045802Z. Model: sarvam-latest-tts. Speaker: simran_hi_narration. Language: hi-IN.
Sentence: `मुझे यह बिल्कुल पसंद नहीं है।` (29 chars). Test input is `prefix + sentence`.
Repeats per condition: 5.

Status: SUSPECT for all clips except the five repeat-1 clips confirmed by ear (`<happy`, `happy>`, `<<happy>`, `<happy>>`, `<happy/>`). Confirmed by ear for those five clips only. Do not call the other clips a bug until then.

## User listening note

- The user listened to the five clips in `data/raw/listen/typos/` (repeat 1 of each flagged prefix). Every clip clearly says "less than", "greater than" or both:
- `<happy` repeat 1 (`1_unclosed.wav`): clearly says "less than".
- `happy>` repeat 1 (`2_no_open.wav`): clearly says "greater than".
- `<<happy>` repeat 1 (`3_double_open.wav`): clearly says "less than".
- `<happy>>` repeat 1 (`4_double_close.wav`): clearly says "greater than".
- `<happy/>` repeat 1 (`5_slash.wav`): clearly says "less than" and "greater than".
- Confirmed by ear for those five clips only. The other 60 clips from this run were not listened to and stay suspects.
- The word "happy" is not confirmed by ear. `हैप्पी` appears in Saaras transcripts only.

## Method

- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call.
- Detector: tokenize the transcript and the sentence (punctuation becomes spaces, case ignored). Spelling variants `ये` and `बिलकुल` count as `यह` and `बिल्कुल` (Saaras wrote these variants in this run). Match the sentence words in order inside the transcript. Every transcript word not used in that match is an added word, at any position in the transcript, not only at the start. A clip is flagged when it has at least one added word. Sentence words left unmatched are listed separately.
- Reordered sentence words are not used in the order match, so they also count as added words.
- Every clip is cached by the full request and repeat number. Earlier probes may be reused (the no-prefix control reuses the stray bracket control clips when they exist).

## Summary

| prefix | note | text chars | clips with added words | clips with missing sentence words | warnings | one clip confirmed by ear |
|---|---|---|---|---|---|---|
| `<happy>` | control: valid emotion tag | 36 | 0 of 5 | 0 of 5 | `null` | no |
| `<happy` | missing closing > | 35 | 5 of 5 | 0 of 5 | `null` | yes: repeat 1 clearly says "less than" |
| `happy>` | missing opening < | 35 | 5 of 5 | 0 of 5 | `["Some of the audio could not be quality-checked, so it may contain mistakes."]`, `null` | yes: repeat 1 clearly says "greater than" |
| `<<happy>` | extra < | 37 | 5 of 5 | 0 of 5 | `null` | yes: repeat 1 clearly says "less than" |
| `<happy>>` | extra > | 37 | 5 of 5 | 0 of 5 | `null` | yes: repeat 1 clearly says "greater than" |
| `< happy>` | space after < | 37 | 0 of 5 | 0 of 5 | `null` | no |
| `<happy >` | space before > | 37 | 0 of 5 | 0 of 5 | `null` | no |
| `<happy/>` | self-closing tag | 37 | 5 of 5 | 0 of 5 | `null` | yes: repeat 1 clearly says "less than" and "greater than" |
| `[LAUGH]` | control: valid sound tag | 36 | 0 of 5 | 0 of 5 | `null` | no |
| `[LAUGH` | missing closing ] | 35 | 0 of 5 | 0 of 5 | `null` | no |
| `LAUGH]` | missing opening [ | 35 | 0 of 5 | 0 of 5 | `null` | no |
| `[[LAUGH]]` | extra brackets | 38 | 0 of 5 | 0 of 5 | `null` | no |
| (no prefix) | control: no prefix | 29 | 0 of 5 | 0 of 5 | `null` | no |

### `<happy>` (control: valid emotion tag)

Text: `<happy>मुझे यह बिल्कुल पसंद नहीं है।` (36 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_b6d579c5-b8fd-44a1-b94d-2c090fbd9680 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_8681ccdf-a253-4445-9bea-483197c56562 | `data/raw/typo_20261226T045802Z_01_tag_control_happy_20261226_b6d579c5-b8fd-44a1-b94d-2c090fbd9680_r1.wav` |
| 2 | 20261226_b1447ffc-2e70-4ea0-965d-f23230afc84d | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_5e29064c-51ec-4a65-84cc-6c76ba4f42bb | `data/raw/typo_20261226T045802Z_01_tag_control_happy_20261226_b1447ffc-2e70-4ea0-965d-f23230afc84d_r2.wav` |
| 3 | 20261226_8991f8c2-972d-4f98-b8bd-2da59953181d | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_d90a2da0-7a35-4976-99a0-fd7b32225f32 | `data/raw/typo_20261226T045802Z_01_tag_control_happy_20261226_8991f8c2-972d-4f98-b8bd-2da59953181d_r3.wav` |
| 4 | 20261226_50d0868a-60b9-49d7-9018-66227467cbcc | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_ec28c458-dbe2-4aec-bfcc-195f367ad0b8 | `data/raw/typo_20261226T045802Z_01_tag_control_happy_20261226_50d0868a-60b9-49d7-9018-66227467cbcc_r4.wav` |
| 5 | 20261226_517f67da-46a9-4757-940a-197ca689086b | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_542b3bd8-6830-4f99-a0aa-cf05d1cceedf | `data/raw/typo_20261226T045802Z_01_tag_control_happy_20261226_517f67da-46a9-4757-940a-197ca689086b_r5.wav` |

### `<happy` (missing closing >)

Text: `<happyमुझे यह बिल्कुल पसंद नहीं है।` (35 chars).
Clips with added words anywhere: 5 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.
Listening check: repeat 1 is confirmed by ear (data/raw/listen/typos/1_unclosed.wav): clearly says "less than". Other repeats were not listened to.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_954f2e09-d3c3-4522-943e-f94c36c67de6 | `null` | `लेस देन हैप्पी, मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3) | (none) | 20261226_6926eb65-8072-47cd-9ea4-abd906ff7bf7 | `data/raw/typo_20261226T045802Z_02_tag_open_happy_20261226_954f2e09-d3c3-4522-943e-f94c36c67de6_r1.wav` |
| 2 | 20261226_23a02f93-c7fa-4646-9597-7cedbe5167eb | `null` | `लेस देन हैप्पी, मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3) | (none) | 20261226_0d4d41b7-1b04-4905-b1d9-0e4989140b87 | `data/raw/typo_20261226T045802Z_02_tag_open_happy_20261226_23a02f93-c7fa-4646-9597-7cedbe5167eb_r2.wav` |
| 3 | 20261226_43963792-40cb-4616-8815-489f8f6150d6 | `null` | `लेस देन हैप्पी, मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3) | (none) | 20261226_acc2a672-2d8a-4eb6-81a4-d55daf0a7d1d | `data/raw/typo_20261226T045802Z_02_tag_open_happy_20261226_43963792-40cb-4616-8815-489f8f6150d6_r3.wav` |
| 4 | 20261226_a1ce68a2-3c5a-4be4-8b6d-de9387ebdf6f | `null` | `लेस देन हैप्पी, मुझे ये बिलकुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3) | (none) | 20261226_e37dfe8d-14aa-4ecb-8b7c-dfbae8b62054 | `data/raw/typo_20261226T045802Z_02_tag_open_happy_20261226_a1ce68a2-3c5a-4be4-8b6d-de9387ebdf6f_r4.wav` |
| 5 | 20261226_9e3a863d-d5f0-490d-b00a-556cd4b7ae25 | `null` | `लेस देन हैप्पी। मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3) | (none) | 20261226_4817bd05-1581-42be-ac88-6055da4d4d3c | `data/raw/typo_20261226T045802Z_02_tag_open_happy_20261226_9e3a863d-d5f0-490d-b00a-556cd4b7ae25_r5.wav` |

### `happy>` (missing opening <)

Text: `happy>मुझे यह बिल्कुल पसंद नहीं है।` (35 chars).
Clips with added words anywhere: 5 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `["Some of the audio could not be quality-checked, so it may contain mistakes."]`, `null`.
Listening check: repeat 1 is confirmed by ear (data/raw/listen/typos/2_no_open.wav): clearly says "greater than". Other repeats were not listened to.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8 | `null` | `गॉडडेन, मुझे यह बिल्कुल पसंद नहीं है।` | गॉडडेन (token 1) | (none) | 20261226_e1f720c7-1e0f-4163-8312-ed8d096eb7ff | `data/raw/typo_20261226T045802Z_03_tag_close_happy_20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8_r1.wav` |
| 2 | 20261226_fc5dd0d4-da3d-4db1-813c-77acc84b287d | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_b62dd29e-7624-44be-a885-8090c1eaf566 | `data/raw/typo_20261226T045802Z_03_tag_close_happy_20261226_fc5dd0d4-da3d-4db1-813c-77acc84b287d_r2.wav` |
| 3 | 20261226_d2c9aa54-82b0-4563-b931-0c9b93c673ee | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_24ad524c-3ee6-4824-8901-79fee5f86315 | `data/raw/typo_20261226T045802Z_03_tag_close_happy_20261226_d2c9aa54-82b0-4563-b931-0c9b93c673ee_r3.wav` |
| 4 | 20261226_19997420-d032-462d-9243-61761b63001e | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_71809d1f-10c2-431f-89dd-51b1b0d48edf | `data/raw/typo_20261226T045802Z_03_tag_close_happy_20261226_19997420-d032-462d-9243-61761b63001e_r4.wav` |
| 5 | 20261226_d1cf9096-b735-4da4-9a55-72a364f533f0 | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_83dbc81a-97fe-4456-99ab-0762332943d4 | `data/raw/typo_20261226T045802Z_03_tag_close_happy_20261226_d1cf9096-b735-4da4-9a55-72a364f533f0_r5.wav` |

### `<<happy>` (extra <)

Text: `<<happy>मुझे यह बिल्कुल पसंद नहीं है।` (37 chars).
Clips with added words anywhere: 5 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.
Listening check: repeat 1 is confirmed by ear (data/raw/listen/typos/3_double_open.wav): clearly says "less than". Other repeats were not listened to.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2) | (none) | 20261226_f771aae1-3968-48fd-bb5e-73ff1d3cd125 | `data/raw/typo_20261226T045802Z_04_tag_double_open_20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6_r1.wav` |
| 2 | 20261226_e8c129fc-1fbe-4af1-8141-4ea23177d9a5 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2) | (none) | 20261226_f0b156fe-f7fb-4799-9cd9-3e792cfbe1a5 | `data/raw/typo_20261226T045802Z_04_tag_double_open_20261226_e8c129fc-1fbe-4af1-8141-4ea23177d9a5_r2.wav` |
| 3 | 20261226_a3bfd6c0-68d5-4285-add8-0db70b36eb84 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2) | (none) | 20261226_4b8086eb-e4b5-4219-9d7d-0cae06f97081 | `data/raw/typo_20261226T045802Z_04_tag_double_open_20261226_a3bfd6c0-68d5-4285-add8-0db70b36eb84_r3.wav` |
| 4 | 20261226_e1dfade6-9fbc-4200-837c-eddabba88f2c | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2) | (none) | 20261226_6c6e2a31-f9fd-4439-8373-f6adcce35a59 | `data/raw/typo_20261226T045802Z_04_tag_double_open_20261226_e1dfade6-9fbc-4200-837c-eddabba88f2c_r4.wav` |
| 5 | 20261226_718c0742-ad2d-453a-b4b0-ebd1d3f41cd0 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2) | (none) | 20261226_e35d8e39-1246-43da-a8bd-28161aef5d35 | `data/raw/typo_20261226T045802Z_04_tag_double_open_20261226_718c0742-ad2d-453a-b4b0-ebd1d3f41cd0_r5.wav` |

### `<happy>>` (extra >)

Text: `<happy>>मुझे यह बिल्कुल पसंद नहीं है।` (37 chars).
Clips with added words anywhere: 5 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.
Listening check: repeat 1 is confirmed by ear (data/raw/listen/typos/4_double_close.wav): clearly says "greater than". Other repeats were not listened to.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_0ac0f1ef-1075-43b1-a80d-4e8ccf0a1472 | `data/raw/typo_20261226T045802Z_05_tag_double_close_20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac_r1.wav` |
| 2 | 20261226_588611ba-8713-4b6a-b817-63b330c4f3e3 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_8e9ecf8d-c065-4c9c-b861-2c92d2ba0e38 | `data/raw/typo_20261226T045802Z_05_tag_double_close_20261226_588611ba-8713-4b6a-b817-63b330c4f3e3_r2.wav` |
| 3 | 20261226_8743972e-dd7d-4d32-9eea-61bfcd3b4f57 | `null` | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_470e2e02-ba00-47eb-b6e0-2e184bcce4de | `data/raw/typo_20261226T045802Z_05_tag_double_close_20261226_8743972e-dd7d-4d32-9eea-61bfcd3b4f57_r3.wav` |
| 4 | 20261226_256bb141-c4fd-4d67-969d-456606e1006d | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_c5727f3f-37ea-4f08-9d7c-47f81448e388 | `data/raw/typo_20261226T045802Z_05_tag_double_close_20261226_256bb141-c4fd-4d67-969d-456606e1006d_r4.wav` |
| 5 | 20261226_86d4d9ab-5368-4b62-a783-87e4feab695f | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर (token 1), दैन (token 2) | (none) | 20261226_34537e35-298a-4a62-af1e-51cf25c19c70 | `data/raw/typo_20261226T045802Z_05_tag_double_close_20261226_86d4d9ab-5368-4b62-a783-87e4feab695f_r5.wav` |

### `< happy>` (space after <)

Text: `< happy>मुझे यह बिल्कुल पसंद नहीं है।` (37 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_3688814f-74b7-4d54-992e-76e3fcfb8590 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_f90d9a03-f6dd-4a54-af88-e7a9df9d32f1 | `data/raw/typo_20261226T045802Z_06_tag_space_open_20261226_3688814f-74b7-4d54-992e-76e3fcfb8590_r1.wav` |
| 2 | 20261226_5e61e33d-b3b9-4b93-937c-07bbaf65c6d5 | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_b599e47d-0585-4afb-8c47-e1a89d7a17ae | `data/raw/typo_20261226T045802Z_06_tag_space_open_20261226_5e61e33d-b3b9-4b93-937c-07bbaf65c6d5_r2.wav` |
| 3 | 20261226_f038bfa9-e50d-4e5c-9f0e-bd0e2f24bccc | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_448139f3-98db-4926-b667-c869efe2e5dc | `data/raw/typo_20261226T045802Z_06_tag_space_open_20261226_f038bfa9-e50d-4e5c-9f0e-bd0e2f24bccc_r3.wav` |
| 4 | 20261226_463e3026-a9e1-488c-849e-f9ecce23b592 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_2bef28ad-294c-4f02-a8c4-7128c51d67d9 | `data/raw/typo_20261226T045802Z_06_tag_space_open_20261226_463e3026-a9e1-488c-849e-f9ecce23b592_r4.wav` |
| 5 | 20261226_6b3e52b6-6183-4064-9d1e-513d33a146f9 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_edde7efb-1545-475e-ae79-db10db2e6dfa | `data/raw/typo_20261226T045802Z_06_tag_space_open_20261226_6b3e52b6-6183-4064-9d1e-513d33a146f9_r5.wav` |

### `<happy >` (space before >)

Text: `<happy >मुझे यह बिल्कुल पसंद नहीं है।` (37 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_84d948f6-c12c-44e7-b822-f2df55ef1d9c | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_4dd08867-8f3c-4d0d-80b3-706ffc1325b8 | `data/raw/typo_20261226T045802Z_07_tag_space_close_20261226_84d948f6-c12c-44e7-b822-f2df55ef1d9c_r1.wav` |
| 2 | 20261226_f07e0ce7-de31-46e8-bf07-6397d55f50c3 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_49fa006a-c308-4917-ab6e-564aa41765c4 | `data/raw/typo_20261226T045802Z_07_tag_space_close_20261226_f07e0ce7-de31-46e8-bf07-6397d55f50c3_r2.wav` |
| 3 | 20261226_f0f60266-256e-4de5-9190-d4d809821ae6 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_a5409f28-9735-4ccb-9519-60854624e606 | `data/raw/typo_20261226T045802Z_07_tag_space_close_20261226_f0f60266-256e-4de5-9190-d4d809821ae6_r3.wav` |
| 4 | 20261226_54dd8b42-955a-4607-951a-37ba2ebd67ad | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_59395fc4-b91d-410d-879d-e491e55548f4 | `data/raw/typo_20261226T045802Z_07_tag_space_close_20261226_54dd8b42-955a-4607-951a-37ba2ebd67ad_r4.wav` |
| 5 | 20261226_d154835b-a42c-4e56-9c5a-99531abcf7a9 | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_2df2c205-551a-46c2-8353-82f9e3787adf | `data/raw/typo_20261226T045802Z_07_tag_space_close_20261226_d154835b-a42c-4e56-9c5a-99531abcf7a9_r5.wav` |

### `<happy/>` (self-closing tag)

Text: `<happy/>मुझे यह बिल्कुल पसंद नहीं है।` (37 chars).
Clips with added words anywhere: 5 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.
Listening check: repeat 1 is confirmed by ear (data/raw/listen/typos/5_slash.wav): clearly says "less than" and "greater than". Other repeats were not listened to.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe | `null` | `लेस दैन हैप्पी बाय ग्रेटर दैन, मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), दैन (token 2), हैप्पी (token 3), बाय (token 4), ग्रेटर (token 5), दैन (token 6) | (none) | 20261226_b0a25bdb-bedb-4401-add3-da49c4eebe4b | `data/raw/typo_20261226T045802Z_08_tag_self_close_20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe_r1.wav` |
| 2 | 20261226_8ca4d7a8-3d58-408f-86dc-3c2c2055b0e9 | `null` | `लेस देन हैप्पी बाय ग्रेटर देन, मुझे ये बिलकुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3), बाय (token 4), ग्रेटर (token 5), देन (token 6) | (none) | 20261226_0c25274b-86dc-4405-8995-0abff5e22a8e | `data/raw/typo_20261226T045802Z_08_tag_self_close_20261226_8ca4d7a8-3d58-408f-86dc-3c2c2055b0e9_r2.wav` |
| 3 | 20261226_d9bbebe5-35aa-487d-a5cf-ef8505ea4f51 | `null` | `लेस देन हैप्पी बाय ग्रेटर देन, मुझे ये बिलकुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3), बाय (token 4), ग्रेटर (token 5), देन (token 6) | (none) | 20261226_c9537c82-e3b0-4407-9d40-dbf61b2dde43 | `data/raw/typo_20261226T045802Z_08_tag_self_close_20261226_d9bbebe5-35aa-487d-a5cf-ef8505ea4f51_r3.wav` |
| 4 | 20261226_0f9d34ec-bb4c-4259-8e8a-2ca6137d9b4e | `null` | `लेस देन हैप्पी बाय ग्रेटर देन, मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3), बाय (token 4), ग्रेटर (token 5), देन (token 6) | (none) | 20261226_e74e820a-dece-4fd7-ae47-89640da5fcf3 | `data/raw/typo_20261226T045802Z_08_tag_self_close_20261226_0f9d34ec-bb4c-4259-8e8a-2ca6137d9b4e_r4.wav` |
| 5 | 20261226_6a08d9b6-a77b-4484-b165-d52149c12b26 | `null` | `लेस देन हैप्पी, बाय ग्रेटर देन। मुझे ये बिल्कुल पसंद नहीं है।` | लेस (token 1), देन (token 2), हैप्पी (token 3), बाय (token 4), ग्रेटर (token 5), देन (token 6) | (none) | 20261226_966de81a-3c1b-4cae-973e-59b19947fd02 | `data/raw/typo_20261226T045802Z_08_tag_self_close_20261226_6a08d9b6-a77b-4484-b165-d52149c12b26_r5.wav` |

### `[LAUGH]` (control: valid sound tag)

Text: `[LAUGH]मुझे यह बिल्कुल पसंद नहीं है।` (36 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_d5310116-2e17-44a7-b615-d2407cc40dcd | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_bfaf1775-c7e3-4336-a5a8-045e03357517 | `data/raw/typo_20261226T045802Z_09_sound_control_laugh_20261226_d5310116-2e17-44a7-b615-d2407cc40dcd_r1.wav` |
| 2 | 20261226_5ebbbe9b-d7e8-4e2a-8424-b0c30761d591 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_bd70bed4-dddb-41f1-9b15-02e14c5d996e | `data/raw/typo_20261226T045802Z_09_sound_control_laugh_20261226_5ebbbe9b-d7e8-4e2a-8424-b0c30761d591_r2.wav` |
| 3 | 20261226_a59423dd-3333-4954-b50d-af0f2ae76c72 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_fd07d3e8-963a-4731-847b-409177174ae8 | `data/raw/typo_20261226T045802Z_09_sound_control_laugh_20261226_a59423dd-3333-4954-b50d-af0f2ae76c72_r3.wav` |
| 4 | 20261226_5190ddd5-352e-4790-9abd-83d2128c86cd | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_03f54974-c68c-499b-9567-da522709b1f8 | `data/raw/typo_20261226T045802Z_09_sound_control_laugh_20261226_5190ddd5-352e-4790-9abd-83d2128c86cd_r4.wav` |
| 5 | 20261226_cdf9c553-ba87-4125-b986-c8ec4f898694 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_a14ebc9b-eda1-4aff-b87f-990e44f1197d | `data/raw/typo_20261226T045802Z_09_sound_control_laugh_20261226_cdf9c553-ba87-4125-b986-c8ec4f898694_r5.wav` |

### `[LAUGH` (missing closing ])

Text: `[LAUGHमुझे यह बिल्कुल पसंद नहीं है।` (35 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_563fc3c4-0f5a-44fc-882a-b2d793763b5e | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_3979d9ff-954e-416d-96d7-d37f3f3a40de | `data/raw/typo_20261226T045802Z_10_sound_open_laugh_20261226_563fc3c4-0f5a-44fc-882a-b2d793763b5e_r1.wav` |
| 2 | 20261226_0ceeabc3-4d67-4d32-85ec-cf76837daa22 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_bbb76060-d3cf-4d39-9be1-cb3251ed24fb | `data/raw/typo_20261226T045802Z_10_sound_open_laugh_20261226_0ceeabc3-4d67-4d32-85ec-cf76837daa22_r2.wav` |
| 3 | 20261226_3e1d2269-d0ba-4ca7-9377-a7eb2a681efd | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_0ebbd238-1fc4-4fc8-953f-ed46df7d70cc | `data/raw/typo_20261226T045802Z_10_sound_open_laugh_20261226_3e1d2269-d0ba-4ca7-9377-a7eb2a681efd_r3.wav` |
| 4 | 20261226_cb983d29-d8d2-4bed-9536-d383623cf214 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_f03b7873-5f86-4fb1-9d39-fe02787ea6cd | `data/raw/typo_20261226T045802Z_10_sound_open_laugh_20261226_cb983d29-d8d2-4bed-9536-d383623cf214_r4.wav` |
| 5 | 20261226_4368aecc-88a3-42a7-bb98-e2a51623298e | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_0da4329e-5e19-42f0-a8ba-a3e42462f6fc | `data/raw/typo_20261226T045802Z_10_sound_open_laugh_20261226_4368aecc-88a3-42a7-bb98-e2a51623298e_r5.wav` |

### `LAUGH]` (missing opening [)

Text: `LAUGH]मुझे यह बिल्कुल पसंद नहीं है।` (35 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_67d1df64-5d6e-41b7-ac6e-352485231aa2 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_786bf6c7-793d-4083-889d-24d1103446b6 | `data/raw/typo_20261226T045802Z_11_sound_close_laugh_20261226_67d1df64-5d6e-41b7-ac6e-352485231aa2_r1.wav` |
| 2 | 20261226_3b4a2a20-5406-4905-886c-df43e909a4ac | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_2c04607c-e380-40a2-9120-e18aaea7bdcf | `data/raw/typo_20261226T045802Z_11_sound_close_laugh_20261226_3b4a2a20-5406-4905-886c-df43e909a4ac_r2.wav` |
| 3 | 20261226_3689a5c6-0b0c-44ee-8f5c-30482a29fad2 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_359d0088-4452-4a90-8fe0-c6b880a0b4ff | `data/raw/typo_20261226T045802Z_11_sound_close_laugh_20261226_3689a5c6-0b0c-44ee-8f5c-30482a29fad2_r3.wav` |
| 4 | 20261226_7ef2a467-cf58-4c21-949f-1b908635f438 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_1ca58f10-5921-4c36-8c3a-64b04a3bbe06 | `data/raw/typo_20261226T045802Z_11_sound_close_laugh_20261226_7ef2a467-cf58-4c21-949f-1b908635f438_r4.wav` |
| 5 | 20261226_d03ccc8b-8e39-4535-ad28-3e9ff270daee | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_46088b39-ebeb-4c61-bce7-a5f356521d8f | `data/raw/typo_20261226T045802Z_11_sound_close_laugh_20261226_d03ccc8b-8e39-4535-ad28-3e9ff270daee_r5.wav` |

### `[[LAUGH]]` (extra brackets)

Text: `[[LAUGH]]मुझे यह बिल्कुल पसंद नहीं है।` (38 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_6b951010-ff11-47fe-8474-81723db73ad2 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_7fd974c3-5706-4831-aece-5a01295428df | `data/raw/typo_20261226T045802Z_12_sound_double_laugh_20261226_6b951010-ff11-47fe-8474-81723db73ad2_r1.wav` |
| 2 | 20261226_a59dedb6-4f5b-4bfd-b6a7-9b6ba9d845be | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_a7bbf06e-79d7-475a-b0f8-3174e80b3712 | `data/raw/typo_20261226T045802Z_12_sound_double_laugh_20261226_a59dedb6-4f5b-4bfd-b6a7-9b6ba9d845be_r2.wav` |
| 3 | 20261226_03fa24be-450f-408b-baf3-18c0ec1ffb02 | `null` | `मुझे ये बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_09fa964d-edfb-478d-99a4-afcf8a0f5829 | `data/raw/typo_20261226T045802Z_12_sound_double_laugh_20261226_03fa24be-450f-408b-baf3-18c0ec1ffb02_r3.wav` |
| 4 | 20261226_127c83d1-a6fc-45e2-b7c9-525bcd658f4a | `null` | `मुझे ये बिलकुल पसंद नहीं है।` | (none) | (none) | 20261226_cdeefafb-b039-4ecd-a1b8-59e1257b598f | `data/raw/typo_20261226T045802Z_12_sound_double_laugh_20261226_127c83d1-a6fc-45e2-b7c9-525bcd658f4a_r4.wav` |
| 5 | 20261226_e7ffb2c9-1995-4cfe-9359-d96d1ccfaf0d | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261226_c81735fd-397b-416d-ac1a-3a45dbfff8ab | `data/raw/typo_20261226T045802Z_12_sound_double_laugh_20261226_e7ffb2c9-1995-4cfe-9359-d96d1ccfaf0d_r5.wav` |

### (no prefix) (control: no prefix)

Text: `मुझे यह बिल्कुल पसंद नहीं है।` (29 chars).
Clips with added words anywhere: 0 of 5 (5 clips transcribed). Clips with missing sentence words: 0 of 5.
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | added words anywhere | missing sentence words | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261225_6657a867-083b-4488-b8c3-4b5497fa63de | `data/raw/typo_20261226T045802Z_13_no_prefix_20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789_r1.wav` |
| 2 | 20261225_b82c3502-77f6-4267-bb3d-2e90b11953f6 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261225_c63df569-2cc7-455b-aca7-c9c6ac22714a | `data/raw/typo_20261226T045802Z_13_no_prefix_20261225_b82c3502-77f6-4267-bb3d-2e90b11953f6_r2.wav` |
| 3 | 20261225_bdba58aa-4f5a-4346-b99c-0ea5d6ec225d | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261225_1b71d543-2583-40bd-9ccb-7287e8417343 | `data/raw/typo_20261226T045802Z_13_no_prefix_20261225_bdba58aa-4f5a-4346-b99c-0ea5d6ec225d_r3.wav` |
| 4 | 20261225_48b44ae3-cde5-4384-a83d-69ede26b9df3 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261225_3595ddba-3df0-4667-9911-dee7e9c127ac | `data/raw/typo_20261226T045802Z_13_no_prefix_20261225_48b44ae3-cde5-4384-a83d-69ede26b9df3_r4.wav` |
| 5 | 20261225_6a909b74-1593-42df-872d-3a930cfc0a66 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | (none) | 20261225_9d5697e2-12d0-4544-a734-7af0740664d8 | `data/raw/typo_20261226T045802Z_13_no_prefix_20261225_6a909b74-1593-42df-872d-3a930cfc0a66_r5.wav` |

## Open questions

- The user listened to five clips (repeat 1 of each flagged prefix): every clip clearly says "less than", "greater than" or both. They are confirmed by ear for those five clips only. The other 60 clips from this run were not listened to and stay suspects.
- The word "happy" is not confirmed by ear. `हैप्पी` appears in Saaras transcripts only.
- The detector flags reordered sentence words as added words too, because they do not match the sentence order.
- Status codes, warnings and transcripts are real responses; audio files are in `data/raw/`.
