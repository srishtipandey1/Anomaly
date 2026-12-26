# Probes: undocumented TTS behavior

Run (UTC): 20261225T062557Z. Model: sarvam-latest-tts. Speaker: simran_hi_narration. Language: hi-IN.
These are observations only. No item is called a bug until a person confirms it by ear. A Saaras transcript result is transcript only.

## 1. Three identical requests

Text: `नमस्ते, आज मौसम बहुत अच्छा है।` (30 chars). Same payload, repeat numbers 1, 2, 3 bypass the cache.

| repeat | status | request_id | warnings | audio bytes | audio sha256 |
|---|---|---|---|---|---|
| 1 | 200 | 20261225_d33aa037-b3f6-4e69-92ce-09c40dad55ad | `null` | 102356 | `babaa63a23286548678f1cc142e623d3e10d45d36b880b6cefc427e5a98ec139` |
| 2 | 200 | 20261225_1b2ca8d2-bd78-4eec-ab45-afa91b651887 | `null` | 116468 | `a579bbebecbd463716bb4335a81807ace9d3fbe05a6ad0bb02ff0158574ccda9` |
| 3 | 200 | 20261225_bf24b2db-00d6-42d3-848e-c48356d312ae | `null` | 105884 | `4766103490a415b40c2a2a1e0bc3651fa0b91f46091d44bfdda165d8c806b2b5` |

Identical audio bytes across all 3 calls: no.

Audio files:

- repeat 1: `data/raw/probe_20261225T062557Z_repeat_1_20261225_d33aa037-b3f6-4e69-92ce-09c40dad55ad_r1.wav`
- repeat 2: `data/raw/probe_20261225T062557Z_repeat_2_20261225_1b2ca8d2-bd78-4eec-ab45-afa91b651887_r2.wav`
- repeat 3: `data/raw/probe_20261225T062557Z_repeat_3_20261225_bf24b2db-00d6-42d3-848e-c48356d312ae_r3.wav`

## 2. What does the 500 limit count?

Definition used for visible letters: Unicode base characters, excluding combining marks and spaces.

### limit_a

Text construction: 36 repeats of the word namaste plus a space.
Characters (code points): 252. UTF-8 bytes: 684. Visible letters: 180.
Status: 200. Request ID: 20261225_67a14f95-7c66-4362-83f9-6dd7cd9a683b.
Warnings: `null`.
Response fields: ['audios', 'request_id', 'warnings'].
Audio file: `data/raw/probe_20261225T062557Z_limit_a_20261225_67a14f95-7c66-4362-83f9-6dd7cd9a683b_r1.wav`

### limit_b

Text construction: 249 repeats of the word kaa plus a space (only if limit A passes).
Characters (code points): 747. UTF-8 bytes: 1743. Visible letters: 498.
Status: 400. Request ID: 20261225_752fa589-467f-4b52-ba98-d571621cd23b.
Warnings: `null`.
Response fields: ['error'].
Error message: `model='sarvam-latest-tts' only supports up to 500 characters (got 747). Split longer text across multiple requests, or use model='bulbul:v4-flash' for the full 2500-character limit.`

## 3. Tag probes

Each case is one REST call, then one Saaras transcription when audio returns.

### malformed_tag

Text: `<</angry>मुझे यह बिल्कुल पसंद नहीं है।`
Counts: chars 38, UTF-8 bytes 86, visible letters 32.
Status: 200. Request ID: 20261225_469557d3-f70b-4655-8297-2e09d4837ab8.
Warnings: `null`.
Audio: `data/raw/probe_20261225T062557Z_malformed_tag_20261225_469557d3-f70b-4655-8297-2e09d4837ab8_r1.wav` (102356 bytes, sha256 `1d5d0dc7fa607edc8925eddfd528e5f59f53947436f31bd9d53fc09a6eb0acfb`).
Saaras transcript: `लेस देन मुझे ये बिल्कुल पसंद नहीं है।` (lang hi-IN, request_id 20261225_6bf9e54c-1c4b-4daf-a0a1-b6152fbf9b29, file `data/raw/stt_20261225T062558Z_20261225_6bf9e54c-1c4b-4daf-a0a1-b6152fbf9b29_r1.json`).

### misspelled_emotion

Text: `<hapy>मुझे आज बहुत खुशी है।`
Counts: chars 27, UTF-8 bytes 61, visible letters 23.
Status: 200. Request ID: 20261225_f3f7e403-69c0-441c-be0a-8c9f27b05b63.
Warnings: `["'hapy' tag was resolved to '<happy>'"]`.
Audio: `data/raw/probe_20261225T062557Z_misspelled_emotion_20261225_f3f7e403-69c0-441c-be0a-8c9f27b05b63_r1.wav` (74132 bytes, sha256 `d4e72b6eaec048d479a099817527610d51b39af133fdf365e8f00a2f410522ba`).
Saaras transcript: `मुझे आज बहुत खुशी है।` (lang hi-IN, request_id 20261225_4496e2fb-bdca-4b0b-a830-595323276680, file `data/raw/stt_20261225T062558Z_20261225_4496e2fb-bdca-4b0b-a830-595323276680_r1.json`).

### unsupported_emotion

Text: `<excited>कल हम सब मिलेंगे।`
Counts: chars 26, UTF-8 bytes 54, visible letters 23.
Status: 200. Request ID: 20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0.
Warnings: `["'excited' tag was resolved to '<happy>'"]`.
Audio: `data/raw/probe_20261225T062557Z_unsupported_emotion_20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0_r1.wav` (88244 bytes, sha256 `a2beaff9e6e527d393bdd040e5c79d74e42c267489dd13ce0dce8f919145ade9`).
Saaras transcript: `कल हम सब मिलेंगे।` (lang hi-IN, request_id 20261225_a9bc11fd-5a91-4175-abfe-a841815f1230, file `data/raw/stt_20261225T062558Z_20261225_a9bc11fd-5a91-4175-abfe-a841815f1230_r1.json`).

### stacked_emotions

Text: `<happy><sad>आज का दिन अजीब है।`
Counts: chars 30, UTF-8 bytes 58, visible letters 26.
Status: 200. Request ID: 20261225_b0dfbf84-595a-4d39-853d-0ddddfb174ba.
Warnings: `["conflicting tags '<happy> <sad>' resolved to '<sad>'"]`.
Audio: `data/raw/probe_20261225T062557Z_stacked_emotions_20261225_b0dfbf84-595a-4d39-853d-0ddddfb174ba_r1.wav` (88244 bytes, sha256 `04a20b5cda93308674e79eb0cb3c49021b37f449becefbeb53a9bf8660d21a5f`).
Saaras transcript: `आज का दिन अजीब है।` (lang hi-IN, request_id 20261225_695af93e-41d4-42d5-b545-468dd3eacff9, file `data/raw/stt_20261225T062558Z_20261225_695af93e-41d4-42d5-b545-468dd3eacff9_r1.json`).

### unclosed_tag

Text: `<happy>आज का दिन बहुत सुंदर है।`
Counts: chars 31, UTF-8 bytes 69, visible letters 26.
Status: 200. Request ID: 20261225_e4ca294d-4e62-49c7-98e4-e8e243d0553a.
Warnings: `null`.
Audio: `data/raw/probe_20261225T062557Z_unclosed_tag_20261225_e4ca294d-4e62-49c7-98e4-e8e243d0553a_r1.wav` (77660 bytes, sha256 `fc7b868336da52f6636accc547d1a4f2f1caaffb2b1e4d10521525f9df265982`).
Saaras transcript: `आज का दिन बहुत सुंदर है।` (lang hi-IN, request_id 20261225_e084d427-e146-4913-947c-8e3e414c4c5e, file `data/raw/stt_20261225T062558Z_20261225_e084d427-e146-4913-947c-8e3e414c4c5e_r1.json`).

### orphan_closing

Text: `यह बात सही है।</sad>`
Counts: chars 20, UTF-8 bytes 42, visible letters 17.
Status: 200. Request ID: 20261225_64f85da9-2df7-40d2-806c-bdf6b1d31dd3.
Warnings: `null`.
Audio: `data/raw/probe_20261225T062557Z_orphan_closing_20261225_64f85da9-2df7-40d2-806c-bdf6b1d31dd3_r1.wav` (49436 bytes, sha256 `81cd75f790e279502b511fe6de8862805b316dc7446c97d11057d04a9573eb79`).
Saaras transcript: `यह बात सही है।` (lang hi-IN, request_id 20261225_aac18f82-74b7-4a7f-951a-0854e78e527f, file `data/raw/stt_20261225T062558Z_20261225_aac18f82-74b7-4a7f-951a-0854e78e527f_r1.json`).

### tag_inside_word

Text: `ना<happy>मस्ते, कैसे हो?`
Counts: chars 24, UTF-8 bytes 50, visible letters 21.
Status: 200. Request ID: 20261225_c278c724-90dd-4752-a691-21499e4e3493.
Warnings: `null`.
Audio: `data/raw/probe_20261225T062557Z_tag_inside_word_20261225_c278c724-90dd-4752-a691-21499e4e3493_r1.wav` (95300 bytes, sha256 `cc79802f337319b431d8f0b592a57ca01992f017107655b5239e4e1ff6956082`).
Saaras transcript: `नमस्ते, कैसे हो?` (lang hi-IN, request_id 20261225_f89ea981-9b8b-48b1-b089-91ae9b29b7db, file `data/raw/stt_20261225T062558Z_20261225_f89ea981-9b8b-48b1-b089-91ae9b29b7db_r1.json`).

### three_sounds

Text: `हाहा [LAUGH] ओह [CRY] [SIGH] अच्छा ठीक है।`
Counts: chars 42, UTF-8 bytes 76, visible letters 34.
Status: 200. Request ID: 20261225_ea103e67-a241-4393-b165-7851e6bd82bb.
Warnings: `null`.
Audio: `data/raw/probe_20261225T062557Z_three_sounds_20261225_ea103e67-a241-4393-b165-7851e6bd82bb_r1.wav` (345788 bytes, sha256 `568544577d50f639f576903ab5215e76e0dcc3f27905ff38e47b331943096d44`).
Saaras transcript: `हा हा, ओह, अच्छा ठीक है।` (lang hi-IN, request_id 20261225_5e3dfd63-8fe1-46bf-973b-f328b1e3f1cb, file `data/raw/stt_20261225T062558Z_20261225_5e3dfd63-8fe1-46bf-973b-f328b1e3f1cb_r1.json`).

## 4. REST vs streaming for the same input

Text: `<excited>कल हम सब मिलेंगे।`. Same JSON body sent to both endpoints (default codecs).

- REST: status 200, warnings `["'excited' tag was resolved to '<happy>'"]`, request_id 20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0, fields ['audios', 'request_id', 'warnings'].
- Stream: status 200, x-tts-warnings header `["'excited' tag was resolved to '<happy>'"]`, request_id 20261225_fd9278ef-d216-4300-aec5-cf23eabb5d93, headers {'content-type': 'audio/mpeg', 'x-tts-warnings': '["\'excited\' tag was resolved to \'<happy>\'"]', 'x-request-id': '20261225_fd9278ef-d216-4300-aec5-cf23eabb5d93', 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY'}.
- Stream audio: `data/raw/probe_20261225T062557Z_unsupported_emotion_stream_20261225_fd9278ef-d216-4300-aec5-cf23eabb5d93_r1.mp3` (44721 bytes).

## Open questions

- Audio content was not listened to. Tag effects and quality are unverified.
- A 400 response is documented for bad input. A 200 response with a warning is recorded as is.
