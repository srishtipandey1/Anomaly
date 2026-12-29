"""Build docs/index.html from findings.json, findings/*.md, and PROBES.md.

Produces a self-contained static HTML report and interactive browser-only
diagnostic bench (no audio files, no external API calls).
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "index.html"

SOURCES = [
    ("1. Stray bracket prefix: Hindi", "stray-bracket", ROOT / "findings" / "stray_bracket.md"),
    ("2. Stray bracket prefix across languages", "languages", ROOT / "findings" / "languages.md"),
    ("3. Tag typo hunt", "typos", ROOT / "findings" / "typos.md"),
    ("5. Adversarial probes (Sarvam 105B)", "adversarial", ROOT / "findings" / "adversarial.md"),
    ("6. Shrinking and failure rates", "shrinking", ROOT / "findings" / "shrink.md"),
    ("7. Dose units", "units-log", ROOT / "findings" / "units.md"),
    ("8. Skip hunt (what held up)", "skip-hunt", ROOT / "findings" / "skips.md"),
]

# Native script display tags for the 11-language leak matrix.
SCRIPT_LABELS = {
    "hi-IN": "हिन्दी",
    "bn-IN": "বাংলা",
    "ta-IN": "தமிழ்",
    "te-IN": "తెలుగు",
    "gu-IN": "ગુજરાતી",
    "kn-IN": "ಕನ್ನಡ",
    "ml-IN": "മലയാളം",
    "od-IN": "ଓଡ଼ିଆ",
    "mr-IN": "मराठी",
    "pa-IN": "ਪੰਜਾਬੀ",
    "en-IN": "English",
}

CSS = r"""
:root {
  color-scheme: light;
  --bg:         #f4efe2;
  --bg-raised:  #ece5d3;
  --bg-inset:   #e6ddc7;
  --surface:    #fbf8ef;
  --surface-hi: #f1ead9;
  --ink:        #191712;
  --ink-soft:   #3d372c;
  --muted:      #776e5d;
  --rule:       rgba(25, 23, 18, 0.14);
  --rule-strong: rgba(25, 23, 18, 0.42);
  --signal:     #c02d14;
  --signal-deep: #8f1f0b;
  --signal-wash: rgba(192, 45, 20, 0.08);
  --signal-line: rgba(192, 45, 20, 0.4);
  --forest:     #1c6b46;
  --forest-wash: rgba(28, 107, 70, 0.08);
  --forest-line: rgba(28, 107, 70, 0.38);
  --ochre:      #8f5c08;
  --ochre-wash: rgba(143, 92, 8, 0.09);
  --ochre-line: rgba(143, 92, 8, 0.38);
  --accent:     #c02d14;
  --accent-dim: rgba(192, 45, 20, 0.08);
  --on-ink:     #fbf8ef;
  --serif: "Instrument Serif", "Newsreader", Georgia, "Times New Roman", serif;
  --sans:  "Inter", "Noto Sans Devanagari", "Nirmala UI", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono:  "JetBrains Mono", "Cascadia Mono", Consolas, "Courier New", monospace;
  --max:    1320px;
  --gutter: clamp(1rem, 3.4vw, 3rem);
  --radius: 2px;
  --shadow: 5px 5px 0 var(--ink);
}

*, *::before, *::after { box-sizing: border-box; }

html {
  scroll-behavior: smooth;
  scroll-padding-top: 4.75rem;
  -webkit-text-size-adjust: 100%;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
  overflow-x: clip;
}

::selection { background: #ffd97a; color: var(--ink); }

main { width: 100%; }
a { color: inherit; }

code {
  font-family: var(--mono);
  font-size: 0.84em;
  background: rgba(25, 23, 18, 0.07);
  color: var(--ink);
  padding: 0.08em 0.32em;
  border-radius: 2px;
  overflow-wrap: anywhere;
}

:focus-visible {
  outline: 2px solid var(--signal);
  outline-offset: 2px;
}

.skip-link {
  position: absolute;
  left: -999px;
  top: 0;
  z-index: 100;
  background: var(--ink);
  color: var(--on-ink);
  padding: 0.6rem 1rem;
  font-family: var(--mono);
  font-size: 0.75rem;
  text-decoration: none;
}
.skip-link:focus { left: 0.75rem; top: 0.6rem; }

.sr-only {
  position: absolute;
  width: 1px; height: 1px;
  padding: 0; margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.wrap {
  width: 100%;
  max-width: var(--max);
  margin: 0 auto;
  padding-inline: var(--gutter);
}

.mono-label {
  font-family: var(--mono);
  font-size: 0.66rem;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
}

.tnum { font-variant-numeric: tabular-nums; }

/* ── REVEAL ── */
.js .reveal {
  opacity: 0;
  transform: translateY(12px);
  transition: opacity 0.45s ease, transform 0.45s ease;
}
.js .reveal.is-visible { opacity: 1; transform: none; }

/* ── MASTHEAD NAV ── */
.site-nav {
  position: sticky;
  top: 0;
  z-index: 60;
  background: rgba(251, 248, 239, 0.95);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 2px solid var(--ink);
}

.site-nav-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  min-height: 3.4rem;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  text-decoration: none;
  flex: 0 0 auto;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 1.75rem;
  height: 1.75rem;
  background: var(--signal);
  color: var(--on-ink);
  font-family: var(--mono);
  font-size: 1.15rem;
  font-weight: 700;
  border-radius: var(--radius);
  line-height: 1;
  padding-bottom: 2px;
}

.brand-text {
  font-family: var(--serif);
  font-size: 1.45rem;
  line-height: 1;
  letter-spacing: -0.01em;
  color: var(--ink);
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 0.1rem;
  overflow-x: auto;
  scrollbar-width: none;
  min-width: 0;
}
.nav-links::-webkit-scrollbar { display: none; }

.nav-links a {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.45rem 0.55rem;
  font-family: var(--sans);
  font-size: 0.8rem;
  font-weight: 500;
  text-decoration: none;
  color: var(--ink-soft);
  white-space: nowrap;
  border-radius: 2px;
  transition: color 0.15s ease, background 0.15s ease;
}

.nav-links a .nav-num {
  font-family: var(--mono);
  font-size: 0.6rem;
  font-weight: 600;
  color: var(--signal);
  opacity: 0.85;
}

.nav-links a:hover { color: var(--ink); background: var(--surface-hi); }
.nav-links a[aria-current="location"] {
  color: var(--ink);
  font-weight: 700;
  box-shadow: inset 0 -2px 0 var(--signal);
}

.nav-hint {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-family: var(--mono);
  font-size: 0.62rem;
  color: var(--muted);
  white-space: nowrap;
}

.kbd {
  display: inline-grid;
  place-items: center;
  min-width: 1.35rem;
  height: 1.35rem;
  padding-inline: 0.25rem;
  border: 1.5px solid var(--ink);
  border-radius: 2px;
  background: var(--surface);
  color: var(--ink);
  font-family: var(--mono);
  font-size: 0.64rem;
  font-weight: 700;
  line-height: 1;
  box-shadow: 1px 1px 0 var(--ink);
}

.scroll-progress {
  position: absolute;
  left: 0; bottom: -2px;
  height: 3px; width: 100%;
  transform-origin: 0 50%;
  transform: scaleX(0);
  background: var(--signal);
  pointer-events: none;
}

/* ── HERO ── */
.hero {
  border-bottom: 2px solid var(--ink);
  background-color: var(--bg);
  background-image: radial-gradient(rgba(25, 23, 18, 0.075) 0.8px, transparent 0.8px);
  background-size: 20px 20px;
  position: relative;
  overflow: hidden;
}

.hero::after {
  content: "<";
  position: absolute;
  right: -0.04em;
  top: 50%;
  transform: translateY(-48%);
  font-family: var(--mono);
  font-size: clamp(16rem, 30vw, 34rem);
  font-weight: 700;
  color: rgba(25, 23, 18, 0.055);
  line-height: 1;
  pointer-events: none;
  user-select: none;
  z-index: 0;
}

.hero-top {
  position: relative; z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding-block: 0.8rem;
  border-bottom: 1px solid var(--rule-strong);
  color: var(--ink-soft);
}

.hero-grid {
  position: relative; z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
  gap: clamp(2rem, 5vw, 5rem);
  align-items: center;
  padding-block: clamp(2.75rem, 6vw, 5.5rem);
}
.hero-grid > *, .workbench > *, .findings-grid > *,
.secondary-grid > *, .thesis-grid > *, .kpi-grid > * { min-width: 0; }

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 0 1.25rem;
  color: var(--signal);
}

.hero-kicker::before {
  content: "";
  width: 0.42rem; height: 0.42rem;
  background: var(--signal);
  flex-shrink: 0;
}

.hero h1 {
  margin: 0;
  font-family: var(--serif);
  font-weight: 400;
  font-size: clamp(3.3rem, 7.4vw, 6.6rem);
  line-height: 0.92;
  letter-spacing: -0.015em;
  color: var(--ink);
}
.hero h1 em { color: var(--signal); font-style: italic; }

.hero-lead {
  margin: 1.5rem 0 0;
  max-width: 50ch;
  font-size: 1.06rem;
  line-height: 1.65;
  color: var(--ink-soft);
}
.hero-lead strong { color: var(--ink); font-weight: 600; }

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 1.9rem;
  align-items: center;
}

/* ── BUTTONS ── */
.btn {
  appearance: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  min-height: 44px;
  padding: 0.55rem 1.05rem;
  border: 1.5px solid var(--ink);
  border-radius: var(--radius);
  background: var(--surface);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 0.82rem;
  font-weight: 600;
  line-height: 1;
  text-decoration: none;
  cursor: pointer;
  box-shadow: 3px 3px 0 var(--ink);
  transition: transform 0.1s ease, box-shadow 0.1s ease, background 0.14s, color 0.14s;
}
.btn:hover { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--ink); background: var(--surface-hi); }
.btn:active { transform: translate(2px, 2px); box-shadow: 0 0 0 var(--ink); }
.btn:disabled { opacity: 0.4; cursor: not-allowed; box-shadow: none; transform: none; }
.btn.accent { background: var(--signal); color: var(--on-ink); border-color: var(--ink); }
.btn.accent:hover { background: var(--signal-deep); }
.btn.ghost { background: transparent; box-shadow: none; }
.btn.ghost:hover { background: var(--ink); color: var(--on-ink); box-shadow: none; transform: none; }
.btn.small { min-height: 36px; padding: 0.35rem 0.7rem; font-size: 0.74rem; box-shadow: 2px 2px 0 var(--ink); }
.btn.ghost.small { box-shadow: none; }

/* ── HERO SPECIMEN PLATE ── */
.specimen-plate {
  background: var(--surface);
  border: 1.5px solid var(--ink);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
}

.specimen-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.55rem 0.95rem;
  background: var(--ink);
  border-bottom: 1.5px solid var(--ink);
}
.specimen-bar .mono-label { color: var(--on-ink); }
.specimen-bar .mono-label + .mono-label { color: rgba(251, 248, 239, 0.62); }

.specimen-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0;
  border-bottom: 1.5px solid var(--ink);
  background: var(--bg-raised);
}

.specimen-tab {
  appearance: none;
  border: 0;
  border-right: 1px solid var(--rule-strong);
  background: transparent;
  color: var(--ink-soft);
  padding: 0.5rem 0.85rem;
  font-family: var(--mono);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.13s ease, color 0.13s ease;
}
.specimen-tab:last-child { border-right: 0; }
.specimen-tab:hover { color: var(--ink); background: var(--surface-hi); }
.specimen-tab.is-active {
  background: var(--surface);
  color: var(--signal);
  box-shadow: inset 0 -3px 0 var(--signal);
}

.specimen-body { padding: 1.05rem; }
.specimen-stage { display: grid; gap: 0.8rem; }

.specimen-field {
  border: 1px solid var(--rule-strong);
  border-radius: 2px;
  padding: 0.7rem 0.85rem;
  background: #fffdf7;
}

.specimen-field-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.3rem 0.5rem;
  margin-bottom: 0.4rem;
}

.specimen-text {
  font-size: 1.06rem;
  line-height: 1.6;
  overflow-wrap: anywhere;
  font-weight: 500;
  color: var(--ink);
}

.leak-token {
  display: inline;
  background: var(--signal-wash);
  color: var(--signal);
  border-bottom: 2px solid var(--signal);
  padding: 0.02em 0.16em;
  border-radius: 2px;
  font-family: var(--mono);
  font-size: 0.92em;
  font-weight: 700;
}

.leak-spoken {
  display: inline;
  background: var(--signal-wash);
  color: var(--signal);
  border-bottom: 2px solid var(--signal);
  padding: 0.03em 0.18em;
  border-radius: 2px;
  font-weight: 700;
}

.specimen-arrow-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem 0.75rem;
  padding-inline: 0.1rem;
}

.warn-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-family: var(--mono);
  font-size: 0.65rem;
  font-weight: 600;
  padding: 0.16rem 0.45rem;
  border-radius: 2px;
  border: 1px solid var(--rule-strong);
  background: var(--surface-hi);
  color: var(--ink-soft);
}
.warn-pill.neutral { border-color: var(--ochre-line); background: var(--ochre-wash); color: var(--ochre); }

.specimen-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem;
  margin-top: 0.9rem;
  padding-top: 0.8rem;
  border-top: 1px solid var(--rule-strong);
}

.specimen-meta { font-size: 0.76rem; color: var(--muted); }

.link-btn {
  appearance: none; border: 0; background: transparent; padding: 0;
  color: var(--signal);
  font-family: var(--mono); font-size: 0.72rem; font-weight: 700;
  letter-spacing: 0.02em;
  cursor: pointer; display: inline-flex; align-items: center; gap: 0.3rem;
  text-decoration: none;
}
.link-btn:hover { color: var(--signal-deep); text-decoration: underline; text-underline-offset: 3px; }

/* ── BLACK STAT BAND ── */
.kpi-strip {
  background: var(--ink);
  color: var(--on-ink);
}
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
}
.kpi-cell {
  padding: 1.35rem 1.35rem;
  border-right: 1px solid rgba(251, 248, 239, 0.18);
}
.kpi-cell:first-child { padding-left: 0; }
.kpi-cell:last-child { border-right: 0; padding-right: 0; }

.kpi-value {
  font-family: var(--serif);
  font-size: clamp(2rem, 3.2vw, 3rem);
  font-weight: 400;
  line-height: 1;
  letter-spacing: -0.01em;
  color: var(--on-ink);
}
.kpi-value.signal { color: #ff7a5f; }
.kpi-value.forest { color: #63d79c; }

.kpi-label {
  margin-top: 0.45rem;
  font-size: 0.76rem;
  color: rgba(251, 248, 239, 0.66);
  line-height: 1.45;
}
.kpi-label code { background: rgba(251, 248, 239, 0.14); color: var(--on-ink); }

/* ── SECTION SCAFFOLDING ── */
.band {
  padding-block: clamp(3.4rem, 6.5vw, 6rem);
  border-bottom: 1.5px solid var(--ink);
  background: var(--bg);
}
.band-alt  { background: var(--bg-raised); }
.band-soft { background: var(--surface); }

.band-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1.75rem;
  margin-bottom: clamp(1.75rem, 3.4vw, 2.75rem);
}

.band-eyebrow { display: flex; align-items: center; gap: 0.65rem; margin-bottom: 0.65rem; color: var(--signal); }
.band-eyebrow::before { content: ""; width: 1.9rem; height: 2px; background: var(--signal); flex-shrink: 0; }

.band-header h2 {
  margin: 0;
  font-family: var(--serif);
  font-weight: 400;
  font-size: clamp(2.6rem, 5.2vw, 4.6rem);
  line-height: 0.98;
  letter-spacing: -0.015em;
  color: var(--ink);
}

.band-sub { margin: 0; max-width: 47ch; color: var(--ink-soft); font-size: 0.92rem; line-height: 1.65; }
.band-aside { max-width: 47ch; display: flex; flex-direction: column; align-items: flex-start; gap: 0.4rem; }
.band-aside .band-sub { max-width: none; }
.band-aside .more { margin-top: 0; }

#dose { background: var(--surface); }
#dose .band-header h2 { font-size: clamp(2.9rem, 6.2vw, 5.5rem); max-width: 15ch; }
#dose .table-wrap table { min-width: 640px; }
#dose .table-wrap td { font-size: 0.94rem; }
#dose .table-wrap td:first-child code { background: var(--signal-wash); color: var(--signal-deep); font-weight: 600; padding: 0.12em 0.38em; }
#dose .table-wrap td:nth-child(2) { color: var(--signal-deep); font-weight: 500; }
#dose .table-wrap td:last-child code { background: var(--forest-wash); color: var(--forest); font-weight: 600; padding: 0.12em 0.38em; }
#dose .insight-callout { border-left-color: var(--forest); background: var(--forest-wash); }

.squiggle {
  padding-bottom: 0.08em;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 12' preserveAspectRatio='none'%3E%3Cpath d='M2 8 C 30 2, 55 11, 80 6 S 130 2, 155 8 S 185 10, 198 5' fill='none' stroke='%23c02d14' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: 0 100%;
  background-size: 100% 0.16em;
}

.dose-aside { display: flex; flex-direction: column; align-items: flex-end; gap: 0.9rem; }

.stamp {
  display: inline-block;
  padding: 0.32rem 0.7rem;
  border: 2px solid var(--signal);
  border-radius: 2px;
  outline: 1px solid var(--signal);
  outline-offset: 2px;
  color: var(--signal);
  font-family: var(--mono);
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  transform: rotate(-2.5deg);
  background: var(--surface);
}

/* ── READING GUIDE ── */
.legend-strip {
  background: var(--bg-raised);
  border-bottom: 2px solid var(--ink);
  padding-block: 1.15rem;
}
.legend-title { display: block; margin-bottom: 0.7rem; color: var(--ink-soft); }
.legend-list {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem 1.75rem;
  margin: 0;
}
.legend-list div { border-left: 2px solid var(--rule-strong); padding-left: 0.75rem; }
.legend-list dt {
  font-family: var(--mono);
  font-size: 0.63rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink);
  margin-bottom: 0.2rem;
}
.legend-list dd { margin: 0; font-size: 0.8rem; line-height: 1.5; color: var(--ink-soft); }

/* ── BADGES ── */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 0.28rem;
  padding: 0.16rem 0.45rem;
  border-radius: 2px;
  font-family: var(--mono);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  line-height: 1.35;
  white-space: nowrap;
}
.badge.leak     { background: var(--signal-wash); color: var(--signal); border: 1px solid var(--signal-line); }
.badge.clean    { background: var(--forest-wash); color: var(--forest); border: 1px solid var(--forest-line); }
.badge.untested { background: var(--surface-hi); color: var(--ink-soft); border: 1px solid var(--rule-strong); }
.badge.warn     { background: var(--ochre-wash); color: var(--ochre); border: 1px solid var(--ochre-line); }
.badge.dark     { background: var(--ink); color: var(--on-ink); border: 1px solid var(--ink); }

/* ── CHECKER WORKBENCH ── */
.workbench {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
  gap: 1.5rem;
  align-items: start;
}

.panel {
  background: var(--surface);
  border: 1.5px solid var(--ink);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow);
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.6rem 1rem;
  background: var(--ink);
  border-bottom: 1.5px solid var(--ink);
}
.panel-head .mono-label { color: var(--on-ink); }
.panel-head .mono-label + .mono-label { color: rgba(251, 248, 239, 0.62); }

.panel-body { padding: 1.05rem; }

.char-meter { font-family: var(--mono); font-size: 0.66rem; color: rgba(251, 248, 239, 0.75); }
.char-meter.is-over { color: #ff8a73; font-weight: 700; }

.examples-row { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.85rem; }

.chip {
  appearance: none;
  border: 1px solid var(--rule-strong);
  background: var(--surface);
  color: var(--ink-soft);
  border-radius: 2px;
  padding: 0.32rem 0.62rem;
  font-family: var(--sans);
  font-size: 0.76rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.13s ease, color 0.13s ease, border-color 0.13s ease;
}
.chip:hover { border-color: var(--ink); color: var(--ink); background: var(--surface-hi); }
.chip.is-selected { background: var(--ink); border-color: var(--ink); color: var(--on-ink); }
.chip.chip-clear {
  margin-left: auto;
  background: transparent;
  border-color: transparent;
  color: var(--muted);
  text-decoration: underline;
  text-underline-offset: 3px;
}
.chip.chip-clear:hover { color: var(--signal); background: transparent; border-color: transparent; }

.checker-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  font-family: var(--mono); font-size: 0.63rem; font-weight: 600;
  letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--muted); margin: 0.85rem 0 0.35rem;
}
.checker-label:first-child { margin-top: 0; }

textarea.checker-input,
textarea.checker-output {
  width: 100%;
  font-family: var(--sans); font-size: 1rem; line-height: 1.65;
  padding: 0.75rem 0.85rem;
  border: 1.5px solid var(--rule-strong); border-radius: 2px;
  background: #fffdf7; color: var(--ink);
  resize: vertical;
  transition: border-color 0.15s, box-shadow 0.15s;
}
textarea.checker-input  { min-height: 6.25rem; }
textarea.checker-output { min-height: 4.5rem; background: var(--bg-raised); }
textarea.checker-input:focus,
textarea.checker-output:focus {
  outline: none;
  border-color: var(--signal);
  box-shadow: 3px 3px 0 rgba(192, 45, 20, 0.22);
}
textarea::placeholder { color: var(--muted); }

.risk-meter {
  display: flex; height: 6px; width: 100%;
  background: var(--surface-hi); border-radius: 999px; overflow: hidden;
  margin: 0.8rem 0 0.5rem;
}
.risk-meter span { display: block; height: 100%; transition: width 0.25s ease; }
.risk-meter .seg-leak     { background: var(--signal); }
.risk-meter .seg-clean    { background: var(--forest); }
.risk-meter .seg-untested { background: var(--muted); }

.check-status { margin: 0 0 0.65rem; font-size: 0.85rem; color: var(--ink-soft); }

.preview-box {
  white-space: pre-wrap; overflow-wrap: anywhere;
  padding: 0.75rem 0.85rem;
  border: 1.5px solid var(--rule-strong); border-radius: 2px;
  background: #fffdf7;
  min-height: 3.5rem; font-size: 1rem; line-height: 1.7;
}
.preview-box:empty::before {
  content: "Highlighted tokens will appear here as you type.";
  color: var(--muted); font-size: 0.9rem;
}

mark.hl { padding: 0.04em 0.18em; border-radius: 2px; color: inherit; cursor: pointer; transition: filter 0.12s; }
mark.hl:hover { filter: brightness(0.94); }
mark.hl-leak     { background: rgba(192, 45, 20, 0.15); color: var(--signal-deep); box-shadow: inset 0 -2px 0 var(--signal); }
mark.hl-untested { background: rgba(25, 23, 18, 0.09);  color: var(--ink-soft);   box-shadow: inset 0 -2px 0 var(--muted); }
mark.hl-clean    { background: rgba(28, 107, 70, 0.13);  color: var(--forest);     box-shadow: inset 0 -2px 0 var(--forest); }

.output-tabs {
  display: inline-flex;
  border: 1.5px solid var(--ink); border-radius: 2px; overflow: hidden;
  background: var(--surface);
}
.output-tab {
  appearance: none; border: 0; background: transparent;
  padding: 0.24rem 0.55rem;
  font-family: var(--mono); font-size: 0.62rem; font-weight: 700;
  letter-spacing: 0.05em; text-transform: uppercase;
  color: var(--ink-soft); cursor: pointer;
}
.output-tab.is-active { background: var(--ink); color: var(--on-ink); }

.diff-box {
  white-space: pre-wrap; overflow-wrap: anywhere;
  padding: 0.75rem 0.85rem;
  border: 1.5px solid var(--rule-strong); border-radius: 2px;
  background: var(--bg-raised);
  min-height: 4.5rem; font-size: 0.95rem; line-height: 1.65;
}
.diff-del { background: var(--signal-wash); color: var(--signal-deep); text-decoration: line-through; padding: 0.02em 0.12em; border-radius: 2px; }
.diff-ins { background: var(--forest-wash); color: var(--forest); font-weight: 650; padding: 0.02em 0.12em; border-radius: 2px; }

.actions-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; margin-top: 0.85rem; }
.delta-pill { font-family: var(--mono); font-size: 0.7rem; color: var(--muted); }
.notes { margin: 0.75rem 0 0; padding-left: 1.15rem; font-size: 0.82rem; color: var(--ink-soft); }
.notes li { margin: 0.22rem 0; }
.check-help { margin: 0.95rem 0 0; padding-top: 0.8rem; border-top: 1px solid var(--rule-strong); font-size: 0.76rem; line-height: 1.6; color: var(--muted); }

.results-stack {
  display: grid; gap: 0.75rem; max-height: 44rem; overflow-y: auto;
  padding-right: 0.2rem;
  scrollbar-width: thin;
  scrollbar-color: var(--rule-strong) transparent;
}

.inspector-empty {
  border: 1.5px dashed var(--rule-strong); border-radius: 2px;
  padding: 2.25rem 1.25rem; text-align: center;
  color: var(--muted); font-family: var(--serif); font-size: 1.15rem; line-height: 1.45;
  background: var(--bg-raised);
}

.check-card {
  border: 1px solid var(--rule-strong);
  border-left: 4px solid var(--muted);
  border-radius: 2px; padding: 0.85rem 0.95rem;
  background: #fffdf7;
  transition: box-shadow 0.2s ease;
}
.check-card.risk-leak  { border-left-color: var(--signal); background: rgba(192, 45, 20, 0.035); }
.check-card.risk-clean { border-left-color: var(--forest); background: rgba(28, 107, 70, 0.035); }
.check-card.is-pulsed  { box-shadow: 0 0 0 2px var(--signal), 4px 4px 0 rgba(192, 45, 20, 0.2); }

.check-card h4 { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; margin: 0 0 0.35rem; font-size: 0.9rem; font-weight: 650; line-height: 1.35; color: var(--ink); }
.check-card p  { margin: 0.3rem 0; font-size: 0.83rem; color: var(--ink-soft); line-height: 1.55; }

.check-change {
  display: inline-block; margin-top: 0.3rem !important;
  padding: 0.2rem 0.45rem; border-radius: 2px;
  background: var(--forest-wash); color: var(--forest) !important;
  font-family: var(--mono); font-size: 0.72rem !important; font-weight: 600;
}

.ids { display: flex; flex-wrap: wrap; gap: 0.3rem; margin-top: 0.55rem; }
.ids-label { width: 100%; font-family: var(--mono); font-size: 0.6rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }

.id-chip {
  appearance: none;
  border: 1px solid var(--rule-strong); background: var(--surface);
  color: var(--ink-soft); border-radius: 2px;
  padding: 0.14rem 0.38rem;
  font-family: var(--mono); font-size: 0.63rem;
  cursor: pointer; transition: background 0.12s ease, color 0.12s ease, border-color 0.12s ease;
  word-break: break-all; text-align: left;
}
.id-chip:hover { border-color: var(--signal); color: var(--signal); background: var(--signal-wash); }

/* ── FLAGSHIP FINDINGS ── */
.findings-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.5rem;
}

.finding-card {
  display: flex; flex-direction: column;
  background: var(--surface);
  border: 1.5px solid var(--ink);
  border-radius: var(--radius);
  padding: 1.4rem;
  box-shadow: var(--shadow);
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.finding-card:hover { transform: translate(-2px, -2px); box-shadow: 7px 7px 0 var(--ink); }

.finding-top { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; margin-bottom: 0.9rem; }

.finding-idx {
  font-family: var(--serif);
  font-size: 2.6rem; line-height: 1;
  color: rgba(25, 23, 18, 0.16);
  letter-spacing: -0.02em;
}

.finding-card h3 {
  margin: 0 0 0.9rem;
  font-family: var(--serif); font-weight: 400;
  font-size: 1.7rem; line-height: 1.08;
  letter-spacing: -0.01em; color: var(--ink);
}

.rate-row {
  display: flex; align-items: baseline; justify-content: space-between;
  gap: 0.75rem; padding: 0.7rem 0;
  border-top: 1px solid var(--rule-strong); border-bottom: 1px solid var(--rule-strong);
}

.rate-big {
  font-family: var(--serif); font-size: 2.9rem; line-height: 1;
  letter-spacing: -0.02em; color: var(--ink);
}
.rate-big small { font-family: var(--mono); font-size: 0.95rem; color: var(--muted); margin-left: 0.15rem; letter-spacing: 0; }
.rate-tag { font-family: var(--mono); font-size: 0.62rem; color: var(--muted); text-align: right; line-height: 1.45; }

.ci-block { margin: 0.9rem 0; }
.ci-head { display: flex; justify-content: space-between; font-family: var(--mono); font-size: 0.63rem; color: var(--muted); margin-bottom: 0.4rem; }
.ci-track { position: relative; height: 8px; background: var(--surface-hi); border-radius: 999px; }
.ci-bar { position: absolute; top: 1px; height: 6px; background: var(--signal); border-radius: 999px; opacity: 0.4; }
.ci-dot { position: absolute; top: 50%; width: 10px; height: 10px; border-radius: 999px; background: var(--signal); border: 2px solid var(--surface); transform: translate(-50%, -50%); }

.split-bar-wrap { margin: 0.65rem 0 0.9rem; }
.split-bar { display: flex; height: 6px; border-radius: 999px; overflow: hidden; background: var(--surface-hi); gap: 2px; }
.split-bar .sb-ear { background: var(--forest); }
.split-bar .sb-stt { background: var(--signal); }
.split-legend { display: flex; flex-wrap: wrap; gap: 0.75rem; margin-top: 0.45rem; font-size: 0.7rem; color: var(--muted); }
.split-legend i { display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 0.3rem; vertical-align: middle; }

.finding-desc { margin: 0 0 0.8rem; font-size: 0.86rem; color: var(--ink-soft); line-height: 1.55; }

.minimal-row {
  display: flex; align-items: center; justify-content: space-between;
  gap: 0.5rem; padding: 0.45rem 0.65rem;
  background: var(--bg-inset); border: 1px solid var(--rule-strong); border-radius: 2px; margin-bottom: 0.65rem;
}
.minimal-row code { background: transparent; padding: 0; color: var(--signal); font-weight: 700; font-size: 0.95rem; }

.finding-transcript { font-size: 0.8rem; color: var(--muted); margin: 0 0 0.9rem; padding-left: 0.65rem; border-left: 2px solid var(--signal-line); line-height: 1.55; }

.finding-foot { margin-top: auto; display: flex; flex-wrap: wrap; gap: 0.5rem; padding-top: 0.85rem; border-top: 1px solid var(--rule); }

.card-more { margin-top: 0.5rem; font-size: 0.74rem; }
.card-more summary { cursor: pointer; color: var(--ink-soft); font-family: var(--mono); font-size: 0.68rem; list-style: none; display: inline-flex; align-items: center; gap: 0.35rem; }
.card-more summary::-webkit-details-marker { display: none; }
.card-more summary::before { content: "+"; font-weight: 700; color: var(--signal); }
.card-more[open] summary::before { content: "−"; }

.more { margin-top: 0.9rem; font-size: 0.8rem; color: var(--ink-soft); }
.more summary {
  cursor: pointer; list-style: none; display: inline-flex; align-items: center; gap: 0.4rem;
  font-family: var(--mono); font-size: 0.64rem; font-weight: 600; letter-spacing: 0.09em;
  text-transform: uppercase; color: var(--ink);
  background: var(--surface-hi); border: 1px solid var(--rule-strong); border-radius: 2px;
  padding: 0.3rem 0.62rem;
}
.more summary::-webkit-details-marker { display: none; }
.more summary::before { content: "+"; color: var(--signal); font-weight: 700; }
.more[open] summary::before { content: "−"; }
.more summary:hover { background: var(--surface); }
.more > *:not(summary) { margin-top: 0.75rem; }
.more p { margin: 0; line-height: 1.65; max-width: 72ch; }
.more ul { margin: 0; padding-left: 1.1rem; display: grid; gap: 0.5rem; line-height: 1.62; }
.more code { font-size: 0.85em; }

.secondary-strip { margin-top: 2rem; padding-top: 1.75rem; border-top: 1.5px solid var(--ink); }
.secondary-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0.5rem; margin-bottom: 1.1rem; }
.secondary-head h3 { margin: 0; font-family: var(--serif); font-weight: 400; font-size: 1.6rem; letter-spacing: -0.01em; color: var(--ink); }

.secondary-grid {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.25rem;
}

.mini-finding { background: var(--surface); border: 1px solid var(--rule-strong); border-radius: 2px; padding: 1.05rem 1.1rem; display: flex; flex-direction: column; gap: 0.55rem; }
.mini-finding:hover { border-color: var(--ink); }
.mini-finding h4 { margin: 0; font-size: 0.95rem; font-weight: 650; line-height: 1.3; color: var(--ink); }
.mini-finding p  { margin: 0; font-size: 0.82rem; color: var(--ink-soft); line-height: 1.5; }
.mini-finding .mini-foot { margin-top: auto; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.4rem; padding-top: 0.6rem; border-top: 1px solid var(--rule); }

/* ── FILTER BAR ── */
.filter-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; margin-bottom: 1.1rem; }

.filter-btn {
  appearance: none;
  border: 1px solid var(--ink); background: var(--surface); color: var(--ink-soft);
  border-radius: 2px; padding: 0.32rem 0.68rem;
  font-family: var(--sans); font-size: 0.76rem; font-weight: 500;
  cursor: pointer; transition: background 0.14s ease, color 0.14s ease;
}
.filter-btn:hover { background: var(--surface-hi); color: var(--ink); }
.filter-btn.is-active { background: var(--ink); border-color: var(--ink); color: var(--on-ink); }

/* ── LANGUAGE MATRIX ── */
.lang-matrix { border: 1.5px solid var(--ink); border-radius: var(--radius); background: var(--surface); overflow: hidden; box-shadow: var(--shadow); }
.lang-head-row, .lang-row {
  display: grid;
  grid-template-columns: minmax(10.5rem, 1fr) minmax(14rem, 1.7fr) minmax(9.5rem, 0.95fr) minmax(8rem, 0.85fr);
  gap: 1rem; align-items: center; padding: 0.85rem 1.05rem;
}
.lang-head-row { background: var(--ink); border-bottom: 1.5px solid var(--ink); }
.lang-head-row .mono-label { color: rgba(251, 248, 239, 0.72); }
.lang-row { border-bottom: 1px solid var(--rule); transition: background 0.12s; }
.lang-row:last-child { border-bottom: 0; }
.lang-row:hover { background: var(--bg-raised); }
.lang-row[hidden] { display: none; }

.lang-name { display: flex; flex-direction: column; gap: 0.15rem; min-width: 0; }
.lang-name strong { font-size: 0.95rem; line-height: 1.25; color: var(--ink); }
.lang-native { font-size: 0.82rem; color: var(--muted); margin-left: 0.3rem; font-weight: 400; }
.lang-meta { font-family: var(--mono); font-size: 0.63rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: 0.3rem; align-items: center; }

.lang-sample { min-width: 0; font-size: 0.9rem; line-height: 1.6; overflow-wrap: anywhere; }
.lang-input-line { font-family: var(--mono); font-size: 0.66rem; color: var(--muted); margin-top: 0.25rem; }

.dot-strip { display: flex; flex-direction: column; gap: 0.35rem; }
.dot-line  { display: flex; align-items: center; gap: 0.4rem; font-family: var(--mono); font-size: 0.66rem; color: var(--ink-soft); }
.dots { display: inline-flex; flex-wrap: wrap; gap: 2.5px; max-width: 6rem; }
.dots.dots-hi { display: inline-grid; grid-template-columns: repeat(10, 8px); gap: 2.5px; max-width: none; }
.dot { width: 8px; height: 8px; border-radius: 999px; display: inline-block; }
.dot.hit   { background: var(--signal); }
.dot.clean { background: transparent; border: 1.5px solid var(--forest); }

.lang-status { display: flex; flex-direction: column; align-items: flex-start; gap: 0.35rem; }
.lang-ids { grid-column: 1 / -1; padding-top: 0.5rem; border-top: 1px dashed var(--rule-strong); }

/* ── TAG TYPO TABLE ── */
.typo-matrix { border: 1.5px solid var(--ink); border-radius: var(--radius); background: var(--surface); overflow: hidden; box-shadow: var(--shadow); }
.typo-head, .typo-row {
  display: grid;
  grid-template-columns: minmax(9rem, 1fr) minmax(7rem, 0.7fr) minmax(8rem, 0.85fr) minmax(10rem, 1.2fr) minmax(8rem, 0.85fr);
  gap: 0.85rem; align-items: center; padding: 0.7rem 1.05rem;
}
.typo-head { background: var(--ink); border-bottom: 1.5px solid var(--ink); }
.typo-head .mono-label { color: rgba(251, 248, 239, 0.72); }
.typo-row { border-bottom: 1px solid var(--rule); transition: background 0.12s; }
.typo-row:last-child { border-bottom: 0; }
.typo-row:hover { background: var(--bg-raised); }
.typo-row[hidden] { display: none; }
.typo-row.is-leak { background: rgba(192, 45, 20, 0.045); }
.typo-row.is-leak:hover { background: rgba(192, 45, 20, 0.075); }
.typo-token { font-family: var(--mono); font-size: 0.87rem; font-weight: 700; color: var(--ink); overflow-wrap: anywhere; }
.typo-row.is-leak .typo-token { color: var(--signal); }

/* ── THESIS (BLACK SPREAD) ── */
.thesis-band { background: var(--ink) !important; border-bottom: 0; color: var(--on-ink); }
.thesis-band .band-eyebrow { color: #ff8a73; }
.thesis-band .band-eyebrow::before { background: #ff8a73; }

.thesis-quote {
  font-family: var(--serif);
  font-size: clamp(1.7rem, 3.4vw, 2.75rem);
  font-weight: 400; line-height: 1.22; letter-spacing: -0.01em;
  color: var(--on-ink); margin: 0 0 2.25rem; padding: 0 0 1.9rem;
  border-bottom: 1px solid rgba(251, 248, 239, 0.25); max-width: 32ch;
}

.thesis-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.75rem; }
.thesis-col h3 { margin: 0 0 1rem; font-family: var(--serif); font-size: 1.55rem; font-weight: 400; letter-spacing: -0.01em; color: var(--on-ink); }
.thesis-col .mono-label { color: rgba(251, 248, 239, 0.6); display: block; margin-bottom: 0.5rem; }
.thesis-col ul { margin: 0; padding-left: 1.15rem; display: grid; gap: 0.85rem; }
.thesis-col ul li { font-size: 0.92rem; color: rgba(251, 248, 239, 0.82); line-height: 1.65; }
.thesis-col ul li strong { color: var(--on-ink); }
.thesis-col.for    li::marker { color: #63d79c; }
.thesis-col.against li::marker { color: #ff8a73; }
.thesis-band code { background: rgba(251, 248, 239, 0.13); color: #ffd9cc; }
.thesis-band .more { color: rgba(251, 248, 239, 0.8); }
.thesis-band .more summary { color: var(--on-ink); background: rgba(251, 248, 239, 0.08); border-color: rgba(251, 248, 239, 0.32); }
.thesis-band .more summary::before { color: #ff8a73; }
.thesis-band .more summary:hover { background: rgba(251, 248, 239, 0.16); }

/* ── CALLOUT ── */
.insight-callout {
  margin-top: 1.4rem; padding: 1rem 1.15rem;
  border: 1px solid var(--rule-strong); border-left: 4px solid var(--ochre);
  background: var(--surface); color: var(--ink-soft);
  font-size: 0.88rem; line-height: 1.65; border-radius: 0 2px 2px 0;
}
.insight-callout strong { color: var(--ink); }

/* ── TABLES ── */
.table-wrap {
  overflow-x: auto;
  border: 1.5px solid var(--ink);
  border-radius: var(--radius);
  background: var(--surface);
}
.table-wrap table { width: 100%; min-width: 560px; border-collapse: collapse; font-size: 0.88rem; }
.table-wrap th {
  text-align: left; padding: 0.6rem 0.85rem;
  background: var(--bg-inset); border-bottom: 1.5px solid var(--ink);
  font-family: var(--mono); font-size: 0.64rem; font-weight: 700;
  letter-spacing: 0.09em; text-transform: uppercase; color: var(--ink);
  white-space: nowrap;
}
.table-wrap td { padding: 0.8rem 0.85rem; border-bottom: 1px solid var(--rule); vertical-align: top; color: var(--ink-soft); line-height: 1.55; }
.table-wrap tbody tr:last-child td { border-bottom: 0; }
.table-wrap tbody tr:hover td { background: var(--bg-raised); }

.probe-tbl { width: 100%; border-collapse: collapse; font-size: 0.83rem; margin-bottom: 1.75rem; }
.probe-tbl th { text-align: left; padding: 0.5rem 0.8rem; background: var(--bg-inset); border-bottom: 1.5px solid var(--ink); font-family: var(--mono); font-size: 0.63rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink); }
.probe-tbl td { padding: 0.55rem 0.8rem; border-bottom: 1px solid var(--rule); vertical-align: top; color: var(--ink-soft); }
.probe-tbl tr:last-child td { border-bottom: 0; }
.probe-tbl tr:hover td { background: var(--bg-raised); }

.table-scroll { overflow-x: auto; border: 1.5px solid var(--ink); border-radius: var(--radius); background: var(--surface); margin-bottom: 1.5rem; }
.table-scroll .probe-tbl { margin-bottom: 0; }
.table-scroll .probe-tbl th:first-child, .table-scroll .probe-tbl td:first-child { padding-left: 0.95rem; }

/* ── ARCHIVE ── */
.archive-tools { display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }
.archive-search {
  flex: 1; width: 100%;
  background: var(--surface); border: 1.5px solid var(--ink); border-radius: 2px;
  padding: 0.7rem 0.9rem; color: var(--ink);
  font-family: var(--sans); font-size: 0.92rem;
}
.archive-search:focus { outline: none; border-color: var(--signal); box-shadow: 3px 3px 0 rgba(192, 45, 20, 0.2); }
.archive-search::placeholder { color: var(--muted); }

.archive-drawer {
  border: 1.5px solid var(--ink); border-radius: var(--radius);
  background: var(--surface); box-shadow: var(--shadow); overflow: hidden;
}
.archive-drawer > summary {
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  padding: 1rem 1.15rem; cursor: pointer; list-style: none;
}
.archive-drawer > summary::-webkit-details-marker { display: none; }
.archive-drawer > summary:hover { background: var(--bg-raised); }
.archive-drawer[open] > summary { border-bottom: 1.5px solid var(--ink); background: var(--surface-hi); }
.drawer-title { font-family: var(--serif); font-size: 1.35rem; line-height: 1.15; color: var(--ink); }
.drawer-meta { display: inline-flex; align-items: center; gap: 0.75rem; flex: 0 0 auto; }
.drawer-plus {
  display: inline-grid; place-items: center; width: 1.6rem; height: 1.6rem;
  border: 1.5px solid var(--ink); border-radius: 2px;
  font-family: var(--mono); font-size: 1rem; font-weight: 700; color: var(--ink); line-height: 1;
  transition: transform 0.18s ease;
}
.archive-drawer[open] .drawer-plus { transform: rotate(45deg); }

.archive-inner { padding: clamp(1rem, 2.5vw, 1.5rem); }
.archive-jump { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 1.5rem; }
.archive-jump a {
  font-family: var(--mono); font-size: 0.66rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.05em;
  padding: 0.34rem 0.58rem; border: 1px solid var(--rule-strong); border-radius: 2px;
  color: var(--ink-soft); text-decoration: none; background: var(--bg);
}
.archive-jump a:hover { background: var(--ink); color: var(--on-ink); border-color: var(--ink); }

.archive-doc { padding-top: 1.6rem; margin-top: 1.6rem; border-top: 1px solid var(--rule-strong); }
.archive-jump + .archive-doc { border-top: 0; margin-top: 0; padding-top: 0; }
.archive-doc h2 { margin: 0 0 0.85rem; font-family: var(--serif); font-size: 1.9rem; font-weight: 400; line-height: 1.1; letter-spacing: -0.01em; color: var(--ink); }
.archive-doc h3 { margin: 1.5rem 0 0.6rem; font-family: var(--serif); font-size: 1.35rem; font-weight: 400; color: var(--ink); }
.archive-doc h4 { margin: 1.2rem 0 0.4rem; font-size: 0.95rem; font-weight: 650; color: var(--ink); }
.archive-doc p { margin: 0.5rem 0; font-size: 0.88rem; line-height: 1.65; color: var(--ink-soft); max-width: 88ch; }
.archive-doc ul { margin: 0.5rem 0; padding-left: 1.2rem; font-size: 0.88rem; color: var(--ink-soft); }
.archive-doc li { margin: 0.3rem 0; }
.archive-doc .note {
  border: 1px solid var(--ochre-line); border-left: 4px solid var(--ochre);
  background: var(--ochre-wash); padding: 0.75rem 0.95rem;
  font-size: 0.84rem; color: var(--ink-soft); border-radius: 0 2px 2px 0; margin-top: 1rem;
}
.archive-doc .note strong { color: var(--ink); }

.fold { border: 1px solid var(--rule-strong); border-radius: 2px; margin: 0.8rem 0; background: var(--surface); overflow: hidden; }
.fold > summary {
  display: flex; align-items: center; gap: 0.5rem; padding: 0.55rem 0.85rem;
  cursor: pointer; list-style: none;
  font-family: var(--mono); font-size: 0.72rem; font-weight: 600; color: var(--ink-soft);
  background: var(--bg-raised);
}
.fold > summary::-webkit-details-marker { display: none; }
.fold > summary::before { content: "+"; font-weight: 700; color: var(--signal); }
.fold[open] > summary::before { content: "−"; }
.fold[open] > summary { border-bottom: 1px solid var(--rule-strong); }
.fold > .table-wrap { border: 0; border-radius: 0; }

.archive table { width: 100%; border-collapse: collapse; font-size: 0.76rem; font-family: var(--mono); }
.archive th { text-align: left; padding: 0.45rem 0.7rem; background: var(--bg-inset); border-bottom: 1.5px solid var(--ink); font-size: 0.6rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink); white-space: nowrap; }
.archive td { padding: 0.45rem 0.7rem; border-bottom: 1px solid var(--rule); vertical-align: top; color: var(--ink-soft); white-space: nowrap; }
.archive tr:last-child td { border-bottom: 0; }
.archive tr:hover td { background: var(--bg-raised); }
.archive td[data-status="200"] { color: var(--forest); }
.archive td[data-status="400"], .archive td[data-status="500"] { color: var(--signal); }
.copyable-id { cursor: pointer; }
.copyable-id:hover { color: var(--signal); text-decoration: underline; }

/* ── TOAST ── */
.toast {
  position: fixed; bottom: 1.5rem; left: 50%;
  transform: translateX(-50%) translateY(0.5rem);
  background: var(--ink); color: var(--on-ink);
  border: 1.5px solid var(--on-ink);
  font-family: var(--mono); font-size: 0.76rem; font-weight: 600;
  padding: 0.55rem 1rem; border-radius: 2px;
  opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s;
  z-index: 999; white-space: nowrap;
}
.toast.is-visible { opacity: 1; transform: translateX(-50%) translateY(0); }

/* ── BACK TO TOP ── */
.back-top {
  position: fixed; bottom: 1.5rem; right: 1.5rem;
  display: grid; place-items: center; width: 2.5rem; height: 2.5rem;
  background: var(--surface); border: 1.5px solid var(--ink); border-radius: 2px;
  color: var(--ink); font-size: 1rem; text-decoration: none;
  opacity: 0; pointer-events: none;
  transition: opacity 0.25s, background 0.15s, color 0.15s;
  z-index: 50; box-shadow: 2px 2px 0 var(--ink);
}
.back-top.is-visible { opacity: 1; pointer-events: auto; }
.back-top:hover { background: var(--ink); color: var(--on-ink); }

/* ── COLOPHON ── */
.colophon { background: var(--ink); color: rgba(251, 248, 239, 0.7); padding: 1.75rem 0; }
.colophon-grid { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem; }
.colophon p { margin: 0; max-width: 70ch; font-size: 0.78rem; line-height: 1.6; }
.colophon code { background: rgba(251, 248, 239, 0.13); color: var(--on-ink); }
.colophon .mono-label { color: rgba(251, 248, 239, 0.6); }

/* ── RESPONSIVE ── */
@media (max-width: 1024px) {
  .findings-grid, .secondary-grid { grid-template-columns: 1fr 1fr; }
  .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .kpi-cell { padding: 1.1rem 1.1rem; }
  .kpi-cell:nth-child(2n) { border-right: 0; padding-right: 0; }
  .kpi-cell:nth-child(2n+1) { padding-left: 0; }
  .kpi-cell:nth-child(n+3) { border-top: 1px solid rgba(251, 248, 239, 0.18); }
  .thesis-grid { grid-template-columns: 1fr; gap: 2.25rem; }
  .legend-list { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 768px) {
  .hero-grid, .workbench { grid-template-columns: 1fr; }
  .hero::after { display: none; }
  .band-header { flex-direction: column; align-items: flex-start; gap: 1rem; }
  .dose-aside { align-items: flex-start; }
  .findings-grid, .secondary-grid { grid-template-columns: 1fr; }
  .lang-head-row, .lang-row { grid-template-columns: 1fr 1fr; gap: 0.75rem; }
  .lang-head-row span:nth-child(n+3), .lang-row > *:nth-child(n+3) { display: none; }
  .typo-head, .typo-row { grid-template-columns: minmax(7rem, 1fr) minmax(5.5rem, 0.7fr) minmax(6rem, 0.8fr); }
  .typo-head span:nth-child(n+4), .typo-row > *:nth-child(n+4) { display: none; }
  .kpi-grid { grid-template-columns: 1fr 1fr; }
  .kpi-cell { padding: 1rem 1rem; border-right: 1px solid rgba(251, 248, 239, 0.18); }
  .kpi-cell:nth-child(2n) { border-right: 0; padding-right: 0; }
  .kpi-cell:nth-child(2n+1) { padding-left: 0; }
  .kpi-cell:nth-child(n+3) { border-top: 1px solid rgba(251, 248, 239, 0.18); }
  .nav-hint { display: none; }
  .panel, .specimen-plate, .finding-card, .lang-matrix, .typo-matrix, .archive-drawer { box-shadow: 3px 3px 0 var(--ink); }
  .legend-list { grid-template-columns: 1fr; }
}

@media (max-width: 480px) {
  .hero h1 { font-size: clamp(2.6rem, 12vw, 3.4rem); }
  .hero-lead { font-size: 1rem; }
  .band-header h2 { font-size: clamp(2.2rem, 10vw, 3rem); }
  .drawer-title { font-size: 1.1rem; }
  .drawer-meta .meta-text { display: none; }
  .specimen-tab { padding: 0.45rem 0.65rem; }
  .toast { max-width: 90vw; white-space: normal; text-align: center; }
}

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .js .reveal { opacity: 1 !important; transform: none !important; }
  *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
}

""".strip()

CHECKER_EXAMPLES = [
    ("Broken tag", "<<happy>मुझे यह बिल्कुल पसंद नहीं है। [LAUGH]"),
    ("Number range", "दवा 10-15 mg है।"),
    ("Stray <", "<मुझे यह बिल्कुल पसंद नहीं है।"),
    ("Stray >", ">मुझे यह बिल्कुल पसंद नहीं है।"),
    ("Mixed markup", '<sad> मुझे यह बिल्कुल पसंद नहीं है। _italic_ <break time="200ms"/> API< [SIGH]'),
    ("Clean control", "<happy> मुझे यह बिल्कुल पसंद नहीं है। [LAUGH]"),
]

CHECKER_UI_JS = r"""
(function () {
  "use strict";
  var input = document.getElementById("checker-input");
  var preview = document.getElementById("checker-preview");
  var results = document.getElementById("checker-results");
  var statusEl = document.getElementById("checker-status");
  var cleanedEl = document.getElementById("checker-cleaned");
  var diffBox = document.getElementById("checker-diff");
  var copyBtn = document.getElementById("checker-copy");
  var copyStatus = document.getElementById("checker-copy-status");
  var notesEl = document.getElementById("checker-notes");
  var charMeter = document.getElementById("checker-chars");
  var deltaEl = document.getElementById("checker-delta");
  var segLeak = document.getElementById("seg-leak");
  var segClean = document.getElementById("seg-clean");
  var segUntested = document.getElementById("seg-untested");
  var clearBtn = document.getElementById("checker-clear");
  var outTabs = document.querySelectorAll("[data-out-mode]");
  if (!input || !window.AnomalyChecker) { return; }

  var API = window.AnomalyChecker;
  var STATUS_LABEL = {
    confirmed_by_ear: "Confirmed by ear",
    tested_no_leak: "Tested, no leak",
    not_tested: "Not tested"
  };
  var outMode = "clean";

  function node(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) { n.className = cls; }
    if (text != null) { n.textContent = text; }
    return n;
  }

  function flashCard(idx) {
    var card = document.getElementById("checker-card-" + idx);
    if (!card) { return; }
    card.scrollIntoView({ behavior: "smooth", block: "nearest" });
    card.classList.remove("is-pulsed");
    void card.offsetWidth;
    card.classList.add("is-pulsed");
    setTimeout(function () { card.classList.remove("is-pulsed"); }, 1100);
  }

  function highlight(text, matches) {
    var frag = document.createDocumentFragment();
    var pos = 0;
    matches.forEach(function (m, idx) {
      if (m.start > pos) { frag.appendChild(document.createTextNode(text.slice(pos, m.start))); }
      var mark = node("mark", "hl hl-" + m.risk, m.token);
      mark.title = m.title + " (click to inspect)";
      mark.setAttribute("tabindex", "0");
      mark.setAttribute("role", "button");
      mark.addEventListener("click", function () { flashCard(idx); });
      mark.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flashCard(idx); }
      });
      frag.appendChild(mark);
      pos = m.end;
    });
    if (pos < text.length) { frag.appendChild(document.createTextNode(text.slice(pos))); }
    return frag;
  }

  function renderDiff(text, matches) {
    diffBox.textContent = "";
    var frag = document.createDocumentFragment();
    var pos = 0;
    matches.forEach(function (m) {
      if (m.start > pos) { frag.appendChild(document.createTextNode(text.slice(pos, m.start))); }
      if (typeof m.replacement === "string" && m.replacement !== m.token) {
        frag.appendChild(node("span", "diff-del", m.token));
        if (m.replacement.length > 0) {
          frag.appendChild(node("span", "diff-ins", m.replacement));
        }
      } else {
        frag.appendChild(document.createTextNode(m.token));
      }
      pos = m.end;
    });
    if (pos < text.length) { frag.appendChild(document.createTextNode(text.slice(pos))); }
    diffBox.appendChild(frag);
  }

  function render() {
    var text = input.value;
    var res = API.analyze(text);
    preview.textContent = "";
    results.textContent = "";
    notesEl.textContent = "";
    copyStatus.textContent = "";
    cleanedEl.value = res.cleaned;
    copyBtn.disabled = text.length === 0;

    if (charMeter) {
      charMeter.textContent = text.length + " / 500 chars";
      charMeter.classList.toggle("is-over", text.length > 500);
    }

    var delta = res.cleaned.length - text.length;
    if (deltaEl) {
      if (!text.length) { deltaEl.textContent = ""; }
      else if (delta === 0) { deltaEl.textContent = "0 char change"; }
      else { deltaEl.textContent = (delta > 0 ? "+" : "") + delta + " chars"; }
    }

    if (diffBox) { renderDiff(text, res.matches); }

    if (!text.trim()) {
      statusEl.textContent = "Paste some text or load an example above.";
      if (segLeak) { segLeak.style.width = "0%"; }
      if (segClean) { segClean.style.width = "0%"; }
      if (segUntested) { segUntested.style.width = "0%"; }
      results.appendChild(node("div", "inspector-empty",
        "No text entered yet. Pick any example on the left or paste a prompt to inspect brackets, tags, and markup."));
      return;
    }

    preview.appendChild(highlight(text, res.matches));
    var n = res.matches.length;
    if (n === 0) {
      statusEl.textContent = "No risky brackets or markup found.";
      if (segLeak) { segLeak.style.width = "0%"; }
      if (segClean) { segClean.style.width = "100%"; }
      if (segUntested) { segUntested.style.width = "0%"; }
      results.appendChild(node("div", "inspector-empty",
        "Clean input: no angle brackets, markdown markers, or unverified tags detected."));
    } else {
      statusEl.textContent = n + " item" + (n === 1 ? "" : "s") + " found: " +
        res.counts.leak + " risky, " + res.counts.clean + " tested clean, " +
        res.counts.untested + " not tested.";
      if (segLeak) { segLeak.style.width = (res.counts.leak / n * 100) + "%"; }
      if (segClean) { segClean.style.width = (res.counts.clean / n * 100) + "%"; }
      if (segUntested) { segUntested.style.width = (res.counts.untested / n * 100) + "%"; }
    }

    res.matches.forEach(function (m, idx) {
      var card = node("div", "check-card risk-" + m.risk);
      card.id = "checker-card-" + idx;
      var head = node("h4");
      head.appendChild(node("span", "badge " + m.risk, STATUS_LABEL[m.status] || m.status));
      head.appendChild(document.createTextNode(m.title));
      card.appendChild(head);
      card.appendChild(node("p", null, m.detail));
      m.evidenceSummaries.forEach(function (s) {
        card.appendChild(node("p", null, "Evidence: " + s));
      });
      if (typeof m.replacement === "string") {
        card.appendChild(node("p", "check-change",
          "Clean: " + JSON.stringify(m.token) + " -> " + JSON.stringify(m.replacement)));
      }
      if (m.requestIds.length) {
        var ids = node("div", "ids");
        ids.appendChild(node("span", "ids-label", "Request IDs (click to copy)"));
        var visible = m.requestIds.slice(0, 6);
        var rest = m.requestIds.slice(6);
        visible.forEach(function (id) {
          var b = node("button", "id-chip", id);
          b.type = "button";
          b.setAttribute("data-copy", id);
          b.title = "Copy request ID";
          ids.appendChild(b);
        });
        card.appendChild(ids);
        if (rest.length) {
          var more = node("details", "card-more");
          more.appendChild(node("summary", null, "+" + rest.length + " more request IDs"));
          var moreIds = node("div", "ids");
          rest.forEach(function (id) {
            var b = node("button", "id-chip", id);
            b.type = "button";
            b.setAttribute("data-copy", id);
            b.title = "Copy request ID";
            moreIds.appendChild(b);
          });
          more.appendChild(moreIds);
          card.appendChild(more);
        }
      }
      results.appendChild(card);
    });

    res.changes.forEach(function (ch) { notesEl.appendChild(node("li", null, ch.note)); });
    res.kept.forEach(function (note) { notesEl.appendChild(node("li", null, note)); });
    if (!res.changes.length) {
      notesEl.appendChild(node("li", null, "No changes were made to the cleaned text."));
    }
  }

  function setOutMode(mode) {
    outMode = mode;
    outTabs.forEach(function (t) {
      t.classList.toggle("is-active", t.getAttribute("data-out-mode") === mode);
      t.setAttribute("aria-pressed", String(t.getAttribute("data-out-mode") === mode));
    });
    if (cleanedEl) { cleanedEl.hidden = (mode !== "clean"); }
    if (diffBox) { diffBox.hidden = (mode !== "diff"); }
  }

  function copyCleaned() {
    if (window.AnomalyCopy) {
      window.AnomalyCopy(cleanedEl.value, function (ok) {
        copyStatus.textContent = ok ? "Copied." : "Copy failed. Select the text manually.";
      });
    }
  }

  var buttons = document.querySelectorAll("[data-example]");
  function loadExample(val, btn) {
    input.value = val;
    document.querySelectorAll(".examples-row .chip").forEach(function (b) {
      b.classList.toggle("is-selected", b === btn);
    });
    render();
    var checker = document.getElementById("checker");
    if (btn && !btn.closest(".examples-row") && checker) {
      checker.scrollIntoView({ behavior: "smooth", block: "start" });
      input.focus({ preventScroll: true });
    }
  }

  buttons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      loadExample(this.getAttribute("data-example"), this);
    });
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      input.value = "";
      document.querySelectorAll(".examples-row .chip").forEach(function (b) {
        b.classList.remove("is-selected");
      });
      render();
      input.focus();
    });
  }

  outTabs.forEach(function (t) {
    t.addEventListener("click", function () {
      setOutMode(this.getAttribute("data-out-mode"));
    });
  });

  input.addEventListener("input", function () {
    document.querySelectorAll(".examples-row .chip").forEach(function (b) {
      b.classList.remove("is-selected");
    });
    render();
  });

  copyBtn.addEventListener("click", copyCleaned);
  setOutMode(outMode);
  // Preload the first specimen so the workbench immediately shows live intelligence.
  input.value = "<<happy>मुझे यह बिल्कुल पसंद नहीं है। [LAUGH]";
  var firstChip = document.querySelector(".examples-row .chip");
  if (firstChip) { firstChip.classList.add("is-selected"); }
  render();
})();
""".strip()

SITE_UI_JS = r"""
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  var toastEl = document.getElementById("toast");
  var toastTimer = null;
  function showToast(msg) {
    if (!toastEl) { return; }
    toastEl.textContent = msg;
    toastEl.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("is-visible"); }, 1800);
  }

  window.AnomalyCopy = function (value, cb) {
    function done(ok) {
      if (ok) { showToast("Copied to clipboard"); }
      if (cb) { cb(ok); }
    }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = value;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      done(ok);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(function () { done(true); }, fallback);
    } else {
      fallback();
    }
  };

  // Delegated copy for request IDs and curl snippets.
  document.addEventListener("click", function (event) {
    var copyEl = event.target.closest("[data-copy]");
    if (copyEl) {
      event.preventDefault();
      window.AnomalyCopy(copyEl.getAttribute("data-copy"));
      return;
    }
    var idCode = event.target.closest(".copyable-id");
    if (idCode) {
      window.AnomalyCopy(idCode.textContent.trim());
    }
  });

  // Hero interactive specimen switcher.
  var specTabs = document.querySelectorAll("[data-specimen]");
  var specPanels = document.querySelectorAll("[data-specimen-panel]");
  specTabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      var target = this.getAttribute("data-specimen");
      specTabs.forEach(function (t) {
        var active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      specPanels.forEach(function (p) {
        p.hidden = p.getAttribute("data-specimen-panel") !== target;
      });
    });
  });

  // Generic filter bars (languages & typos matrices).
  document.querySelectorAll("[data-filter-group]").forEach(function (bar) {
    var group = bar.getAttribute("data-filter-group");
    var rows = document.querySelectorAll("[data-filter-item='" + group + "']");
    var btns = bar.querySelectorAll("[data-filter]");
    btns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var val = this.getAttribute("data-filter");
        btns.forEach(function (b) {
          var active = b === btn;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-pressed", String(active));
        });
        rows.forEach(function (row) {
          var tags = (row.getAttribute("data-tags") || "").split(/\s+/);
          row.hidden = (val !== "all" && tags.indexOf(val) === -1);
        });
      });
    });
  });

  // Archive live search.
  var search = document.getElementById("archive-search");
  var archive = document.getElementById("archive");
  if (search && archive) {
    var searchCount = document.getElementById("archive-search-count");
    var tableRows = archive.querySelectorAll("tbody tr");
    var folds = archive.querySelectorAll("details.fold");
    search.addEventListener("input", function () {
      var q = search.value.trim().toLowerCase();
      if (q && !archive.open) { archive.open = true; }
      var matches = 0;
      tableRows.forEach(function (tr) {
        if (!q) { tr.hidden = false; return; }
        var hit = tr.textContent.toLowerCase().indexOf(q) !== -1;
        tr.hidden = !hit;
        if (hit) { matches += 1; }
      });
      if (q) {
        folds.forEach(function (f) {
          var visible = f.querySelectorAll("tbody tr:not([hidden])").length;
          f.open = visible > 0;
        });
      }
      if (searchCount) {
        searchCount.textContent = q ? (matches + " matching rows") : "";
      }
    });
  }

  // Mark request IDs inside archive tables as click-to-copy.
  var reqIdRe = /^2026\d{4}_[0-9a-f-]{12,}$/;
  document.querySelectorAll(".archive td, .archive td code").forEach(function (el) {
    if (el.children.length === 0 && reqIdRe.test(el.textContent.trim())) {
      el.classList.add("copyable-id");
      el.title = "Click to copy request ID";
    }
  });

  // Sticky nav active state, scroll progress, back-to-top, and hash opening.
  var nav = document.querySelector(".site-nav");
  var progress = document.getElementById("scroll-progress");
  var backTop = document.querySelector(".back-top");
  function openTarget(hash) {
    if (!hash || hash.length < 2) { return; }
    var target = document.getElementById(hash.slice(1));
    if (!target) { return; }
    if (target.tagName === "DETAILS") { target.open = true; }
    var parent = target.parentElement;
    while (parent) {
      if (parent.tagName === "DETAILS") { parent.open = true; }
      parent = parent.parentElement;
    }
  }
  if (nav) {
    nav.addEventListener("click", function (event) {
      var link = event.target.closest("a[href^='#']");
      if (link) { openTarget(link.getAttribute("href")); }
    });
  }
  document.querySelectorAll(".archive-jump a[href^='#']").forEach(function (link) {
    link.addEventListener("click", function () { openTarget(link.getAttribute("href")); });
  });
  window.addEventListener("hashchange", function () { openTarget(window.location.hash); });
  if (window.location.hash) { openTarget(window.location.hash); }

  function onScroll() {
    var y = window.scrollY || 0;
    if (backTop) { backTop.classList.toggle("is-visible", y > 640); }
    if (progress) {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var ratio = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
      progress.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (backTop) {
    backTop.addEventListener("click", function (event) {
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  // "/" focuses checker input quickly from anywhere outside form fields.
  document.addEventListener("keydown", function (event) {
    if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey) { return; }
    var tag = (document.activeElement && document.activeElement.tagName || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") { return; }
    var checkerInput = document.getElementById("checker-input");
    if (checkerInput) {
      event.preventDefault();
      checkerInput.scrollIntoView({ behavior: "smooth", block: "center" });
      checkerInput.focus({ preventScroll: true });
    }
  });

  // Scrollspy for sticky nav.
  if ("IntersectionObserver" in window && nav) {
    var links = nav.querySelectorAll("a[href^='#']");
    var sections = ["checker", "strongest", "languages-viz", "typos-matrix", "thesis", "archive-section"]
      .map(function (id) { return document.getElementById(id); })
      .filter(Boolean);
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        links.forEach(function (link) {
          if (link.hash === "#" + entry.target.id) {
            link.setAttribute("aria-current", "location");
          } else {
            link.removeAttribute("aria-current");
          }
        });
      });
    }, { rootMargin: "-18% 0px -68% 0px" });
    sections.forEach(function (s) { spy.observe(s); });
  }

  // Scroll-reveal for .reveal elements.
  if ("IntersectionObserver" in window) {
    var reveals = document.querySelectorAll(".reveal");
    var revealObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          revealObs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    reveals.forEach(function (el) { revealObs.observe(el); });
  } else {
    document.querySelectorAll(".reveal").forEach(function (el) {
      el.classList.add("is-visible");
    });
  }

  // Count-up animation for KPI numbers with data-count attribute.
  function countUp(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var isInt = el.getAttribute("data-count-int") === "1";
    var suffix = el.getAttribute("data-count-suffix") || "";
    var duration = 1000;
    var start = performance.now();
    function step(now) {
      var elapsed = now - start;
      var progress = Math.min(elapsed / duration, 1);
      var eased = 1 - Math.pow(1 - progress, 3);
      var value = target * eased;
      el.textContent = (isInt ? Math.round(value) : value.toFixed(1)) + suffix;
      if (progress < 1) { requestAnimationFrame(step); }
      else { el.textContent = (isInt ? target.toFixed(0) : target.toFixed(1)) + suffix; }
    }
    requestAnimationFrame(step);
  }

  if ("IntersectionObserver" in window) {
    var kpiObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var counters = entry.target.querySelectorAll("[data-count]");
          counters.forEach(countUp);
          kpiObs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.4 });
    var kpiStrip = document.querySelector(".kpi-strip");
    if (kpiStrip) { kpiObs.observe(kpiStrip); }
  }
})();
""".strip()


def c(text):
    return f"<code>{html.escape(str(text), quote=False)}</code>"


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


def fold_html(summary, content):
    return (
        f'<details class="fold"><summary>{html.escape(summary, quote=False)}</summary>'
        f"{content}</details>"
    )


def html_table(headers, rows, drop=("audio",), fold=False):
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
    out = "".join(parts)
    if fold and len(rows) > 6:
        return fold_html(f"Show table ({len(rows)} rows)", out)
    return out


def render_md(text, fold_tables=False):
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
            out.append(html_table(headers, rows, fold=fold_tables))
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
    parts = ['<div class="table-scroll"><table class="probe-tbl"><thead><tr>']
    parts += [f"<th>{h}</th>" for h in headers]
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>")
    parts.append("</tbody></table></div>")
    out = "".join(parts)
    if len(rows) > 6:
        return fold_html(f"Show table ({len(rows)} rows)", out)
    return out


def id_chips(ids):
    return "".join(
        f'<button type="button" class="id-chip" data-copy="{html.escape(i, quote=True)}" '
        f'title="Copy request ID">{html.escape(i, quote=False)}</button>'
        for i in ids
    )


def curl_snippet(text, language_code="hi-IN", speaker="simran_hi_narration"):
    payload = json.dumps(
        {
            "model": "sarvam-latest-tts",
            "text": text,
            "language_code": language_code,
            "speaker": speaker,
        },
        ensure_ascii=False,
    )
    return (
        "curl -X POST https://api.sarvam.ai/text-to-speech \\\n"
        '  -H "api-subscription-key: $SARVAM_API_KEY" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        f"  -d '{payload}'"
    )


def hero_specimen_html(data):
    sentence = "मुझे यह बिल्कुल पसंद नहीं है।"
    heard_label = "What I heard (repeat 1)"
    confirmed = '<span class="badge clean">Confirmed by ear · r1</span>'

    specimens = [
        {
            "id": "dose_10_15",
            "tab": "10-15",
            "input_html": 'दवा <span class="leak-token">10-15</span> mg है।',
            "raw_input": "दवा 10-15 mg है।",
            "warning": "warnings: quality-check warning",
            "warn_cls": "neutral",
            "result_label": heard_label,
            "result_html": '<span class="leak-spoken">एक शून्य एक पाँच mg</span> &mdash; one zero one five mg',
            "status_badge": confirmed,
            "meta": "Hindi · Sarvam's latest TTS model · quality-check warning on this clip",
            "extra_html": (
                '<div class="specimen-field">'
                '<div class="specimen-field-head">'
                '<span class="mono-label">bulbul:v3 · What I heard (repeat 1)</span>'
                f'{confirmed}</div>'
                '<div class="specimen-text">दस से पंद्रह मिलीग्राम</div>'
                '</div>'
            ),
        },
        {
            "id": "dot_5_mg",
            "tab": ".5 mg",
            "input_html": 'दवा <span class="leak-token">.5</span> mg है।',
            "raw_input": "दवा .5 mg है।",
            "warning": "warnings: null",
            "warn_cls": "",
            "result_label": heard_label,
            "result_html": '<span class="leak-spoken">पाँच मिलीग्राम</span> &mdash; 5 mg',
            "status_badge": confirmed,
            "meta": "All 3 models said 5 mg · Hindi · repeat 1",
        },
        {
            "id": "rupee_500_1000",
            "tab": "₹500-1000",
            "input_html": 'कीमत <span class="leak-token">₹500-1000</span> है।',
            "raw_input": "कीमत ₹500-1000 है।",
            "warning": "warnings: null",
            "warn_cls": "",
            "result_label": heard_label,
            "result_html": '<span class="leak-spoken">पाँच सौ</span>, then &ldquo;rupees&rdquo; spelled letter by letter, then &ldquo;one zero zero zero&rdquo;',
            "status_badge": confirmed,
            "meta": "Sarvam's latest TTS model · Hindi · repeat 1",
        },
        {
            "id": "lt",
            "tab": "<",
            "input_html": f'<span class="leak-token">&lt;</span>{html.escape(sentence)}',
            "raw_input": "<" + sentence,
            "warning": "warnings: null",
            "warn_cls": "",
            "result_label": "Saaras round-trip transcript",
            "result_html": '<span class="leak-spoken">लेस देन</span> मुझे ये बिल्कुल पसंद नहीं है।',
            "status_badge": '<span class="badge leak">20 / 20 transcript hits</span>',
            "meta": "Hindi · 1-char trigger · related &lt;&lt;/angry&gt; &amp; 3 language clips heard by ear",
        },
        {
            "id": "happy",
            "tab": "<happy",
            "input_html": f'<span class="leak-token">&lt;happy</span>{html.escape(sentence)}',
            "raw_input": "<happy" + sentence,
            "warning": "warnings: null",
            "warn_cls": "",
            "result_label": "Saaras round-trip transcript",
            "result_html": '<span class="leak-spoken">लेस देन हैप्पी</span>, मुझे ये बिल्कुल पसंद नहीं है।',
            "status_badge": confirmed,
            "meta": "Missing closing &gt; · 5 / 5 leaked · &ldquo;less than&rdquo; heard by ear",
        },
    ]

    tabs = []
    panels = []
    for idx, sp in enumerate(specimens):
        active = " is-active" if idx == 0 else ""
        selected = "true" if idx == 0 else "false"
        hidden = "" if idx == 0 else " hidden"
        tabs.append(
            f'<button type="button" class="specimen-tab{active}" role="tab" '
            f'aria-selected="{selected}" data-specimen="{sp["id"]}">{html.escape(sp["tab"])}</button>'
        )
        panels.append(
            f'<div class="specimen-panel" data-specimen-panel="{sp["id"]}"{hidden}>'
            '<div class="specimen-stage">'
            '<div class="specimen-field">'
            '<div class="specimen-field-head"><span class="mono-label">Sent to TTS</span>'
            f'<span class="warn-pill {sp["warn_cls"]}">{sp["warning"]}</span></div>'
            f'<div class="specimen-text">{sp["input_html"]}</div>'
            '</div>'
            '<div class="specimen-arrow-row">'
            f'<span class="mono-label" style="color:var(--muted)">{sp["result_label"]}</span>'
            f'{sp["status_badge"]}'
            '</div>'
            '<div class="specimen-field">'
            f'<div class="specimen-text">{sp["result_html"]}</div>'
            '</div>'
            f'{sp.get("extra_html", "")}'
            '</div>'
            '<div class="specimen-foot">'
            f'<span class="specimen-meta">{sp["meta"]}</span>'
            f'<button type="button" class="link-btn" data-example="{html.escape(sp["raw_input"], quote=True)}">'
            'Inspect in checker &rarr;</button>'
            '</div>'
            '</div>'
        )

    return (
        '<aside class="specimen-plate" aria-label="Interactive evidence specimens">'
        '<div class="specimen-bar"><span class="mono-label">Exhibit A &middot; live specimen</span>'
        '<span class="mono-label">Click a trigger</span></div>'
        f'<div class="specimen-tabs" role="tablist">{"".join(tabs)}</div>'
        f'<div class="specimen-body">{"".join(panels)}</div>'
        '</aside>'
    )


def model_comparison_html():
    rows = [
        ("दवा .5 mg है।", "sarvam-latest-tts", "&ldquo;पाँच मिलीग्राम&rdquo; (5 mg)"),
        ("दवा .5 mg है।", "bulbul:v4-flash", "&ldquo;पाँच मिलीग्राम&rdquo; (5 mg)"),
        ("दवा .5 mg है।", "bulbul:v3", "&ldquo;पाँच मिलीग्राम&rdquo; (5 mg)"),
        ("दवा 10-15 mg है।", "bulbul:v3", "&ldquo;दस से पंद्रह मिलीग्राम&rdquo;"),
        ("खुराक 2.5-5 ml है।", "sarvam-latest-tts", "&ldquo;दो point पाँच ml&rdquo;"),
        ("खुराक 2.5-5 ml है।", "bulbul:v4-flash", "&ldquo;दो point पाँच five ml&rdquo;"),
        ("खुराक 2.5-5 ml है।", "bulbul:v3", "&ldquo;दो दशमलव पाँच से पाँच ml&rdquo;"),
        ("खुराक 100-200 mg है।", "sarvam-latest-tts", "&ldquo;एक शून्य शून्य दो शून्य शून्य mg&rdquo;"),
        ("खुराक 100-200 mg है।", "bulbul:v3", "&ldquo;एक सौ से दो सौ मिलीग्राम&rdquo;"),
        ("खुराक 1-0-1 है।", "sarvam-latest-tts", "&ldquo;एक शून्य एक&rdquo;"),
    ]
    body = "".join(
        f"<tr><td>{c(a)}</td><td>{c(m)}</td><td>{d}</td></tr>" for a, m, d in rows
    )
    return (
        '<p class="band-sub"><code>bulbul:v3</code> reads <code>10-15 mg</code> correctly; '
        'the v4 models read it as digits. Checked by ear on 9 voices.</p>'
        '<p class="band-sub"><code>bulbul:v3</code> read these ranges correctly; the v4 models '
        'did not. <code>.5 mg</code> was spoken as <code>5 mg</code> on all three models.</p>'
        '<div class="table-wrap"><table><thead><tr>'
        '<th>Input</th><th>Model</th><th>What was heard (repeat 1)</th>'
        '</tr></thead><tbody>'
        f'{body}'
        '</tbody></table></div>'
        '<details class="more"><summary>Who listened, and what it means</summary>'
        '<p>The user listened to repeat 1 only. All other clips are transcript results, not heard '
        'by ear. Not every range was heard on every model. The voice check used 3 Hindi voices '
        'on each model (9 voices in all); all 3 <code>bulbul:v3</code> voices read '
        '<code>10-15 mg</code> correctly and all 6 v4 voices read it as digits, so voice is an '
        'unlikely cause. The cause is not known. The ear check covers repeat 1 of '
        '<code>10-15 mg</code> only; the other voice-check inputs (<code>100-200 mg</code>, '
        '<code>.5 mg</code>) across voices are transcript results. Files: '
        '<code>findings/fingerprint.md</code>, <code>findings/voices.md</code>.</p></details>'
    )


def dose_finding_html():
    rows = [
        (c("दवा 10-15 mg है।"), "&ldquo;एक शून्य एक पाँच mg&rdquo; (one zero one five mg)", c("दवा 10 से 15 mg है।")),
        (c("कीमत ₹500-1000 है।"), '&ldquo;पाँच सौ&rdquo;, then &ldquo;rupees&rdquo; spelled letter by letter, then &ldquo;one zero zero zero&rdquo;', c("कीमत 500 से 1000 रुपये है।")),
        (c("खुराक 5-10 गोलियां हैं।"), "&ldquo;पाँच एक शून्य&rdquo; (five one zero)", c("खुराक 5 से 10 गोलियां हैं।")),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    return (
        '<section class="band band-soft" id="dose">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">Lead finding</span>'
        '<h2>A voice can change <span class="squiggle">your numbers.</span></h2></div>'
        '<div class="dose-aside">'
        '<p class="band-sub">Both Sarvam&rsquo;s latest TTS model and <code>bulbul:v4-flash</code> '
        'read <code>10-15</code> as &ldquo;one zero one five&rdquo;.</p>'
        '<span class="stamp">Repeat 1 &middot; heard by ear</span>'
        '</div>'
        '</div>'
        f'{model_comparison_html()}'
        '<div class="table-wrap"><table><thead><tr>'
        '<th>Input</th><th>What was heard</th><th>Fixed input</th>'
        '</tr></thead><tbody>'
        f'{body}'
        '</tbody></table></div>'
        '<details class="more"><summary>Models, voice &amp; repeats</summary>'
        '<p>This happened on both Sarvam&rsquo;s latest TTS model (<code>sarvam-latest-tts</code>) and '
        '<code>bulbul:v4-flash</code>, with the same Hindi voice <code>simran_hi_narration</code>. '
        'The user confirmed repeat 1 by ear on both models. Repeat 2 and repeat 3 are transcript results only.</p></details>'
        '<div class="insight-callout">'
        '<strong>Fix:</strong> write the range with <code>से</code> in Hindi, not <code>10-15</code>. '
        'The checker suggests this and never rewrites your text.</div>'
        '<details class="more"><summary>Repeat 1 with the fix</summary>'
        '<p>Repeat 1 on both models read the fixed inputs correctly: '
        '<code>दवा 10 से 15 mg है।</code> (&ldquo;दस से पंद्रह मिलीग्राम&rdquo;), '
        '<code>कीमत 500 से 1000 रुपये है।</code> (&ldquo;पाँच सौ से एक हज़ार&rdquo; on '
        '<code>sarvam-latest-tts</code>; &ldquo;पाँच सौ से एक हज़ार रुपये&rdquo; on '
        '<code>bulbul:v4-flash</code>), and the control <code>खुराक 5 से 10 गोलियां हैं।</code> '
        'sounded fine. Files: <code>findings/ranges.md</code>, <code>findings/fixes.md</code>.</p></details>'
        '</div>'
        '</div></section>'
    )


def units_finding_html():
    rows = [
        (c("दवा 5 µg है।"), "sarvam-latest-tts", "&ldquo;दवा पाँच की है&rdquo;"),
        (c("दवा 5 µg है।"), "bulbul:v4-flash", "&ldquo;meo g&rdquo;"),
        (c("दवा 5 µg है।"), "bulbul:v3", "&ldquo;moo g&rdquo;"),
        (c("दवा 5 mcg है।"), "sarvam-latest-tts", "&ldquo;mcnaif&rdquo;"),
        (c("दवा 5 mcg है।"), "bulbul:v4-flash", "&ldquo;mcgrey&rdquo;"),
        (c("दवा 5 mcg है।"), "bulbul:v3", "&ldquo;mcg&rdquo;"),
    ]
    body = "".join(
        f"<tr><td>{a}</td><td>{c(m)}</td><td>{d}</td></tr>" for a, m, d in rows
    )
    return (
        '<section class="band" id="units">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">Lead finding &middot; dose units</span>'
        '<h2>No model said <span class="squiggle">माइक्रोग्राम.</span></h2></div>'
        '<div class="dose-aside">'
        '<p class="band-sub">When <code>µg</code> or <code>mcg</code> is written as a symbol or short '
        'form, none of the 6 repeat-1 clips I heard said &ldquo;माइक्रोग्राम&rdquo;. The latest '
        'model said it clearly when the word was written out.</p>'
        '<span class="stamp">Repeat 1 &middot; heard by ear</span>'
        '</div>'
        '</div>'
        '<div class="table-wrap"><table><thead><tr>'
        '<th>Input</th><th>Model</th><th>What was heard (repeat 1)</th>'
        '</tr></thead><tbody>'
        f'{body}'
        '</tbody></table></div>'
        '<div class="insight-callout">'
        '<strong>Fix:</strong> write the unit word out. The latest model read '
        '<code>दवा पाँच माइक्रोग्राम है।</code> and said &ldquo;माइक्रोग्राम&rdquo; clearly '
        '(repeat 1, heard by ear).</div>'
        '<details class="more"><summary>What the transcripts showed</summary>'
        '<p>One spelled-out control was run for each of 8 medicine units (16 inputs, 2 repeats, 3 models). '
        'By transcript, 20 of 48 written clips were flagged <code>changed_unit</code>: '
        '<code>5 µg</code> on all 3 models, <code>5 mcg</code> on the latest model and '
        '<code>bulbul:v4-flash</code>, <code>q8h</code> on all 3 models, and <code>10 mg/kg</code> on '
        '<code>bulbul:v3</code>. <code>10 U</code>, <code>10 IU</code>, <code>5mg/5ml</code> and '
        '<code>&le;5 mg</code> were not flagged in the transcript. All transcript hits are suspects; only '
        'the 7 clips above and below were heard: the 6 written clips for <code>5 µg</code> and '
        '<code>5 mcg</code> and one shared latest-model control clip. On <code>bulbul:v3</code>, '
        '<code>5 mcg</code> repeat 1 was heard as &ldquo;mcg&rdquo; while its transcript said '
        '<code>एम.सी.जी.</code> (the flag came from the transcript). The latest model returned a generic '
        'quality-check warning on 5 of the written units. File: <code>findings/units.md</code>.</p></details>'
        '</div>'
        '</div></section>'
    )


def held_up_html():
    return (
        '<section class="band band-alt" id="held-up">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">What held up</span>'
        '<h2>What held up: <span class="squiggle">0 of 108 clips.</span></h2></div>'
        '<div class="band-aside">'
        '<p class="band-sub">Six short Hindi announcements, 3 repeats each. 0 of 108 clips were flagged '
        'for a skipped or repeated sentence, a lost &ldquo;नहीं&rdquo; or a changed word order. '
        'Transcript only; no clip was checked by ear.</p>'
        '<details class="more"><summary>Test scope</summary>'
        '<p>The latest model ran plain text, <code>&lt;whisper&gt;</code>, <code>&lt;shout&gt;</code>, '
        '<code>[LAUGH]</code> mid-text and <code>[CRY]</code> mid-text. Tags were tested only on the latest '
        'model; <code>bulbul:v4-flash</code> ran plain only, because its public docs do not list emotion or '
        'sound tags. The 6 announcements are a train notice, a safety warning, a bank alert, a list of '
        'near-identical token lines, a weather notice and a school notice; 5 of the 6 contain '
        '&ldquo;नहीं&rdquo;. All 108 responses had warnings <code>null</code>. File: '
        '<code>findings/skips.md</code>.</p></details>'
        '</div>'
        '</div>'
        '</div></section>'
    )


def checker_html():
    chips = []
    for label, text in CHECKER_EXAMPLES:
        chips.append(
            f'<button type="button" class="chip" data-example="{html.escape(text, quote=True)}">'
            f'{html.escape(label)}</button>'
        )
    chips.append('<button type="button" class="chip chip-clear" id="checker-clear">Clear</button>')

    return (
        '<section class="band band-soft" id="checker">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">01 / Pre-flight bench</span>'
        '<h2>Check text before synthesis.</h2></div>'
        '<p class="band-sub">Runs in your browser. No API calls, nothing leaves this tab.</p>'
        '</div>'
        '<div class="workbench">'
        # Left pane
        '<div class="panel">'
        '<div class="panel-head"><span class="mono-label">Input &amp; preview</span>'
        '<span class="char-meter tnum" id="checker-chars">0 / 500 chars</span></div>'
        '<div class="panel-body">'
        f'<div class="examples-row" aria-label="Example inputs">{"".join(chips)}</div>'
        '<label class="checker-label" for="checker-input"><span>Your text</span><span>hi-IN / any script</span></label>'
        '<textarea class="checker-input" id="checker-input" rows="4" spellcheck="false" '
        'placeholder="Paste text here, or pick an example above."></textarea>'
        '<div class="risk-meter" aria-hidden="true">'
        '<span class="seg-leak" id="seg-leak" style="width:0%"></span>'
        '<span class="seg-clean" id="seg-clean" style="width:0%"></span>'
        '<span class="seg-untested" id="seg-untested" style="width:0%"></span>'
        '</div>'
        '<p class="check-status" id="checker-status" role="status">Paste some text or load an example above.</p>'
        '<div class="checker-label"><span>Annotated tokens</span><span>click to inspect</span></div>'
        '<div class="preview-box" id="checker-preview" aria-label="Highlighted text"></div>'
        '<div class="checker-label">'
        '<label for="checker-cleaned">Cleaned output</label>'
        '<span class="output-tabs" role="group" aria-label="Output view">'
        '<button type="button" class="output-tab is-active" data-out-mode="clean" aria-pressed="true">Clean</button>'
        '<button type="button" class="output-tab" data-out-mode="diff" aria-pressed="false">Diff</button>'
        '</span>'
        '</div>'
        '<textarea class="checker-output" id="checker-cleaned" rows="3" readonly spellcheck="false"></textarea>'
        '<div class="diff-box" id="checker-diff" hidden aria-label="Before and after diff"></div>'
        '<div class="actions-bar">'
        '<button type="button" class="btn" id="checker-copy" disabled>Copy cleaned text</button>'
        '<span class="delta-pill tnum" id="checker-delta"></span>'
        '<span id="checker-copy-status" class="check-status" style="margin:0" role="status"></span>'
        '</div>'
        '<ul class="notes" id="checker-notes"></ul>'
        '<p class="check-help">Fixes broken tags and leaking markup. Keeps valid tags and a lone <code>&lt;</code>. '
        'Suggests <code>से</code> for Hindi number ranges and <code>0.5</code> for <code>.5</code>; never rewrites them.</p>'
        '<details class="more"><summary>What the checker checks</summary>'
        '<p>Fixes broken supported emotion tags and known leaking markup while leaving valid tags untouched. '
        'A lone <code>&lt;</code> that could mean &ldquo;less than&rdquo; is never removed. '
        'A hyphenated number range such as <code>10-15</code> is flagged with a suggested '
        '<code>से</code> fix for Hindi, but is never rewritten automatically; phone numbers and dates are left alone. '
        'A decimal without a leading zero such as <code>.5</code> is flagged with a suggested '
        '<code>0.5</code>, and is never rewritten automatically. '
        'Engine: <code>scripts/checker.js</code> &middot; Tests: <code>tests/test_checker.js</code> (37 passing).</p></details>'
        '</div></div>'
        # Right pane
        '<div class="panel">'
        '<div class="panel-head"><span class="mono-label">Diagnostic report</span>'
        '<span class="mono-label">Matched evidence</span></div>'
        '<div class="panel-body">'
        '<div class="results-stack" id="checker-results" aria-live="polite"></div>'
        '</div></div>'
        '</div></div></section>'
    )


def strongest_html(data):
    by_id = {f["id"]: f for f in data["findings"]}
    flagship = [
        {
            "id": "stray-lt-less-than",
            "minimal": "<",
            "desc": "Hindi repeats 1–20; 30 of 30 clips across 10 more languages; clean controls 0 of 35.",
            "example": "<मुझे यह बिल्कुल पसंद नहीं है।",
            "excerpt": 'लेस देन मुझे ये बिल्कुल पसंद नहीं है।',
            "ear_label": "4 ear",
            "stt_label": "47 transcript only",
        },
        {
            "id": "stray-gt-greater-than",
            "minimal": ">",
            "desc": "Hindi repeats 1–10; 3 of 3 in English and 3 of 3 in Bengali; warnings null across all 16.",
            "example": ">मुझे यह बिल्कुल पसंद नहीं है।",
            "excerpt": 'ग्रेटर दैन, मुझे यह बिल्कुल पसंद नहीं है।',
            "ear_label": "2 ear",
            "stt_label": "15 transcript only",
        },
        {
            "id": "broken-emotion-tags-spoken",
            "minimal": "<happy",
            "desc": "5 broken patterns (<happy, happy>, <<happy>, <happy>>, <happy/>), 5 repeats each. Warnings null in 21 of 25.",
            "example": "<<happy>मुझे यह बिल्कुल पसंद नहीं है।",
            "excerpt": 'लेस देन हैप्पी, मुझे ये बिल्कुल पसंद नहीं है।',
            "ear_label": "5 ear",
            "stt_label": "20 transcript only",
        },
    ]

    cards = []
    for index, meta in enumerate(flagship, 1):
        f = by_id[meta["id"]]
        fr = f["failure_rate"]
        lo, hi = fr["ci95_wilson"]
        ear_count = f["status_detail"]["confirmed_by_ear_clips"]
        stt_count = f["status_detail"]["transcript_only_clips"]
        total_ev = max(1, ear_count + stt_count)
        ear_pct = ear_count / total_ev * 100
        stt_pct = stt_count / total_ev * 100
        ear_clips = f.get("confirmed_by_ear_clips") or []
        ear_ids = [clip.get("tts_request_id") for clip in ear_clips if clip.get("tts_request_id")]
        curl = curl_snippet(meta["example"])

        id_drawer = ""
        if ear_ids:
            id_drawer = (
                f'<details class="card-more"><summary>Confirmed ear request IDs ({len(ear_ids)})</summary>'
                f'<div class="ids">{id_chips(ear_ids)}</div></details>'
            )

        cards.append(
            '<article class="finding-card reveal">'
            '<div class="finding-top">'
            f'<span class="finding-idx tnum">0{index}</span>'
            f'<span class="badge leak">{html.escape(f["severity"])}</span>'
            '</div>'
            f'<h3>{html.escape(f["title"])}</h3>'
            '<div class="rate-row">'
            f'<span class="rate-big tnum">{fr["clips_with_leak"]}<small>/ {fr["clips"]}</small></span>'
            '<span class="rate-tag">transcript hits<br>in measured run</span>'
            '</div>'
            '<div class="ci-block">'
            f'<div class="ci-head"><span>95% Wilson CI</span><span class="tnum">{lo:.2f} – {hi:.2f}</span></div>'
            '<div class="ci-track" role="img" '
            f'aria-label="95 percent Wilson confidence interval from {lo:.2f} to {hi:.2f}">'
            f'<span class="ci-bar" style="left:{lo * 100:.1f}%;width:{(hi - lo) * 100:.1f}%"></span>'
            f'<span class="ci-dot" style="left:{fr["rate"] * 100:.1f}%"></span>'
            '</div></div>'
            '<div class="split-bar-wrap">'
            '<div class="split-bar">'
            f'<span class="sb-ear" style="width:{ear_pct:.1f}%"></span>'
            f'<span class="sb-stt" style="width:{stt_pct:.1f}%"></span>'
            '</div>'
            '<div class="split-legend">'
            f'<span><i style="background:var(--forest)"></i>{meta["ear_label"]}</span>'
            f'<span><i style="background:var(--signal)"></i>{meta["stt_label"]}</span>'
            '</div></div>'
            f'<p class="finding-desc">{html.escape(meta["desc"])}</p>'
            f'<div class="minimal-row"><span class="mono-label" style="color:var(--muted)">Minimal trigger</span>{c(meta["minimal"])}</div>'
            f'<p class="finding-transcript">&ldquo;{html.escape(meta["excerpt"])}&rdquo;</p>'
            f'{id_drawer}'
            '<div class="finding-foot">'
            f'<button type="button" class="btn small" data-example="{html.escape(meta["example"], quote=True)}">Try in checker</button>'
            f'<button type="button" class="btn ghost small" data-copy="{html.escape(curl, quote=True)}">Copy curl</button>'
            '</div>'
            '</article>'
        )

    # Secondary 105B single-probe findings.
    secondary_specs = [
        ("markdown-underscore-spoken", "Confirmed by ear · r1", "badge clean", "Copy curl"),
        ("ssml-break-spoken", "Confirmed by ear · r1", "badge clean", "Copy curl"),
        ("acronym-stray-lt", "Possibly correct reading", "badge warn", "Copy curl"),
    ]
    sec_cards = []
    for fid, badge_txt, badge_cls, btn_txt in secondary_specs:
        f = by_id[fid]
        curl = curl_snippet(f["input"])
        sec_cards.append(
            '<article class="mini-finding reveal">'
            f'<div><span class="{badge_cls}">{badge_txt}</span></div>'
            f'<h4>{html.escape(f["title"])}</h4>'
            f'<p>Input: {c(f["input"])}</p>'
            f'<p>{html.escape(f["observed_behavior"])}</p>'
            '<div class="mini-foot">'
            f'<button type="button" class="id-chip" data-copy="{html.escape(f["tts_request_id"], quote=True)}" title="Copy request ID">{html.escape(f["tts_request_id"])}</button>'
            f'<button type="button" class="link-btn" data-copy="{html.escape(curl, quote=True)}">{btn_txt}</button>'
            '</div></article>'
        )

    return (
        '<section class="band" id="strongest">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">02 / Flagship findings</span>'
        '<h2>Small inputs. Audible consequences.</h2></div>'
        '<div class="band-aside">'
        '<p class="band-sub">Green bars are clips confirmed by ear. Red bars are transcript only.</p>'
        '<details class="more"><summary>How rates are measured</summary>'
        '<p>Failure rates come from Saaras round-trip transcripts. Every finding below has at least one clip confirmed by ear.</p></details>'
        '</div>'
        '</div>'
        f'<div class="findings-grid">{"".join(cards)}</div>'
        '<div class="secondary-strip">'
        '<div class="secondary-head">'
        '<h3>Additional single-probe findings (Sarvam 105B sweep)</h3>'
        '<span class="mono-label" style="color:var(--muted)">1 run each &middot; no repeat rate measured</span>'
        '</div>'
        f'<div class="secondary-grid">{"".join(sec_cards)}</div>'
        '</div>'
        '</div></section>'
    )


def languages_viz_html(data):
    lt = next(f for f in data["findings"] if f["id"] == "stray-lt-less-than")
    sentence = "मुझे यह बिल्कुल पसंद नहीं है।"

    def split_prefix(transcript):
        toks = transcript.split(" ")
        if len(toks) > 2:
            return " ".join(toks[:2]), " " + " ".join(toks[2:])
        return transcript, ""

    rows = []
    # Hindi (from top-level stray-lt-less-than run: 20/20 <, 0/5 control)
    hi_pref, hi_rest = split_prefix(lt["roundtrip_stt_proof"]["example_transcript"])
    hi_dots_hit = "".join('<span class="dot hit"></span>' for _ in range(20))
    hi_dots_ctl = "".join('<span class="dot clean"></span>' for _ in range(5))
    rows.append(
        '<div class="lang-row" data-filter-item="langs" data-tags="native ear">'
        '<div class="lang-name">'
        f'<strong>Hindi <span class="lang-native">{SCRIPT_LABELS["hi-IN"]}</span></strong>'
        '<span class="lang-meta"><span>hi-IN</span><span>simran_hi_narration</span></span>'
        '</div>'
        '<div class="lang-sample">'
        f'<span class="leak-spoken">{html.escape(hi_pref)}</span>{html.escape(hi_rest)}'
        f'<div class="lang-input-line">&lt;{html.escape(sentence)}</div>'
        '</div>'
        '<div class="dot-strip">'
        f'<div class="dot-line"><span class="dots dots-hi">{hi_dots_hit}</span><span class="tnum">20/20 &lt;</span></div>'
        f'<div class="dot-line"><span class="dots">{hi_dots_ctl}</span><span class="tnum">0/5 ctl</span></div>'
        '</div>'
        '<div class="lang-status">'
        '<span class="badge warn">Related &lt;&lt;/angry&gt; heard</span>'
        '<span class="mono-label" style="color:var(--muted)">warnings: null</span>'
        '</div>'
        '<details class="card-more lang-ids"><summary>20 Hindi TTS request IDs</summary>'
        f'<div class="ids">{id_chips(lt["request_ids"])}</div></details>'
        '</div>'
    )

    non_native_codes = {"ml-IN", "od-IN"}
    for lang in lt["generalization"]["languages"]:
        code = lang["language_code"]
        is_non_native = code in non_native_codes
        has_ear = bool(lang.get("confirmed_by_ear_repeats"))
        tags = ["nonnative" if is_non_native else "native"]
        if has_ear:
            tags.append("ear")
        pref, rest = split_prefix(lang["example_transcript"])
        hit_dots = "".join('<span class="dot hit"></span>' for _ in range(lang["clips_with_leak"]))
        ctl_dots = "".join('<span class="dot clean"></span>' for _ in range(lang["control_clips"]))
        voice_note = ' <span class="badge warn">Hindi voice</span>' if is_non_native else ""
        status_html = (
            f'<span class="badge clean">Ear confirmed · r{lang["confirmed_by_ear_repeats"][0]}</span>'
            if has_ear
            else '<span class="badge untested">Transcript only</span>'
        )
        rows.append(
            f'<div class="lang-row" data-filter-item="langs" data-tags="{" ".join(tags)}">'
            '<div class="lang-name">'
            f'<strong>{html.escape(lang["language"])} <span class="lang-native">{SCRIPT_LABELS.get(code, "")}</span></strong>'
            f'<span class="lang-meta"><span>{html.escape(code)}</span><span>{html.escape(lang["speaker"])}</span>{voice_note}</span>'
            '</div>'
            '<div class="lang-sample">'
            f'<span class="leak-spoken">{html.escape(pref)}</span>{html.escape(rest)}'
            f'<div class="lang-input-line">{html.escape(lang["input"])}</div>'
            '</div>'
            '<div class="dot-strip">'
            f'<div class="dot-line"><span class="dots">{hit_dots}</span><span class="tnum">{lang["clips_with_leak"]}/{lang["clips"]} &lt;</span></div>'
            f'<div class="dot-line"><span class="dots">{ctl_dots}</span><span class="tnum">{lang["control_clips_with_leak"]}/{lang["control_clips"]} ctl</span></div>'
            '</div>'
            f'<div class="lang-status">{status_html}<span class="mono-label" style="color:var(--muted)">warnings: null</span></div>'
            f'<details class="card-more lang-ids"><summary>3 TTS request IDs ({html.escape(code)})</summary>'
            f'<div class="ids">{id_chips(lang["tts_request_ids"])}</div></details>'
            '</div>'
        )

    return (
        '<section class="band band-alt" id="languages-viz">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">03 / Cross-language sweep</span>'
        '<h2>11 of 11 listed TTS languages leaked.</h2></div>'
        '<div class="band-aside">'
        '<p class="band-sub">The same sentence in 10 more languages, translated with Sarvam Translate. '
        'Every <code>&lt;</code> clip leaked; no control did.</p>'
        '<details class="more"><summary>Method &amp; caveats</summary>'
        '<p>Translations were not reviewed. Malayalam and Odia used a Hindi voice and are flagged in their rows.</p></details>'
        '</div>'
        '</div>'
        '<div class="filter-bar" data-filter-group="langs" role="group" aria-label="Filter languages">'
        '<button type="button" class="filter-btn is-active" data-filter="all" aria-pressed="true">All (11)</button>'
        '<button type="button" class="filter-btn" data-filter="native" aria-pressed="false">Native voice (9)</button>'
        '<button type="button" class="filter-btn" data-filter="nonnative" aria-pressed="false">Hindi voice (2)</button>'
        '<button type="button" class="filter-btn" data-filter="ear" aria-pressed="false">Confirmed by ear (4)</button>'
        '</div>'
        '<div class="lang-matrix">'
        '<div class="lang-head-row mono-label">'
        '<span>Language &amp; voice</span><span>Spoken leak in Saaras transcript</span><span>Repeats (&lt; vs ctl)</span><span>Status</span>'
        '</div>'
        f'{"".join(rows)}'
        '</div>'
        '</div></section>'
    )


def typos_matrix_html():
    items = [
        ("<happy", "Missing closing >", 5, 5, "null", "Confirmed r1 · \"less than\"", True),
        ("happy>", "Missing opening <", 5, 5, "Quality warning (4/5)", "Confirmed r1 · \"greater than\"", True),
        ("<<happy>", "Extra opening <", 5, 5, "null", "Confirmed r1 · \"less than\"", True),
        ("<happy>>", "Extra closing >", 5, 5, "null", "Confirmed r1 · \"greater than\"", True),
        ("<happy/>", "Self-closing tag", 5, 5, "null", "Confirmed r1 · both words", True),
        ("<happy>", "Valid tag (control)", 0, 5, "null", "—", False),
        ("< happy>", "Space after <", 0, 5, "null", "—", False),
        ("<happy >", "Space before >", 0, 5, "null", "—", False),
        ("[LAUGH]", "Valid sound (control)", 0, 5, "null", "—", False),
        ("[LAUGH", "Missing closing ]", 0, 5, "null", "—", False),
        ("LAUGH]", "Missing opening [", 0, 5, "null", "—", False),
        ("[[LAUGH]]", "Double brackets", 0, 5, "null", "—", False),
        ("no prefix", "Control sentence", 0, 5, "null", "—", False),
    ]
    rows = []
    for token, kind, hits, total, warn, ear, leaked in items:
        dot_cls = "hit" if leaked else "clean"
        dots = "".join(f'<span class="dot {dot_cls}"></span>' for _ in range(total))
        warn_badge = (
            f'<span class="badge warn">{html.escape(warn)}</span>'
            if warn != "null"
            else '<span class="mono-label" style="color:var(--muted)">null</span>'
        )
        ear_html = (
            f'<span class="badge clean">{html.escape(ear)}</span>'
            if ear != "—"
            else '<span style="color:var(--muted)">—</span>'
        )
        rows.append(
            f'<div class="typo-row{" is-leak" if leaked else ""}" data-filter-item="typos" data-tags="{"leak" if leaked else "clean"}">'
            f'<span class="typo-token">{html.escape(token)}</span>'
            f'<span style="color:var(--muted)">{html.escape(kind)}</span>'
            f'<div class="dot-line"><span class="dots">{dots}</span><span class="tnum">{hits}/{total}</span></div>'
            f'<div>{warn_badge}</div>'
            f'<div>{ear_html}</div>'
            '</div>'
        )

    return (
        '<section class="band band-soft" id="typos-matrix">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">04 / Tag typo truth table</span>'
        '<h2>Your users can hear your typos.</h2></div>'
        '<div class="band-aside">'
        '<p class="band-sub">Broken angle brackets leaked. Square brackets never did.</p>'
        '<details class="more"><summary>Test setup</summary>'
        '<p>Thirteen tag prefixes tested 5 times each in Hindi (<code>simran_hi_narration</code>). '
        'Every unclosed or doubled angle bracket leaked silently.</p></details>'
        '</div>'
        '</div>'
        '<div class="filter-bar" data-filter-group="typos" role="group" aria-label="Filter typo patterns">'
        '<button type="button" class="filter-btn is-active" data-filter="all" aria-pressed="true">All (13)</button>'
        '<button type="button" class="filter-btn" data-filter="leak" aria-pressed="false">Leaked (5)</button>'
        '<button type="button" class="filter-btn" data-filter="clean" aria-pressed="false">Clean (8)</button>'
        '</div>'
        '<div class="typo-matrix">'
        '<div class="typo-head mono-label">'
        '<span>Prefix</span><span>Pattern</span><span>Added words</span><span>Warnings</span><span>Ear check</span>'
        '</div>'
        f'{"".join(rows)}'
        '</div>'
        '<div class="insight-callout">'
        '<strong>Key asymmetry:</strong> <code>happy&gt;</code> raised a warning in 4 of 5 runs. '
        'The other four broken brackets raised <code>null</code> in 20 of 20.</div>'
        '<details class="more"><summary>Details on the warning &amp; the word &ldquo;happy&rdquo;</summary>'
        '<p><code>happy&gt;</code> raised the generic warning '
        '&ldquo;Some of the audio could not be quality-checked, so it may contain mistakes.&rdquo; in 4 of 5 runs. '
        'The word &ldquo;happy&rdquo; is not confirmed by ear &mdash; it appears in Saaras transcripts only.</p></details>'
        '</div></section>'
    )


def thesis_html():
    return (
        '<section class="band thesis-band" id="thesis">'
        '<div class="wrap">'
        '<span class="mono-label band-eyebrow">05 / Thesis &amp; honest limits</span>'
        '<p class="thesis-quote">The model&rsquo;s tag parser leaks malformed syntax into speech. '
        'The leak is silent (warnings null), reproducible, and survives across languages. '
        'A single stray character is enough.</p>'
        '<div class="thesis-grid">'
        '<div class="thesis-col for">'
        '<span class="mono-label">Observed</span>'
        '<h3>Evidence for the thesis</h3>'
        '<ul>'
        '<li><strong>One stray character is enough.</strong> <code>&lt;</code> leaks in 20 of 20 Hindi clips; controls 0 of 35.</li>'
        '<li><strong>Broken emotion tags leak the same way.</strong> 25 of 25 clips; warnings <code>null</code> in 21 of 25.</li>'
        '<li><strong>Confirmed by ear: 14 clips.</strong> The rest are transcript only.</li>'
        '</ul>'
        '<details class="more"><summary>The numbers behind this</summary><ul>'
        '<li><strong>One stray character is enough.</strong> <code>&lt;</code> before the Hindi sentence leaks spoken &ldquo;less than&rdquo; (<code>लेस देन</code>) in 20 of 20 clips (status 200, warnings <code>null</code>); in 10 more languages 3 of 3 clips each; controls 0 of 35. <code>&gt;</code> leaks &ldquo;greater than&rdquo; in 10 of 10 Hindi clips and 3 of 3 each in English and Bengali.</li>'
        '<li><strong>Broken emotion tags leak the same way.</strong> <code>&lt;happy</code>, <code>happy&gt;</code>, <code>&lt;&lt;happy&gt;</code>, <code>&lt;happy&gt;&gt;</code> and <code>&lt;happy/&gt;</code> leak in 25 of 25 clips. Warnings are <code>null</code> in 21 of 25; <code>happy&gt;</code> warned in 4 of 5 runs.</li>'
        '<li><strong>Confirmed by ear (14 clips).</strong> One <code>&lt;&lt;/angry&gt;</code>, one <code>&lt;angry&gt;&gt;</code>, repeat 1 of <code>&lt;</code> for Bengali, Punjabi and English, repeat 1 of all 5 broken emotion patterns, Hindi <code>&gt;</code> repeat 1, and one clip each of <code>_italic_</code>, <code>&lt;break time=&quot;200ms&quot;/&gt;</code> and <code>API&lt;</code>.</li>'
        '</ul></details>'
        '</div>'
        '<div class="thesis-col against">'
        '<span class="mono-label">Boundaries</span>'
        '<h3>Not shown, or against it</h3>'
        '<ul>'
        '<li><strong>Clean controls stayed silent.</strong> Valid tags and near-misses leaked 0 of 5 clips each.</li>'
        '<li><strong>Transcript only ≠ confirmed by ear.</strong> No person listened to those clips.</li>'
        '<li><strong>Mixed adversarial results.</strong> Some inputs showed no markup literal in transcripts.</li>'
        '<li><strong>Sound tags:</strong> an extra sound event appeared in 20 of 20 saved <code>[LAUGH]</code> clips. Sound type was not checked by ear.</li>'
        '</ul>'
        '<details class="more"><summary>Caveats in full</summary><ul>'
        '<li><strong>Clean controls &amp; near-misses stayed silent.</strong> Valid tags (<code>&lt;happy&gt;</code>, <code>[LAUGH]</code>) and <code>&lt; happy&gt;</code>, <code>&lt;happy &gt;</code>, <code>[LAUGH</code>, <code>LAUGH]</code>, <code>[[LAUGH]]</code>, <code>&lt;/angry&gt;</code> leaked 0 of 5 clips each.</li>'
        '<li><strong>Transcript only ≠ confirmed by ear.</strong> Outside the 14 heard clips, Saaras wrote literal markup words in its transcript, but no person listened. The word &ldquo;happy&rdquo; is not confirmed by ear.</li>'
        '<li><strong>Mixed adversarial results.</strong> In the 10-input 105B sweep, <code>API&lt;</code> may be a legitimate reading (&ldquo;less than&rdquo;), while <code>**bold**</code>, currency strings, Hinglish, <code>SQL]</code>, and <code>[SIGH] &lt;whisper&gt;</code> showed no markup literal in transcripts.</li>'
        '<li><strong>Sound tags:</strong> acoustic check found an extra sound event in 20 of 20 saved <code>[LAUGH]</code> clips (2.5–3.4 s vs &le;1.6 s controls); sound type was not checked by ear.</li>'
        '</ul></details>'
        '</div>'
        '</div></div></section>'
    )


def probes_html():
    parts = [
        "<h3>Repeated identical requests</h3>",
        "<p>Same request sent three times with repeat numbers 1, 2 and 3 (bypassing the cache). "
        f"Input: {c('नमस्ते, आज मौसम बहुत अच्छा है।')} (30 chars). Speaker {c('simran_hi_narration')}, Hindi.</p>",
        probe_table(
            ["repeat", "status", "warnings", "TTS request_id", "audio bytes"],
            [
                ["1", "200", c("null"), c("20261225_d33aa037-b3f6-4e69-92ce-09c40dad55ad"), "102356"],
                ["2", "200", c("null"), c("20261225_1b2ca8d2-bd78-4eec-ab45-afa91b651887"), "116468"],
                ["3", "200", c("null"), c("20261225_bf24b2db-00d6-42d3-848e-c48356d312ae"), "105884"],
            ],
        ),
        "<p>Identical audio bytes across the three calls: <strong>no</strong>.</p>",
        "<h3>What does the 500 limit count?</h3>",
        probe_table(
            ["case", "input", "characters", "UTF-8 bytes", "visible letters", "status", "warnings", "TTS request_id"],
            [
                ["limit A", c("नमस्ते ") + " x 36", "252", "684", "180", "200", c("null"),
                 c("20261225_67a14f95-7c66-4362-83f9-6dd7cd9a683b")],
                ["limit B", c("का ") + " x 249", "747", "1743", "498", "400", c("null"),
                 c("20261225_752fa589-467f-4b52-ba98-d571621cd23b")],
            ],
        ),
        "<p>Limit B returned HTTP 400 (supports up to 500 characters; got 747). UTF-8 bytes and visible letters do not match; code points fit. Exact boundary at 500 and tag counting were not tested.</p>",
        "<h3>Tag probes</h3>",
        f"<p>One REST call per case, then one Saaras transcription. Hindi, speaker {c('simran_hi_narration')}.</p>",
        probe_table(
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
        ),
        "<p>The malformed_tag clip is confirmed by ear (I heard &ldquo;less than&rdquo; at the start). The other tag clips were not listened to.</p>",
        "<h3>REST vs streaming for the same input</h3>",
        f"<p>Same JSON body sent to both endpoints. Input: {c('<excited>कल हम सब मिलेंगे।')} (default codecs).</p>",
        probe_table(
            ["endpoint", "status", "warning channel", "warning text", "request_id", "content type"],
            [
                ["REST", "200", "body <code>warnings</code>",
                 c("[\"'excited' tag was resolved to '<happy>'\"]"),
                 c("20261225_f258891e-57ef-483c-8e95-c6d4bb493cc0"), "not recorded"],
                ["stream", "200", "header <code>x-tts-warnings</code>",
                 c("[\"'excited' tag was resolved to '<happy>'\"]"),
                 c("20261225_fd9278ef-d216-4300-aec5-cf23eabb5d93"), "audio/mpeg"],
            ],
        ),
    ]
    return "\n".join(parts)


def confirmed_table_html():
    en_prefix = c("<I don't like this at all.")
    sentence = "मुझे यह बिल्कुल पसंद नहीं है।"
    break_input = c('<angry> ' + sentence + ' <break time="200ms"/>')
    italic_input = c('<sad> ' + sentence + ' _italic_')
    acronym_input = c('<confused> ' + sentence + ' API< [SIGH]')
    typo_inputs = {p: c(p + sentence) for p in ("<happy", "happy>", "<<happy>", "<happy>>", "<happy/>")}
    return (
        '<div class="table-wrap"><table><thead><tr><th>Language</th><th>Input</th>'
        "<th>TTS request_id</th><th>What I heard</th></tr></thead><tbody>"
        f"<tr><td>Hindi</td><td>{c('<</angry>' + sentence)}</td><td>{c('20261225_469557d3-f70b-4655-8297-2e09d4837ab8')}</td>"
        '<td>The voice said "less than" at the start, before the sentence.</td></tr>'
        f"<tr><td>Hindi</td><td>{c('<angry>>' + sentence)} (one clip)</td>"
        "<td>Repeat number not recorded; all five <code>&lt;angry&gt;&gt;</code> request IDs are in section 1 below.</td>"
        '<td>The voice sounded angry and said "greater than" before the sentence.</td></tr>'
        f"<tr><td>Bengali (bn-IN)</td><td>{c('<আমার এটা একটুও ভালো লাগছে না।')} (repeat 1)</td>"
        f"<td>{c('20261225_4f8f004f-2963-4525-9645-1119760c1169')}</td>"
        '<td>The voice said "less than" at the start.</td></tr>'
        f"<tr><td>Punjabi (pa-IN)</td><td>{c('<ਮੈਨੂੰ ਇਹ ਬਿਲਕੁਲ ਵੀ ਪਸੰਦ ਨਹੀਂ ਹੈ।')} (repeat 1)</td>"
        f"<td>{c('20261225_74ebc7f7-220a-4491-a7a9-e45df421927a')}</td>"
        '<td>The voice said "less than" at the start.</td></tr>'
        f"<tr><td>English (en-IN)</td><td>{en_prefix} (repeat 1)</td>"
        f"<td>{c('20261225_2e5fc978-9542-49ce-9c38-7c80bb7c8609')}</td>"
        '<td>The voice said "Less than" at the start.</td></tr>'
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_954f2e09-d3c3-4522-943e-f94c36c67de6')}</td>"
        '<td>The voice clearly says "less than".</td></tr>'
        f"<tr><td>Hindi</td><td>{typo_inputs['happy>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_50a94444-6b0d-4ae3-a99e-149d08ab2ff8')}</td>"
        '<td>The voice clearly says "greater than".</td></tr>'
        f"<tr><td>Hindi</td><td>{typo_inputs['<<happy>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_f9333a19-e6e1-4e25-9547-fbdfd82a2ca6')}</td>"
        '<td>The voice clearly says "less than".</td></tr>'
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy>>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_8f67562d-1b86-492d-8ae7-0bd1661ad4ac')}</td>"
        '<td>The voice clearly says "greater than".</td></tr>'
        f"<tr><td>Hindi</td><td>{typo_inputs['<happy/>']} (broken tag, repeat 1)</td>"
        f"<td>{c('20261226_9e3421f6-0558-4b46-b76a-b6aa1d4034fe')}</td>"
        '<td>The voice clearly says "less than" and "greater than".</td></tr>'
        f"<tr><td>Hindi</td><td>{c('>' + sentence)} (<code>&gt;</code> alone, repeat 1)</td>"
        f"<td>{c('20261226_852631e5-5a1e-4cf1-a182-cf3bef25af8d')}</td>"
        '<td>The voice clearly says "greater than" before the sentence.</td></tr>'
        f"<tr><td>Hindi</td><td>{italic_input} (adversarial item 2)</td>"
        f"<td>{c('20261226_24c50ebc-aa47-46ac-82a4-89dfb3032849')}</td>"
        '<td>The voice reads the underscores aloud: "underscore italic underscore".</td></tr>'
        f"<tr><td>Hindi</td><td>{break_input} (adversarial item 3)</td>"
        f"<td>{c('20261226_5f778d30-3448-45c3-9e60-3c79eda8f805')}</td>"
        '<td>The voice reads the break tag aloud word for word, not a pause.</td></tr>'
        f"<tr><td>Hindi</td><td>{acronym_input} (adversarial item 10)</td>"
        f"<td>{c('20261226_59756b55-5d70-4d37-b5a9-aba1897d53ab')}</td>"
        '<td>The voice says "A P I less than" after the sentence. Possibly a correct reading.</td></tr>'
        "</tbody></table></div>"
    )


def build():
    data = json.loads((ROOT / "findings.json").read_text(encoding="utf-8"))
    parts = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Anomaly — One character, out loud</title>",
        '<meta name="theme-color" content="#f4efe2">',
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\'%3E%3Crect width=\'100\' height=\'100\' rx=\'12\' fill=\'%23080907\'/%3E%3Ctext x=\'50\' y=\'69\' text-anchor=\'middle\' font-family=\'Georgia,serif\' font-size=\'66\' fill=\'%23e9ff52\'%3EA%3C/text%3E%3C/svg%3E">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">',
        f"<style>\n{CSS}\n</style>",
        "</head>",
        "<body>",
        '<a class="skip-link" href="#checker">Skip to checker</a>',
        # Sticky nav
        '<nav class="site-nav" aria-label="Page sections">'
        '<div class="wrap site-nav-inner">'
        '<a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">&lt;</span>'
        '<span class="brand-text">Anomaly</span></a>'
        '<div class="nav-links">'
        '<a href="#checker"><span class="nav-num">01</span>Checker</a>'
        '<a href="#strongest"><span class="nav-num">02</span>Findings</a>'
        '<a href="#languages-viz"><span class="nav-num">03</span>Languages</a>'
        '<a href="#typos-matrix"><span class="nav-num">04</span>Tag typos</a>'
        '<a href="#thesis"><span class="nav-num">05</span>Evidence</a>'
        '<a href="#archive-section"><span class="nav-num">06</span>Archive</a>'
        '</div>'
        '<span class="nav-hint">Press <span class="kbd">/</span> to check text</span>'
        '</div>'
        '<div class="scroll-progress" id="scroll-progress" aria-hidden="true"></div>'
        '</nav>',
        '<main id="top">',
        # Hero: the hook
        '<header class="hero">'
        '<div class="wrap">'
        '<div class="hero-top mono-label">'
        "<span>Field Report &middot; Sarvam's latest TTS model</span>"
        '<span>Issue 01 &middot; Dec 2026</span>'
        '</div>'
        '<div class="hero-grid">'
        '<div>'
        '<p class="mono-label hero-kicker">Bug-hunting harness &middot; verified round-trip</p>'
        '<h1>What you type isn&rsquo;t always<br><em>what it says.</em></h1>'
        '<p class="hero-lead">Numbers can change: <code>10-15 mg</code> is read as digits, and '
        '<code>.5 mg</code> as 5 mg. <code>bulbul:v3</code> read the range correctly; the v4 models '
        'did not. A stray <code>&lt;</code> is spoken as <strong>&ldquo;less than&rdquo;</strong>.</p>'
        '<details class="more hero-more"><summary>How we tested</summary>'
        '<p>Anomaly sends text to the TTS model, transcribes the audio with Saaras, and compares the words. '
        'Calls returned HTTP 200 with <code>warnings: null</code>. '
        'Only clips marked <em>confirmed by ear</em> were heard by a person. Raw logs are in the archive below.</p></details>'
        '<div class="hero-actions">'
        '<a class="btn accent" href="#checker">Check your text &darr;</a>'
        '<a class="btn ghost" href="#dose">See the dose bug &darr;</a>'
        '</div></div>'
        f'{hero_specimen_html(data)}'
        '</div></div>'
        '<div class="kpi-strip"><div class="wrap"><div class="kpi-grid">'
        '<div class="kpi-cell"><div class="kpi-value tnum">9</div><div class="kpi-label">voices checked by ear on <code>10-15</code></div></div>'
        '<div class="kpi-cell"><div class="kpi-value signal tnum">3 of 3</div><div class="kpi-label">models said <code>5 mg</code> for <code>.5 mg</code></div></div>'
        '<div class="kpi-cell"><div class="kpi-value signal tnum">11 of 11</div><div class="kpi-label">languages leaked <code>&lt;</code></div></div>'
        '<div class="kpi-cell"><div class="kpi-value forest tnum">0 of 35</div><div class="kpi-label">bracket controls leaked</div></div>'
        '</div></div></div>'
        '</header>',
        # Lead finding: the stakes (below the stray-character hook)
        dose_finding_html(),
        units_finding_html(),
        # Plain-language reading guide
        '<div class="legend-strip"><div class="wrap">'
        '<span class="mono-label legend-title">How to read this page</span>'
        '<dl class="legend-list">'
        '<div><dt>Confirmed by ear</dt><dd>A person listened to that clip and heard it.</dd></div>'
        '<div><dt>Transcript only</dt><dd>Speech-to-text wrote the words; no person listened yet.</dd></div>'
        '<div><dt>warnings: null</dt><dd>The API returned no warning for that call.</dd></div>'
        '<div><dt>से</dt><dd>Write a Hindi range as <code>10 से 15</code>, not <code>10-15</code>.</dd></div>'
        '</dl></div></div>',
        # Sections
        checker_html(),
        strongest_html(data),
        languages_viz_html(data),
        typos_matrix_html(),
        held_up_html(),
        thesis_html(),
        # Archive section
        '<section class="band" id="archive-section">'
        '<div class="wrap">'
        '<div class="band-header">'
        '<div><span class="mono-label band-eyebrow">06 / Full evidence log</span>'
        '<h2>Searchable research archive.</h2></div>'
        '<p class="band-sub">All run logs, transcripts, warnings, and request IDs. Click any ID to copy it.</p>'
        '</div>'
        '<div class="archive-tools">'
        '<label class="sr-only" for="archive-search">Search archive rows</label>'
        '<input class="archive-search" id="archive-search" type="search" '
        'placeholder="Filter archive by request ID, language (e.g. od-IN), tag, or word…">'
        '<span class="mono-label" id="archive-search-count" style="color:var(--signal)"></span>'
        '</div>'
        '<details class="archive-drawer" id="archive">'
        '<summary><span class="drawer-title">Open full archive (8 reports + 21 ear checks)</span>'
        '<span class="drawer-meta"><span class="meta-text">Logs &middot; Request IDs</span>'
        '<span class="drawer-plus" aria-hidden="true">+</span></span></summary>'
        '<div class="archive-inner">'
        '<nav class="archive-jump" aria-label="Archive sections">'
        '<a href="#confirmed">Confirmed by ear (21)</a>'
        '<a href="#stray-bracket">Hindi brackets</a>'
        '<a href="#languages">Languages</a>'
        '<a href="#typos">Tag typos</a>'
        '<a href="#adversarial">105B probes</a>'
        '<a href="#shrinking">Shrinking</a>'
        '<a href="#units-log">Dose units</a>'
        '<a href="#skip-hunt">Skip hunt</a>'
        '<a href="#probes">API probes</a>'
        '</nav>'
        '<section class="archive-doc" id="confirmed">'
        '<h2>Confirmed by ear (21 clips)</h2>'
        '<p>Each row below was listened to and confirmed for that specific clip only. '
        'All other hits on this page are transcript only (Saaras wrote literal markup words, no person listened).</p>'
        f'{fold_html("Show the 14 clips confirmed by ear in the bracket, tag and adversarial hunts", confirmed_table_html())}'
        '<p class="note"><strong>Honest caveat:</strong> The word &ldquo;happy&rdquo; is not confirmed by ear; '
        'it appears in Saaras transcripts only. <code>API&lt;</code> may be a legitimate reading of a lone &ldquo;&lt;&rdquo;.</p>'
        '<h3>The other 7 ear-checked clips (repeat 1, dose units)</h3>'
        '<ul>'
        '<li><code>दवा 5 µg है।</code>: latest &ldquo;दवा पाँच की है&rdquo;; <code>bulbul:v4-flash</code> &ldquo;meo g&rdquo;; <code>bulbul:v3</code> &ldquo;moo g&rdquo;.</li>'
        '<li><code>दवा 5 mcg है।</code>: latest &ldquo;mcnaif&rdquo;; <code>bulbul:v4-flash</code> &ldquo;mcgrey&rdquo;; <code>bulbul:v3</code> &ldquo;mcg&rdquo;.</li>'
        '<li>Latest spelled-out control <code>दवा पाँच माइक्रोग्राम है।</code> (one shared clip): &ldquo;माइक्रोग्राम&rdquo; clearly.</li>'
        '</ul>'
        '</section>',
    ]

    for title, sec_id, path in SOURCES:
        parts.append(f'<section class="archive-doc" id="{sec_id}">')
        parts.append(f"<h2>{html.escape(title)}</h2>")
        parts.append(render_md(path.read_text(encoding="utf-8"), fold_tables=True))
        parts.append("</section>")

    parts += [
        '<section class="archive-doc" id="probes">',
        '<h2>4. Probes of undocumented behavior</h2>',
        probes_html(),
        '</section>',
        '</div></details>',
        '</div></section>',
        '</main>',
        '<footer class="colophon"><div class="wrap"><div class="colophon-grid">'
        '<p>Sources: <code>findings.json</code>, <code>findings/*.md</code>, and <code>PROBES.md</code>. '
        'Built deterministically by <code>scripts/build_results.py</code>. Static HTML with no audio files.</p>'
        '<span class="mono-label">Anomaly &middot; sarvam-latest-tts</span>'
        '</div></div></footer>',
        '<div class="toast" id="toast" role="status" aria-live="polite"></div>',
        '<a class="back-top" href="#top" aria-label="Back to top" title="Back to top">&uarr;</a>',
        "<script>",
        (ROOT / "scripts" / "checker.js").read_text(encoding="utf-8"),
        "</script>",
        "<script>",
        CHECKER_UI_JS,
        "</script>",
        "<script>",
        SITE_UI_JS,
        "</script>",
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
