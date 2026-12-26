"""Build docs/index.html from the committed findings files and PROBES.md.

The page is static HTML with no audio. The sentences, lists and tables of
findings/stray_bracket.md and findings/languages.md are rendered as HTML and
the audio column is dropped from tables. The probe results are copied from
PROBES.md as compact tables. No API calls are made.
"""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "index.html"

SOURCES = [
    ("1. Stray bracket prefix: Hindi", ROOT / "findings" / "stray_bracket.md"),
    ("2. Stray bracket prefix across languages", ROOT / "findings" / "languages.md"),
    ("3. Tag typo hunt", ROOT / "findings" / "typos.md"),
]

CSS = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin: 0; background: #f5f5f1; color: #1d1d1b; line-height: 1.5;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }
main { max-width: 1120px; margin: 0 auto; padding: 1.5rem 1.25rem 4rem; }
header { background: #1d1d1b; color: #fff; border-radius: 10px; padding: 1.6rem 1.9rem; margin-bottom: 1.25rem; }
.kicker { margin: 0 0 .2rem; text-transform: uppercase; letter-spacing: .12em;
  font-size: .78rem; color: #f0b35e; font-weight: 600; }
header h1 { margin: 0 0 .45rem; font-size: 1.95rem; line-height: 1.2; }
.lead { margin: 0; color: #deded8; max-width: 74ch; }
header code { background: #3a3a36; color: #fff; }
section.doc, section.callout { background: #fff; border-radius: 10px; padding: 1.15rem 1.6rem 1.4rem;
  margin-bottom: 1.25rem; box-shadow: 0 1px 2px rgba(0, 0, 0, .06); }
section.callout { border-left: 5px solid #b45309; background: #fffaf0; }
h2 { font-size: 1.3rem; margin: 0 0 .7rem; line-height: 1.25; }
h3 { font-size: 1.05rem; margin: 1.4rem 0 .45rem; border-bottom: 1px solid #e6e4dc; padding-bottom: .22rem; }
h4 { font-size: .98rem; margin: 1.1rem 0 .3rem; }
p { margin: .4rem 0 .65rem; }
ul { margin: .35rem 0 .75rem; padding-left: 1.3rem; }
li { margin: .15rem 0; }
code { font-family: "Cascadia Mono", Consolas, "Courier New", monospace; font-size: .86em;
  background: #f2f1ec; border-radius: 4px; padding: .08em .3em; overflow-wrap: anywhere; }
.table-wrap { overflow-x: auto; margin: .45rem 0 .95rem; border: 1px solid #e6e4dc; border-radius: 6px; }
table { border-collapse: collapse; width: 100%; font-size: .82rem; }
th, td { text-align: left; vertical-align: top; padding: .4rem .55rem; border-bottom: 1px solid #ecebe5; }
th { background: #f4f3ee; font-weight: 600; white-space: nowrap; }
tbody tr:last-child td { border-bottom: none; }
td code { background: transparent; padding: 0; }
.note { background: #fff3cd; border-radius: 6px; padding: .6rem .75rem; }
.topquote { font-size: 1.2rem; font-weight: 600; margin: 0 0 .9rem; max-width: 82ch; }
footer { color: #5d5b55; font-size: .85rem; margin-top: 1.6rem; }
@media (max-width: 640px) {
  main { padding: .8rem .55rem 3rem; }
  section.doc, section.callout { padding: .9rem; }
  header { padding: 1.2rem; }
}
""".strip()


def c(text):
    """Inline code cell with HTML escaping."""
    return f"<code>{html.escape(text, quote=False)}</code>"


def inline(text):
    out = html.escape(text.strip(), quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", out)


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def html_table(headers, rows, drop=("audio",)):
    keep = [i for i, h in enumerate(headers) if h.strip().lower() not in drop]
    parts = ['<div class="table-wrap"><table><thead><tr>']
    parts += [f"<th>{inline(headers[i])}</th>" for i in keep]
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for i in keep:
            parts.append(f"<td>{inline(row[i] if i < len(row) else '')}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table></div>")
    return "".join(parts)


def render_md(text):
    """Render the small Markdown subset used by the findings files."""
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)
    skipped_h1 = False
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            out.append(f"<h4>{inline(line[4:])}</h4>")
            i += 1
            continue
        if line.startswith("## "):
            out.append(f"<h3>{inline(line[3:])}</h3>")
            i += 1
            continue
        if line.startswith("# ") and not skipped_h1:
            skipped_h1 = True
            i += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            headers = split_row(table_lines[0])
            rows = [split_row(t) for t in table_lines[2:]]
            out.append(html_table(headers, rows))
            continue
        if line.startswith("- "):
            items = []
            while i < n and (lines[i].startswith("- ") or lines[i].startswith("  ")):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                elif items:
                    items[-1] = items[-1] + " " + lines[i].strip()
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(it)}</li>" for it in items) + "</ul>")
            continue
        para = []
        while i < n and lines[i].strip() and not lines[i].startswith(("#", "|", "- ")):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>" + "<br>".join(inline(p) for p in para) + "</p>")
    return "\n".join(out)


def probe_table(headers, rows):
    parts = ['<div class="table-wrap"><table><thead><tr>']
    parts += [f"<th>{h}</th>" for h in headers]
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>")
    parts.append("</tbody></table></div>")
    return "".join(parts)


def thesis_html():
    """Thesis section at the top of the page, with evidence for and against it."""
    parts = ['<section class="callout" id="thesis">']
    parts.append(
        '<p class="topquote">The model\'s tag parser leaks malformed syntax into speech. '
        "The leak is silent (warnings null), reproducible, and survives across languages. "
        "A single stray character is enough.</p>"
    )
    parts.append("<h2>Evidence for the thesis</h2>")
    parts.append("<ul>")
    parts.append(
        "<li><strong>One stray character is enough.</strong> <code>&lt;</code> before the Hindi sentence leaks "
        "spoken &quot;less than&quot; (<code>लेस देन</code>) in 20 of 20 clips (status 200, warnings <code>null</code>). "
        "In 10 more languages, <code>&lt;</code> leaks 3 of 3 clips each; the control without <code>&lt;</code> leaks "
        "0 of 33 clips (0 of 5 in Hindi).</li>"
    )
    parts.append(
        "<li><strong>Broken emotion tags leak the same way.</strong> <code>&lt;happy</code>, <code>happy&gt;</code>, "
        "<code>&lt;&lt;happy&gt;</code>, <code>&lt;happy&gt;&gt;</code> and <code>&lt;happy/&gt;</code> leak spoken "
        "&quot;less than&quot; / &quot;greater than&quot; in 25 of 25 clips. Warnings are <code>null</code> in 21 of 25; "
        "<code>happy&gt;</code> gave a generic warning in 4 of 5 runs.</li>"
    )
    parts.append(
        "<li><strong>Round-trip proof.</strong> The API's own Saaras speech-to-text transcribes the leaked literal "
        "markup as words (&quot;less than&quot;, &quot;greater than&quot;) inside the sentence. This self-contradiction "
        "proof is the default evidence path for a tag leak.</li>"
    )
    parts.append(
        "<li><strong>Confirmed by ear.</strong> Ten clips: one <code>&lt;&lt;/angry&gt;</code> clip, one "
        "<code>&lt;angry&gt;&gt;</code> clip, the <code>&lt;</code> repeat-1 clip for Bengali, Punjabi and English, "
        "and repeat 1 of <code>&lt;happy</code>, <code>happy&gt;</code>, <code>&lt;&lt;happy&gt;</code>, "
        "<code>&lt;happy&gt;&gt;</code> and <code>&lt;happy/&gt;</code>.</li>"
    )
    parts.append("</ul>")
    parts.append("<h2>Evidence against the thesis, or not yet shown</h2>")
    parts.append("<ul>")
    parts.append(
        "<li>Valid tags (<code>&lt;happy&gt;</code>, <code>[LAUGH]</code>) and the near-miss forms "
        "<code>&lt; happy&gt;</code>, <code>&lt;happy &gt;</code>, <code>[LAUGH</code>, <code>LAUGH]</code>, "
        "<code>[[LAUGH]]</code> and <code>&lt;/angry&gt;</code> did not leak: 0 of 5 clips each.</li>"
    )
    parts.append(
        "<li>The voice says &quot;less than&quot; / &quot;greater than&quot;, not the letter or the tag name. "
        "The word &quot;happy&quot; is not confirmed by ear.</li>"
    )
    parts.append(
        "<li>Only the 10 clips above were listened to. Every other hit is a Saaras transcript result and stays a "
        "suspect until confirmed by ear or by the round-trip proof rule.</li>"
    )
    parts.append(
        "<li>Markdown, SSML, Hinglish, currency and acronym probes generated by Sarvam 105B are reported on "
        "this page. Minimal inputs and measured rates are reported on this page too.</li>"
    )
    parts.append("</ul>")
    parts.append("</section>")
    return "\n".join(parts)


def typos_overview_html():
    """Top-of-page tag typo summary, copied from findings/typos.md (all 13 inputs)."""
    rows = [
        ["`<happy>` (valid tag, control)", "0 of 5", "none", "no"],
        ["`<happy`", "5 of 5", "none", 'yes: repeat 1 says "less than"'],
        ["`happy>`", "5 of 5",
         '4 of 5: "Some of the audio could not be quality-checked, so it may contain mistakes."',
         'yes: repeat 1 says "greater than"'],
        ["`<<happy>`", "5 of 5", "none", 'yes: repeat 1 says "less than"'],
        ["`<happy>>`", "5 of 5", "none", 'yes: repeat 1 says "greater than"'],
        ["`< happy>`", "0 of 5", "none", "no"],
        ["`<happy >`", "0 of 5", "none", "no"],
        ["`<happy/>`", "5 of 5", "none", 'yes: repeat 1 says "less than" and "greater than"'],
        ["`[LAUGH]` (valid tag, control)", "0 of 5", "none", "no"],
        ["`[LAUGH`", "0 of 5", "none", "no"],
        ["`LAUGH]`", "0 of 5", "none", "no"],
        ["`[[LAUGH]]`", "0 of 5", "none", "no"],
        ["no prefix (control)", "0 of 5", "none", "no"],
    ]
    return html_table(["input", "runs with added words", "warnings", "one clip confirmed by ear"], rows)


def probes_html():
    """Probe results copied from PROBES.md (single run, unchanged)."""
    parts = []
    parts.append("<h3>Repeated identical requests</h3>")
    parts.append(
        "<p>Same request sent three times with repeat numbers 1, 2 and 3 (they bypass the cache). "
        f"Input: {c('नमस्ते, आज मौसम बहुत अच्छा है।')} (30 chars). Speaker {c('simran_hi_narration')}, Hindi.</p>"
    )
    parts.append(probe_table(
        ["repeat", "status", "warnings", "TTS request_id", "audio bytes"],
        [
            ["1", "200", c("null"), c("20261225_d33aa037-b3f6-4e69-92ce-09c40dad55ad"), "102356"],
            ["2", "200", c("null"), c("20261225_1b2ca8d2-bd78-4eec-ab45-afa91b651887"), "116468"],
            ["3", "200", c("null"), c("20261225_bf24b2db-00d6-42d3-848e-c48356d312ae"), "105884"],
        ],
    ))
    parts.append("<p>Identical audio bytes across the three calls: <strong>no</strong>.</p>")

    parts.append("<h3>What does the 500 limit count?</h3>")
    parts.append(probe_table(
        ["case", "input", "characters", "UTF-8 bytes", "visible letters", "status", "warnings", "TTS request_id"],
        [
            ["limit A", c("नमस्ते ") + " x 36", "252", "684", "180", "200", c("null"),
             c("20261225_67a14f95-7c66-4362-83f9-6dd7cd9a683b")],
            ["limit B", c("का ") + " x 249", "747", "1743", "498", "400", c("null"),
             c("20261225_752fa589-467f-4b52-ba98-d571621cd23b")],
        ],
    ))
    parts.append(
        "<p>Limit B returned HTTP 400. The error text says the model only supports up to 500 characters "
        "and reports 747. UTF-8 bytes (684 / 1743) and visible letters (180 / 498) do not match the limit; "
        "code points fit (252 accepted, 747 rejected). The exact 500-character boundary and whether tags "
        "count in the limit were not tested.</p>"
    )

    parts.append("<h3>Tag probes</h3>")
    parts.append(
        "<p>One REST call per case, then one Saaras transcription when audio returns. "
        f"Hindi, speaker {c('simran_hi_narration')}.</p>"
    )
    parts.append(probe_table(
        ["case", "input", "status", "warnings", "TTS request_id", "Saaras transcript", "STT request_id"],
        [
            ["malformed_tag", c("<</angry>मुझे यह बिल्कुल पसंद नहीं है।"), "200", c("null"),
             c("20261225_469557d3-f70b-4655-8297-2e09d4837ab8"),
             c("लेस देन मुझे ये बिल्कुल पसंद नहीं है।"),
             c("20261225_6bf9e54c-1c4b-4daf-a0a1-b6152fbf9b29")],
            ["misspelled_emotion", c("<hapy>मुझे आज बहुत खुशी है।"), "200",
             c("[\"'hapy' tag was resolved to '<happy>'\"]"),
             c("20261225_f3f7e403-69c0-441c-be0a-8c9f27b05b63"),
             c("मुझे आज बहुत खुशी है।"),
             c("20261225_4496e2fb-bdca-4b0b-a830-595323276680")],
            ["unsupported_emotion", c("<excited>कल हम सब मिलेंगे।"), "200",
             c("[\"'excited' tag was resolved to '<happy>'\"]"),
             c("20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0"),
             c("कल हम सब मिलेंगे।"),
             c("20261225_a9bc11fd-5a91-4175-abfe-a841815f1230")],
            ["stacked_emotions", c("<happy><sad>आज का दिन अजीब है।"), "200",
             c("[\"conflicting tags '<happy> <sad>' resolved to '<sad>'\"]"),
             c("20261225_b0dfbf84-595a-4d39-853d-0ddddfb174ba"),
             c("आज का दिन अजीब है।"),
             c("20261225_695af93e-41d4-42d5-b545-468dd3eacff9")],
            ["unclosed_tag", c("<happy>आज का दिन बहुत सुंदर है।"), "200", c("null"),
             c("20261225_e4ca294d-4e62-49c7-98e4-e8e243d0553a"),
             c("आज का दिन बहुत सुंदर है।"),
             c("20261225_e084d427-e146-4913-947c-8e3e414c4c5e")],
            ["orphan_closing", c("यह बात सही है।</sad>"), "200", c("null"),
             c("20261225_64f85da9-2df7-40d2-806c-bdf6b1d31dd3"),
             c("यह बात सही है।"),
             c("20261225_aac18f82-74b7-4a7f-951a-0854e78e527f")],
            ["tag_inside_word", c("ना<happy>मस्ते, कैसे हो?"), "200", c("null"),
             c("20261225_c278c724-90dd-4752-a691-21499e4e3493"),
             c("नमस्ते, कैसे हो?"),
             c("20261225_f89ea981-9b8b-48b1-b089-91ae9b29b7db")],
            ["three_sounds", c("हाहा [LAUGH] ओह [CRY] [SIGH] अच्छा ठीक है।"), "200", c("null"),
             c("20261225_ea103e67-a241-4393-b165-7851e6bd82bb"),
             c("हा हा, ओह, अच्छा ठीक है।"),
             c("20261225_5e3dfd63-8fe1-46bf-973b-f328b1e3f1cb")],
        ],
    ))
    parts.append(
        f"<p>The malformed_tag clip is confirmed by ear (I heard \"less than\" at the start). "
        "The other tag clips were not listened to.</p>"
    )

    parts.append("<h3>REST vs streaming for the same input</h3>")
    parts.append(f"<p>Same JSON body sent to both endpoints. Input: {c('<excited>कल हम सब मिलेंगे।')} (default codecs).</p>")
    parts.append(probe_table(
        ["endpoint", "status", "warning channel", "warning text", "request_id", "content type"],
        [
            ["REST", "200", "body <code>warnings</code>",
             c("[\"'excited' tag was resolved to '<happy>'\"]"),
             c("20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0"), "not recorded"],
            ["stream", "200", "header <code>x-tts-warnings</code>",
             c("[\"'excited' tag was resolved to '<happy>'\"]"),
             c("20261225_fd9278ef-d216-4300-aec5-cf23eabb5d93"), "audio/mpeg"],
        ],
    ))
    return "\n".join(parts)


def build():
    en_prefix = c("<I don't like this at all.")
    sentence = "मुझे यह बिल्कुल पसंद नहीं है।"
    typo_inputs = {p: c(p + sentence) for p in ("<happy", "happy>", "<<happy>", "<happy>>", "<happy/>")}
    parts = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Anomaly: measured findings</title>",
        f"<style>\n{CSS}\n</style>",
        "</head>",
        "<body>",
        "<main>",
        "<header>",
        '<p class="kicker">Anomaly</p>',
        "<h1>Measured findings</h1>",
        "<p class=\"lead\">Anomaly is a bug-hunting harness for Sarvam's latest TTS model "
        f"({c('sarvam-latest-tts')}). This page lists the results measured so far, with inputs, counts "
        "and request IDs. It has no audio.</p>",
        "</header>",
        thesis_html(),
        '<section class="doc" id="typos-overview">',
        '<p class="lead">Your users can hear your typos. A broken tag such as &lt;happy can be spoken aloud. '
        "Anomaly finds these cases, measures how often they happen and gives the exact input to reproduce them.</p>",
        "<h2>Tag typos</h2>",
        typos_overview_html(),
        '<p class="note"><code>happy&gt;</code> raised a generic quality warning in 4 of 5 runs, while the other four '
        "broken patterns raised none. The warning text is &quot;Some of the audio could not be quality-checked, so it may "
        "contain mistakes.&quot; The five clips confirmed by ear are repeat 1 of each broken pattern; the other 60 clips "
        "were not listened to. The word &quot;happy&quot; is not confirmed by ear.</p>",
        "</section>",
        '<section class="callout" id="confirmed">',
        "<h2>Confirmed by ear</h2>",
        "<p>These ten clips are confirmed by ear:</p>",
        '<div class="table-wrap"><table><thead><tr><th>Language</th><th>Input</th>'
        "<th>TTS request_id</th><th>What I heard</th></tr></thead><tbody>",
        f"<tr><td>Hindi</td><td>{c('<</angry>मुझे यह बिल्कुल पसंद नहीं है।')}</td>"
        f"<td>{c('20261225_469557d3-f70b-4655-8297-2e09d4837ab8')}</td>"
        "<td>The voice said \"less than\" at the start, before the sentence.</td></tr>",
        f"<tr><td>Hindi</td><td>{c('<angry>>मुझे यह बिल्कुल पसंद नहीं है।')} (one clip)</td>"
        "<td>Repeat number not recorded; all five <code>&lt;angry&gt;&gt;</code> request IDs are in the table below.</td>"
        "<td>The voice sounded angry and said \"greater than\" before the sentence.</td></tr>",
        f"<tr><td>Bengali (bn-IN)</td><td>{c('<আমার এটা একটুও ভালো লাগছে না।')} (<code>&lt;</code>, repeat 1)</td>"
        f"<td>{c('20261225_4f8f004f-2963-4525-9645-1119760c1169')}</td>"
        "<td>The voice said \"less than\" at the start.</td></tr>",
        f"<tr><td>Punjabi (pa-IN)</td><td>{c('<ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।')} (<code>&lt;</code>, repeat 1)</td>"
        f"<td>{c('20261225_74ebc7f7-220a-4491-a7a9-e45df421927a')}</td>"
        "<td>The voice said \"less than\" at the start.</td></tr>",
        f"<tr><td>English (en-IN)</td><td>{en_prefix} (<code>&lt;</code>, repeat 1)</td>"
        f"<td>{c('20261225_2e5fc978-9542-49ce-9c38-7c80bb7c8609')}</td>"
        "<td>The voice said \"Less than\" at the start.</td></tr>",
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_954f2e09-d3c3-4522-943e-f94c36c67de6')}</td>"
        "<td>The voice clearly says \"less than\".</td></tr>",
        f"<tr><td>Hindi</td><td>{typo_inputs['happy>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8')}</td>"
        "<td>The voice clearly says \"greater than\".</td></tr>",
        f"<tr><td>Hindi</td><td>{typo_inputs['<<happy>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6')}</td>"
        "<td>The voice clearly says \"less than\".</td></tr>",
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy>>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac')}</td>"
        "<td>The voice clearly says \"greater than\".</td></tr>",
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy/>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe')}</td>"
        "<td>The voice clearly says \"less than\" and \"greater than\".</td></tr>",
        "</tbody></table></div>",
        "<p>The Bengali, Punjabi and English clips are the <code>&lt;</code> repeat-1 clips for those languages. "
        "The five tag typo clips are repeat 1 of each broken pattern (<code>&lt;happy</code>, <code>happy&gt;</code>, "
        "<code>&lt;&lt;happy&gt;</code>, <code>&lt;happy&gt;&gt;</code>, <code>&lt;happy/&gt;</code>). "
        "Each one is confirmed for repeat 1 only. The word &quot;happy&quot; is not confirmed by ear; it appears in "
        "Saaras transcripts only.</p>",
        '<p class="note"><strong>All other results on this page are Saaras transcript results.</strong> '
        "A transcript result is a suspect, not a confirmed bug. Those clips were not listened to.</p>",
        "</section>",
    ]
    for title, path in SOURCES:
        parts.append('<section class="doc">')
        parts.append(f"<h2>{title}</h2>")
        parts.append(render_md(path.read_text(encoding="utf-8")))
        parts.append("</section>")
    parts += [
        '<section class="doc">',
        "<h2>4. Probes of undocumented behavior</h2>",
        probes_html(),
        "</section>",
        "<footer>Sources: findings/stray_bracket.md, findings/languages.md, findings/typos.md and PROBES.md. "
        "This page is built by scripts/build_results.py. It includes no audio.</footer>",
        "</main>",
        "</body>",
        "</html>",
    ]
    return "\n".join(parts) + "\n"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
