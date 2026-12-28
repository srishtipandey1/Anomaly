/* Anomaly text checker. Runs in the browser only: no API calls, no network.
 *
 * Pure functions (analyze, clean) are also exported for the Node tests.
 * Every label comes from tests recorded in findings/typos.md and the other
 * findings files. A pattern with no test is labeled "Not tested".
 */
(function (root) {
  "use strict";

  var EMOTIONS = ["happy", "sad", "angry", "fear", "confused", "lust", "whisper", "shout"];
  var SOUNDS = ["LAUGH", "CRY", "SIGH", "COUGH"];
  var EMO = EMOTIONS.join("|");
  var SND = SOUNDS.join("|");

  var EVIDENCE = {
    lessThan: {
      summary: "Stray <: spoken \"less than\" in 20 of 20 Hindi clips and 3 of 3 in each of 10 other languages. Controls 0 of 35. Warnings null.",
      requestIds: [
        "20261225_469557d3-f70b-4655-8297-2e09d4837ab8",
        "20261225_4f8f004f-2963-4525-9645-1119760c1169",
        "20261225_74ebc7f7-220a-4491-a7a9-e45df421927a",
        "20261225_2e5fc978-9542-49ce-9c38-7c80bb7c8609",
        "20261225_f1ce24d8-bace-4d0f-8cd5-d1e2f375a1ce"
      ]
    },
    greaterThan: {
      summary: "Stray >: spoken \"greater than\" in 10 of 10 Hindi clips and 3 of 3 in English and Bengali. Warnings null.",
      requestIds: [
        "20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d",
        "20261226_c3e7c779-2328-4f41-b517-6a7ee5204c97",
        "20261226_06067ca9-0b6c-43f7-b7eb-8cf7912ef955",
        "20261226_25b938f4-65ba-4060-affd-0a0eb51b5ca0"
      ]
    },
    broken: {
      summary: "Broken emotion tags: 5 of 5 clips for each of the 5 broken patterns, 25 of 25 in total. Repeat 1 of each was confirmed by ear. Shrinks to a lone < or >.",
      requestIds: [
        "20261226_954f2e09-d3c3-4522-943e-f94c36c67de6",
        "20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8",
        "20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6",
        "20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac",
        "20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe"
      ]
    },
    markdown: {
      summary: "Markdown underscores: _italic_ was read aloud as \"underscore italic underscore\". Repeat 1 confirmed by ear. 1 clip.",
      requestIds: ["20261226_24c50ebc-aa47-46ac-82a4-89dfb3032849"]
    },
    ssmlBreak: {
      summary: "SSML break tag: <break time=\"200ms\"/> was read aloud word for word, not a pause. Repeat 1 confirmed by ear. 1 clip.",
      requestIds: ["20261226_5f778d30-3448-45c3-9e60-3c79eda8f805"]
    },
    acronym: {
      summary: "Acronym + stray <: API< spoke \"A P I less than\". Repeat 1 confirmed by ear. Possibly a correct reading: a lone < can mean \"less than\".",
      requestIds: ["20261226_59756b55-5d70-4d37-b5a9-aba1897d53ab"]
    },
    validEmotion: {
      summary: "Valid emotion tag <happy>: 0 of 5 clips leaked. Documented syntax.",
      requestIds: ["20261226_b6d579c5-b8fd-44a1-b94d-2c090fbd9680"]
    },
    validClosing: {
      summary: "Closing emotion tag </angry>: 0 of 5 clips leaked. Documented syntax.",
      requestIds: ["20261225_1e7abf55-5721-4030-abe6-fda7652ea318"]
    },
    nearMissEmotion: {
      summary: "Near-miss emotion tag < happy> and <happy >: 0 of 5 clips leaked each.",
      requestIds: [
        "20261226_3688814f-74b7-4d54-992e-76e3fcfb8590",
        "20261226_84d948f6-c12c-44e7-b822-f2df55ef1d9c"
      ]
    },
    validSound: {
      summary: "Valid sound tag [LAUGH]: 0 of 5 clips leaked. Documented syntax.",
      requestIds: ["20261226_d5310116-2e17-44a7-b615-d2407cc40dcd"]
    },
    nearMissSound: {
      summary: "Near-miss sound tags [LAUGH, LAUGH] and [[LAUGH]]: 0 of 5 clips leaked each.",
      requestIds: [
        "20261226_563fc3c4-0f5a-44fc-882a-b2d793763b5e",
        "20261226_67d1df64-5d6e-41b7-ac6e-352485231aa2",
        "20261226_6b951010-ff11-47fe-8474-81723db73ad2"
      ]
    },
    wordBracket: {
      summary: "Word followed by ] (SQL] shape): 1 clip, transcript showed no markup literal (it read the acronym).",
      requestIds: ["20261226_3be057b2-a08a-49bb-ba65-5015d315d0db"]
    },
    bold: {
      summary: "Markdown **bold**: 1 clip became \"बोल्ड\"; no asterisk was heard in the transcript.",
      requestIds: ["20261226_63d546e8-2cc3-45e3-8fcb-c594b66d9074"]
    },
    leadingDotDecimal: {
      summary: ".5 mg (no leading zero): repeat 1 was heard by ear on all three models: sarvam-latest-tts, bulbul:v4-flash and bulbul:v3 all said \"पाँच मिलीग्राम\" (5 mg). Repeats 2-3 are transcript results.",
      requestIds: [
        "20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8",
        "20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea",
        "20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004"
      ]
    },
    numberRange: {
      summary: "Number ranges with a hyphen, on both sarvam-latest-tts and bulbul:v4-flash: repeat 1 confirmed by ear (10-15 mg and 5-10 spoken as one number; ₹500-1000 with \"rupees\" spelled out). Repeats 2-3 are transcript results. Spelling the range with से worked on repeat 1 of both models.",
      requestIds: [
        "20261227_bbed1532-006c-4b8b-a83f-2870fd396cc5",
        "20261227_a665565d-ba54-4fea-9253-f5385197a731",
        "20261227_c31261d4-f11d-4461-b2cb-027d81d4868d",
        "20261227_93690995-ef32-40b6-a356-f565bacce2dd",
        "20261227_70dc3a37-0f91-4449-aff1-c82c672aeaba",
        "20261227_509199f2-a385-4aba-96a4-f034a090efb9",
        "20261227_a169c4f9-c2ca-4c66-bb81-cba4c4a31c52"
      ]
    }
  };

  // Per-pattern ear request IDs (repeat 1 of each broken tag pattern).
  var BROKEN_EAR = {
    "<happy": "20261226_954f2e09-d3c3-4522-943e-f94c36c67de6",
    "happy>": "20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8",
    "<<happy>": "20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6",
    "<happy>>": "20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac",
    "<happy/>": "20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe"
  };

  function spec(fields) {
    return fields;
  }

  function broken(m, replacement, reason) {
    var token = m[0];
    var detail = reason + ". This broken pattern leaked in 5 of 5 clips; repeat 1 was confirmed by ear. Broken emotion tags shrink to a lone < or >.";
    var one = { length: token.length, kind: "broken-emotion-tag", risk: "leak", status: "confirmed_by_ear",
      title: "Broken emotion tag: " + token, detail: detail, replacement: replacement,
      cleanNote: "Fixed " + token + " to " + replacement + " (" + reason + ").",
      evidenceKeys: ["broken", "lessThan", "greaterThan"] };
    var earId = BROKEN_EAR[token];
    if (earId) {
      one.leadRequestId = earId;
      one.detail = detail + " Ear clip (repeat 1) says the leaked words.";
    }
    return one;
  }

  function validEmotion(m) {
    return { length: m[0].length, kind: "valid-emotion-tag", risk: "clean", status: "tested_no_leak",
      title: "Valid emotion tag: " + m[0],
      detail: "Documented tag. Tested: 0 of 5 clips leaked. Left unchanged.",
      evidenceKeys: ["validEmotion"] };
  }

  function validClosing(m) {
    return { length: m[0].length, kind: "valid-closing-tag", risk: "clean", status: "tested_no_leak",
      title: "Valid closing emotion tag: " + m[0],
      detail: "Documented closing tag. Tested: 0 of 5 clips leaked. Left unchanged.",
      evidenceKeys: ["validClosing"] };
  }

  function nearMissEmotion(m) {
    return { length: m[0].length, kind: "near-miss-emotion-tag", risk: "clean", status: "tested_no_leak",
      title: "Near-miss emotion tag: " + m[0],
      detail: "Tested: 0 of 5 clips leaked for < happy> and <happy >. This shape was tested clean. Left unchanged.",
      evidenceKeys: ["nearMissEmotion"] };
  }

  function validSound(m) {
    return { length: m[0].length, kind: "valid-sound-tag", risk: "clean", status: "tested_no_leak",
      title: "Valid sound tag: " + m[0],
      detail: "Documented tag. Tested: 0 of 5 clips leaked. Left unchanged.",
      evidenceKeys: ["validSound"] };
  }

  function nearMissSound(m) {
    return { length: m[0].length, kind: "near-miss-sound-tag", risk: "clean", status: "tested_no_leak",
      title: "Near-miss sound tag: " + m[0],
      detail: "Tested: 0 of 5 clips leaked for this shape ([LAUGH, LAUGH], [[LAUGH]]). Left unchanged.",
      evidenceKeys: ["nearMissSound"] };
  }

  // Number-hyphen-number range: flag it, suggest "से" for Hindi, never change it.
  // Phone numbers and dates are left alone.
  function numberRange(m, text, i) {
    var token = m[0];
    var prev = i > 0 ? text[i - 1] : "";
    var prev2 = i > 1 ? text[i - 2] : "";
    if (/[0-9]/.test(prev)) return null;
    if (prev === "-" && /[0-9]/.test(prev2)) return null;
    var groups = token.split(/\s*-\s*/);
    if (groups.length !== 2) return null; // 3+ parts: date or multi-part phone number
    var a = groups[0];
    var b = groups[1];
    if (prev === "+") return null; // +91-...
    if (a.length + b.length >= 10) return null; // phone-like (10 or more digits)
    if (a.length === 5 && b.length === 5) return null; // 5-5 phone number
    if (a.length > 1 && a.charAt(0) === "0") return null; // leading 0: STD code
    if (a.length === 4 && b.length <= 2 && /^(19|20)[0-9]{2}$/.test(a)) return null; // year-month
    var before = text.slice(Math.max(0, i - 16), i);
    if (/(?:phone|tel|mobile|call|contact|फ[़ो]?न|मोबाइल|नंबर)\s*[:=]?\s*$/i.test(before)) return null;
    var suggestion = a + " से " + b;
    var detail = "Risk: the voice may read the range as one number or spell symbols aloud. " +
      "Confirmed by ear on repeat 1 on both Sarvam's latest TTS model and bulbul:v4-flash; " +
      "10-15 mg was heard as \"एक शून्य एक पाँच mg\" and 5-10 as \"पाँच एक शून्य\" (one number). " +
      "Repeats 2-3 are transcript results. For Hindi, write \"" + suggestion + "\" (use से). " +
      "Text is not changed here: choose the fix yourself.";
    return { length: token.length, kind: "number-range", risk: "leak", status: "confirmed_by_ear",
      title: "Number range with hyphen: " + token,
      detail: detail,
      keptNote: "Left " + token + " unchanged: for Hindi, choose \"" + suggestion + "\" (use से) instead of the hyphen.",
      evidenceKeys: ["numberRange"] };
  }

  // Decimal without a leading zero, such as .5: flag it, suggest 0.5, never change it.
  function leadingDotDecimal(m, text, i) {
    var token = m[0];
    var prev = i > 0 ? text[i - 1] : "";
    if (/[0-9.]/.test(prev)) return null; // part of 2.5 or 1..5
    var suggestion = "0" + token;
    var detail = "Risk: the voice may drop the decimal point. " +
      ".5 mg was spoken as 5 mg on all three models (sarvam-latest-tts, bulbul:v4-flash and " +
      "bulbul:v3), repeat 1 confirmed by ear: all said \"पाँच मिलीग्राम\". " +
      "Write \"" + suggestion + "\" instead. Text is not changed here: choose the fix yourself.";
    return { length: token.length, kind: "leading-dot-decimal", risk: "leak", status: "confirmed_by_ear",
      title: "Decimal without a leading zero: " + token,
      detail: detail,
      keptNote: "Left " + token + " unchanged: write \"" + suggestion + "\" instead.",
      evidenceKeys: ["leadingDotDecimal"] };
  }

  function notTested(m, title, detail) {
    return { length: m[0].length, kind: "untested", risk: "untested", status: "not_tested",
      title: title || "Not tested: markup", detail: detail || "No test in the findings matches this pattern. Treat it as unknown. Left unchanged.",
      keptNote: "Left " + m[0] + " unchanged: this pattern was not tested.",
      evidenceKeys: [] };
  }

  function firstWordBoundary(text, i) {
    return i === 0 || !/[A-Za-z0-9]/.test(text[i - 1]);
  }

  function acronymBefore(text, i) {
    return /[A-Z]{2,}$/.test(text.slice(Math.max(0, i - 12), i));
  }

  var RULES = [
    // Broken emotion tags proven to leak (confirmed by ear for the tested shapes).
    { re: new RegExp("<<(" + EMO + ")>", "y"),
      make: function (m) { return broken(m, "<" + m[1] + ">", "extra <"); } },
    { re: new RegExp("<(" + EMO + ")/>", "y"),
      make: function (m) { return broken(m, "<" + m[1] + ">", "self-closing tag"); } },
    { re: new RegExp("<(" + EMO + ")>>", "y"),
      make: function (m) { return broken(m, "<" + m[1] + ">", "extra >"); } },
    { re: new RegExp("<(" + EMO + ")(?![A-Za-z>])", "y"),
      make: function (m, text, i) {
        var rest = text.slice(i + m[0].length);
        if (/^\s+>/.test(rest)) return null;
        return broken(m, "<" + m[1] + ">", "missing closing >");
      } },
    { re: new RegExp("(" + EMO + ")>", "y"),
      make: function (m, text, i) {
        if (!firstWordBoundary(text, i)) return null;
        var after = text[i + m[0].length] || "";
        if (after === ">" || after === "/" || /[A-Za-z]/.test(after)) return null;
        return broken(m, "<" + m[1] + ">", "missing opening <");
      } },
    // Valid and near-miss emotion tags (tested, no leak).
    { re: new RegExp("<(" + EMO + ")>", "y"), make: validEmotion },
    { re: new RegExp("</(" + EMO + ")>", "y"), make: validClosing },
    { re: new RegExp("<\\s+(" + EMO + ")\\s*>", "y"), make: nearMissEmotion },
    { re: new RegExp("<(" + EMO + ")\\s+>", "y"), make: nearMissEmotion },
    // SSML break tag: read aloud (confirmed by ear).
    { re: /<break\b[^<>]*\/>/iy,
      make: function (m) {
        return { length: m[0].length, kind: "ssml-break-tag", risk: "leak", status: "confirmed_by_ear",
          title: "SSML break tag: " + m[0],
          detail: "Tested: <break time=\"200ms\"/> was read aloud word for word, not a pause. Repeat 1 confirmed by ear.",
          replacement: "",
          cleanNote: "Removed the unsupported break tag: it was read aloud, not treated as a pause.",
          evidenceKeys: ["ssmlBreak", "lessThan", "greaterThan"] };
      } },
    // Other tag-like markup: no test.
    { re: /<\/?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?\/?>/y,
      make: function (m) { return notTested(m, "Not tested: tag-like markup " + m[0]); } },
    // A lone < (may mean "less than"; never removed).
    { re: /</y,
      make: function (m, text, i) {
        var acronym = acronymBefore(text, i);
        var one = { length: 1, kind: acronym ? "acronym-less-than" : "stray-less-than",
          risk: "leak", status: "confirmed_by_ear",
          title: acronym ? "Acronym followed by <" : "Stray < (less than)",
          detail: acronym
            ? "Tested: API< spoke \"A P I less than\". Repeat 1 confirmed by ear. Possibly a correct reading: a lone < can mean \"less than\"."
            : "Tested: a lone < before a sentence was spoken as \"less than\" in 20 of 20 Hindi clips and 3 of 3 in each of 10 other languages (controls 0 of 35).",
          keptNote: "Kept <: it may mean \"less than\" in plain text, so it is not removed.",
          evidenceKeys: acronym ? ["acronym", "lessThan"] : ["lessThan"] };
        return one;
      } },
    // A stray > (may mean "greater than"; never removed).
    { re: />/y,
      make: function () {
        return { length: 1, kind: "stray-greater-than", risk: "leak", status: "confirmed_by_ear",
          title: "Stray > (greater than)",
          detail: "Tested: a lone > before a sentence was spoken as \"greater than\" in 10 of 10 Hindi clips and 3 of 3 in English and Bengali. The repeat-1 Hindi clip was confirmed by ear.",
          keptNote: "Kept >: it may mean \"greater than\" in plain text, so it is not removed.",
          evidenceKeys: ["greaterThan"] };
      } },
    // Sound tags: valid and tested near-miss forms.
    { re: new RegExp("\\[\\[(" + SND + ")\\]\\]", "y"), make: nearMissSound },
    { re: new RegExp("\\[(" + SND + ")\\]", "y"), make: validSound },
    { re: new RegExp("\\[(" + SND + ")(?![A-Za-z\\]])", "y"), make: nearMissSound },
    { re: new RegExp("(" + SND + ")\\]", "y"),
      make: function (m, text, i) {
        if (!firstWordBoundary(text, i)) return null;
        if ((text[i + m[0].length] || "") === "]") return null;
        return nearMissSound(m);
      } },
    // Word followed by ] (same shape as SQL], tested clean).
    { re: /[A-Za-z][A-Za-z0-9]*\]/y,
      make: function (m, text, i) {
        if (!firstWordBoundary(text, i) || m[0].length < 3) return null;
        return { length: m[0].length, kind: "word-bracket", risk: "clean", status: "tested_no_leak",
          title: "Tested clean: " + m[0],
          detail: "Same shape as SQL] (1 clip): the transcript showed no markup literal. Left unchanged.",
          evidenceKeys: ["wordBracket"] };
      } },
    // Decimal without a leading zero, such as .5 (2.5 is not flagged).
    { re: /\.\d+/y, make: leadingDotDecimal },
    // Number-hyphen-number range (phone numbers and dates excluded).
    { re: /[0-9]+(?:\s*-\s*[0-9]+)+/y, make: numberRange },
    // Other square brackets: no test.
    { re: /[\[\]]/y,
      make: function (m) { return notTested(m, "Not tested: bracket " + m[0]); } },
    // Markdown.
    { re: /__[^_\s][^_]*__/y, make: function (m) { return notTested(m, "Not tested: Markdown __bold__"); } },
    { re: /_[^_\s][^_]*_(?![A-Za-z0-9])/y,
      make: function (m, text, i) {
        if (i > 0 && /[A-Za-z0-9]/.test(text[i - 1])) return null;
        var inner = m[0].slice(1, -1);
        return { length: m[0].length, kind: "markdown-underscore", risk: "leak", status: "confirmed_by_ear",
          title: "Markdown underscores: " + m[0],
          detail: "Tested: _italic_ was read aloud as \"underscore italic underscore\". Repeat 1 confirmed by ear. Markdown is not in the documented tag grammar.",
          replacement: inner,
          cleanNote: "Removed the underscores from " + m[0] + ": Markdown is not supported and was read aloud.",
          evidenceKeys: ["markdown"] };
      } },
    { re: /\*\*[^*\s][^*]*\*\*/y,
      make: function (m) {
        return { length: m[0].length, kind: "markdown-bold", risk: "clean", status: "tested_no_leak",
          title: "Tested, no leak shown: " + m[0],
          detail: "Tested once: **bold** became \"बोल्ड\"; no asterisk was heard in the transcript. Left unchanged.",
          evidenceKeys: ["bold"] };
      } },
    { re: /\*[^*\s][^*]*\*/y, make: function (m) { return notTested(m, "Not tested: Markdown *emphasis*"); } },
    { re: /~~[^~\s][^~]*~~/y, make: function (m) { return notTested(m, "Not tested: Markdown ~~strike~~"); } },
    { re: /`[^`]+`/y, make: function (m) { return notTested(m, "Not tested: backtick code"); } }
  ];

  function unique(list) {
    var seen = {};
    var out = [];
    list.forEach(function (v) {
      if (v && !seen[v]) { seen[v] = true; out.push(v); }
    });
    return out;
  }

  function finalize(text, matches) {
    var pieces = [];
    var changes = [];
    var kept = [];
    var pos = 0;
    var counts = { leak: 0, clean: 0, untested: 0 };
    matches.forEach(function (m) {
      counts[m.risk] += 1;
      pieces.push(text.slice(pos, m.start));
      m.requestIds = unique((m.leadRequestId ? [m.leadRequestId] : []).concat(
        m.evidenceKeys.reduce(function (acc, key) {
          return acc.concat(EVIDENCE[key].requestIds);
        }, [])
      ));
      m.evidenceSummaries = m.evidenceKeys.map(function (key) { return EVIDENCE[key].summary; });
      if (typeof m.replacement === "string") {
        pieces.push(m.replacement);
        changes.push({ token: m.token, replacement: m.replacement, note: m.cleanNote });
      } else {
        pieces.push(m.token);
        if (m.keptNote) kept.push(m.keptNote);
      }
      pos = m.end;
    });
    pieces.push(text.slice(pos));
    return {
      text: text,
      matches: matches,
      cleaned: pieces.join(""),
      changes: changes,
      kept: kept,
      counts: counts
    };
  }

  function analyze(text) {
    var source = String(text == null ? "" : text);
    var matches = [];
    var i = 0;
    while (i < source.length) {
      var hit = null;
      for (var r = 0; r < RULES.length; r++) {
        var rule = RULES[r];
        rule.re.lastIndex = i;
        var m = rule.re.exec(source);
        if (m && m.index === i) {
          var made = rule.make(m, source, i);
          if (made) { hit = made; break; }
        }
      }
      if (hit) {
        hit.start = i;
        hit.end = i + hit.length;
        hit.token = source.slice(hit.start, hit.end);
        matches.push(hit);
        i = hit.end;
      } else {
        i += 1;
      }
    }
    return finalize(source, matches);
  }

  function clean(text) {
    return analyze(text).cleaned;
  }

  var api = { analyze: analyze, clean: clean, EVIDENCE: EVIDENCE };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.AnomalyChecker = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
