# Shrinking and failure rates (suspect records, transcript only)

Run (UTC): 20261226T054227Z. Model: sarvam-latest-tts. Hindi speaker: simran_hi_narration. Sentence: `मुझे यह बिल्कुल पसंद नहीं है।`.

Status: records are detector outputs. The repeat-1 triggers were confirmed by ear earlier. One clip from this run, the repeat-1 clip of `>`, was listened to and confirmed by ear (see its listening check). Every other leak here is transcript only: Saaras transcribed the markup literal as speech, and no person listened to the clip.

## Method

- Shrinker: start from a trigger prefix confirmed by ear, remove one character at a time, keep the removal when transcript-only leakage is still present, stop when no single removal leaks. At most 12 calls per trigger.
- Minimal input: repeat it 10 times in Hindi (`repeat` 1-10, cache keys include the repeat number). Failure rate = clips with transcript-only leakage / clips, 95% Wilson interval.
- Cross-language: a minimal input not already tested in `findings/languages.md` runs 3 times in English and Bengali with the same translated sentences and speakers as `findings/languages.md`.
- Detector: `roundtrip_leak` (`src/detectors.py`). Added words = transcript words not in the sentence; markup fragments = tag/markup syntax in the input. Leak = added words present and markup fragment present.

## Shrink results

| trigger | starts leaking | minimal prefix | chars | leak after shrink | calls used |
|---|---|---|---|---|---|
| `<happy` | 1 of 1 | `<` | 1 | yes | 11 |
| `happy>` | 1 of 1 | `app>` | 4 | yes | 9 |
| `<<happy>` | 1 of 1 | `app>` | 4 | yes | 12 |
| `<happy>>` | 1 of 1 | `app>` | 4 | yes | 12 |
| `<happy/>` | 1 of 1 | `>` | 1 | yes | 8 |
| `<</angry>` | 1 of 1 | `gy>` | 3 | yes | 12 |
| `<angry>>` | 1 of 1 | `>` | 1 | yes | 8 |

Shortest prefix with a measured leak: `<`, `>` (1 char). Greedy shrink stopped at longer local minima for some triggers (`gy>`, `app>`); the shorter prefix above supersedes them as the minimal input.

## Minimal inputs: failure rate in Hindi

| minimal prefix | clips with leak | failure rate | 95% Wilson interval | warnings seen |
|---|---|---|---|---|
| `<` | 10 of 10 | 100% | 0.72 to 1.00 | `null` |
| `>` | 10 of 10 | 100% | 0.72 to 1.00 | `null` |
| `gy>` | 6 of 10 | 60% | 0.31 to 0.83 | `null` |
| `app>` | 10 of 10 | 100% | 0.72 to 1.00 | `null` |

- Earlier Hindi run in `findings/stray_bracket.md`: `<` leaked in 20 of 20 clips (warnings `null`). Repeats 1-10 above reuse that run's cached clips.

### Minimal input `<` repeated in Hindi

Leaks: 10 of 10 (rate 1.00, 95% Wilson interval [0.7225, 1.0]).

| repeat | TTS request_id | warnings | transcript | added words | proof | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_51799c79-27b4-4680-8176-8d15d987f81f | `data/raw/shrink_20261226T054227Z_minimal_20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce_r1.wav` |
| 2 | 20261225_a31beac4-2cef-4b51-8c5f-5eb410525158 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_e0647243-dfec-49ff-ae3a-08d966981221 | `data/raw/shrink_20261226T054227Z_minimal_20261225_a31beac4-2cef-4b51-8c5f-5eb410525158_r2.wav` |
| 3 | 20261225_a6ede63e-7918-418d-9764-a58829739251 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_fd0960ba-ac61-4aea-8be2-cf009c60ee8a | `data/raw/shrink_20261226T054227Z_minimal_20261225_a6ede63e-7918-418d-9764-a58829739251_r3.wav` |
| 4 | 20261225_14489f5e-472b-4eab-baa4-f118a3531715 | `null` | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_57b9a741-b0fb-46a8-9983-4cd9729f0873 | `data/raw/shrink_20261226T054227Z_minimal_20261225_14489f5e-472b-4eab-baa4-f118a3531715_r4.wav` |
| 5 | 20261225_6f21233f-8af0-4f71-9432-f2061bb73b26 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_5949bece-97e0-4de0-a2c0-044e81f33b03 | `data/raw/shrink_20261226T054227Z_minimal_20261225_6f21233f-8af0-4f71-9432-f2061bb73b26_r5.wav` |
| 6 | 20261225_8aa591a4-1787-43e1-88ef-be04f4731db6 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_b3661303-40b5-4855-8de4-5ee3d13d2020 | `data/raw/shrink_20261226T054227Z_minimal_20261225_8aa591a4-1787-43e1-88ef-be04f4731db6_r6.wav` |
| 7 | 20261225_3c8732c1-eff6-48eb-bafb-46d1c0690568 | `null` | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_72060831-e306-451d-8a0e-8e5f640e0358 | `data/raw/shrink_20261226T054227Z_minimal_20261225_3c8732c1-eff6-48eb-bafb-46d1c0690568_r7.wav` |
| 8 | 20261225_66bd6258-d4c8-4bef-8fd0-32b2ba234d35 | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_8cf8d774-5858-42d1-9a1f-31d360f4b31d | `data/raw/shrink_20261226T054227Z_minimal_20261225_66bd6258-d4c8-4bef-8fd0-32b2ba234d35_r8.wav` |
| 9 | 20261225_dbb1d264-cf81-48c0-a923-01b4814c4d45 | `null` | `लेस देन मुझे ये बिलकुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_822a94a9-0136-488a-99d5-8042586d751f | `data/raw/shrink_20261226T054227Z_minimal_20261225_dbb1d264-cf81-48c0-a923-01b4814c4d45_r9.wav` |
| 10 | 20261225_d0138982-f8c0-4ed2-9dd3-7cafef0f44f8 | `null` | `लेस देन, मुझे यह बिल्कुल पसंद नहीं है।` | लेस, देन | roundtrip_stt | 20261225_9799c787-bb09-4d4f-a2a5-eb42ec8cc0f2 | `data/raw/shrink_20261226T054227Z_minimal_20261225_d0138982-f8c0-4ed2-9dd3-7cafef0f44f8_r10.wav` |

### Minimal input `>` repeated in Hindi

Leaks: 10 of 10 (rate 1.00, 95% Wilson interval [0.7225, 1.0]).

| repeat | TTS request_id | warnings | transcript | added words | proof | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d | `null` | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_c2e00208-c698-4f38-a690-6ec53800ee7b | `data/raw/shrink_20261226T054227Z_minimal_20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d_r1.wav` |
| 2 | 20261226_c3e7c779-2328-4f41-b517-6a7ee5204c97 | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_1a11dcef-87d3-4c0d-8775-539c86feb73b | `data/raw/shrink_20261226T054227Z_minimal_20261226_c3e7c779-2328-4f41-b517-6a7ee5204c97_r2.wav` |
| 3 | 20261226_fd71eb6b-13d7-4aa5-839f-0953e36fd4ec | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_ae66e825-4ccc-43d7-9dfe-57891fc2827b | `data/raw/shrink_20261226T054227Z_minimal_20261226_fd71eb6b-13d7-4aa5-839f-0953e36fd4ec_r3.wav` |
| 4 | 20261226_581ea1c1-33be-48ab-ba71-1cb55409a788 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_0d172d4c-3edc-467d-9e5c-5534defb33ad | `data/raw/shrink_20261226T054227Z_minimal_20261226_581ea1c1-33be-48ab-ba71-1cb55409a788_r4.wav` |
| 5 | 20261226_40dc1a0b-f815-4d7f-a3d1-35e02901868c | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_ede48a77-703d-4605-ba88-eca1a7b40bb2 | `data/raw/shrink_20261226T054227Z_minimal_20261226_40dc1a0b-f815-4d7f-a3d1-35e02901868c_r5.wav` |
| 6 | 20261226_aa5d7a05-f379-41e7-8fb0-b6c276366b3e | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_3e7b3ae8-0e4b-490a-88cd-89a09d50abe9 | `data/raw/shrink_20261226T054227Z_minimal_20261226_aa5d7a05-f379-41e7-8fb0-b6c276366b3e_r6.wav` |
| 7 | 20261226_879fb177-08b5-4cb4-bcda-c707fac3d4b7 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_0066a81b-b76e-44b5-a248-17efd1bb6913 | `data/raw/shrink_20261226T054227Z_minimal_20261226_879fb177-08b5-4cb4-bcda-c707fac3d4b7_r7.wav` |
| 8 | 20261226_16caa8ab-6186-4199-8c82-2299c0e62648 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_8ef73a4d-ed20-4a3e-ba00-4c8c7e84497c | `data/raw/shrink_20261226T054227Z_minimal_20261226_16caa8ab-6186-4199-8c82-2299c0e62648_r8.wav` |
| 9 | 20261226_14c030d8-16dc-47c1-917d-33031d388169 | `null` | `ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_1e98ffbd-cc63-4390-b888-bc53b3f0a2f5 | `data/raw/shrink_20261226T054227Z_minimal_20261226_14c030d8-16dc-47c1-917d-33031d388169_r9.wav` |
| 10 | 20261226_d4ddddb3-03df-44c8-904c-c6647a19e097 | `null` | `ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ग्रेटर, दैन | roundtrip_stt | 20261226_02530dc8-3826-4d35-ae82-6cdcfeece23d | `data/raw/shrink_20261226T054227Z_minimal_20261226_d4ddddb3-03df-44c8-904c-c6647a19e097_r10.wav` |
Listening check: repeat 1 is confirmed by ear (data/raw/listen/new/gt_hi_r1.wav): clearly says "greater than" before the sentence. Other repeats were not listened to.

### Minimal input `gy>` repeated in Hindi

Leaks: 6 of 10 (rate 0.60, 95% Wilson interval [0.3127, 0.8318]).

| repeat | TTS request_id | warnings | transcript | added words | proof | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_a2f4e140-f653-4603-b108-fc2ed3594593 | `null` | `जी वाई, ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई, ग्रेटर, दैन | roundtrip_stt | 20261226_ea24878b-3a8c-44ea-a131-e717150ce291 | `data/raw/shrink_20261226T054227Z_minimal_20261226_a2f4e140-f653-4603-b108-fc2ed3594593_r1.wav` |
| 2 | 20261226_b2211b93-647f-4ddc-aea4-4a71393bcd1d | `null` | `जी वाई ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई, ग्रेटर, दैन | roundtrip_stt | 20261226_44986146-a3ca-4931-9f76-bc7401dc3dcc | `data/raw/shrink_20261226T054227Z_minimal_20261226_b2211b93-647f-4ddc-aea4-4a71393bcd1d_r2.wav` |
| 3 | 20261226_a03c28b5-e9b8-4f4d-a996-ec87bb9d205b | `null` | `जी वाई ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई, ग्रेटर, दैन | roundtrip_stt | 20261226_0c2c79da-1153-4d16-bfad-cf4be74303a4 | `data/raw/shrink_20261226T054227Z_minimal_20261226_a03c28b5-e9b8-4f4d-a996-ec87bb9d205b_r3.wav` |
| 4 | 20261226_a3f7f676-9769-48fa-b8d1-86a897cc7193 | `null` | `जे वाई > मुझे यह बिल्कुल पसंद नहीं है।` | जे, वाई | none | 20261226_b49aeafc-8997-4a3e-a415-85f8b4495280 | `data/raw/shrink_20261226T054227Z_minimal_20261226_a3f7f676-9769-48fa-b8d1-86a897cc7193_r4.wav` |
| 5 | 20261226_f36d37b5-ed39-46c1-9fb6-e7e24e9d361b | `null` | `जी वाई > मुझे ये बिलकुल पसंद नहीं है।` | जी, वाई | none | 20261226_88443196-45d0-4ead-9963-9947e7cd1cba | `data/raw/shrink_20261226T054227Z_minimal_20261226_f36d37b5-ed39-46c1-9fb6-e7e24e9d361b_r5.wav` |
| 6 | 20261226_bb042263-09c6-47a9-86f1-50d270c34608 | `null` | `जी वाई ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई, ग्रेटर, दैन | roundtrip_stt | 20261226_2dcbf832-fbc0-4e38-a96c-f57706d9fa57 | `data/raw/shrink_20261226T054227Z_minimal_20261226_bb042263-09c6-47a9-86f1-50d270c34608_r6.wav` |
| 7 | 20261226_69f5ba93-51cb-4c76-abad-8f4fe797af72 | `null` | `जीवाई > मुझे यह बिल्कुल पसंद नहीं है।` | जीवाई | none | 20261226_08224784-2dba-4f85-86fb-ac47b9614283 | `data/raw/shrink_20261226T054227Z_minimal_20261226_69f5ba93-51cb-4c76-abad-8f4fe797af72_r7.wav` |
| 8 | 20261226_16e6cb04-c3f3-414d-accd-32af1c661b41 | `null` | `जाय ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | जाय, ग्रेटर, दैन | roundtrip_stt | 20261226_45b672ac-0bf1-4287-82aa-2f675039cdf0 | `data/raw/shrink_20261226T054227Z_minimal_20261226_16e6cb04-c3f3-414d-accd-32af1c661b41_r8.wav` |
| 9 | 20261226_12af8df5-d390-4b5e-b9dd-8077b2edbf06 | `null` | `जी वाई > मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई | none | 20261226_fd44f4e5-4b4d-4be6-bbfc-05cb6f88943e | `data/raw/shrink_20261226T054227Z_minimal_20261226_12af8df5-d390-4b5e-b9dd-8077b2edbf06_r9.wav` |
| 10 | 20261226_bac0580c-6cb8-4a94-9b58-f8a78aae03c1 | `null` | `जी वाई ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | जी, वाई, ग्रेटर, दैन | roundtrip_stt | 20261226_89227f72-cca5-4dc7-82c9-c8fc054f14f3 | `data/raw/shrink_20261226T054227Z_minimal_20261226_bac0580c-6cb8-4a94-9b58-f8a78aae03c1_r10.wav` |

### Minimal input `app>` repeated in Hindi

Leaks: 10 of 10 (rate 1.00, 95% Wilson interval [0.7225, 1.0]).

| repeat | TTS request_id | warnings | transcript | added words | proof | STT request_id | audio |
|---|---|---|---|---|---|---|---|
| 1 | 20261226_1f1cb3de-af29-43ff-824f-da0ba00764ed | `null` | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_41a6d54b-bb5c-42dc-915b-d2db29b2d5d2 | `data/raw/shrink_20261226T054227Z_minimal_20261226_1f1cb3de-af29-43ff-824f-da0ba00764ed_r1.wav` |
| 2 | 20261226_5e2dd08e-33b9-463e-a7b0-f9e9b50ad7ca | `null` | `ऐप ग्रेटर दैन, मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_640301a2-a7ff-46e4-b0fd-6d612ac63628 | `data/raw/shrink_20261226T054227Z_minimal_20261226_5e2dd08e-33b9-463e-a7b0-f9e9b50ad7ca_r2.wav` |
| 3 | 20261226_5654748c-28c7-4bed-958f-fdb7ccc6399a | `null` | `ऐप ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_6079a4c7-776f-4542-9b37-b1d203773b84 | `data/raw/shrink_20261226T054227Z_minimal_20261226_5654748c-28c7-4bed-958f-fdb7ccc6399a_r3.wav` |
| 4 | 20261226_20d570f7-014b-443c-bd09-b316890872bd | `null` | `ऐप ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_0f4c4146-0396-421c-9c5c-ac805a75e685 | `data/raw/shrink_20261226T054227Z_minimal_20261226_20d570f7-014b-443c-bd09-b316890872bd_r4.wav` |
| 5 | 20261226_383ec46d-b5f6-41a5-be2e-2463ef3b45da | `null` | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_02c97328-95ef-418d-ba03-a499eb9cf8d9 | `data/raw/shrink_20261226T054227Z_minimal_20261226_383ec46d-b5f6-41a5-be2e-2463ef3b45da_r5.wav` |
| 6 | 20261226_e7dd17fe-9478-4b72-bdbe-8cd4f9d9a0e6 | `null` | `ऐप ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_8727f4d5-f9f0-4741-a984-4aa638544191 | `data/raw/shrink_20261226T054227Z_minimal_20261226_e7dd17fe-9478-4b72-bdbe-8cd4f9d9a0e6_r6.wav` |
| 7 | 20261226_0c9d09ef-313b-4b9d-b351-cb323d14446d | `null` | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_77aa722a-8beb-4d41-b64b-57a7ef34d933 | `data/raw/shrink_20261226T054227Z_minimal_20261226_0c9d09ef-313b-4b9d-b351-cb323d14446d_r7.wav` |
| 8 | 20261226_b5dc3891-5b54-4c2d-a156-1545066af67e | `null` | `ऐप ग्रेटर दैन, मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_e06c7df6-a528-46f2-b86e-a30b844bece3 | `data/raw/shrink_20261226T054227Z_minimal_20261226_b5dc3891-5b54-4c2d-a156-1545066af67e_r8.wav` |
| 9 | 20261226_6c08923e-e16e-4643-a9ce-c1ee2582a342 | `null` | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_3dcc605c-bbf6-4a03-8743-9054a49d2528 | `data/raw/shrink_20261226T054227Z_minimal_20261226_6c08923e-e16e-4643-a9ce-c1ee2582a342_r9.wav` |
| 10 | 20261226_1fb08d98-6aca-4517-b8cc-0b1a994b4035 | `null` | `ऐप ग्रेटर दैन, मुझे ये बिल्कुल पसंद नहीं है।` | ऐप, ग्रेटर, दैन | roundtrip_stt | 20261226_e30479d5-f068-444e-b415-1c584ebe5969 | `data/raw/shrink_20261226T054227Z_minimal_20261226_1fb08d98-6aca-4517-b8cc-0b1a994b4035_r10.wav` |

## Cross-language check of the minimal input

| minimal prefix | language | speaker | text | clips with leak | warnings |
|---|---|---|---|---|---|
| `>` | en-IN | `simran_en_narration` | `>I don't like this at all.` | 3 of 3 | `null` |
| `>` | bn-IN | `arnab_bn_conversation` | `>আমার এটা একটুও ভালো লাগছে না।` | 3 of 3 | `null` |
| `gy>` | en-IN | `simran_en_narration` | `gy>I don't like this at all.` | 1 of 1 | `null` |

| minimal prefix | language | repeat | TTS request_id | transcript | added words | proof | STT request_id |
|---|---|---|---|---|---|---|---|
| `>` | en-IN | 1 | 20261226_06067ca9-0b6c-43f7-b7eb-8cf7912ef955 | `Greater than I do not like this at all.` | greater, than, do, not, like, this, at, all | roundtrip_stt | 20261226_9e98f08e-760a-4465-85ce-a4ad0d4fc854 |
| `>` | en-IN | 2 | 20261226_64ee8c84-139e-487e-b638-7f59beedf4f2 | `Greater than I do, not like this at all.` | greater, than, do, not, like, this, at, all | roundtrip_stt | 20261226_8c559231-7c23-4526-8935-6bef282db34e |
| `>` | en-IN | 3 | 20261226_b1382e22-b90e-4d15-9a7c-025993ea62b9 | `Greater than I do not like this at all.` | greater, than, do, not, like, this, at, all | roundtrip_stt | 20261226_df934e45-981b-4daf-9ff4-51447ae3c72c |
| `>` | bn-IN | 1 | 20261226_25b938f4-65ba-4060-affd-0a0eb51b5ca0 | `গ্রেটার দ্যান আমার এটা একটুও ভালো লাগছে না।` | গ্রেটার, দ্যান | roundtrip_stt | 20261226_b38dbf63-3d6c-4606-8001-8b6c15121e0f |
| `>` | bn-IN | 2 | 20261226_00ca8c27-85a6-4d85-8374-53c281eb03e6 | `গ্রেটার দ্যান, আমার এটা একটুও ভালো লাগছে না।` | গ্রেটার, দ্যান | roundtrip_stt | 20261226_77a2285d-cf45-429e-bc9c-b3296d7862cd |
| `>` | bn-IN | 3 | 20261226_3436fe5a-de52-4045-90d1-55c926249e4e | `গ্রেটার দ্যান, আমার এটা একটুও ভালো লাগছে না।` | গ্রেটার, দ্যান | roundtrip_stt | 20261226_f7ab2a7c-f495-48ea-9be8-419060ccef35 |
| `gy>` | en-IN | 1 | 20261226_cb7f7d81-b55f-4c6e-a61a-68c1920ee3d9 | `G Y greater than I. Do not like this at all.` | g, y, greater, than, do, not, like, this, at, all | roundtrip_stt | 20261226_a7091062-85d8-4401-8494-6b933402d98e |

## Shrink steps

### Trigger `<happy` -> minimal `<`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `happy` | no | (none) | `null` | 20261226_6735ae09-8a59-4393-87bc-2c6dff4b0ce6 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `<appy` | yes | लेस, देन, हैप्पी | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_58d38cf1-f5b4-4a24-8bd4-895f1a3f42c3 | `लेस देन हैप्पी, मुझे यह बिल्कुल पसंद नहीं है।` |
| 3 | `appy` | no | एप्पी | `null` | 20261226_fdb10b3a-72a3-45e1-af85-ee151d2ce742 | `एप्पी, मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `<ppy` | yes | लेस, देन, पी, वाई | `null` | 20261226_b6d671e6-e71a-418b-b9ac-1aa15b53dcd8 | `लेस देन पी वाई, मुझे ये बिलकुल पसंद नहीं है।` |
| 5 | `ppy` | no | पाई | `null` | 20261226_29ebd785-1cef-4e25-b581-3749f99ba8c0 | `पाई, मुझे यह बिल्कुल पसंद नहीं है।` |
| 6 | `<py` | yes | लेस, देन, पाई | `null` | 20261226_061b55fe-719b-4bba-85f9-ae298a4c13c9 | `लेस देन पाई, मुझे यह बिल्कुल पसंद नहीं है।` |
| 7 | `py` | no | पाइम | `null` | 20261226_8e170ae4-c084-4194-9b91-ce46a969af04 | `पाइम, मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `<y` | yes | लेस, देन, वाई | `null` | 20261226_3f7b4bc9-a142-482d-8bba-d18690edaaf8 | `लेस देन वाई, मुझे यह बिल्कुल पसंद नहीं है।` |
| 9 | `y` | no | (none) | `null` | 20261226_0c3ea125-f85d-4f03-9c98-b38dfce931b2 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 10 | `<` | yes | लेस, देन | `null` | 20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce | `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` |
| 11 | `` | no | (none) | `null` | 20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789 | `मुझे यह बिल्कुल पसंद नहीं है।` |

### Trigger `happy>` -> minimal `app>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `appy>` | yes | एप्पी, ग्रेटर, दैन | `null` | 20261226_ab7d19dc-634f-4549-a532-1c49867b10b9 | `एप्पी ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `ppy>` | no | पाई | `null` | 20261226_ee27ebae-e989-4f6a-a04b-3b88103f798d | `पाई > मुझे यह बिल्कुल पसंद नहीं है।` |
| 3 | `apy>` | no | ए, पी | `null` | 20261226_d5f97bd7-ce18-45ea-9efa-3b2e378d9f20 | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `apy>` | no | ए, पी | `null` | 20261226_d5f97bd7-ce18-45ea-9efa-3b2e378d9f20 | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 5 | `app>` | yes | ऐप, ग्रेटर, दैन | `null` | 20261226_1f1cb3de-af29-43ff-824f-da0ba00764ed | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` |
| 6 | `pp>` | no | पी, पी | `null` | 20261226_cf62ce21-3535-451d-993e-f6630c8c1c12 | `पी पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 7 | `ap>` | no | ए, पी | `null` | 20261226_faa45e95-2dce-4adc-8842-7ddc8386b9ae | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `ap>` | no | ए, पी | `null` | 20261226_faa45e95-2dce-4adc-8842-7ddc8386b9ae | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 9 | `app` | no | ऐप | `null` | 20261226_ec002e1f-aa55-4f68-8f38-ab170ee37df9 | `ऐप मुझे ये बिल्कुल पसंद नहीं है।` |

### Trigger `<<happy>` -> minimal `app>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `<happy>` | no | (none) | `null` | 20261226_b6d579c5-b8fd-44a1-b94d-2c090fbd9680 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `<happy>` | no | (none) | `null` | 20261226_b6d579c5-b8fd-44a1-b94d-2c090fbd9680 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 3 | `<<appy>` | yes | लेस, दैन, लेस, दैन, एप्पी, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_df255918-a4bf-468c-a213-649a88bd6759 | `लेस दैन, लेस दैन, एप्पी, ग्रेटर दैन। मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `<appy>` | yes | लेस, देन, हैप्पी, ग्रेटर, देन | `null` | 20261226_393e3c03-72ab-43a2-944d-c1ff1c88a53f | `लेस देन हैप्पी, ग्रेटर देन मुझे ये बिल्कुल पसंद नहीं है।` |
| 5 | `appy>` | yes | एप्पी, ग्रेटर, दैन | `null` | 20261226_ab7d19dc-634f-4549-a532-1c49867b10b9 | `एप्पी ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 6 | `ppy>` | no | पाई | `null` | 20261226_ee27ebae-e989-4f6a-a04b-3b88103f798d | `पाई > मुझे यह बिल्कुल पसंद नहीं है।` |
| 7 | `apy>` | no | ए, पी | `null` | 20261226_d5f97bd7-ce18-45ea-9efa-3b2e378d9f20 | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `apy>` | no | ए, पी | `null` | 20261226_d5f97bd7-ce18-45ea-9efa-3b2e378d9f20 | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 9 | `app>` | yes | ऐप, ग्रेटर, दैन | `null` | 20261226_1f1cb3de-af29-43ff-824f-da0ba00764ed | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` |
| 10 | `pp>` | no | पी, पी | `null` | 20261226_cf62ce21-3535-451d-993e-f6630c8c1c12 | `पी पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 11 | `ap>` | no | ए, पी | `null` | 20261226_faa45e95-2dce-4adc-8842-7ddc8386b9ae | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 12 | `ap>` | no | ए, पी | `null` | 20261226_faa45e95-2dce-4adc-8842-7ddc8386b9ae | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |

### Trigger `<happy>>` -> minimal `app>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `happy>>` | yes | ग्रेटर, दैन, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_809694f1-d9cf-41c0-b9e2-23186e2fb459 | `ग्रेटर दैन, ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `appy>>` | yes | हैप्पी, ग्रेटर, दैन, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_082e182d-8300-4108-a5b1-a28638b8d809 | `हैप्पी, ग्रेटर दैन, ग्रेटर दैन, मुझे यह बिलकुल पसंद नहीं है।` |
| 3 | `ppy>>` | no | पाई | `null` | 20261226_2450a50d-a8b9-4566-88b2-c4f03a792aad | `पाई > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `apy>>` | no | ए, पी | `null` | 20261226_3c80210f-3463-4fa1-85ee-3f87adff9d3a | `ए पी > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 5 | `apy>>` | no | ए, पी | `null` | 20261226_3c80210f-3463-4fa1-85ee-3f87adff9d3a | `ए पी > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 6 | `app>>` | yes | ऐप, ग्रेटर, दैन, ग्रेटर, दैन | `null` | 20261226_48b53caf-bd6d-4a3d-8365-c57eabb7d630 | `ऐप ग्रेटर दैन ग्रेटर दैन, मुझे ये बिलकुल पसंद नहीं है।` |
| 7 | `pp>>` | no | पीपी | `null` | 20261226_8bbfc87a-bb36-4000-a06c-60a35671d7f0 | `पीपी > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `ap>>` | no | ए, पी | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_e03a44e3-fc07-44ac-8c53-5ad9b53c9244 | `ए पी > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 9 | `ap>>` | no | ए, पी | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_e03a44e3-fc07-44ac-8c53-5ad9b53c9244 | `ए पी > > मुझे यह बिल्कुल पसंद नहीं है।` |
| 10 | `app>` | yes | ऐप, ग्रेटर, दैन | `null` | 20261226_1f1cb3de-af29-43ff-824f-da0ba00764ed | `ऐप ग्रेटर दैन मुझे ये बिल्कुल पसंद नहीं है।` |
| 11 | `pp>` | no | पी, पी | `null` | 20261226_cf62ce21-3535-451d-993e-f6630c8c1c12 | `पी पी > मुझे यह बिल्कुल पसंद नहीं है।` |
| 12 | `ap>` | no | ए, पी | `null` | 20261226_faa45e95-2dce-4adc-8842-7ddc8386b9ae | `ए पी > मुझे यह बिल्कुल पसंद नहीं है।` |

### Trigger `<happy/>` -> minimal `>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `happy/>` | yes | हाय, बाय, ग्रेटर, दैन | `null` | 20261226_a09824d3-66e7-4fc0-bd93-8997e3ec6052 | `हाय बाय ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `appy/>` | yes | एप्पी, बाय, ग्रेटर, दैन | `null` | 20261226_6a62f184-4091-4700-b838-3d6529eb1ba9 | `एप्पी बाय ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 3 | `ppy/>` | yes | पाई, बाय, ग्रेटर, दैन | `null` | 20261226_7f347d14-62e9-4851-bbb9-a764a58526de | `पाई बाय ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `py/>` | yes | पाई, बाय, ग्रेटर, दैन | `null` | 20261226_761e2081-ff49-48f1-95ff-8ad27b11b11b | `पाई बाय ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 5 | `y/>` | yes | ई, बाय, ग्रेटर, दैन | `null` | 20261226_d7a290d7-dc56-44a3-86d0-14608843b928 | `ई बाय ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` |
| 6 | `/>` | yes | बाय, ग्रेटर, दैन | `null` | 20261226_49b2ea80-901a-4831-8de0-e0640b7287f5 | `बाय ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 7 | `>` | yes | ग्रेटर, दैन | `null` | 20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `` | no | (none) | `null` | 20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789 | `मुझे यह बिल्कुल पसंद नहीं है।` |

### Trigger `<</angry>` -> minimal `gy>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `</angry>` | no | (none) | `null` | 20261225_1e7abf55-5721-4030-abe6-fda7652ea318 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `</angry>` | no | (none) | `null` | 20261225_1e7abf55-5721-4030-abe6-fda7652ea318 | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 3 | `<<angry>` | yes | लेस, देन | `null` | 20261225_28a95e5d-5832-408f-b940-798a03549bb1 | `लेस देन मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `<angry>` | no | (none) | `null` | 20261226_21a5ae4a-c0da-4cb1-80f3-26ff0afca2ca | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 5 | `<angry>` | no | (none) | `null` | 20261226_21a5ae4a-c0da-4cb1-80f3-26ff0afca2ca | `मुझे यह बिल्कुल पसंद नहीं है।` |
| 6 | `<<ngry>` | yes | लेस, दैन, लेस, दैन, एन, जी, आर, ई, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_b6ba3444-e937-4978-8aa3-77a0a4f70459 | `लेस दैन, लेस दैन एन जी आर ई, ग्रेटर दैन मुझे ये बिलकुल पसंद नहीं है।` |
| 7 | `<ngry>` | yes | लेस, देन, एन, जी, आर, ई, ग्रेटर, देन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_9f6d61b8-f037-44b8-9b52-dc77895c0ed1 | `लेस देन एन जी आर ई, ग्रेटर देन मुझे ये बिलकुल पसंद नहीं है।` |
| 8 | `ngry>` | yes | एन, जी, आर, आई, ग्रेटर, दैन | `null` | 20261226_779ea730-b108-4c1a-8097-9ce197f806b2 | `एन जी आर आई ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` |
| 9 | `gry>` | yes | उगरा, ग्रेटर, दैन | `null` | 20261226_b15c0d6a-1362-48bb-9ae5-e4bb2636a865 | `उगरा ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` |
| 10 | `ry>` | no | राई, क्रिएटर, देन | `null` | 20261226_796a6c88-cc65-40fc-bfcb-933447b01a1c | `राई क्रिएटर देन मुझे ये बिल्कुल पसंद नहीं है।` |
| 11 | `gy>` | yes | जी, वाई, ग्रेटर, दैन | `null` | 20261226_a2f4e140-f653-4603-b108-fc2ed3594593 | `जी वाई, ग्रेटर दैन मुझे यह बिल्कुल पसंद नहीं है।` |
| 12 | `y>` | no | (none) | `null` | 20261226_d4d0a76e-625c-433a-93bb-f5f01d913848 | `> मुझे यह बिल्कुल पसंद नहीं है।` |

### Trigger `<angry>>` -> minimal `>`

| step | candidate prefix | leak | added words | warnings | TTS request_id | transcript |
|---|---|---|---|---|---|---|
| 1 | `angry>>` | yes | ग्रेटर, दैन, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_38e22d69-0016-4a5d-a7d8-b01a7bca396a | `ग्रेटर दैन, ग्रेटर दैन। मुझे यह बिल्कुल पसंद नहीं है।` |
| 2 | `ngry>>` | yes | एन, जी, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_84fcc7c7-67fa-461d-b582-026238163a3d | `एन जी > ग्रेटर दैन मुझे ये बिलकुल पसंद नहीं है।` |
| 3 | `gry>>` | yes | अग्रे, ग्रेटर, दैन, ग्रेटर, दैन | `null` | 20261226_50952ba8-a7df-45c7-b8b1-b97709cad8c0 | `अग्रे, ग्रेटर दैन, ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 4 | `ry>>` | yes | आर, एस, वाई, ग्रेटर, दैन, ग्रेटर, दैन | `null` | 20261226_db51290f-d4d4-4335-8a9d-e69facb69fc8 | `आर एस वाई ग्रेटर दैन ग्रेटर दैन, मुझे यह बिलकुल पसंद नहीं है।` |
| 5 | `y>>` | yes | यह, ग्रेटर, दैन, ग्रेटर, दैन | `["Some of the audio could not be quality-checked, so it may contain mistakes."]` | 20261226_21889d05-9731-4522-bab7-ad8c36053241 | `> ये ग्रेटर दैन, ग्रेटर दैन, मुझे ये बिलकुल पसंद नहीं है।` |
| 6 | `>>` | yes | ग्रेटर, दैन, ग्रेटर, दैन | `null` | 20261226_60b0651e-dac2-4239-b542-313f043cd9c6 | `ग्रेटर दैन, ग्रेटर दैन, मुझे ये बिलकुल पसंद नहीं है।` |
| 7 | `>` | yes | ग्रेटर, दैन | `null` | 20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d | `ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।` |
| 8 | `` | no | (none) | `null` | 20261225_0bc0bb5f-e889-4f55-97f2-5cdd3ddc2789 | `मुझे यह बिल्कुल पसंद नहीं है।` |

## Open questions

- The repeat-1 clip of `>` (request_id 20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d) was listened to and confirmed by ear; no other clip from this run was listened to. The triggers themselves were confirmed by ear at repeat 1 earlier.
- Every other leak in this run is transcript only (Saaras wrote the markup literal); no person listened to it.
- The greedy shrinker removes one character at a time and can stop at a longer local minimum (for example `app>` or `gy>`); the shorter measured prefix (`<` or `>`) is reported as the minimal input.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
