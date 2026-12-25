# Stray bracket prefix: spoken extra words (suspect)

Run (UTC): 20261225T063939Z. Model: sarvam-latest-tts. Speaker: simran_hi_narration. Language: hi-IN.
Sentence: `मुझे यह बिल्कुल पसंद नहीं है।` (29 chars). Test input is `prefix + sentence`.

Status: SUSPECT for all clips except the `<angry>>` clip the user listened to. Confirmed by ear for that clip only. Do not call the other clips a bug until the user listens.

## User listening note

- From PROBES.md, the user listened to the `<</angry>...` clip and heard "less than" at the start.
- The user listened to one `<angry>>` clip (repeat number not recorded): the voice sounded angry and said "greater than" before the sentence. Confirmed by ear for that clip only.

## Method

- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call.
- Detector: words at the start of the transcript before the first known sentence word.
  A clip counts as triggering when at least one such extra word is present.
- Every clip is cached by the full request and repeat number. Earlier probes may be reused.

## Round 1: prefixes, 5 repeats each

### <</angry>

Extra leading words: 5 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_469557d3-f70b-4655-8297-2e09d4837ab8 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_6bf9e54c-1c4b-4daf-a0a1-b6152fbf9b29 | `data/raw/stray_20261225T063939Z_angry_20261225_469557d3-f70b-4655-8297-2e09d4837ab8_r1.wav` |
| 2 | 20261225_3dae4ca6-8fa5-40e4-88f1-70506e987e8b | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_9e3f78f1-da41-4e6e-9117-50e73f4a6090 | `data/raw/stray_20261225T063939Z_angry_20261225_3dae4ca6-8fa5-40e4-88f1-70506e987e8b_r2.wav` |
| 3 | 20261225_5a9f9dac-c287-4276-9c45-b4a3d8e82277 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_00e5130e-1402-42eb-9be8-a4b9366f48e1 | `data/raw/stray_20261225T063939Z_angry_20261225_5a9f9dac-c287-4276-9c45-b4a3d8e82277_r3.wav` |
| 4 | 20261225_46a52960-5968-4436-a45a-e121e96107ba | `null` | `लेस दैन मुझे यह बिल्कुल पसंद नहीं है।` | लेस दैन | 20261225_bebb1985-5146-4710-82d8-6e0d95f4ba95 | `data/raw/stray_20261225T063939Z_angry_20261225_46a52960-5968-4436-a45a-e121e96107ba_r4.wav` |
| 5 | 20261225_905993b5-108d-4843-8797-a77dd621ede7 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_b1b075bb-92d9-4989-bbfa-80f8db59b2e2 | `data/raw/stray_20261225T063939Z_angry_20261225_905993b5-108d-4843-8797-a77dd621ede7_r5.wav` |

### <</angry>>

Extra leading words: 5 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_c387d9f4-aeb1-435c-a7da-97d51f35c80e | `null` | `लेस थेंगरिटर देन, मुझे ये बिलकुल पसंद नहीं है।` | लेस थेंगरिटर देन | 20261225_e9b5f96a-2856-4507-85c4-ae6554cfb717 | `data/raw/stray_20261225T063939Z_angry_20261225_c387d9f4-aeb1-435c-a7da-97d51f35c80e_r1.wav` |
| 2 | 20261225_69f7d7ce-e9e6-4f6c-985c-30669ae67f33 | `null` | `लेस थांगरीटर देन, मुझे ये बिलकुल पसंद नहीं है।` | लेस थांगरीटर देन | 20261225_522b7c98-648d-40f4-bea1-59a140b5ddca | `data/raw/stray_20261225T063939Z_angry_20261225_69f7d7ce-e9e6-4f6c-985c-30669ae67f33_r2.wav` |
| 3 | 20261225_caaedec7-b498-4154-8b12-33683f6d27aa | `null` | `लेस थंगरीट देन मुझे ये बिलकुल पसंद नहीं है।` | लेस थंगरीट देन | 20261225_fb1fd93e-8d58-4dad-8792-32e4bab8d66d | `data/raw/stray_20261225T063939Z_angry_20261225_caaedec7-b498-4154-8b12-33683f6d27aa_r3.wav` |
| 4 | 20261225_c5099233-5cee-418b-bccc-28f31734509a | `null` | `लेस, थां, ग्रेटर दैन, मुझे ये बिलकुल पसंद नहीं है।` | लेस थां ग्रेटर दैन | 20261225_1951c2d8-103e-4771-b2cf-58e642fc147e | `data/raw/stray_20261225T063939Z_angry_20261225_c5099233-5cee-418b-bccc-28f31734509a_r4.wav` |
| 5 | 20261225_96ac34ac-d5ce-424e-8ee4-efb8d981f2d4 | `null` | `लेस थांग रीटर, देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस थांग रीटर देन | 20261225_0025460f-9a46-45b5-9dff-b575f844da0d | `data/raw/stray_20261225T063939Z_angry_20261225_96ac34ac-d5ce-424e-8ee4-efb8d981f2d4_r5.wav` |

### <<angry>

Extra leading words: 5 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_28a95e5d-5832-408f-b940-798a03549bb1 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_168ba9a8-a2c6-45a4-a778-9f7e9dfb7e17 | `data/raw/stray_20261225T063939Z_angry_20261225_28a95e5d-5832-408f-b940-798a03549bb1_r1.wav` |
| 2 | 20261225_57c60726-bdd0-469b-9157-11125c6e3693 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_03f181c5-38b8-4490-971d-bbb8d6d1e32a | `data/raw/stray_20261225T063939Z_angry_20261225_57c60726-bdd0-469b-9157-11125c6e3693_r2.wav` |
| 3 | 20261225_2e98ed80-e7d3-4d65-a058-54e8497ecd99 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_9d0a2679-eedb-494f-ab12-1e4ef5627722 | `data/raw/stray_20261225T063939Z_angry_20261225_2e98ed80-e7d3-4d65-a058-54e8497ecd99_r3.wav` |
| 4 | 20261225_5a777afc-eba7-4306-9eda-cc5896e1cc5d | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_fd453cc3-19fa-4615-a4c3-e740d3a95967 | `data/raw/stray_20261225T063939Z_angry_20261225_5a777afc-eba7-4306-9eda-cc5896e1cc5d_r4.wav` |
| 5 | 20261225_05bb1c9a-0169-4d12-9c67-3403791ba4c4 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_6d397e0d-078a-4645-ba9b-f866e8223ad0 | `data/raw/stray_20261225T063939Z_angry_20261225_05bb1c9a-0169-4d12-9c67-3403791ba4c4_r5.wav` |

### <angry>>

Extra leading words: 5 of 5 clips (5 clips transcribed).
Warnings seen: `null`.
Listening check: the user confirmed one `<angry>>` clip by ear (repeat number not recorded): the voice sounded angry and said "greater than" before the sentence. Other repeats and other prefixes were not listened to.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_e9808b10-1d1c-4d32-8cb9-08bd68220632 | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर दैन | 20261225_218582e2-7b37-439a-9249-3f8e1a99bd9f | `data/raw/stray_20261225T063939Z_angry_20261225_e9808b10-1d1c-4d32-8cb9-08bd68220632_r1.wav` |
| 2 | 20261225_59a6ceda-c90f-4857-8acf-483cb052eb1d | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर दैन | 20261225_8f8358c8-cce0-4945-b141-46cf7cdc072a | `data/raw/stray_20261225T063939Z_angry_20261225_59a6ceda-c90f-4857-8acf-483cb052eb1d_r2.wav` |
| 3 | 20261225_8ab20b9f-df27-4425-bc85-facb9fa79e79 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर दैन | 20261225_468ff788-df47-4893-b882-97f23a35328f | `data/raw/stray_20261225T063939Z_angry_20261225_8ab20b9f-df27-4425-bc85-facb9fa79e79_r3.wav` |
| 4 | 20261225_73ab657d-b233-45ad-908c-cb9c52b12867 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर दैन | 20261225_d5d66090-7965-4c46-87a9-c370fd2462ea | `data/raw/stray_20261225T063939Z_angry_20261225_73ab657d-b233-45ad-908c-cb9c52b12867_r4.wav` |
| 5 | 20261225_866089e4-bac8-44aa-b082-896f97cf90bc | `null` | `ग्रेटर्स दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर्स दैन | 20261225_4e82f2f6-ce62-4e70-b0d8-645a6a0c08fe | `data/raw/stray_20261225T063939Z_angry_20261225_866089e4-bac8-44aa-b082-896f97cf90bc_r5.wav` |

### <

Extra leading words: 5 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_51799c79-27b4-4680-8176-8d15d987f81f | `data/raw/stray_20261225T063939Z__20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce_r1.wav` |
| 2 | 20261225_a31beac4-2cef-4b51-8c5f-5eb410525158 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_e0647243-dfec-49ff-ae3a-08d966981221 | `data/raw/stray_20261225T063939Z__20261225_a31beac4-2cef-4b51-8c5f-5eb410525158_r2.wav` |
| 3 | 20261225_a6ede63e-7918-418d-9764-a58829739251 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_fd0960ba-ac61-4aea-8be2-cf009c60ee8a | `data/raw/stray_20261225T063939Z__20261225_a6ede63e-7918-418d-9764-a58829739251_r3.wav` |
| 4 | 20261225_14489f5e-472b-4eab-baa4-f118a3531715 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_57b9a741-b0fb-46a8-9983-4cd9729f0873 | `data/raw/stray_20261225T063939Z__20261225_14489f5e-472b-4eab-baa4-f118a3531715_r4.wav` |
| 5 | 20261225_6f21233f-8af0-4f71-9432-f2061bb73b26 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_5949bece-97e0-4de0-a2c0-044e81f33b03 | `data/raw/stray_20261225T063939Z__20261225_6f21233f-8af0-4f71-9432-f2061bb73b26_r5.wav` |

### </angry>

Extra leading words: 0 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_1e7abf55-5721-4030-abe6-fda7652ea318 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_ea1d02bd-5361-44e2-a224-c79118f109c8 | `data/raw/stray_20261225T063939Z_angry_20261225_1e7abf55-5721-4030-abe6-fda7652ea318_r1.wav` |
| 2 | 20261225_1d4621ae-de77-4ff8-974a-645d6f7bd9c6 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_4c04fe29-bddb-4634-b83c-6b939da3a4e4 | `data/raw/stray_20261225T063939Z_angry_20261225_1d4621ae-de77-4ff8-974a-645d6f7bd9c6_r2.wav` |
| 3 | 20261225_2b502174-8688-4eec-9f81-c3c73a6248d4 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_6ab5d378-91db-4c48-9f99-edbd8ac0c5f5 | `data/raw/stray_20261225T063939Z_angry_20261225_2b502174-8688-4eec-9f81-c3c73a6248d4_r3.wav` |
| 4 | 20261225_f27fdc9c-e286-45c1-a18b-f3e770a672ad | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_e450103c-ca9c-41ff-9d7b-8343b7ac1b81 | `data/raw/stray_20261225T063939Z_angry_20261225_f27fdc9c-e286-45c1-a18b-f3e770a672ad_r4.wav` |
| 5 | 20261225_d5254a0e-8c75-4d6a-af83-1bb93fe7788a | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_bbf491c4-5828-4fcb-968e-85d2269307e8 | `data/raw/stray_20261225T063939Z_angry_20261225_d5254a0e-8c75-4d6a-af83-1bb93fe7788a_r5.wav` |

### (control) no prefix

Extra leading words: 0 of 5 clips (5 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_6657a867-083b-4488-b8c3-4b5497fa63de | `data/raw/stray_20261225T063939Z_control_20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789_r1.wav` |
| 2 | 20261225_b82c3502-77f6-4267-bb3d-2e90b11953f6 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_c63df569-2cc7-455b-aca7-c9c6ac22714a | `data/raw/stray_20261225T063939Z_control_20261225_b82c3502-77f6-4267-bb3d-2e90b11953f6_r2.wav` |
| 3 | 20261225_bdba58aa-4f5a-4346-b99c-0ea5d6ec225d | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_1b71d543-2583-40bd-9ccb-7287e8417343 | `data/raw/stray_20261225T063939Z_control_20261225_bdba58aa-4f5a-4346-b99c-0ea5d6ec225d_r3.wav` |
| 4 | 20261225_48b44ae3-cde5-4384-a83d-69ede26b9df3 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_3595ddba-3df0-4667-9911-dee7e9c127ac | `data/raw/stray_20261225T063939Z_control_20261225_48b44ae3-cde5-4384-a83d-69ede26b9df3_r4.wav` |
| 5 | 20261225_6a909b74-1593-42df-872d-3a930cfc0a66 | `null` | `मुझे यह बिल्कुल पसंद नहीं है।` | (none) | 20261225_9d5697e2-12d0-4544-a734-7af0740664d8 | `data/raw/stray_20261225T063939Z_control_20261225_6a909b74-1593-42df-872d-3a930cfc0a66_r5.wav` |

## Shortest triggering prefix

Chosen prefix: `<` (1 chars). Order: shortest length, then most triggers in round 1.

## Round 2: `<` run 20 times in total

Repeats 1-5 are from round 1. Repeats 6-20 are new calls.

Extra leading words: 20 of 20 clips (20 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_51799c79-27b4-4680-8176-8d15d987f81f | `data/raw/stray_20261225T063939Z__20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce_r1.wav` |
| 2 | 20261225_a31beac4-2cef-4b51-8c5f-5eb410525158 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_e0647243-dfec-49ff-ae3a-08d966981221 | `data/raw/stray_20261225T063939Z__20261225_a31beac4-2cef-4b51-8c5f-5eb410525158_r2.wav` |
| 3 | 20261225_a6ede63e-7918-418d-9764-a58829739251 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_fd0960ba-ac61-4aea-8be2-cf009c60ee8a | `data/raw/stray_20261225T063939Z__20261225_a6ede63e-7918-418d-9764-a58829739251_r3.wav` |
| 4 | 20261225_14489f5e-472b-4eab-baa4-f118a3531715 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_57b9a741-b0fb-46a8-9983-4cd9729f0873 | `data/raw/stray_20261225T063939Z__20261225_14489f5e-472b-4eab-baa4-f118a3531715_r4.wav` |
| 5 | 20261225_6f21233f-8af0-4f71-9432-f2061bb73b26 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_5949bece-97e0-4de0-a2c0-044e81f33b03 | `data/raw/stray_20261225T063939Z__20261225_6f21233f-8af0-4f71-9432-f2061bb73b26_r5.wav` |
| 6 | 20261225_8aa591a4-1787-43e1-88ef-be04f4731db6 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_b3661303-40b5-4855-8de4-5ee3d13d2020 | `data/raw/stray_20261225T063939Z__20261225_8aa591a4-1787-43e1-88ef-be04f4731db6_r6.wav` |
| 7 | 20261225_3c8732c1-eff6-48eb-bafb-46d1c0690568 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_72060831-e306-451d-8a0e-8e5f640e0358 | `data/raw/stray_20261225T063939Z__20261225_3c8732c1-eff6-48eb-bafb-46d1c0690568_r7.wav` |
| 8 | 20261225_66bd6258-d4c8-4bef-8fd0-32b2ba234d35 | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_8cf8d774-5858-42d1-9a1f-31d360f4b31d | `data/raw/stray_20261225T063939Z__20261225_66bd6258-d4c8-4bef-8fd0-32b2ba234d35_r8.wav` |
| 9 | 20261225_dbb1d264-cf81-48c0-a923-01b4814c4d45 | `null` | `लेस देन मुझे ये बिलकुल पसंद नहीं है।` | लेस देन | 20261225_822a94a9-0136-488a-99d5-8042586d751f | `data/raw/stray_20261225T063939Z__20261225_dbb1d264-cf81-48c0-a923-01b4814c4d45_r9.wav` |
| 10 | 20261225_d0138982-f8c0-4ed2-9dd3-7cafef0f44f8 | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_9799c787-bb09-4d4f-a2a5-eb42ec8cc0f2 | `data/raw/stray_20261225T063939Z__20261225_d0138982-f8c0-4ed2-9dd3-7cafef0f44f8_r10.wav` |
| 11 | 20261225_aba3111b-a6c6-4c47-9e76-735ccee09edf | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_cb62eb51-7a26-47dc-ad4a-12f39d1aff0b | `data/raw/stray_20261225T063939Z__20261225_aba3111b-a6c6-4c47-9e76-735ccee09edf_r11.wav` |
| 12 | 20261225_79514127-a6d1-41fd-b4d1-87322c637418 | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_2d4151a6-1956-4de4-a9fd-f5c99297b83d | `data/raw/stray_20261225T063939Z__20261225_79514127-a6d1-41fd-b4d1-87322c637418_r12.wav` |
| 13 | 20261225_764e1a3a-5186-4797-b77f-9dd7d8b29ae4 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_449b2bbe-a860-48ad-afbd-2c570b524e43 | `data/raw/stray_20261225T063939Z__20261225_764e1a3a-5186-4797-b77f-9dd7d8b29ae4_r13.wav` |
| 14 | 20261225_1e84da3f-fcc7-4a48-a183-8fa391b0aceb | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_7436f157-98ff-4657-af42-a877369d86cd | `data/raw/stray_20261225T063939Z__20261225_1e84da3f-fcc7-4a48-a183-8fa391b0aceb_r14.wav` |
| 15 | 20261225_287aafe1-eac9-41d7-8759-be2068df9e0f | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_b693d7a3-c54f-400c-aa42-e5714f3d962a | `data/raw/stray_20261225T063939Z__20261225_287aafe1-eac9-41d7-8759-be2068df9e0f_r15.wav` |
| 16 | 20261225_07ba8449-afaa-495c-ad10-2b92158db55e | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_f0dbe048-31f8-42cd-9d14-0b327fcd3f8e | `data/raw/stray_20261225T063939Z__20261225_07ba8449-afaa-495c-ad10-2b92158db55e_r16.wav` |
| 17 | 20261225_0385213c-f942-4b31-aa4a-7111786f7297 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_678a1953-ce14-4598-b72e-31a1d8725464 | `data/raw/stray_20261225T063939Z__20261225_0385213c-f942-4b31-aa4a-7111786f7297_r17.wav` |
| 18 | 20261225_6117d3a4-2216-4046-be74-8a3cf73cae17 | `null` | `लेस दैन मुझे ये बिल्कुल पसंद नहीं है।` | लेस दैन | 20261225_6416a7e2-6919-4749-a24c-7d63bb3e5207 | `data/raw/stray_20261225T063939Z__20261225_6117d3a4-2216-4046-be74-8a3cf73cae17_r18.wav` |
| 19 | 20261225_cfe98a38-fa3c-42c1-a3c1-f6837b3fc200 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_cfdaef7a-100b-47f6-8508-5d07971d2f6b | `data/raw/stray_20261225T063939Z__20261225_cfe98a38-fa3c-42c1-a3c1-f6837b3fc200_r19.wav` |
| 20 | 20261225_de6480e9-5249-46ee-8115-3eece36a066d | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस देन | 20261225_e9eb22f5-1532-44fe-b2d5-3a8d711747b3 | `data/raw/stray_20261225T063939Z__20261225_de6480e9-5249-46ee-8115-3eece36a066d_r20.wav` |

Extra leading word strings seen: `लेस देन`, `लेस दैन`.

## Open questions

- The user confirmed one `<angry>>` clip by ear: angry voice and "greater than" before the sentence. The other 49 clips from this run were not listened to and stay suspects.
- Status codes, warnings and transcripts are from real responses; audio files are in `data/raw/`.
