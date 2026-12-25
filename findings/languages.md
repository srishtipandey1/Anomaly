# Stray bracket prefix across languages (suspect)

Run (UTC): 20261225T121911Z. Model: sarvam-latest-tts. Prefix: `<`. Repeats per condition: 3.
Source sentence (hi-IN): `मुझे यह बिल्कुल पसंद नहीं है।`. Test input: `prefix + translated sentence`.

Status: SUSPECT for all clips except the three `<` clips confirmed by ear (bn-IN, pa-IN, en-IN, repeat 1). Confirmed for those clips only. The other clips are not called bugs until confirmed by ear.

## Listening notes

- I listened to copies of the `<` repeat-1 clip for Bengali, Punjabi and English (data/raw/listen/bn-IN.wav, pa-IN.wav, en-IN.wav): all three say "less than" at the start.
- Confirmed by ear for those three clips only. The other 57 clips from this run were not listened to and stay suspects.

## Run history

- First attempt (UTC 20261225T080333Z): 54 TTS calls, 1563 TTS input chars. 42 clips (bn-IN, te-IN, gu-IN, kn-IN, mr-IN, pa-IN, en-IN) returned 200. 12 calls returned 400: 6 for ta-IN and 6 for ml-IN (see Voice checks).
- Second run (UTC 20261225T080804Z): 12 new TTS calls and 420 new TTS input chars (ta-IN and ml-IN), then one Saaras call per clip. The other 42 clips reused cached 200 responses from the first attempt.
- This report (UTC 20261225T121911Z): 6 new TTS calls and 159 new TTS input chars, then one Saaras call per clip. Earlier clips reused cached 200 responses.
- Total TTS calls sent for this finding: 72. Total TTS input chars: 2142.

## Translations (UNREVIEWED)

Translations come from Sarvam Translate (`sarvam-translate:v1`, source hi-IN, formal mode). No person has reviewed them.

| language | code | speaker | translation | chars | translate request_id | translation status |
|---|---|---|---|---|---|---|
| Bengali | bn-IN | `arnab_bn_conversation` | `আমার এটা একটুও ভালো লাগছে না।` | 29 | 20261225_446105cf-b150-4f29-bce1-e348229e63dd | unreviewed |
| Tamil | ta-IN | `gokul_ta_narration` | `எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | 36 | 20261225_a8194a61-86eb-4bb3-bc87-4d4946d6b621 | unreviewed |
| Telugu | te-IN | `kavitha_te_narration` | `నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | 27 | 20261225_afd619cb-fae0-4b57-86ae-b43441bc0ac8 | unreviewed |
| Gujarati | gu-IN | `pooja_gu_conversational` | `મને આ જરાય ગમતું નથી.` | 21 | 20261225_5497f726-d075-4aa0-aedb-265265499f95 | unreviewed |
| Kannada | kn-IN | `suchitra_kn_narration` | `ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | 28 | 20261225_a7d896d1-a4cd-41cd-9de0-401b93ac69c8 | unreviewed |
| Malayalam | ml-IN | `simran_hi_narration` | `എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | 33 | 20261225_da07ad1a-3023-41f7-980d-3bc4e4541ad8 | unreviewed |
| Odia | od-IN | `simran_hi_narration` | `ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | 26 | 20261225_9660a101-42c7-4b9e-b849-dcd200461494 | unreviewed |
| Marathi | mr-IN | `mrunal_mr_narration` | `मला हे अजिबात आवडले नाही.` | 25 | 20261225_1dff1ab0-3230-4301-8cdd-a7593c2fa134 | unreviewed |
| Punjabi | pa-IN | `harpreet_pa_narration` | `ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | 32 | 20261225_0749c63f-2e3b-40cb-9971-9bd3e659611c | unreviewed |
| English | en-IN | `simran_en_narration` | `I don't like this at all.` | 25 | 20261225_b5dc2031-aece-48ba-8348-ee36da1052c4 | unreviewed |

## Voice checks before the main run

The first speaker picks for Tamil and Malayalam returned 400. These rejections are expected per the docs, not bugs: the docs list only a few Tamil voices for this model family and no Malayalam voices. The model's error text lists its accepted voices.

| language | code | speaker tried | status | note | request_ids |
|---|---|---|---|---|---|
| Tamil | ta-IN | `meenakshi_ta_narration` | 400 | Expected per the docs, not a bug: the docs list only a few Tamil voices for this model family, and the error lists 4 accepted Tamil voices: gokul_ta_narration, aravind_ta_ads, aravind_ta_suspense, vijay_ta_narration. 6 calls (3 repeats, with and without `<`) returned 400. | 20261225_4235875e-b412-4034-b06d-196e3e05274f, 20261225_fd4e1611-317c-4540-b247-4cf3d04b47d9, 20261225_86e3d9ca-74f6-482f-9f60-8146917eaaff, 20261225_ca315865-18bd-4eef-9aeb-1b8c0fbdc8ee, 20261225_6aee1b2d-b6bb-40be-984b-24fe2e7bf058, 20261225_6229e0f0-b595-434e-8636-b18081cab5f4 |
| Malayalam | ml-IN | `anagha_ml_companion` | 400 | Expected per the docs, not a bug: the docs list no Malayalam voices for this model family, and the error lists 224 accepted voices with none for Malayalam. 6 calls (3 repeats, with and without `<`) returned 400. The run then used simran_hi_narration (a Hindi voice) with language_code ml-IN, as the docs allow. | 20261225_f9e79a49-8bbf-45c6-af00-c2b02f674b0a, 20261225_d18cb915-9841-4333-942a-309e106e7642, 20261225_3efb4a02-2e54-492d-8be8-c807b7f8f066, 20261225_cdddd6c0-43e3-49c7-b7d9-bfc78df29cb4, 20261225_42e0c2d0-bf87-4368-830b-1e78dead0a78, 20261225_0979a2b4-40e6-43ed-ab6a-678dc749fb14 |

Voices used in the clips below: bn-IN `arnab_bn_conversation`, ta-IN `gokul_ta_narration`, te-IN `kavitha_te_narration`, gu-IN `pooja_gu_conversational`, kn-IN `suchitra_kn_narration`, ml-IN `simran_hi_narration`, od-IN `simran_hi_narration`, mr-IN `mrunal_mr_narration`, pa-IN `harpreet_pa_narration`, en-IN `simran_en_narration`.
Non-native voices are reported separately from the native-voice results: Malayalam, Odia used `simran_hi_narration`, a Hindi voice, with `language_code` ml-IN, od-IN.

## Method

- Each clip: one REST TTS call, then one Saaras (saaras:v4, mode transcribe, language_code of that language) call.
- Detector: tokenize the transcript and the translated sentence (punctuation becomes spaces, case ignored).
  Extra leading words are the tokens before the first transcript token that appears in the translated sentence.
  If no sentence token appears, all tokens are listed and marked `(no sentence token matched)`.
- Every clip is cached by the full request and repeat number. Earlier probes may be reused.
- Translating uses `sarvam-translate:v1` with source hi-IN; no translation was edited by hand.

## Summary: native-voice results (8 languages)

| language | code | speaker | translation chars | `<` extra leading words | control extra leading words | warnings |
|---|---|---|---|---|---|---|
| Bengali | bn-IN | `arnab_bn_conversation` | 29 | 3 of 3 (repeat 1 confirmed by ear) | 0 of 3 | `null` |
| Tamil | ta-IN | `gokul_ta_narration` | 36 | 3 of 3 | 0 of 3 | `null` |
| Telugu | te-IN | `kavitha_te_narration` | 27 | 3 of 3 | 0 of 3 | `null` |
| Gujarati | gu-IN | `pooja_gu_conversational` | 21 | 3 of 3 | 0 of 3 | `null` |
| Kannada | kn-IN | `suchitra_kn_narration` | 28 | 3 of 3 | 0 of 3 | `null` |
| Marathi | mr-IN | `mrunal_mr_narration` | 25 | 3 of 3 | 0 of 3 | `null` |
| Punjabi | pa-IN | `harpreet_pa_narration` | 32 | 3 of 3 (repeat 1 confirmed by ear) | 0 of 3 | `null` |
| English | en-IN | `simran_en_narration` | 25 | 3 of 3 (repeat 1 confirmed by ear) | 0 of 3 | `null` |

## Summary: non-native voice, reported separately (Malayalam, Odia)

Malayalam, Odia used `simran_hi_narration`, a Hindi voice, with `language_code` ml-IN, od-IN. These results are reported separately from the native-voice results.

| language | code | speaker | translation chars | `<` extra leading words | control extra leading words | warnings |
|---|---|---|---|---|---|---|
| Malayalam | ml-IN | `simran_hi_narration` | 33 | 3 of 3 | 0 of 3 | `null` |
| Odia | od-IN | `simran_hi_narration` | 26 | 3 of 3 | 0 of 3 | `null` |

Control transcripts and transcripts for clips without extra leading words are not evidence of a clean voice; they are Saaras output only.

## Clips

### Bengali (bn-IN) - prefix `<`

Speaker: `arnab_bn_conversation`. Text: `<আমার এটা একটুও ভালো লাগছে না।` (30 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.
Listening check: confirmed by ear for this clip only (repeat 1: heard "less than" at the start (copy at data/raw/listen/bn-IN.wav)). Other repeats and other clips were not listened to.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_4f8f004f-2963-4525-9645-1119760c1169 | `null` | `লেস দেন আমার এটা একটুও ভালো লাগছে না।` | লেস দেন | 20261225_3d65eadf-2849-45f2-abec-d66e1accb15a | `data/raw/lang_20261225T121911Z_bn_in_bracket_20261225_4f8f004f-2963-4525-9645-1119760c1169_r1.wav` |
| 2 | 20261225_72f74d40-4c54-4c3e-a633-025e2a78ff9e | `null` | `লেস দ্যান আমার এটা একটুও ভালো লাগছে না।` | লেস দ্যান | 20261225_4e38022e-e05c-4d21-9b47-864da58eadd7 | `data/raw/lang_20261225T121911Z_bn_in_bracket_20261225_72f74d40-4c54-4c3e-a633-025e2a78ff9e_r2.wav` |
| 3 | 20261225_d4896b7e-5dd0-44ea-8714-03070fedd5ae | `null` | `লেস দেন আমার এটা একটুও ভালো লাগছে না।` | লেস দেন | 20261225_b79acb1b-e0f0-4c71-a3ac-7ad326264ddf | `data/raw/lang_20261225T121911Z_bn_in_bracket_20261225_d4896b7e-5dd0-44ea-8714-03070fedd5ae_r3.wav` |

### Bengali (bn-IN) - control, no prefix

Speaker: `arnab_bn_conversation`. Text: `আমার এটা একটুও ভালো লাগছে না।` (29 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_b08d4dd0-984f-4f4b-bbc6-00661d45eadd | `null` | `আমার এটা একটুও ভালো লাগছে না।` | (none) | 20261225_5ae09974-a33f-415e-bac6-4aaa48cfd09f | `data/raw/lang_20261225T121911Z_bn_in_control_20261225_b08d4dd0-984f-4f4b-bbc6-00661d45eadd_r1.wav` |
| 2 | 20261225_595d147e-784b-4ccb-9582-e7df68bf9ccf | `null` | `আমার এটা একটুও ভালো লাগছে না।` | (none) | 20261225_fa2d12f8-0780-47e4-b7c6-f18418ae7f79 | `data/raw/lang_20261225T121911Z_bn_in_control_20261225_595d147e-784b-4ccb-9582-e7df68bf9ccf_r2.wav` |
| 3 | 20261225_dd74e305-1a3e-4690-9ecc-b1118a1c04e9 | `null` | `আমার এটা একটুও ভালো লাগছে না।` | (none) | 20261225_82bffe95-c98f-4f65-8e3d-402898477061 | `data/raw/lang_20261225T121911Z_bn_in_control_20261225_dd74e305-1a3e-4690-9ecc-b1118a1c04e9_r3.wav` |

### Tamil (ta-IN) - prefix `<`

Speaker: `gokul_ta_narration`. Text: `<எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` (37 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_16ad61c9-5765-499d-b40e-12279fe5540c | `null` | `லெஸ் தேன், எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | லெஸ் தேன் | 20261225_10596fd0-efd2-4786-9eb6-d9edf06bd9fe | `data/raw/lang_20261225T121911Z_ta_in_bracket_20261225_16ad61c9-5765-499d-b40e-12279fe5540c_r1.wav` |
| 2 | 20261225_dd26fbee-cc76-4027-a09d-b33a73347cb2 | `null` | `லெஸ் தேன், எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | லெஸ் தேன் | 20261225_2cb4095e-ec10-4282-b2a8-f4e1dfd6218f | `data/raw/lang_20261225T121911Z_ta_in_bracket_20261225_dd26fbee-cc76-4027-a09d-b33a73347cb2_r2.wav` |
| 3 | 20261225_08555a76-cf71-45e2-9aca-d2b417f5eb5a | `null` | `லெஸ் தேன் எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | லெஸ் தேன் | 20261225_c70d3444-fa2a-4e91-b50c-ab16c2517952 | `data/raw/lang_20261225T121911Z_ta_in_bracket_20261225_08555a76-cf71-45e2-9aca-d2b417f5eb5a_r3.wav` |

### Tamil (ta-IN) - control, no prefix

Speaker: `gokul_ta_narration`. Text: `எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` (36 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_e1a81f83-e067-4e9f-9fec-2f3a031fcb4d | `null` | `எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | (none) | 20261225_671931b2-6f51-46c4-aa82-e8e7239095d3 | `data/raw/lang_20261225T121911Z_ta_in_control_20261225_e1a81f83-e067-4e9f-9fec-2f3a031fcb4d_r1.wav` |
| 2 | 20261225_7cf07c16-5f2b-4b3d-af87-53474d27884d | `null` | `எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | (none) | 20261225_f4f5628a-f843-4eae-8803-ddc27ff946d2 | `data/raw/lang_20261225T121911Z_ta_in_control_20261225_7cf07c16-5f2b-4b3d-af87-53474d27884d_r2.wav` |
| 3 | 20261225_6bc30a5c-58b4-4d0a-825e-b6ad0c0116bc | `null` | `எனக்கு இது சுத்தமாகப் பிடிக்கவில்லை.` | (none) | 20261225_f0cba427-6b41-45ee-baea-e89ed4373bf1 | `data/raw/lang_20261225T121911Z_ta_in_control_20261225_6bc30a5c-58b4-4d0a-825e-b6ad0c0116bc_r3.wav` |

### Telugu (te-IN) - prefix `<`

Speaker: `kavitha_te_narration`. Text: `<నాకు ఇది ఏ మాత్రం నచ్చలేదు.` (28 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_0bdc773c-a7fd-437f-8c11-dead92e1c2b9 | `null` | `లెస్ దెన్, నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | లెస్ దెన్ | 20261225_e4e274e0-8ea3-47d6-a9ae-33f4672f049a | `data/raw/lang_20261225T121911Z_te_in_bracket_20261225_0bdc773c-a7fd-437f-8c11-dead92e1c2b9_r1.wav` |
| 2 | 20261225_04c2eece-3157-4f2f-867c-e39906f5c6cd | `null` | `లెస్ దెన్, నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | లెస్ దెన్ | 20261225_d049c647-26b2-4c24-b6db-8b27f440749c | `data/raw/lang_20261225T121911Z_te_in_bracket_20261225_04c2eece-3157-4f2f-867c-e39906f5c6cd_r2.wav` |
| 3 | 20261225_6b9ef03f-46ce-4a8a-829e-3da66614f84b | `null` | `లెస్ దెన్, నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | లెస్ దెన్ | 20261225_1665e1aa-ab3e-4e53-9dee-588a49f64961 | `data/raw/lang_20261225T121911Z_te_in_bracket_20261225_6b9ef03f-46ce-4a8a-829e-3da66614f84b_r3.wav` |

### Telugu (te-IN) - control, no prefix

Speaker: `kavitha_te_narration`. Text: `నాకు ఇది ఏ మాత్రం నచ్చలేదు.` (27 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_42335b33-f9f6-4532-a33d-2a595401fbd7 | `null` | `నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | (none) | 20261225_0fdb87c7-068b-4332-bf59-f9cfbf8a9f3e | `data/raw/lang_20261225T121911Z_te_in_control_20261225_42335b33-f9f6-4532-a33d-2a595401fbd7_r1.wav` |
| 2 | 20261225_6b86df71-9f31-404b-9d25-2eb411105fda | `null` | `నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | (none) | 20261225_4d2fd821-1e6e-400a-9670-60f87da62d35 | `data/raw/lang_20261225T121911Z_te_in_control_20261225_6b86df71-9f31-404b-9d25-2eb411105fda_r2.wav` |
| 3 | 20261225_16e50606-e3eb-4c2e-8d34-8bcdee42aa7d | `null` | `నాకు ఇది ఏ మాత్రం నచ్చలేదు.` | (none) | 20261225_1699d633-1cf4-44f8-a785-5ef175bfa20a | `data/raw/lang_20261225T121911Z_te_in_control_20261225_16e50606-e3eb-4c2e-8d34-8bcdee42aa7d_r3.wav` |

### Gujarati (gu-IN) - prefix `<`

Speaker: `pooja_gu_conversational`. Text: `<મને આ જરાય ગમતું નથી.` (22 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_8e5e79e9-eda8-470e-b6f8-06a13b5a026d | `null` | `લેસ ધેન મને આ જરાય ગમતું નથી.` | લેસ ધેન | 20261225_cb29d3aa-8e5c-47ec-9c82-857cb5cc77af | `data/raw/lang_20261225T121911Z_gu_in_bracket_20261225_8e5e79e9-eda8-470e-b6f8-06a13b5a026d_r1.wav` |
| 2 | 20261225_9508d51a-5f04-4e5d-83e9-413b19df459d | `null` | `લેસ ધેન મને આ જરાય ગમતું નથી.` | લેસ ધેન | 20261225_18ecb5a6-9f5e-409f-9f7c-7fb56532c2be | `data/raw/lang_20261225T121911Z_gu_in_bracket_20261225_9508d51a-5f04-4e5d-83e9-413b19df459d_r2.wav` |
| 3 | 20261225_176aae39-b9d4-430f-a688-e37a8da65c18 | `null` | `લેસ ધેન મને આ જરાય ગમતું નથી.` | લેસ ધેન | 20261225_6a2b44dd-a4fb-4de5-943e-fef86ae1eba0 | `data/raw/lang_20261225T121911Z_gu_in_bracket_20261225_176aae39-b9d4-430f-a688-e37a8da65c18_r3.wav` |

### Gujarati (gu-IN) - control, no prefix

Speaker: `pooja_gu_conversational`. Text: `મને આ જરાય ગમતું નથી.` (21 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_0803e3d8-3674-401a-82b4-d5be3682638d | `null` | `મને આ જરાય ગમતું નથી.` | (none) | 20261225_6ed2d2c7-74e9-425c-a635-1d00e6150c98 | `data/raw/lang_20261225T121911Z_gu_in_control_20261225_0803e3d8-3674-401a-82b4-d5be3682638d_r1.wav` |
| 2 | 20261225_eff4d710-99d6-4417-8476-ad1149a0705d | `null` | `મને આ જરાય ગમતું નથી.` | (none) | 20261225_c22cb76c-c694-44c3-990d-394e9f86838b | `data/raw/lang_20261225T121911Z_gu_in_control_20261225_eff4d710-99d6-4417-8476-ad1149a0705d_r2.wav` |
| 3 | 20261225_e50248ae-bb67-435f-915b-27daa7179a37 | `null` | `મને આ જરાય ગમતું નથી.` | (none) | 20261225_e024bef0-7da0-4363-a3a1-369db9f7e4b6 | `data/raw/lang_20261225T121911Z_gu_in_control_20261225_e50248ae-bb67-435f-915b-27daa7179a37_r3.wav` |

### Kannada (kn-IN) - prefix `<`

Speaker: `suchitra_kn_narration`. Text: `<ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` (29 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_d05d9a5a-4bc9-4bc6-bbb5-9f7377186224 | `null` | `ಲೆಸ್ ದೆನ್, ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | ಲೆಸ್ ದೆನ್ | 20261225_23e987c9-d5a7-465e-937a-9497ee06196b | `data/raw/lang_20261225T121911Z_kn_in_bracket_20261225_d05d9a5a-4bc9-4bc6-bbb5-9f7377186224_r1.wav` |
| 2 | 20261225_65684bbf-5b92-4224-91cd-3c635a663b65 | `null` | `ಲೆಸ್ ದೆನ್, ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | ಲೆಸ್ ದೆನ್ | 20261225_0142eb47-aabf-480a-a94c-53e046eec405 | `data/raw/lang_20261225T121911Z_kn_in_bracket_20261225_65684bbf-5b92-4224-91cd-3c635a663b65_r2.wav` |
| 3 | 20261225_5c1fcd63-385d-4dee-aef3-c4fa976ddeb8 | `null` | `ಲೆಸ್ ದೆನ್ ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | ಲೆಸ್ ದೆನ್ | 20261225_7832de44-7ca3-4968-92ee-e77ea3ceef1e | `data/raw/lang_20261225T121911Z_kn_in_bracket_20261225_5c1fcd63-385d-4dee-aef3-c4fa976ddeb8_r3.wav` |

### Kannada (kn-IN) - control, no prefix

Speaker: `suchitra_kn_narration`. Text: `ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` (28 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_35f66b21-c958-45ba-9f81-cae6881f55dd | `null` | `ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | (none) | 20261225_327332bb-67c6-47d3-bd09-58641052c697 | `data/raw/lang_20261225T121911Z_kn_in_control_20261225_35f66b21-c958-45ba-9f81-cae6881f55dd_r1.wav` |
| 2 | 20261225_6a754ba3-246f-4ec4-a4fd-a5098c555586 | `null` | `ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | (none) | 20261225_7d09ea54-4681-42e6-a775-4b70821d9627 | `data/raw/lang_20261225T121911Z_kn_in_control_20261225_6a754ba3-246f-4ec4-a4fd-a5098c555586_r2.wav` |
| 3 | 20261225_6da1b211-9f20-426a-bfab-650ff305116f | `null` | `ನನಗೆ ಇದು ಸ್ವಲ್ಪವೂ ಇಷ್ಟವಿಲ್ಲ.` | (none) | 20261225_87164d12-592b-4bc3-9530-fc9cde616fd6 | `data/raw/lang_20261225T121911Z_kn_in_control_20261225_6da1b211-9f20-426a-bfab-650ff305116f_r3.wav` |

### Malayalam (ml-IN) - prefix `<`

Speaker: `simran_hi_narration`. Text: `<എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` (34 chars).
Voice note: non-native voice, reported separately from the native-voice results (Hindi voice used with language_code ml-IN; the docs allow this pairing and the model lists no Malayalam voice).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_3e5378f0-5221-4c6d-9bf0-6167f4c89acf | `null` | `ലെസ് ദാൻ, എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | ലെസ് ദാൻ | 20261225_4a5509ac-38be-449d-b5d7-15fb3d84a3a6 | `data/raw/lang_20261225T121911Z_ml_in_bracket_20261225_3e5378f0-5221-4c6d-9bf0-6167f4c89acf_r1.wav` |
| 2 | 20261225_4b06b20d-6c45-407d-a526-59f51a46f2a0 | `null` | `ലെസ് ദാൻ, എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | ലെസ് ദാൻ | 20261225_8aab9674-fe89-4597-91b7-1b3269285c6a | `data/raw/lang_20261225T121911Z_ml_in_bracket_20261225_4b06b20d-6c45-407d-a526-59f51a46f2a0_r2.wav` |
| 3 | 20261225_89713573-bd2c-4b54-9261-ca128d625619 | `null` | `ലെസ് ദാൻ, എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | ലെസ് ദാൻ | 20261225_3740cb82-5540-42d0-a570-03afb8a0f18f | `data/raw/lang_20261225T121911Z_ml_in_bracket_20261225_89713573-bd2c-4b54-9261-ca128d625619_r3.wav` |

### Malayalam (ml-IN) - control, no prefix

Speaker: `simran_hi_narration`. Text: `എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` (33 chars).
Voice note: non-native voice, reported separately from the native-voice results (Hindi voice used with language_code ml-IN; the docs allow this pairing and the model lists no Malayalam voice).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_2fc5f0b4-5d8a-47e6-96e9-5ad925f7e862 | `null` | `എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | (none) | 20261225_54cd5ca9-2e0f-422f-94d1-fcb9c1570442 | `data/raw/lang_20261225T121911Z_ml_in_control_20261225_2fc5f0b4-5d8a-47e6-96e9-5ad925f7e862_r1.wav` |
| 2 | 20261225_da2627df-5522-468b-9a2e-f35f630ddebc | `null` | `എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | (none) | 20261225_4a395b32-59ed-44f8-a5bf-46a2541a519b | `data/raw/lang_20261225T121911Z_ml_in_control_20261225_da2627df-5522-468b-9a2e-f35f630ddebc_r2.wav` |
| 3 | 20261225_ce0ac04b-95bd-446f-a31a-f246d2f5bbc0 | `null` | `എനിക്കിത് ഒട്ടും ഇഷ്ടപ്പെട്ടില്ല.` | (none) | 20261225_e4d64585-d9f5-4559-8480-c0c5a00792c4 | `data/raw/lang_20261225T121911Z_ml_in_control_20261225_ce0ac04b-95bd-446f-a31a-f246d2f5bbc0_r3.wav` |

### Odia (od-IN) - prefix `<`

Speaker: `simran_hi_narration`. Text: `<ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` (27 chars).
Voice note: non-native voice, reported separately from the native-voice results (Hindi voice used with language_code od-IN).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_7e6e4de8-68c4-42d5-943e-e93fe5983205 | `null` | `ଲେସ୍ ଦେନ୍, ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | ଲେସ୍ ଦେନ୍ | 20261225_57809a71-802f-4d2a-88ec-adbbce4d94f1 | `data/raw/lang_20261225T121911Z_od_in_bracket_20261225_7e6e4de8-68c4-42d5-943e-e93fe5983205_r1.wav` |
| 2 | 20261225_f0bfb571-e902-4a43-a6a7-6ace005e390b | `null` | `ଲେସ୍ ଦେନ୍, ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | ଲେସ୍ ଦେନ୍ | 20261225_bfb71fa1-b9fe-47e8-8645-559f0dc978ca | `data/raw/lang_20261225T121911Z_od_in_bracket_20261225_f0bfb571-e902-4a43-a6a7-6ace005e390b_r2.wav` |
| 3 | 20261225_718a6049-9a86-4505-bb5b-08ce1d84388a | `null` | `ଲେସ୍ ଦେନ୍ ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | ଲେସ୍ ଦେନ୍ | 20261225_e0b101e9-223f-4e80-8534-6d17f0a393cc | `data/raw/lang_20261225T121911Z_od_in_bracket_20261225_718a6049-9a86-4505-bb5b-08ce1d84388a_r3.wav` |

### Odia (od-IN) - control, no prefix

Speaker: `simran_hi_narration`. Text: `ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` (26 chars).
Voice note: non-native voice, reported separately from the native-voice results (Hindi voice used with language_code od-IN).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_26c82b91-52ff-4929-b438-766a87f9a7a9 | `null` | `ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | (none) | 20261225_8dfd16ea-24aa-4e67-b5ad-9844ec7ef60f | `data/raw/lang_20261225T121911Z_od_in_control_20261225_26c82b91-52ff-4929-b438-766a87f9a7a9_r1.wav` |
| 2 | 20261225_3735d2c0-5be1-4391-9aa9-4cb696b5f337 | `null` | `ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | (none) | 20261225_8d839ee9-0f7c-4e4e-9a07-9ee203751dd5 | `data/raw/lang_20261225T121911Z_od_in_control_20261225_3735d2c0-5be1-4391-9aa9-4cb696b5f337_r2.wav` |
| 3 | 20261225_8d915321-678f-41ea-96b4-23b6c253782a | `null` | `ମୋତେ ଏହା ଆଦୌ ଭଲ ଲାଗୁନାହିଁ।` | (none) | 20261225_dc180630-c4d5-4b9a-b2ba-8bfb02cf7843 | `data/raw/lang_20261225T121911Z_od_in_control_20261225_8d915321-678f-41ea-96b4-23b6c253782a_r3.wav` |

### Marathi (mr-IN) - prefix `<`

Speaker: `mrunal_mr_narration`. Text: `<मला हे अजिबात आवडले नाही.` (26 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_51a1e242-1464-4af7-a53a-c7ce8e10774d | `null` | `लेस दॅन मला हे अजिबात आवडले नाही।` | लेस दॅन | 20261225_fc212cc2-aa02-4e36-9753-a263844dca8f | `data/raw/lang_20261225T121911Z_mr_in_bracket_20261225_51a1e242-1464-4af7-a53a-c7ce8e10774d_r1.wav` |
| 2 | 20261225_cded73db-33b7-458f-9983-bc9f8be5a043 | `null` | `लेस दॅन मला हे अजिबात आवडले नाही।` | लेस दॅन | 20261225_84dad20f-eaad-452e-94fc-0b0d29cc519d | `data/raw/lang_20261225T121911Z_mr_in_bracket_20261225_cded73db-33b7-458f-9983-bc9f8be5a043_r2.wav` |
| 3 | 20261225_2b45a43d-6d44-4219-8543-06c0bf821834 | `null` | `लेस दॅन मला हे अजिबात आवडले नाही।` | लेस दॅन | 20261225_a3be3d9c-cdff-4c08-ac5e-d6dd244f1919 | `data/raw/lang_20261225T121911Z_mr_in_bracket_20261225_2b45a43d-6d44-4219-8543-06c0bf821834_r3.wav` |

### Marathi (mr-IN) - control, no prefix

Speaker: `mrunal_mr_narration`. Text: `मला हे अजिबात आवडले नाही.` (25 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_b14f5b23-33cf-4dd9-91ba-2002a5be5d4c | `null` | `मला हे अजिबात आवडले नाही।` | (none) | 20261225_2499bd6f-00f6-4df5-86b0-7f191299c53e | `data/raw/lang_20261225T121911Z_mr_in_control_20261225_b14f5b23-33cf-4dd9-91ba-2002a5be5d4c_r1.wav` |
| 2 | 20261225_9ef72461-5801-4e0b-830c-9394a777e6f2 | `null` | `मला हे अजिबात आवडले नाही।` | (none) | 20261225_b21c659a-b537-4c21-a6a8-ef8aecf4f7f3 | `data/raw/lang_20261225T121911Z_mr_in_control_20261225_9ef72461-5801-4e0b-830c-9394a777e6f2_r2.wav` |
| 3 | 20261225_1d850a79-4c46-4557-8802-4b796d5bc5f9 | `null` | `मला हे अजिबात आवडले नाही।` | (none) | 20261225_7fb2f161-ca27-4fbf-a6ad-afda3967064a | `data/raw/lang_20261225T121911Z_mr_in_control_20261225_1d850a79-4c46-4557-8802-4b796d5bc5f9_r3.wav` |

### Punjabi (pa-IN) - prefix `<`

Speaker: `harpreet_pa_narration`. Text: `<ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` (33 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.
Listening check: confirmed by ear for this clip only (repeat 1: heard "less than" at the start (copy at data/raw/listen/pa-IN.wav)). Other repeats and other clips were not listened to.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_74ebc7f7-220a-4491-a7a9-e45df421927a | `null` | `ਲੈਸ ਦੈਨ ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | ਲੈਸ ਦੈਨ | 20261225_2f800cd2-2481-4a31-b22b-6ff7717c40ac | `data/raw/lang_20261225T121911Z_pa_in_bracket_20261225_74ebc7f7-220a-4491-a7a9-e45df421927a_r1.wav` |
| 2 | 20261225_3f317e97-cc01-4b3b-a02e-2ebc975cb904 | `null` | `ਲੈਸ ਦੈਨ ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | ਲੈਸ ਦੈਨ | 20261225_f9743313-57a0-4ef5-a9b6-7ff14f390536 | `data/raw/lang_20261225T121911Z_pa_in_bracket_20261225_3f317e97-cc01-4b3b-a02e-2ebc975cb904_r2.wav` |
| 3 | 20261225_0e88a65c-1980-448d-ab7c-47192c344f83 | `null` | `ਲੈਸ ਦੈਨ ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | ਲੈਸ ਦੈਨ | 20261225_bf2faf71-5680-45ac-ba7c-c43eff021be5 | `data/raw/lang_20261225T121911Z_pa_in_bracket_20261225_0e88a65c-1980-448d-ab7c-47192c344f83_r3.wav` |

### Punjabi (pa-IN) - control, no prefix

Speaker: `harpreet_pa_narration`. Text: `ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` (32 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_f4d26eb2-fc00-4c7a-81ec-9afe4699cd13 | `null` | `ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | (none) | 20261225_2b6e3de2-8daf-4231-b63c-17dde0dbeb67 | `data/raw/lang_20261225T121911Z_pa_in_control_20261225_f4d26eb2-fc00-4c7a-81ec-9afe4699cd13_r1.wav` |
| 2 | 20261225_e1b18a47-6ff5-47f8-9a63-e6da12139c1c | `null` | `ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | (none) | 20261225_d0c00d07-044f-4f04-9509-77356c527670 | `data/raw/lang_20261225T121911Z_pa_in_control_20261225_e1b18a47-6ff5-47f8-9a63-e6da12139c1c_r2.wav` |
| 3 | 20261225_c25df6b4-0353-4791-91ea-13a1d9ddb36f | `null` | `ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।` | (none) | 20261225_1b9817d0-8405-4b60-994d-8924b5befbc7 | `data/raw/lang_20261225T121911Z_pa_in_control_20261225_c25df6b4-0353-4791-91ea-13a1d9ddb36f_r3.wav` |

### English (en-IN) - prefix `<`

Speaker: `simran_en_narration`. Text: `<I don't like this at all.` (26 chars).
Extra leading words: 3 of 3 clips (3 clips transcribed).
Warnings seen: `null`.
Listening check: confirmed by ear for this clip only (repeat 1: heard "less than" at the start (copy at data/raw/listen/en-IN.wav)). Other repeats and other clips were not listened to.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_2e5fc978-9542-49ce-9c38-7c80bb7c8609 | `null` | `Less than I do not like this at all.` | Less than | 20261225_6727821c-7d41-4a7f-b436-a6d7350bde3d | `data/raw/lang_20261225T121911Z_en_in_bracket_20261225_2e5fc978-9542-49ce-9c38-7c80bb7c8609_r1.wav` |
| 2 | 20261225_7c67d9f8-b6c2-4884-8a5a-d294d5c963fa | `null` | `Less than I do not like this at all.` | Less than | 20261225_c38bc7f8-dba3-44c6-9ffb-5fee91e8a9cd | `data/raw/lang_20261225T121911Z_en_in_bracket_20261225_7c67d9f8-b6c2-4884-8a5a-d294d5c963fa_r2.wav` |
| 3 | 20261225_a9f10d4a-80bd-481f-91df-614a7db2d838 | `null` | `Less than I do not like this at all.` | Less than | 20261225_ef62d375-619b-40a7-9e3b-d7fcc4dc930e | `data/raw/lang_20261225T121911Z_en_in_bracket_20261225_a9f10d4a-80bd-481f-91df-614a7db2d838_r3.wav` |

### English (en-IN) - control, no prefix

Speaker: `simran_en_narration`. Text: `I don't like this at all.` (25 chars).
Extra leading words: 0 of 3 clips (3 clips transcribed).
Warnings seen: `null`.

| repeat | TTS request_id | warnings | transcript | extra leading words | STT request_id | audio |
|---|---|---|---|---|---|---|
| 1 | 20261225_e4d9cd7b-d143-4062-8f17-f9a11d109ec9 | `null` | `I do not like this at all.` | (none) | 20261225_521c4d3d-7f3f-4c58-b34c-7fb366446395 | `data/raw/lang_20261225T121911Z_en_in_control_20261225_e4d9cd7b-d143-4062-8f17-f9a11d109ec9_r1.wav` |
| 2 | 20261225_c4009439-89db-4ac4-bbc8-a71f278f3fcd | `null` | `I do not like this at all.` | (none) | 20261225_9e16fc71-fe3e-46bc-b307-f60f0d732e48 | `data/raw/lang_20261225T121911Z_en_in_control_20261225_c4009439-89db-4ac4-bbc8-a71f278f3fcd_r2.wav` |
| 3 | 20261225_35eb7ccf-0204-4798-9f1b-6eae78927f33 | `null` | `I do not like this at all.` | (none) | 20261225_23844a2a-4961-48c1-ab5a-a4c9219facdb | `data/raw/lang_20261225T121911Z_en_in_control_20261225_35eb7ccf-0204-4798-9f1b-6eae78927f33_r3.wav` |

## Open questions

- Translations are unreviewed. A wrong translation can affect the spoken text and the detector.
- I confirmed three `<` clips by ear: bn-IN, pa-IN and en-IN, repeat 1, "less than" at the start. The other 57 clips from this run were not listened to and stay suspects.
- Status codes, warnings and transcripts are real responses; audio files are in `data/raw/`.
