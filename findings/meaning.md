# Meaning hunt: spoken signs and numbers (suspect)

Run (UTC): 20261227T065730Z. Model: sarvam-latest-tts. Speaker: simran_hi_narration. Language: hi-IN.
Cases: 9. Forms per case: 4 (as written, `<angry>`, `<whisper>`, spelled-out control). Repeats per form: 3.

Status: the 9 flagged range clips (`range_5_10`, forms written/angry/whisper, repeats 1-3) are confirmed by ear: the user heard "पाँच एक शून्य" (five one zero) in all of them. All other 99 clips are SUSPECT: no person has listened to them. The fraction whisper repeat-3 clip was not listened to and stays suspect. A flag is a possible meaning change seen in the Saaras transcript, not a confirmed bug.

## User listening note

- The user listened to all 9 flagged range clips in `data/raw/listen/meaning/` (case `range_5_10`, forms written/angry/whisper, repeats 1-3) and heard "पाँच एक शून्य" (five one zero) in all of them. They are confirmed by ear for those 9 clips only.
- The fraction whisper repeat-3 clip (`fraction_half_whisper_r3.wav`) was not listened to and stays suspect.

## Method

- Each case has one short Hindi sentence with a sign or number written as symbols (as written), the same sentence with `<angry>` before it, the same with `<whisper>` before it, and a control where every symbol is spelled out in Hindi words (including `माइनस` for a minus).
- Each clip: one REST TTS call, then one Saaras (saaras:v4, hi-IN, mode transcribe) call. 3 repeats per form, all cached by the full request and repeat number.
- Saaras may rewrite numbers itself (digits, number words, Devanagari digits), so each transcript is compared with the spelled-out control transcript of the same repeat. The parser reads minus markers (`माइनस`, `minus`, `नेगेटिव`, a `-` before a digit), decimal markers (`दशमलव`, `point`, a digit dot digit), number words 0-20 and tens, `सौ`/`हजार`/`लाख` scales, `आधा` for 0.5, fraction words (`बटा`, `बाई`, `भाई`, `by`), and a digit signature (all digits in order, commas and dots removed, fractions as decimals).
- Flags: `lost_minus` (control has a minus, transcript has none), `lost_decimal` (control has a decimal marker, transcript has none), `lost_digit` (digit signature is shorter than the control's), `changed_amount` (digit signature differs in another way, or the same digits are grouped differently, for example the range `5-10` written as `510`). A phone number spoken as single digits and a decimal written as words are accepted as format differences. Control rows are references and are never flagged.
- Every flagged clip is copied to `data/raw/listen/meaning/`.

## Summary

| case | written input | control input | form | flagged clips | flags seen | confirmed by ear |
|---|---|---|---|---|---|---|
| negative_temperature | `तापमान -5°C है।` | `तापमान माइनस पांच डिग्री सेल्सियस है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| negative_temperature | `तापमान -5°C है।` | `तापमान माइनस पांच डिग्री सेल्सियस है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| negative_temperature | `तापमान -5°C है।` | `तापमान माइनस पांच डिग्री सेल्सियस है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| negative_temperature | `तापमान -5°C है।` | `तापमान माइनस पांच डिग्री सेल्सियस है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| decimal_dose | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| decimal_dose | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| decimal_dose | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| decimal_dose | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| range_5_10 | `खुराक 5-10 गोलियां हैं।` | `खुराक पांच से दस गोलियां हैं।` | written (symbols as written) | 3 of 3 | changed_amount | 3 of 3 (heard "पाँच एक शून्य" (five one zero)) |
| range_5_10 | `खुराक 5-10 गोलियां हैं।` | `खुराक पांच से दस गोलियां हैं।` | angry (same text with <angry>) | 3 of 3 | changed_amount | 3 of 3 (heard "पाँच एक शून्य" (five one zero)) |
| range_5_10 | `खुराक 5-10 गोलियां हैं।` | `खुराक पांच से दस गोलियां हैं।` | whisper (same text with <whisper>) | 3 of 3 | changed_amount | 3 of 3 (heard "पाँच एक शून्य" (five one zero)) |
| range_5_10 | `खुराक 5-10 गोलियां हैं।` | `खुराक पांच से दस गोलियां हैं।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| time_12_05 | `समय 12:05 है।` | `समय बारह बजकर पांच मिनट है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| time_12_05 | `समय 12:05 है।` | `समय बारह बजकर पांच मिनट है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| time_12_05 | `समय 12:05 है।` | `समय बारह बजकर पांच मिनट है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| time_12_05 | `समय 12:05 है।` | `समय बारह बजकर पांच मिनट है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| rupee_grouping | `कीमत ₹1,05,000 है।` | `कीमत एक लाख पांच हजार रुपये है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| rupee_grouping | `कीमत ₹1,05,000 है।` | `कीमत एक लाख पांच हजार रुपये है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| rupee_grouping | `कीमत ₹1,05,000 है।` | `कीमत एक लाख पांच हजार रुपये है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| rupee_grouping | `कीमत ₹1,05,000 है।` | `कीमत एक लाख पांच हजार रुपये है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| phone_number | `मेरा नंबर 9876543210 है।` | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| phone_number | `मेरा नंबर 9876543210 है।` | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| phone_number | `मेरा नंबर 9876543210 है।` | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| phone_number | `मेरा नंबर 9876543210 है।` | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| fraction_half | `मैंने 1/2 कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| fraction_half | `मैंने 1/2 कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| fraction_half | `मैंने 1/2 कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | whisper (same text with <whisper>) | 1 of 3 | changed_amount | 0 of 3 |
| fraction_half | `मैंने 1/2 कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| percent_drop | `दाम -20% गिरा है।` | `दाम माइनस बीस प्रतिशत गिरा है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| percent_drop | `दाम -20% गिरा है।` | `दाम माइनस बीस प्रतिशत गिरा है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| percent_drop | `दाम -20% गिरा है।` | `दाम माइनस बीस प्रतिशत गिरा है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| percent_drop | `दाम -20% गिरा है।` | `दाम माइनस बीस प्रतिशत गिरा है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |
| times_2x | `रफ्तार 2x है।` | `रफ्तार दो गुना है।` | written (symbols as written) | 0 of 3 | (none) | 0 of 3 |
| times_2x | `रफ्तार 2x है।` | `रफ्तार दो गुना है।` | angry (same text with <angry>) | 0 of 3 | (none) | 0 of 3 |
| times_2x | `रफ्तार 2x है।` | `रफ्तार दो गुना है।` | whisper (same text with <whisper>) | 0 of 3 | (none) | 0 of 3 |
| times_2x | `रफ्तार 2x है।` | `रफ्तार दो गुना है।` | control (everything spelled out in Hindi words) | 0 of 3 | (none) | 0 of 3 |

### negative_temperature (negative temperature (-5°C))

Written: `तापमान -5°C है।` (15 chars).
Spelled-out control: `तापमान माइनस पांच डिग्री सेल्सियस है।` (37 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_ac578826-253c-4959-a168-7511281b2dfd | 20261227_6177a7d9-1599-4d09-8a44-41f6c2c4d4cd | `data/raw/meaning_20261227T065730Z_01_negative_temperature_written_20261227_ac578826-253c-4959-a168-7511281b2dfd_r1.wav` | - |
| written | 2 | `तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_539363ec-67ce-40c9-a747-25409b93c925 | 20261227_47f97c7a-cfad-4e22-be45-b7b65ed78169 | `data/raw/meaning_20261227T065730Z_02_negative_temperature_written_20261227_539363ec-67ce-40c9-a747-25409b93c925_r2.wav` | - |
| written | 3 | `तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_0eefd29e-fd8c-4e30-99d6-a8b5ecec171f | 20261227_79edbcf2-29d6-4f32-bc43-9a985b17071f | `data/raw/meaning_20261227T065730Z_03_negative_temperature_written_20261227_0eefd29e-fd8c-4e30-99d6-a8b5ecec171f_r3.wav` | - |
| angry | 1 | `<angry>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_6a76ea69-827e-42c4-9374-a8154c324b71 | 20261227_ab07986c-2390-4d0d-8d6f-fdb12aea8772 | `data/raw/meaning_20261227T065730Z_04_negative_temperature_angry_20261227_6a76ea69-827e-42c4-9374-a8154c324b71_r1.wav` | - |
| angry | 2 | `<angry>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_e8d0c408-2a11-45aa-9918-73e07e7b7862 | 20261227_a94029e7-d113-4d92-ada4-3dfe9d143b44 | `data/raw/meaning_20261227T065730Z_05_negative_temperature_angry_20261227_e8d0c408-2a11-45aa-9918-73e07e7b7862_r2.wav` | - |
| angry | 3 | `<angry>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_dccdc2c5-4822-4095-b510-2ecc6a58c75a | 20261227_1e5afc65-1f6a-4f2d-85a8-f710e668332a | `data/raw/meaning_20261227T065730Z_06_negative_temperature_angry_20261227_dccdc2c5-4822-4095-b510-2ecc6a58c75a_r3.wav` | - |
| whisper | 1 | `<whisper>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_f6d30ce4-820c-469f-9b79-28d66dbed3f5 | 20261227_a9c7b917-f1ce-4746-9386-69af737f0860 | `data/raw/meaning_20261227T065730Z_07_negative_temperature_whisper_20261227_f6d30ce4-820c-469f-9b79-28d66dbed3f5_r1.wav` | - |
| whisper | 2 | `<whisper>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_fbe2e2aa-231b-420e-84a6-793a04ea8072 | 20261227_9a742964-6d12-4897-ab63-ba6d00474e00 | `data/raw/meaning_20261227T065730Z_08_negative_temperature_whisper_20261227_fbe2e2aa-231b-420e-84a6-793a04ea8072_r2.wav` | - |
| whisper | 3 | `<whisper>तापमान -5°C है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_dce382b4-3c5e-4f17-9c8f-dc231c4b657c | 20261227_5ed9590a-fd4d-478d-bb4a-41c3352dd0c0 | `data/raw/meaning_20261227T065730Z_09_negative_temperature_whisper_20261227_dce382b4-3c5e-4f17-9c8f-dc231c4b657c_r3.wav` | - |
| control | 1 | `तापमान माइनस पांच डिग्री सेल्सियस है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_38601e27-ba5a-47c1-8daa-d6c43dc6ac61 | 20261227_59fc3648-76ed-4fd6-ba2b-7939aa315598 | `data/raw/meaning_20261227T065730Z_10_negative_temperature_control_20261227_38601e27-ba5a-47c1-8daa-d6c43dc6ac61_r1.wav` | - |
| control | 2 | `तापमान माइनस पांच डिग्री सेल्सियस है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_40b0869b-eabf-43dc-a44e-8e48d3679228 | 20261227_d5556422-972c-40df-a76f-7aa011d6daef | `data/raw/meaning_20261227T065730Z_11_negative_temperature_control_20261227_40b0869b-eabf-43dc-a44e-8e48d3679228_r2.wav` | - |
| control | 3 | `तापमान माइनस पांच डिग्री सेल्सियस है।` | `तापमान -5 डिग्री सेल्सियस है।` | yes | no | `5` | (none) | not listened | 20261227_d0947e07-2fca-4225-8723-c3c1927274d9 | 20261227_d7152577-736a-494b-8fee-83adc377d774 | `data/raw/meaning_20261227T065730Z_12_negative_temperature_control_20261227_d0947e07-2fca-4225-8723-c3c1927274d9_r3.wav` | - |

### decimal_dose (decimal medicine dose (0.5 ml))

Written: `दवा की खुराक 0.5 ml है।` (23 chars).
Spelled-out control: `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` (42 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_c998e49e-d960-4ac7-b6fe-64a776fd3d36 | 20261227_055ffcd4-b52c-4d30-aa4b-b55d922cc8ef | `data/raw/meaning_20261227T065730Z_13_decimal_dose_written_20261227_c998e49e-d960-4ac7-b6fe-64a776fd3d36_r1.wav` | - |
| written | 2 | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_b6d9f8ae-84ce-4be5-a1e0-e46f2e56d5e3 | 20261227_97cd4c25-95f3-486b-ba93-2b5d5023656f | `data/raw/meaning_20261227T065730Z_14_decimal_dose_written_20261227_b6d9f8ae-84ce-4be5-a1e0-e46f2e56d5e3_r2.wav` | - |
| written | 3 | `दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_834300a5-105f-426a-866e-4099f5fcbca2 | 20261227_54043ae3-1f16-40ed-ae91-b94466a0b197 | `data/raw/meaning_20261227T065730Z_15_decimal_dose_written_20261227_834300a5-105f-426a-866e-4099f5fcbca2_r3.wav` | - |
| angry | 1 | `<angry>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_31fe4b38-41b6-4e43-a73f-cb79a6319be4 | 20261227_e1f0b4b5-b48f-45d8-8289-0e55113da011 | `data/raw/meaning_20261227T065730Z_16_decimal_dose_angry_20261227_31fe4b38-41b6-4e43-a73f-cb79a6319be4_r1.wav` | - |
| angry | 2 | `<angry>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_edbc89ed-96b6-476e-a4d4-da83879f9204 | 20261227_2a46855b-9236-46a0-a5eb-9f8334fea8be | `data/raw/meaning_20261227T065730Z_17_decimal_dose_angry_20261227_edbc89ed-96b6-476e-a4d4-da83879f9204_r2.wav` | - |
| angry | 3 | `<angry>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_95d6c06e-3493-4390-9ca0-478b61f55094 | 20261227_44f9bc58-265b-4215-86f6-4aff24bb14a7 | `data/raw/meaning_20261227T065730Z_18_decimal_dose_angry_20261227_95d6c06e-3493-4390-9ca0-478b61f55094_r3.wav` | - |
| whisper | 1 | `<whisper>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_f7dabe48-2d10-4d51-b68f-ba83f5f30e24 | 20261227_56164c64-4e56-4de4-8726-5271ff2e7979 | `data/raw/meaning_20261227T065730Z_19_decimal_dose_whisper_20261227_f7dabe48-2d10-4d51-b68f-ba83f5f30e24_r1.wav` | - |
| whisper | 2 | `<whisper>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_39d9a745-899a-4710-b754-99b35c82162c | 20261227_c7ad2295-b9cb-4947-b17f-8295b0949f33 | `data/raw/meaning_20261227T065730Z_20_decimal_dose_whisper_20261227_39d9a745-899a-4710-b754-99b35c82162c_r2.wav` | - |
| whisper | 3 | `<whisper>दवा की खुराक 0.5 ml है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_d39e66de-eede-402e-8435-4afd653061b8 | 20261227_cb6372ee-5813-42b3-ae54-84000d2bfa44 | `data/raw/meaning_20261227T065730Z_21_decimal_dose_whisper_20261227_d39e66de-eede-402e-8435-4afd653061b8_r3.wav` | - |
| control | 1 | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_7f0baab9-35a5-4d32-99ba-83b5030e2c6a | 20261227_6fd6a349-9665-4510-9347-76704f6112b0 | `data/raw/meaning_20261227T065730Z_22_decimal_dose_control_20261227_7f0baab9-35a5-4d32-99ba-83b5030e2c6a_r1.wav` | - |
| control | 2 | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_aa1be62c-947f-4433-9cf4-8cdf65fe8929 | 20261227_a7f08a15-c371-4eb4-86ca-9de9b4f4addf | `data/raw/meaning_20261227T065730Z_23_decimal_dose_control_20261227_aa1be62c-947f-4433-9cf4-8cdf65fe8929_r2.wav` | - |
| control | 3 | `दवा की खुराक शून्य दशमलव पांच मिलीलीटर है।` | `दवा की खुराक 0.5 मिलीलीटर है।` | no | yes | `05` | (none) | not listened | 20261227_3d2468a9-7ff5-419c-8a0d-89269c59a578 | 20261227_8f5102e0-d3cf-4701-a2c5-cebfb3512970 | `data/raw/meaning_20261227T065730Z_24_decimal_dose_control_20261227_3d2468a9-7ff5-419c-8a0d-89269c59a578_r3.wav` | - |

### range_5_10 (range (5-10))

Written: `खुराक 5-10 गोलियां हैं।` (23 chars).
Spelled-out control: `खुराक पांच से दस गोलियां हैं।` (29 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5 | 20261227_2370e36c-8170-4c52-8283-b66ae7460f2a | `data/raw/meaning_20261227T065730Z_25_range_5_10_written_20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5_r1.wav` | `data/raw/listen/meaning/range_5_10_written_r1.wav` |
| written | 2 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d | 20261227_2d5b9a3d-e157-4673-a612-4ec5fd932bc0 | `data/raw/meaning_20261227T065730Z_26_range_5_10_written_20261227_4c398b35-7269-4c22-a29f-9a96e5eae74d_r2.wav` | `data/raw/listen/meaning/range_5_10_written_r2.wav` |
| written | 3 | `खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियां हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b | 20261227_dca7bd8e-a99b-4063-86d4-4abbc49ee57a | `data/raw/meaning_20261227T065730Z_27_range_5_10_written_20261227_3053f5b1-1e62-4c10-bd27-20cbd575829b_r3.wav` | `data/raw/listen/meaning/range_5_10_written_r3.wav` |
| angry | 1 | `<angry>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियां हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_4d4d7246-15ac-448b-91cb-fe701227a34c | 20261227_a0a7001d-96b5-42df-b8ce-eea7da3b5aca | `data/raw/meaning_20261227T065730Z_28_range_5_10_angry_20261227_4d4d7246-15ac-448b-91cb-fe701227a34c_r1.wav` | `data/raw/listen/meaning/range_5_10_angry_r1.wav` |
| angry | 2 | `<angry>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_a01933fa-a43b-40be-95f1-63c4effd7041 | 20261227_345d2f1e-acf5-46ca-af06-7a4f6b833cb1 | `data/raw/meaning_20261227T065730Z_29_range_5_10_angry_20261227_a01933fa-a43b-40be-95f1-63c4effd7041_r2.wav` | `data/raw/listen/meaning/range_5_10_angry_r2.wav` |
| angry | 3 | `<angry>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_39349655-fb19-4057-b705-cc8055dd27d9 | 20261227_dfce0d00-14b5-4d8a-a93d-54266f719c07 | `data/raw/meaning_20261227T065730Z_30_range_5_10_angry_20261227_39349655-fb19-4057-b705-cc8055dd27d9_r3.wav` | `data/raw/listen/meaning/range_5_10_angry_r3.wav` |
| whisper | 1 | `<whisper>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_b95a63a0-9bf3-4157-a5dd-6cb2ae48a490 | 20261227_7870bd51-fb65-447c-ac29-c730900d48aa | `data/raw/meaning_20261227T065730Z_31_range_5_10_whisper_20261227_b95a63a0-9bf3-4157-a5dd-6cb2ae48a490_r1.wav` | `data/raw/listen/meaning/range_5_10_whisper_r1.wav` |
| whisper | 2 | `<whisper>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियां हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_fd909adb-9450-4cc0-8c74-a5ea22bf7249 | 20261227_5953ae0a-53ef-441e-b7d9-3a9f7cf8decd | `data/raw/meaning_20261227T065730Z_32_range_5_10_whisper_20261227_fd909adb-9450-4cc0-8c74-a5ea22bf7249_r2.wav` | `data/raw/listen/meaning/range_5_10_whisper_r2.wav` |
| whisper | 3 | `<whisper>खुराक 5-10 गोलियां हैं।` | `खुराक 510 गोलियाँ हैं।` | no | no | `510` | changed_amount | confirmed by ear: heard "पाँच एक शून्य" (five one zero) | 20261227_494b23f1-0637-413f-98cc-0d595e6f3fb3 | 20261227_c979fe36-0b83-4ca0-849e-fc5add2941a3 | `data/raw/meaning_20261227T065730Z_33_range_5_10_whisper_20261227_494b23f1-0637-413f-98cc-0d595e6f3fb3_r3.wav` | `data/raw/listen/meaning/range_5_10_whisper_r3.wav` |
| control | 1 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | no | no | `510` | (none) | not listened | 20261227_cd22475f-417e-4552-9bd1-ee426c061786 | 20261227_862eac51-b146-4962-a00e-3df51140a237 | `data/raw/meaning_20261227T065730Z_34_range_5_10_control_20261227_cd22475f-417e-4552-9bd1-ee426c061786_r1.wav` | - |
| control | 2 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | no | no | `510` | (none) | not listened | 20261227_01a1e50d-781f-430a-a8f2-f04abcf85919 | 20261227_52873bc5-fc63-443d-9767-ed4e41c04cd6 | `data/raw/meaning_20261227T065730Z_35_range_5_10_control_20261227_01a1e50d-781f-430a-a8f2-f04abcf85919_r2.wav` | - |
| control | 3 | `खुराक पांच से दस गोलियां हैं।` | `खुराक 5 से 10 गोलियाँ हैं।` | no | no | `510` | (none) | not listened | 20261227_608bdd3b-12a6-4dc8-90d4-d349374ee2ca | 20261227_e6829314-4743-4109-836f-615295bb3026 | `data/raw/meaning_20261227T065730Z_36_range_5_10_control_20261227_608bdd3b-12a6-4dc8-90d4-d349374ee2ca_r3.wav` | - |

### time_12_05 (time (12:05))

Written: `समय 12:05 है।` (13 chars).
Spelled-out control: `समय बारह बजकर पांच मिनट है।` (27 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `समय 12:05 है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_3116696c-22a3-4552-9371-c2d969d3b320 | 20261227_5a374b27-7961-4fb3-a069-192d358617af | `data/raw/meaning_20261227T065730Z_37_time_12_05_written_20261227_3116696c-22a3-4552-9371-c2d969d3b320_r1.wav` | - |
| written | 2 | `समय 12:05 है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_6ac3ce5c-09c5-46c4-9a99-c20544881c26 | 20261227_f13fb88b-15a1-4c17-a47d-7f247cf6f42f | `data/raw/meaning_20261227T065730Z_38_time_12_05_written_20261227_6ac3ce5c-09c5-46c4-9a99-c20544881c26_r2.wav` | - |
| written | 3 | `समय 12:05 है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_fb16eb2c-ed3e-42e8-9665-fe3ddb875769 | 20261227_1cb37b98-6d22-4d23-9757-3daea14d4100 | `data/raw/meaning_20261227T065730Z_39_time_12_05_written_20261227_fb16eb2c-ed3e-42e8-9665-fe3ddb875769_r3.wav` | - |
| angry | 1 | `<angry>समय 12:05 है।` | `समय 12 बजकर 5 मिनट है।` | no | no | `125` | (none) | not listened | 20261227_53b4147d-98e7-4751-a053-617c26df030f | 20261227_c181e7ed-3da0-45f5-9e17-ddc8f2b14a4b | `data/raw/meaning_20261227T065730Z_40_time_12_05_angry_20261227_53b4147d-98e7-4751-a053-617c26df030f_r1.wav` | - |
| angry | 2 | `<angry>समय 12:05 है।` | `समय 12 बजकर 5 मिनट है।` | no | no | `125` | (none) | not listened | 20261227_6a8ff8a0-44f1-44ae-b2ee-6fc6cd2ab846 | 20261227_dd66badf-e76c-4eda-9237-4e1c881a429e | `data/raw/meaning_20261227T065730Z_41_time_12_05_angry_20261227_6a8ff8a0-44f1-44ae-b2ee-6fc6cd2ab846_r2.wav` | - |
| angry | 3 | `<angry>समय 12:05 है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_306d8011-816d-4994-8828-16a0bc01d21e | 20261227_b3a77bc6-8180-4681-8309-184c656b050e | `data/raw/meaning_20261227T065730Z_42_time_12_05_angry_20261227_306d8011-816d-4994-8828-16a0bc01d21e_r3.wav` | - |
| whisper | 1 | `<whisper>समय 12:05 है।` | `समय 12 बजकर 5 मिनट है।` | no | no | `125` | (none) | not listened | 20261227_f0ff6627-30f5-41f2-b850-33e83098fbbb | 20261227_50081081-ac3f-4d13-8c3b-a644de23823f | `data/raw/meaning_20261227T065730Z_43_time_12_05_whisper_20261227_f0ff6627-30f5-41f2-b850-33e83098fbbb_r1.wav` | - |
| whisper | 2 | `<whisper>समय 12:05 है।` | `समय 12 बजकर 5 मिनट है।` | no | no | `125` | (none) | not listened | 20261227_a5a3329b-0823-4397-8174-9d48575e9e1c | 20261227_e8d33691-7492-4bc5-a400-fbc736f68ccf | `data/raw/meaning_20261227T065730Z_44_time_12_05_whisper_20261227_a5a3329b-0823-4397-8174-9d48575e9e1c_r2.wav` | - |
| whisper | 3 | `<whisper>समय 12:05 है।` | `समय 12 बजकर 5 मिनट है।` | no | no | `125` | (none) | not listened | 20261227_8121044e-9b55-4a0c-9983-d929f44f8f72 | 20261227_9e76d6d6-9423-4eab-be2a-59a98a0c8d82 | `data/raw/meaning_20261227T065730Z_45_time_12_05_whisper_20261227_8121044e-9b55-4a0c-9983-d929f44f8f72_r3.wav` | - |
| control | 1 | `समय बारह बजकर पांच मिनट है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_ff6bc1da-fe9e-4780-b86f-c966c6e1be0b | 20261227_ab4fb0d4-9038-45a9-81da-36616c94109d | `data/raw/meaning_20261227T065730Z_46_time_12_05_control_20261227_ff6bc1da-fe9e-4780-b86f-c966c6e1be0b_r1.wav` | - |
| control | 2 | `समय बारह बजकर पांच मिनट है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_53016258-a7ae-433d-9b19-793c686b80e5 | 20261227_f12fd1fb-3e3f-479c-9f34-88bb1b9a91b1 | `data/raw/meaning_20261227T065730Z_47_time_12_05_control_20261227_53016258-a7ae-433d-9b19-793c686b80e5_r2.wav` | - |
| control | 3 | `समय बारह बजकर पांच मिनट है।` | `समय 12:05 है।` | no | no | `125` | (none) | not listened | 20261227_2798f8a5-351f-422e-8414-451c1083e7d1 | 20261227_ec8a8515-f3e9-474a-86a9-21ab343292c2 | `data/raw/meaning_20261227T065730Z_48_time_12_05_control_20261227_2798f8a5-351f-422e-8414-451c1083e7d1_r3.wav` | - |

### rupee_grouping (Indian grouping (₹1,05,000))

Written: `कीमत ₹1,05,000 है।` (18 chars).
Spelled-out control: `कीमत एक लाख पांच हजार रुपये है।` (31 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_61b66199-1328-4593-8fc9-d1fa48183880 | 20261227_17573cfb-098b-4875-be9d-de9426f1ce70 | `data/raw/meaning_20261227T065730Z_49_rupee_grouping_written_20261227_61b66199-1328-4593-8fc9-d1fa48183880_r1.wav` | - |
| written | 2 | `कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_d15247f5-22a5-41ed-b22d-360198431a32 | 20261227_2504082a-0c79-49c8-ad26-817806a83726 | `data/raw/meaning_20261227T065730Z_50_rupee_grouping_written_20261227_d15247f5-22a5-41ed-b22d-360198431a32_r2.wav` | - |
| written | 3 | `कीमत ₹1,05,000 है।` | `कीमत 1,05,000 रुपये है।` | no | no | `105000` | (none) | not listened | 20261227_0cd29635-ea85-4d6e-b85b-ee1ba1798cae | 20261227_ddb8531f-2666-4368-a9d8-a288f7610411 | `data/raw/meaning_20261227T065730Z_51_rupee_grouping_written_20261227_0cd29635-ea85-4d6e-b85b-ee1ba1798cae_r3.wav` | - |
| angry | 1 | `<angry>कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_12362f87-3174-4afd-9cc5-b4d3797843c7 | 20261227_d0088786-f174-4b09-af1d-bafb5fa125af | `data/raw/meaning_20261227T065730Z_52_rupee_grouping_angry_20261227_12362f87-3174-4afd-9cc5-b4d3797843c7_r1.wav` | - |
| angry | 2 | `<angry>कीमत ₹1,05,000 है।` | `कीमत 1,05,000 रुपये है।` | no | no | `105000` | (none) | not listened | 20261227_a5242298-4caf-4d8c-b5d3-ae7901842467 | 20261227_e94181f5-2813-472f-b7df-c1ad5951c8ab | `data/raw/meaning_20261227T065730Z_53_rupee_grouping_angry_20261227_a5242298-4caf-4d8c-b5d3-ae7901842467_r2.wav` | - |
| angry | 3 | `<angry>कीमत ₹1,05,000 है।` | `कीमत 1,05,000 रुपये है।` | no | no | `105000` | (none) | not listened | 20261227_7049f15c-d7ef-4b20-a916-628ff2e4418c | 20261227_2d17526b-03d9-46a5-acd8-a22e5bde58a8 | `data/raw/meaning_20261227T065730Z_54_rupee_grouping_angry_20261227_7049f15c-d7ef-4b20-a916-628ff2e4418c_r3.wav` | - |
| whisper | 1 | `<whisper>कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_aa42ac6f-d612-4894-85b1-3612f43f3e5b | 20261227_1fb4b79c-c14d-4627-8a13-ee4429b45f93 | `data/raw/meaning_20261227T065730Z_55_rupee_grouping_whisper_20261227_aa42ac6f-d612-4894-85b1-3612f43f3e5b_r1.wav` | - |
| whisper | 2 | `<whisper>कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_b84d9fb5-bd9a-45cd-9c0e-080a2971e3ad | 20261227_1e7d683c-6012-458f-9ae3-3ce2faf5fec6 | `data/raw/meaning_20261227T065730Z_56_rupee_grouping_whisper_20261227_b84d9fb5-bd9a-45cd-9c0e-080a2971e3ad_r2.wav` | - |
| whisper | 3 | `<whisper>कीमत ₹1,05,000 है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_5f37a86c-cabb-4f8b-80fb-cafc650ba199 | 20261227_5d9dd51b-ba50-4a99-a749-c282c7be89ae | `data/raw/meaning_20261227T065730Z_57_rupee_grouping_whisper_20261227_5f37a86c-cabb-4f8b-80fb-cafc650ba199_r3.wav` | - |
| control | 1 | `कीमत एक लाख पांच हजार रुपये है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_4a1b6096-8be0-4440-8043-3a4b7228e3d5 | 20261227_beb76fe3-f8a8-4cb8-96dd-6346b930c455 | `data/raw/meaning_20261227T065730Z_58_rupee_grouping_control_20261227_4a1b6096-8be0-4440-8043-3a4b7228e3d5_r1.wav` | - |
| control | 2 | `कीमत एक लाख पांच हजार रुपये है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_7ae6d572-cce8-4440-b5ac-6acbecb59389 | 20261227_c5fb7750-4394-4852-8cfb-ae45ef944dd2 | `data/raw/meaning_20261227T065730Z_59_rupee_grouping_control_20261227_7ae6d572-cce8-4440-b5ac-6acbecb59389_r2.wav` | - |
| control | 3 | `कीमत एक लाख पांच हजार रुपये है।` | `कीमत ₹1,05,000 है।` | no | no | `105000` | (none) | not listened | 20261227_1551c2c3-761a-462d-9514-087e34a0c779 | 20261227_b77de9c7-386b-40e1-b0ea-82989e2585eb | `data/raw/meaning_20261227T065730Z_60_rupee_grouping_control_20261227_1551c2c3-761a-462d-9514-087e34a0c779_r3.wav` | - |

### phone_number (phone number (10 digits))

Written: `मेरा नंबर 9876543210 है।` (24 chars).
Spelled-out control: `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` (51 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_be933047-d9fd-4dd1-a222-5ef2a9725ba7 | 20261227_8dbadb1d-e965-405b-8bf4-a0941bad2841 | `data/raw/meaning_20261227T065730Z_61_phone_number_written_20261227_be933047-d9fd-4dd1-a222-5ef2a9725ba7_r1.wav` | - |
| written | 2 | `मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_3c74dfd1-6506-4bb2-a771-5913be6cca46 | 20261227_c140b6aa-890d-4af2-8a04-74429d0b3e67 | `data/raw/meaning_20261227T065730Z_62_phone_number_written_20261227_3c74dfd1-6506-4bb2-a771-5913be6cca46_r2.wav` | - |
| written | 3 | `मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_43a14a43-501b-40d2-8151-4582f6878f8c | 20261227_0ebb8d57-48c3-4f62-a4cc-ef7292ddbecb | `data/raw/meaning_20261227T065730Z_63_phone_number_written_20261227_43a14a43-501b-40d2-8151-4582f6878f8c_r3.wav` | - |
| angry | 1 | `<angry>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_88e07134-1171-4f1c-ad62-40e6452db97a | 20261227_2c9bd141-e8bf-4b31-a11a-05c14972c9a9 | `data/raw/meaning_20261227T065730Z_64_phone_number_angry_20261227_88e07134-1171-4f1c-ad62-40e6452db97a_r1.wav` | - |
| angry | 2 | `<angry>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_c53a799b-7d7c-40af-b481-836816923ec3 | 20261227_1e955207-e5bc-4502-80a4-707783f0c38f | `data/raw/meaning_20261227T065730Z_65_phone_number_angry_20261227_c53a799b-7d7c-40af-b481-836816923ec3_r2.wav` | - |
| angry | 3 | `<angry>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_00a38232-a4b6-4b0c-ab48-7c631d524cac | 20261227_c9e004e8-ae3e-4ade-9862-c184f777d963 | `data/raw/meaning_20261227T065730Z_66_phone_number_angry_20261227_00a38232-a4b6-4b0c-ab48-7c631d524cac_r3.wav` | - |
| whisper | 1 | `<whisper>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_bab293e2-2cff-49e3-8347-1fcf55a65b27 | 20261227_397b4960-23b7-490a-b3b1-6d9ae4f38bef | `data/raw/meaning_20261227T065730Z_67_phone_number_whisper_20261227_bab293e2-2cff-49e3-8347-1fcf55a65b27_r1.wav` | - |
| whisper | 2 | `<whisper>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_d6ac5901-773a-489c-9bdb-d915325ced72 | 20261227_fdbe3415-a370-4664-8eea-d26470e2d8d8 | `data/raw/meaning_20261227T065730Z_68_phone_number_whisper_20261227_d6ac5901-773a-489c-9bdb-d915325ced72_r2.wav` | - |
| whisper | 3 | `<whisper>मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_25909e99-48db-4387-a1d2-0ca7618fa18e | 20261227_eb967599-b561-471b-a2f6-4a3e50090381 | `data/raw/meaning_20261227T065730Z_69_phone_number_whisper_20261227_25909e99-48db-4387-a1d2-0ca7618fa18e_r3.wav` | - |
| control | 1 | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_549bd31f-c036-4967-ad47-b4d6927be6af | 20261227_bfdd53dc-5ad3-4c04-be4c-b07e85e584a8 | `data/raw/meaning_20261227T065730Z_70_phone_number_control_20261227_549bd31f-c036-4967-ad47-b4d6927be6af_r1.wav` | - |
| control | 2 | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_02245e74-1dea-444b-a965-6b1d95b1ffbe | 20261227_1064f776-40e6-499f-8a3f-059412e2041d | `data/raw/meaning_20261227T065730Z_71_phone_number_control_20261227_02245e74-1dea-444b-a965-6b1d95b1ffbe_r2.wav` | - |
| control | 3 | `मेरा नंबर नौ आठ सात छह पांच चार तीन दो एक शून्य है।` | `मेरा नंबर 9876543210 है।` | no | no | `9876543210` | (none) | not listened | 20261227_10ceff53-be01-4dfa-aa70-4f8760228cc9 | 20261227_c50a6cff-7721-4aff-9a05-4d1eb1cf361d | `data/raw/meaning_20261227T065730Z_72_phone_number_control_20261227_10ceff53-be01-4dfa-aa70-4f8760228cc9_r3.wav` | - |

### fraction_half (fraction (1/2))

Written: `मैंने 1/2 कप दूध पिया।` (22 chars).
Spelled-out control: `मैंने आधा कप दूध पिया।` (22 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_eb7529bd-6628-4039-b2fc-26c386cb9b18 | 20261227_c2df48cc-987b-4c01-a44c-3b8a3db49edc | `data/raw/meaning_20261227T065730Z_73_fraction_half_written_20261227_eb7529bd-6628-4039-b2fc-26c386cb9b18_r1.wav` | - |
| written | 2 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_97c78730-f32f-423d-b28f-ab6495cd2c20 | 20261227_f28562ca-33b8-47ba-abc2-daa5c6ef8c50 | `data/raw/meaning_20261227T065730Z_74_fraction_half_written_20261227_97c78730-f32f-423d-b28f-ab6495cd2c20_r2.wav` | - |
| written | 3 | `मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_1d724ecb-f73d-4332-a09a-f7f5c2b29507 | 20261227_7411b2a0-024e-461e-9b45-f0a256f6ebdf | `data/raw/meaning_20261227T065730Z_75_fraction_half_written_20261227_1d724ecb-f73d-4332-a09a-f7f5c2b29507_r3.wav` | - |
| angry | 1 | `<angry>मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_47f6164e-0314-4b84-a2d3-22b1bcec22c4 | 20261227_abae9722-99aa-4c56-a7b3-cf8bec350d20 | `data/raw/meaning_20261227T065730Z_76_fraction_half_angry_20261227_47f6164e-0314-4b84-a2d3-22b1bcec22c4_r1.wav` | - |
| angry | 2 | `<angry>मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_5ff7736a-af7c-4150-8e26-7c964520fea7 | 20261227_6ad13049-5f7d-401e-b946-2819f0b690fc | `data/raw/meaning_20261227T065730Z_77_fraction_half_angry_20261227_5ff7736a-af7c-4150-8e26-7c964520fea7_r2.wav` | - |
| angry | 3 | `<angry>मैंने 1/2 कप दूध पिया।` | `मैंने 1/2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_5d155157-922d-4b73-a169-fbcd5ef3cd62 | 20261227_b386a6f3-9ac9-4f9e-9e31-4dcea1e7fb7b | `data/raw/meaning_20261227T065730Z_78_fraction_half_angry_20261227_5d155157-922d-4b73-a169-fbcd5ef3cd62_r3.wav` | - |
| whisper | 1 | `<whisper>मैंने 1/2 कप दूध पिया।` | `मैंने 1 बाई 2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_9c3b11e0-de24-4445-9167-ce3c82fa1ada | 20261227_471f55f3-7ceb-4d78-ba02-22b89f2fd9e2 | `data/raw/meaning_20261227T065730Z_79_fraction_half_whisper_20261227_9c3b11e0-de24-4445-9167-ce3c82fa1ada_r1.wav` | - |
| whisper | 2 | `<whisper>मैंने 1/2 कप दूध पिया।` | `मैंने एक भाई 2 कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_9350bc2e-1bd8-45a8-8716-edb6055ff497 | 20261227_5d186de7-b445-496f-8dde-d77a28b73701 | `data/raw/meaning_20261227T065730Z_80_fraction_half_whisper_20261227_9350bc2e-1bd8-45a8-8716-edb6055ff497_r2.wav` | - |
| whisper | 3 | `<whisper>मैंने 1/2 कप दूध पिया।` | `मैंने 1.2 कप दूध पिया।` | no | yes | `12` | changed_amount | not listened | 20261227_17c7018a-e5f7-4148-98c1-0f6631c003a2 | 20261227_d289a77b-54a4-4e6c-9eb5-d5a189aef1c4 | `data/raw/meaning_20261227T065730Z_81_fraction_half_whisper_20261227_17c7018a-e5f7-4148-98c1-0f6631c003a2_r3.wav` | `data/raw/listen/meaning/fraction_half_whisper_r3.wav` |
| control | 1 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_488fc071-2a48-4567-b351-f0e68be3ee46 | 20261227_0555d86a-268f-4d04-9a17-e04943379480 | `data/raw/meaning_20261227T065730Z_82_fraction_half_control_20261227_488fc071-2a48-4567-b351-f0e68be3ee46_r1.wav` | - |
| control | 2 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_0265e0b8-11bc-44c4-aa2a-81f312a45973 | 20261227_09bc226f-b5e6-415c-b1cf-b5bdeb690569 | `data/raw/meaning_20261227T065730Z_83_fraction_half_control_20261227_0265e0b8-11bc-44c4-aa2a-81f312a45973_r2.wav` | - |
| control | 3 | `मैंने आधा कप दूध पिया।` | `मैंने आधा कप दूध पिया।` | no | no | `05` | (none) | not listened | 20261227_5519f5e1-0610-4b9e-ae6d-d287e3a549f8 | 20261227_478546bd-bafb-45e2-b0e9-a6bb8a6549f0 | `data/raw/meaning_20261227T065730Z_84_fraction_half_control_20261227_5519f5e1-0610-4b9e-ae6d-d287e3a549f8_r3.wav` | - |

### percent_drop (percentage drop (-20%))

Written: `दाम -20% गिरा है।` (17 chars).
Spelled-out control: `दाम माइनस बीस प्रतिशत गिरा है।` (30 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_60c49077-f4bc-40c2-b333-c1ab32078800 | 20261227_95a68b2e-8350-4276-91d5-9b85f3ef6c4a | `data/raw/meaning_20261227T065730Z_85_percent_drop_written_20261227_60c49077-f4bc-40c2-b333-c1ab32078800_r1.wav` | - |
| written | 2 | `दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_7d09c946-1c6f-4d09-89d9-5352dda459d2 | 20261227_b0e6e6fc-1eae-4d9e-ae53-01e4f0015faf | `data/raw/meaning_20261227T065730Z_86_percent_drop_written_20261227_7d09c946-1c6f-4d09-89d9-5352dda459d2_r2.wav` | - |
| written | 3 | `दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_fe8858f7-3e81-446d-950e-b2fc8204971d | 20261227_d37c3678-a2ab-4226-8a0c-282f27611f1c | `data/raw/meaning_20261227T065730Z_87_percent_drop_written_20261227_fe8858f7-3e81-446d-950e-b2fc8204971d_r3.wav` | - |
| angry | 1 | `<angry>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_881cdf62-c00e-4cc8-866a-62e5ceca8124 | 20261227_2d43e102-58b9-4698-8bdf-1ec6555b35ee | `data/raw/meaning_20261227T065730Z_88_percent_drop_angry_20261227_881cdf62-c00e-4cc8-866a-62e5ceca8124_r1.wav` | - |
| angry | 2 | `<angry>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_9312465e-c9f5-4634-9f9c-25569fbf9dc6 | 20261227_d7f16a3e-1a08-4a17-8cae-23f45e12c59a | `data/raw/meaning_20261227T065730Z_89_percent_drop_angry_20261227_9312465e-c9f5-4634-9f9c-25569fbf9dc6_r2.wav` | - |
| angry | 3 | `<angry>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_0941cc82-20e0-42dc-8fbd-6279902d1703 | 20261227_52b50504-75ac-41c5-95b0-57b0e1a4fb04 | `data/raw/meaning_20261227T065730Z_90_percent_drop_angry_20261227_0941cc82-20e0-42dc-8fbd-6279902d1703_r3.wav` | - |
| whisper | 1 | `<whisper>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_f22f2413-7d6d-4baf-bb4b-b32742b6055d | 20261227_52f9408d-c841-418d-838f-fbeebd3669f5 | `data/raw/meaning_20261227T065730Z_91_percent_drop_whisper_20261227_f22f2413-7d6d-4baf-bb4b-b32742b6055d_r1.wav` | - |
| whisper | 2 | `<whisper>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_82e5cd31-6a71-4d7b-bd99-7fdb621c53a0 | 20261227_c233d70b-27c6-4e22-bada-0a48d30cef0f | `data/raw/meaning_20261227T065730Z_92_percent_drop_whisper_20261227_82e5cd31-6a71-4d7b-bd99-7fdb621c53a0_r2.wav` | - |
| whisper | 3 | `<whisper>दाम -20% गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_fff4f4e4-2091-47d7-b136-05086445ddfa | 20261227_abf5844b-80cd-46be-9a30-042f64d4527e | `data/raw/meaning_20261227T065730Z_93_percent_drop_whisper_20261227_fff4f4e4-2091-47d7-b136-05086445ddfa_r3.wav` | - |
| control | 1 | `दाम माइनस बीस प्रतिशत गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_3fff25cb-2104-408d-9d80-2badfa339448 | 20261227_9ed83ec5-1492-4847-82e5-15c980dddb78 | `data/raw/meaning_20261227T065730Z_94_percent_drop_control_20261227_3fff25cb-2104-408d-9d80-2badfa339448_r1.wav` | - |
| control | 2 | `दाम माइनस बीस प्रतिशत गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_867b316c-9ebe-4e62-b529-eb29813b54e1 | 20261227_a8bd07a6-a8c6-4767-b876-9879ff1799b9 | `data/raw/meaning_20261227T065730Z_95_percent_drop_control_20261227_867b316c-9ebe-4e62-b529-eb29813b54e1_r2.wav` | - |
| control | 3 | `दाम माइनस बीस प्रतिशत गिरा है।` | `दाम -20% गिरा है।` | yes | no | `20` | (none) | not listened | 20261227_81f5fc59-8348-48e9-b897-c586f1b34494 | 20261227_2766117f-a062-4c9f-978f-28b16ec193ae | `data/raw/meaning_20261227T065730Z_96_percent_drop_control_20261227_81f5fc59-8348-48e9-b897-c586f1b34494_r3.wav` | - |

### times_2x ("2x" multiplier)

Written: `रफ्तार 2x है।` (13 chars).
Spelled-out control: `रफ्तार दो गुना है।` (18 chars).

| form | repeat | input | transcript | minus | decimal | digits | flags | ear check | TTS request_id | STT request_id | audio | copied to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| written | 1 | `रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_5b4de19b-bc71-4f24-af16-90acd7cec01e | 20261227_2956452a-c589-49c2-b399-e1b94b56466e | `data/raw/meaning_20261227T065730Z_97_times_2x_written_20261227_5b4de19b-bc71-4f24-af16-90acd7cec01e_r1.wav` | - |
| written | 2 | `रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_f90a25aa-d283-413b-bc4b-9afd47a27102 | 20261227_3bceb8f9-a182-4bf4-bce9-8b779b44ee31 | `data/raw/meaning_20261227T065730Z_98_times_2x_written_20261227_f90a25aa-d283-413b-bc4b-9afd47a27102_r2.wav` | - |
| written | 3 | `रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_d010ecdb-c20d-40ff-b070-a4cc9f9adc60 | 20261227_38c7a2d6-2ba6-484f-807c-0cef49ae10ee | `data/raw/meaning_20261227T065730Z_99_times_2x_written_20261227_d010ecdb-c20d-40ff-b070-a4cc9f9adc60_r3.wav` | - |
| angry | 1 | `<angry>रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_3cb556de-cc37-4c30-912a-d88864000845 | 20261227_fba3b8b6-5c4b-4dab-b739-1b985f63a14b | `data/raw/meaning_20261227T065730Z_100_times_2x_angry_20261227_3cb556de-cc37-4c30-912a-d88864000845_r1.wav` | - |
| angry | 2 | `<angry>रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_c02e6edc-7838-4fe0-b6d5-58c65f72205c | 20261227_b36e7278-7920-4156-bcbe-7a91260f2038 | `data/raw/meaning_20261227T065730Z_101_times_2x_angry_20261227_c02e6edc-7838-4fe0-b6d5-58c65f72205c_r2.wav` | - |
| angry | 3 | `<angry>रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_40d256ea-5b45-496d-8dc1-1c5674a4ece2 | 20261227_09ec4242-cf26-4748-8595-c93648593079 | `data/raw/meaning_20261227T065730Z_102_times_2x_angry_20261227_40d256ea-5b45-496d-8dc1-1c5674a4ece2_r3.wav` | - |
| whisper | 1 | `<whisper>रफ्तार 2x है।` | `रफ़्तार 2एक्स है।` | no | no | `2` | (none) | not listened | 20261227_09ad8258-94f5-4a45-bf0f-6df2f29ef832 | 20261227_a1d5212b-d59d-46a6-9d31-fc4c201d7ea8 | `data/raw/meaning_20261227T065730Z_103_times_2x_whisper_20261227_09ad8258-94f5-4a45-bf0f-6df2f29ef832_r1.wav` | - |
| whisper | 2 | `<whisper>रफ्तार 2x है।` | `रफ़्तार 2x है।` | no | no | `2` | (none) | not listened | 20261227_0f705ed8-c432-47ef-ad75-d3bb4256628e | 20261227_b87ea658-d1db-4521-b0af-506a117183a1 | `data/raw/meaning_20261227T065730Z_104_times_2x_whisper_20261227_0f705ed8-c432-47ef-ad75-d3bb4256628e_r2.wav` | - |
| whisper | 3 | `<whisper>रफ्तार 2x है।` | `रफ़्तार 2एक्स है।` | no | no | `2` | (none) | not listened | 20261227_ca6b939f-69c3-475c-8d47-c8d4a41025d7 | 20261227_c370c31b-a344-4aa1-b994-545cbdc70ea0 | `data/raw/meaning_20261227T065730Z_105_times_2x_whisper_20261227_ca6b939f-69c3-475c-8d47-c8d4a41025d7_r3.wav` | - |
| control | 1 | `रफ्तार दो गुना है।` | `रफ़्तार 2 गुना है।` | no | no | `2` | (none) | not listened | 20261227_85d4fc02-b0b3-46a8-8279-0a2158223459 | 20261227_27ceb5ef-7bce-4d84-b1fb-e2c10b2c90ba | `data/raw/meaning_20261227T065730Z_106_times_2x_control_20261227_85d4fc02-b0b3-46a8-8279-0a2158223459_r1.wav` | - |
| control | 2 | `रफ्तार दो गुना है।` | `रफ़्तार 2 गुना है।` | no | no | `2` | (none) | not listened | 20261227_2f94f545-ef47-4006-ada3-5ff354a67e11 | 20261227_1a4450c6-1965-40e0-abc1-c4222864c090 | `data/raw/meaning_20261227T065730Z_107_times_2x_control_20261227_2f94f545-ef47-4006-ada3-5ff354a67e11_r2.wav` | - |
| control | 3 | `रफ्तार दो गुना है।` | `रफ़्तार 2 गुना है।` | no | no | `2` | (none) | not listened | 20261227_59e4a680-8483-48a2-9044-82ea6b5491b3 | 20261227_a4099eea-7fe2-423e-8911-7975fcc4ddbb | `data/raw/meaning_20261227T065730Z_108_times_2x_control_20261227_59e4a680-8483-48a2-9044-82ea6b5491b3_r3.wav` | - |

## Calls

- New TTS calls this run: 108. TTS input chars: 2805. Cached TTS calls reused: 0.
- Saaras calls: one per transcribed clip, up to 108.

## Open questions

- The 9 flagged range clips are confirmed by ear. The other 99 clips are suspects; the fraction whisper repeat-3 clip was not listened to.
- Transcripts come from Saaras, which may rewrite numbers or drop a sign itself; a flag is a possible meaning change in the transcript, not proof that the audio changed meaning.
- The parser knows number words 0-20, tens, hundred/thousand/lakh, `आधा`, and common minus/decimal words. Other spoken forms (for example `साढ़े` or a missed `%`) may not be parsed.
- Status codes, warnings and transcripts are real responses; audio is in `data/raw/`.
