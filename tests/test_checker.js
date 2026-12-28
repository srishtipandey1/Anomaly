/* Tests for scripts/checker.js. Run: node tests/test_checker.js
 *
 * Covers every pattern in findings/typos.md, plus the stray brackets,
 * markup cases and cleaning safety rules.
 */
"use strict";

const assert = require("assert");
const path = require("path");
const checker = require(path.join(__dirname, "..", "scripts", "checker.js"));

const SENTENCE = "मुझे यह बिल्कुल पसंद नहीं है।";

let passed = 0;
function test(name, fn) {
  try {
    fn();
    passed += 1;
  } catch (err) {
    console.error("FAIL: " + name);
    console.error("  " + err.message);
    process.exitCode = 1;
  }
}

function kinds(text) {
  return checker.analyze(text).matches.map((m) => m.kind);
}

function statuses(text) {
  return checker.analyze(text).matches.map((m) => m.status);
}

function only(text, kind, status) {
  const res = checker.analyze(text);
  assert.deepStrictEqual(res.matches.map((m) => m.kind), [kind], "kinds for " + JSON.stringify(text));
  assert.strictEqual(res.matches[0].status, status, "status for " + JSON.stringify(text));
  return res;
}

/* ---------- every pattern in findings/typos.md ---------- */

test("typos.md: <happy> (valid tag, control) is clean and unchanged", () => {
  const text = "<happy>" + SENTENCE;
  const res = only(text, "valid-emotion-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: <happy (missing closing >) is flagged and fixed to <happy>", () => {
  const text = "<happy" + SENTENCE;
  const res = only(text, "broken-emotion-tag", "confirmed_by_ear");
  assert.strictEqual(res.matches[0].token, "<happy");
  assert.strictEqual(res.cleaned, "<happy>" + SENTENCE);
  assert.strictEqual(res.changes.length, 1);
});

test("typos.md: happy> (missing opening <) is flagged and fixed to <happy>", () => {
  const text = "happy>" + SENTENCE;
  const res = only(text, "broken-emotion-tag", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<happy>" + SENTENCE);
});

test("typos.md: <<happy> (extra <) is flagged and fixed to <happy>", () => {
  const text = "<<happy>" + SENTENCE;
  const res = only(text, "broken-emotion-tag", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<happy>" + SENTENCE);
});

test("typos.md: <happy>> (extra >) is flagged and fixed to <happy>", () => {
  const text = "<happy>>" + SENTENCE;
  const res = only(text, "broken-emotion-tag", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<happy>" + SENTENCE);
});

test("typos.md: < happy> (space after <) is tested clean and unchanged", () => {
  const text = "< happy>" + SENTENCE;
  const res = only(text, "near-miss-emotion-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: <happy > (space before >) is tested clean and unchanged", () => {
  const text = "<happy >" + SENTENCE;
  const res = only(text, "near-miss-emotion-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: <happy/> (self-closing tag) is flagged and fixed to <happy>", () => {
  const text = "<happy/>" + SENTENCE;
  const res = only(text, "broken-emotion-tag", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<happy>" + SENTENCE);
});

test("typos.md: [LAUGH] (valid sound tag, control) is clean and unchanged", () => {
  const text = "[LAUGH]" + SENTENCE;
  const res = only(text, "valid-sound-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: [LAUGH (missing closing ]) is tested clean and unchanged", () => {
  const text = "[LAUGH" + SENTENCE;
  const res = only(text, "near-miss-sound-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: LAUGH] (missing opening [) is tested clean and unchanged", () => {
  const text = "LAUGH]" + SENTENCE;
  const res = only(text, "near-miss-sound-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: [[LAUGH]] (extra brackets) is tested clean and unchanged", () => {
  const text = "[[LAUGH]]" + SENTENCE;
  const res = only(text, "near-miss-sound-tag", "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("typos.md: no prefix (control) has no matches and is unchanged", () => {
  const res = checker.analyze(SENTENCE);
  assert.strictEqual(res.matches.length, 0);
  assert.strictEqual(res.cleaned, SENTENCE);
});

/* ---------- stray brackets, markup and listening evidence ---------- */

test("stray < is confirmed by ear and is never removed by cleaning", () => {
  const text = "<" + SENTENCE;
  const res = only(text, "stray-less-than", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, text);
  assert.ok(res.kept.some((k) => k.includes("less than")));
  assert.ok(res.matches[0].requestIds.length > 0);
});

test("stray > is confirmed by ear and is never removed by cleaning", () => {
  const text = ">" + SENTENCE;
  const res = only(text, "stray-greater-than", "confirmed_by_ear");
  assert.strictEqual(res.cleaned, text);
  assert.ok(res.kept.some((k) => k.includes("greater than")));
  assert.ok(res.matches[0].requestIds.includes("20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d"));
});

test("API< is flagged, marked possibly a correct reading, and keeps <", () => {
  const text = "<confused> " + SENTENCE + " API< [SIGH]";
  const res = checker.analyze(text);
  const hit = res.matches.find((m) => m.kind === "acronym-less-than");
  assert.ok(hit, "acronym-less-than match");
  assert.strictEqual(hit.status, "confirmed_by_ear");
  assert.ok(hit.detail.toLowerCase().includes("possibly a correct reading"));
  assert.ok(hit.requestIds.includes("20261226_59756b55-5d70-4d37-b5a9-aba1897d53ab"));
  assert.strictEqual(res.cleaned, text, "API< must not lose its <");
});

test("_italic_ is confirmed by ear and cleaned by removing underscores", () => {
  const text = "<sad> " + SENTENCE + " _italic_";
  const res = checker.analyze(text);
  const hit = res.matches.find((m) => m.kind === "markdown-underscore");
  assert.ok(hit);
  assert.strictEqual(hit.status, "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<sad> " + SENTENCE + " italic");
});

test("break tag is confirmed by ear and cleaned by removal", () => {
  const text = "<angry> " + SENTENCE + ' <break time="200ms"/>';
  const res = checker.analyze(text);
  const hit = res.matches.find((m) => m.kind === "ssml-break-tag");
  assert.ok(hit);
  assert.strictEqual(hit.status, "confirmed_by_ear");
  assert.strictEqual(res.cleaned, "<angry> " + SENTENCE + " ");
});

test("SQL] is tested clean and unchanged", () => {
  const text = "<fear> " + SENTENCE + " SQL]";
  const res = checker.analyze(text);
  assert.deepStrictEqual(kinds(text), ["valid-emotion-tag", "word-bracket"]);
  assert.strictEqual(res.matches[1].status, "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

test("**bold** is tested clean (no asterisk heard) and unchanged", () => {
  const text = "<happy> " + SENTENCE + " **bold**";
  const res = checker.analyze(text);
  assert.deepStrictEqual(kinds(text), ["valid-emotion-tag", "markdown-bold"]);
  assert.strictEqual(res.matches[1].status, "tested_no_leak");
  assert.strictEqual(res.cleaned, text);
});

/* ---------- untested patterns are labeled "not tested" ---------- */

test("unknown tags are labeled not tested and left alone", () => {
  const text = "Hello <b>world</b> and <foo bar>";
  const res = checker.analyze(text);
  assert.ok(res.matches.length >= 3);
  res.matches.forEach((m) => {
    assert.strictEqual(m.status, "not_tested");
    assert.strictEqual(m.risk, "untested");
  });
  assert.ok(res.matches.some((m) => m.title.startsWith("Not tested")));
  assert.strictEqual(res.cleaned, text);
});

test("untested brackets and markdown are labeled not tested and left alone", () => {
  ["[note]", "*star*", "~~strike~~", "`code`", "__bold__"].forEach((frag) => {
    const res = checker.analyze("Text " + frag);
    assert.ok(res.matches.length >= 1, frag);
    assert.strictEqual(res.matches[0].status, "not_tested", frag);
    assert.strictEqual(res.cleaned, "Text " + frag, frag);
  });
});

/* ---------- cleaning safety and mixed input ---------- */

test("valid tags are left alone while broken tags are fixed", () => {
  const text = "<<happy> text <sad> more </sad> [LAUGH] <break time=\"200ms\"/>";
  const res = checker.analyze(text);
  assert.strictEqual(res.cleaned, "<happy> text <sad> more </sad> [LAUGH] ");
});

test("snake_case is not treated as markdown", () => {
  const res = checker.analyze("my_var_name stays");
  assert.strictEqual(res.matches.length, 0);
  assert.strictEqual(res.cleaned, "my_var_name stays");
});

test("normal text with no markup has no matches", () => {
  const res = checker.analyze("नमस्ते, आप कैसे हैं? 1 + 1 = 2.");
  assert.strictEqual(res.matches.length, 0);
  assert.strictEqual(res.cleaned, res.text);
});

test("mixed example reports leak, clean and untested items with request IDs", () => {
  const text = "<sad> " + SENTENCE + ' _italic_ <break time="200ms"/> API< [SIGH] <b>hi</b>';
  const res = checker.analyze(text);
  const byKind = {};
  res.matches.forEach((m) => { byKind[m.kind] = m; });
  assert.strictEqual(byKind["markdown-underscore"].status, "confirmed_by_ear");
  assert.strictEqual(byKind["ssml-break-tag"].status, "confirmed_by_ear");
  assert.strictEqual(byKind["acronym-less-than"].status, "confirmed_by_ear");
  assert.strictEqual(byKind["valid-sound-tag"].status, "tested_no_leak");
  assert.strictEqual(byKind["untested"].status, "not_tested");
  assert.ok(res.cleaned.includes("italic"));
  assert.ok(!res.cleaned.includes("_italic_"));
  assert.ok(!res.cleaned.includes("<break"));
  assert.ok(res.cleaned.includes("API<"), "less-than < kept");
  assert.ok(res.cleaned.includes("<b>hi</b>"), "untested markup kept");
  res.matches.filter((m) => m.status === "confirmed_by_ear").forEach((m) => {
    assert.ok(m.requestIds.length > 0, "request ids for " + m.kind);
  });
});

/* ---------- number-hyphen-number range rule ---------- */

test("range: 10-15 mg is flagged, suggests से, and is left unchanged", () => {
  const text = "दवा 10-15 mg है।";
  const res = only(text, "number-range", "confirmed_by_ear");
  const hit = res.matches[0];
  assert.strictEqual(hit.risk, "leak");
  assert.strictEqual(hit.token, "10-15");
  assert.ok(hit.detail.includes("से"));
  assert.ok(hit.keptNote.includes("10 से 15"));
  assert.ok(hit.requestIds.includes("20261227_a665565d-ba54-4fea-9253-f5385197a731"));
  assert.strictEqual(res.cleaned, text, "range must not be rewritten automatically");
  assert.strictEqual(res.changes.length, 0);
});

test("range: ₹500-1000 is flagged and suggests 500 से 1000 without changing text", () => {
  const text = "कीमत ₹500-1000 है।";
  const res = only(text, "number-range", "confirmed_by_ear");
  assert.strictEqual(res.matches[0].token, "500-1000");
  assert.ok(res.matches[0].keptNote.includes("500 से 1000"));
  assert.strictEqual(res.cleaned, text);
});

test("range: 5-10 and spaced 5 - 10 are flagged and left unchanged", () => {
  ["खुराक 5-10 गोलियां हैं।", "खुराक 5 - 10 गोलियां हैं।"].forEach((text) => {
    const res = only(text, "number-range", "confirmed_by_ear");
    assert.ok(res.matches[0].keptNote.includes("5 से 10"), text);
    assert.strictEqual(res.cleaned, text, text);
  });
});

test("range rule leaves phone numbers alone", () => {
  ["98765-43210", "+91-98765-43210", "Call 98765-43210 now", "फ़ोन 98765-43210", "022-12345678"].forEach((text) => {
    const res = checker.analyze(text);
    assert.strictEqual(res.matches.length, 0, text);
    assert.strictEqual(res.cleaned, text, text);
  });
});

test("range rule leaves dates alone", () => {
  ["2026-12-27", "27-12-2026", "2026-12", "Meeting on 2026-12-27"].forEach((text) => {
    const res = checker.analyze(text);
    assert.strictEqual(res.matches.length, 0, text);
    assert.strictEqual(res.cleaned, text, text);
  });
});

test("range rule ignores single amounts like ₹500 and ₹1000", () => {
  ["कीमत ₹500 है।", "कीमत ₹1000 है।"].forEach((text) => {
    assert.strictEqual(checker.analyze(text).matches.length, 0, text);
  });
});

test("range rule works with other markup and still never rewrites the range", () => {
  const text = "<happy> दवा 10-15 mg है। <<happy>";
  const res = checker.analyze(text);
  assert.deepStrictEqual(kinds(text), ["valid-emotion-tag", "number-range", "broken-emotion-tag"]);
  assert.ok(res.cleaned.includes("10-15"), "range kept as written");
  assert.ok(res.cleaned.startsWith("<happy> "), "valid tag kept");
  assert.strictEqual(res.changes.length, 1, "only the broken tag is changed");
});

/* ---------- decimal without a leading zero rule ---------- */

test("decimal: .5 mg is flagged, suggests 0.5, and is left unchanged", () => {
  const text = "दवा .5 mg है।";
  const res = only(text, "leading-dot-decimal", "confirmed_by_ear");
  const hit = res.matches[0];
  assert.strictEqual(hit.risk, "leak");
  assert.strictEqual(hit.token, ".5");
  assert.ok(hit.detail.includes("0.5"));
  assert.ok(hit.keptNote.includes("0.5"));
  assert.ok(hit.requestIds.includes("20261228_af1ac0a4-dcff-4045-99ce-5824a99ad9e8"));
  assert.ok(hit.requestIds.includes("20261228_3def8c8b-0b2b-4387-8fed-66c8219996ea"));
  assert.ok(hit.requestIds.includes("20261228_89a2b93b-cbe2-4cbc-9e09-afad51628004"));
  assert.strictEqual(res.cleaned, text, "decimal must not be rewritten automatically");
  assert.strictEqual(res.changes.length, 0);
});

test("decimal: 0.5 and 1.0 are not flagged (leading zero or a digit before the dot)", () => {
  ["दवा 0.5 mg है।", "दवा 1.0 mg है।", "खुराक 2.5 ml है।", "खुराक 2.5-5 ml है।"].forEach((text) => {
    const res = checker.analyze(text);
    assert.strictEqual(res.matches.some((m) => m.kind === "leading-dot-decimal"), false, text);
  });
});

test("decimal: .25 suggests 0.25 and a pair of decimals is flagged twice", () => {
  const res = checker.analyze(".5 and .25");
  assert.deepStrictEqual(kinds(".5 and .25"), ["leading-dot-decimal", "leading-dot-decimal"]);
  assert.ok(res.matches[0].keptNote.includes("0.5"));
  assert.ok(res.matches[1].keptNote.includes("0.25"));
});

test("decimal: .5 in a sentence with other markup keeps every token unchanged", () => {
  const text = "<happy> दवा .5 mg है। [LAUGH]";
  const res = checker.analyze(text);
  assert.deepStrictEqual(kinds(text), ["valid-emotion-tag", "leading-dot-decimal", "valid-sound-tag"]);
  assert.strictEqual(res.cleaned, text);
});

if (!process.exitCode) {
  console.log("All " + passed + " checker tests passed.");
}
