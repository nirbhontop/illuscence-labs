# Illuscence Labs

**Making agent traffic visible.**

Illuscence Labs is an independent, home-run security lab building open-source
tools for the layer where AI agents call tools. This repository is the source
for the Illuscence Labs homepage and for the four standalone project websites —
each with a plain-language overview, technical notes, and a research paper PDF —
plus the paper build pipeline and the QA scripts that verify all five sites.

**Live lab:** <https://illuscence-labs.vercel.app>

---

## The four projects

| Project | What it does | Live site | Source | Paper |
|---|---|---|---|---|
| **q-sentinel** `v0.5.0` · MIT · Rust | A local policy gate between an agent and its MCP servers. Every JSON-RPC request must carry a valid signature, a fresh nonce, an allowed tool and a non-downgraded TLS connection; anything ambiguous fails closed. | [q-sentinel-mcp.vercel.app](https://q-sentinel-mcp.vercel.app) | [nirbhontop/q-sentinel](https://github.com/nirbhontop/q-sentinel) | 24 pages · 0.8 MB |
| **mcp-canary** `v0.3.0` · MIT · Rust | A real MCP decoy server that hands out fake, unique secrets, and a transparent stdio monitor that catches a canary leaving the agent — plain, encoded or split — into a hash-chained evidence log. | [mcp-canary.vercel.app](https://mcp-canary.vercel.app) | [nirbhontop/mcp-canary](https://github.com/nirbhontop/mcp-canary) | 13 pages · 0.3 MB |
| **MCP Provenance Protocol** `v0.1.0` · Apache-2.0 · Rust + TypeScript | Signed, content-addressed, multi-parent data lineage for MCP tool chains. An envelope names its inputs and output, commits to content with BLAKE3/SHA-256 digests, and verifies the whole derivation DAG along six explicit axes. | [mcp-provenance-protocol.vercel.app](https://mcp-provenance-protocol.vercel.app) | [nirbhontop/mcp-provenance-protocol](https://github.com/nirbhontop/mcp-provenance-protocol) | 12 pages · 0.3 MB |
| **mcp-guard** `v2.0.0` · MIT · Rust | A static auditor for MCP server configurations and agent rule files. It checks 14 rule IDs, reports what it can prove, and replaces the Node implementation with a Rust binary measured against it. | [mcp-guard-one.vercel.app](https://mcp-guard-one.vercel.app) | [nirbhontop/mcp-guard](https://github.com/nirbhontop/mcp-guard) | 11 pages · 0.3 MB |

Every project site is a separate Vercel deployment with its own domain-like
project URL. The four papers are rebuilt from source in `_qa/papers/` and are
served from each project's own site.

---

## The live sites

Each site has the same structure:

- `/` — the plain-language overview: what it does, how it works, an interactive
  explanation, what it does not cover, and the headline evidence.
- `/technical.html` — the deeper engineering notes: data formats, pipeline,
  measurements, limits and the full research paper link.
- `/assets/papers/<name>.pdf` — the research paper PDF.

### Illuscence Labs — <https://illuscence-labs.vercel.app>

The editorial home of the lab. It carries the hero ("Making agent traffic
visible."), the four-project index, "How it fits" (where each tool sits in the
agent traffic path), the research-paper shelf, the lab note, and contact links.
Project cards and paper cards link out to the project sites in a new tab. The
lab site itself holds only its homepage; it is what this repository's root
deploys when linked to Vercel.

### q-sentinel — <https://q-sentinel-mcp.vercel.app>

*Enforce policy on agent traffic.* Field report QS-05.

- **Threat it addresses:** an agent or a compromised client sending unsigned,
  replayed, downgraded or out-of-policy tool calls.
- **Mechanism:** envelope v2, strict request parsing, key allow-listing, tool
  grants, durable nonce replay guard, TLS downgrade refusal, and
  `allow_classical_fallback = false` by default. A refusal is logged.
- **Measured:** 167 automated tests passing on Linux and Windows; ML-DSA
  signature verification measured at 46 µs on Linux CI (104–153 µs on the
  Windows test machine); single timings, not a throughput claim.
- **Limits stated on the site:** it only guards MCP JSON-RPC over HTTP; it is
  not a host firewall; v0.5.0 has not had an independent security audit.

### mcp-canary — <https://mcp-canary.vercel.app>

*Plant a fake secret. Know the moment it leaves.*

- **Mechanism:** a real MCP decoy server handing out unique fake secrets; a
  transparent stdio monitor; deterministic layered detection across JSON
  strings, URL encoding, base64, escapes, Unicode normalisation, whitespace and
  fragments; a hash-chained evidence log with append and verify operations.
- **Measured (documented on the site):** 162 automated tests, zero failures;
  54 of 68 planted leaks caught in its own corpus, 14 documented misses
  (20.6 %), 52 clean or near-miss messages left quiet; 0 false positives on
  20,000 synthetic samples. Throughput on the Windows laptop: 56.3–70.0 MiB/s
  exact matching versus 3.8–4.1 MiB/s layered; Linux CI: 263.0 versus
  10.4 MiB/s. Evidence append 10.9–12.1 ms on Windows; verifying a 1,000-record
  log 44.6–47.1 ms. A 304-message session adds +48.5 ms versus 19.5 ms
  (~29 ms overhead). The 0.2.0 audit recorded 18 findings before the 0.3.0
  work.
- **Limits stated on the site:** the corpus is its own; misses are listed
  rather than hidden; detection is deterministic pattern matching, not a model.

### MCP Provenance Protocol — <https://mcp-provenance-protocol.vercel.app>

*Prove how an answer was put together.*

- **Mechanism:** a signed, content-addressed, multi-parent data-lineage
  envelope. Canonical JSON (JCS), BLAKE3/SHA-256 digests, Ed25519 detached JWS
  with RFC 7638 key ids. Six verification axes: integrity, authenticity, trust,
  freshness, completeness, consistency.
- **Measured:** 80 tests (68 Rust + 12 TypeScript), six crates plus an
  independent TypeScript SDK, six shared cross-language conformance vector
  files. Benchmarks over 20,000 iterations: sign 69.3 µs median, verify-auth
  117.7 µs, verify-integrity 6.0 µs, BLAKE3 0.4 µs. Wire sizes: 136 B content,
  387 B signed view, 648 B envelope (512 B overhead). The worked DAG example has
  5 objects, 5 edges and 1 multi-parent merge; five adversarial scenarios are
  shown. Limits: 10,000 nodes, 100,000 edges, depth 1,000, 100 parents,
  256 KiB envelope cap, 16 MiB content cap. Anchor commit `dbf2fed`.
- **Limits stated on the site:** no reference middleware, no SCITT
  compatibility claim, no discovery protocol, no fuzzing results and no graph
  benchmarks are claimed; post-quantum signatures are reserved for a later
  version. Protocol v0.1.0.

### mcp-guard — <https://mcp-guard-one.vercel.app>

*Audit agent configs before they run.*

- **Mechanism:** a static auditor for MCP server configurations and agent rule
  files. 14 rule IDs across critical/high/medium/low severity; weights 25, 15, 7
  and 2; score is `max(0, 100 − Σ weights)`; exit codes distinguish clean,
  findings and errors.
- **Measured on Windows 11 (Intel Core i7-13650HX, 20 logical CPUs, Node
  v26.13.0), median wall-clock of 30 interleaved runs after 3 warm-ups:**
  200 files 126.5 → 30.2 ms (4.2×), 20,000 files 762.0 → 81.9 ms (9.3×),
  200,000 files 4,805.7 → 387.8 ms (12.4×), and this repository including
  `target/` 91.3 → 18.6 ms (4.9×). A first, single-threaded Rust build measured
  about 2.3× on the 20,000- and 200,000-file trees; running the walk and audit
  in parallel on rayon raised it to 9.3× and 12.4×, so most of the large-tree
  gain is parallel I/O.
- **Limits stated on the site:** mcp-guard's detection accuracy has not been
  measured; these numbers compare speed on the same inputs, not fidelity.

---

## Repository layout

```text
.
├── index.html                  # Illuscence Labs homepage (repo root = lab site)
├── assets/                     # lab-only CSS, JS and brand assets
│   ├── brand/                  #   favicon.svg, lockup-light.png
│   ├── css/lab.css             #   the editorial design system
│   └── js/                     #   lab.js (behaviour), objects.js (WebGL)
├── vercel.json                 # static config for the lab Vercel project
├── .vercelignore               # keeps sites/ and _qa/ out of the lab deployment
├── sites/
│   ├── README.md               # deployment notes for the four project sites
│   ├── q-sentinel/             # index.html, technical.html, assets/, vercel.json
│   ├── mcp-canary/
│   ├── mcp-provenance-protocol/
│   └── mcp-guard/
└── _qa/
    ├── README.md               # how to run the tests and tools
    ├── lab-qa.mjs              # layout / console / overflow / WebGL QA
    ├── interact.mjs            # interactive demo tests + PDF checks
    ├── newtab-test.mjs         # link policy + cross-site navigation (35 checks)
    ├── live-smoke.mjs          # end-to-end smoke test against live Vercel URLs
    ├── verify_live.py          # crawls every page, asset and cross-site link
    ├── check_split.py          # static check of local links and link attributes
    ├── pdf_bounds.py           # PDF page size, margins and page-number checks
    ├── split_sites.py          # rebuilds sites/* from the pre-split backup
    ├── newtab_links.py         # link policy normaliser (HTML + runtime twin)
    ├── lab_common.py, ov_*.py  # overview page generators
    ├── rechrome.py             # technical-notes CTA/styling pass
    ├── update_counts.py        # keeps page counts on the site truthful
    └── papers/                 # paper sources, print CSS and build pipeline
```

Every folder under `sites/` is self-contained: HTML, all CSS and JS it needs, a
favicon and its paper PDF. Nothing in a project site loads from another site's
origin (apart from Google Fonts and links the reader can click).

---

## How the sites are built

### Design system

The lab homepage and the four project overviews share an editorial system:

- **Type:** Instrument Serif for display headlines, Newsreader for editorial
  body copy, Manrope for interface text, IBM Plex Mono for code and labels.
- **Palette:** warm paper backgrounds, ink-green text, and a per-project accent
  (`mint` for q-sentinel, `amber` for mcp-canary, `periwinkle` for MPP, `coral`
  for mcp-guard).
- **Motion:** scroll reveals, count-ups, and a WebGL object per project
  (gate, canary, lineage links, lens) that degrades to a CSS fallback when
  WebGL is unavailable. `prefers-reduced-motion` is respected.
- **Accessibility:** skip link, visible focus styles, semantic landmarks,
  ARIA state on interactive demos, keyboard-operable menus and toggles.
- **No tracking, no email gate:** reading the papers does not require a form,
  an account or an email address.

### Link policy

The rule is deliberately simple:

| Link kind | Behaviour |
|---|---|
| External URLs (`http://`, `https://`, `//`) and absolute links to another one of the five sites | Open in a new tab with `rel="noopener noreferrer"` |
| Paper PDFs (local `*.pdf` or absolute `.pdf` URLs) | Open in a new tab with `rel="noopener noreferrer"` |
| Links to another page on the same site, in-page `#fragment` jumps, `mailto:` | Stay in the same tab |

This is enforced in three places: statically in the HTML, at runtime by
`syncLinkTarget()` in `assets/js/lab.js` and `assets/js/site.js`, and during
regeneration by `_qa/newtab_links.py` / `_qa/split_sites.py`.

### From one site to five

The site was originally one folder with the four projects nested underneath.
It was then split into five standalone sites:

- The lab homepage now lives at the repository root and links to the project
  sites with absolute URLs.
- Each project lives in `sites/<project>/`. Links back to the lab or to a
  sibling project are absolute URLs (new tab); links to its own overview,
  technical notes, in-page sections and PDF are relative (same tab).
- `_qa/split_sites.py` performs this transformation deterministically from the
  pre-split monolith backup kept locally in `_qa/site_pre_split/` (not
  committed). The output is checked by `_qa/check_split.py`.

---

## Research papers

Each project has a paper written in the same plain academic format as
`q-sentinel-paper.pdf`:

- US Letter (612 × 792 pt), 1-inch margins.
- Times New Roman title block, author line, centred date, bold "Abstract" and
  10 pt justified abstract.
- Numbered sections 1–9, Times New Roman body at 10.8 pt, justified with
  1.25 line height.
- Booktabs-style tables (top/bottom rules, caption above the table).
- Monochrome/grayscale SVG line drawings and bar charts with bordered figure
  boxes and captions below the figure.
- Plain Courier code blocks; link colour `#0000cc`; reference list with `[n]`
  hanging indents.
- Centred Times-Roman page number at the foot of each page; no running header
  or footer; PDF metadata title/author/subject/keywords stamped after render.

| Paper | File inside its site | Pages | Size | Bytes |
|---|---|---|---|---|
| q-sentinel — *Fail-closed enforcement for signed MCP JSON-RPC traffic with q-sentinel* (Field report QS-05) | `sites/q-sentinel/assets/papers/q-sentinel.pdf` | 24 | 0.8 MB | 824,509 |
| mcp-canary — *Canary tokens for MCP agents: detecting planted-secret exfiltration across encodings and message fragments* | `sites/mcp-canary/assets/papers/mcp-canary.pdf` | 13 | 0.3 MB | 290,320 |
| MCP Provenance Protocol — *Signed, content-addressed multi-parent data lineage for MCP tool chains* | `sites/mcp-provenance-protocol/assets/papers/mcp-provenance-protocol.pdf` | 12 | 0.3 MB | 258,421 |
| mcp-guard — *mcp-guard: Static auditing of MCP server configurations and agent rule files* | `sites/mcp-guard/assets/papers/mcp-guard.pdf` | 11 | 0.3 MB | 273,440 |

### Paper build pipeline

The papers are not hand-exported from a word processor. Each paper is four
HTML fragments rendered by headless Google Chrome and finished with PyMuPDF:

```text
_qa/papers/
├── paper.css               # plain academic print stylesheet
├── paper_common.py         # wraps fragments in <article class="paper">, renders via Chrome,
│                           # stamps centred page numbers and PDF metadata
├── render.mjs              # Chrome print-to-PDF launcher (US Letter, 1 in margins, no header/footer)
├── assemble.py             # joins the four fragments into one document
├── build_all.py            # runs all three paper builds in sequence
├── build_canary.py / build_guard.py / build_mpp.py
├── unify_fragments.py      # one-time normalisation pass (titles, numbering, captions above tables,
│                           # grayscale bars, SVG colour and font normalisation)
├── canary_1..4.html        # manuscript fragments (intro, mechanism, evaluation, limits/refs)
├── mpp_1..4.html
├── guard_1..4.html
└── _v1_backup/             # pre-restyle copies of every fragment and build script
```

To rebuild the three built papers (q-sentinel's PDF is the reference file and
is updated by copying the new reference):

```powershell
cd _qa\papers
python build_canary.py
python build_mpp.py
python build_guard.py
```

The rebuilt PDFs land directly in `sites/<project>/assets/papers/`. The sizes
on the lab homepage cards and the page counts on the overview and technical
pages are kept in sync (see `_qa/update_counts.py`).

### Honest limits

The sites state limits as plainly as they state results, and this README keeps
them:

- **q-sentinel** is a single-maintainer v0.5.0 project without an independent
  security audit; its latency numbers are single timings and it only covers
  MCP JSON-RPC traffic passing through it.
- **mcp-canary** measures against its own 68-case corpus; 14 misses are kept on
  purpose and listed; detection is deterministic pattern matching.
- **MCP Provenance Protocol** does not claim a reference middleware, SCITT
  compatibility, peer discovery, fuzz results or graph benchmarks; the
  post-quantum signature slot is reserved.
- **mcp-guard** has not measured detection accuracy; benchmark numbers are
  wall-clock medians on one Windows 11 machine (Intel i7-13650HX, Node
  v26.13.0, 30 interleaved runs after 3 warm-ups).
- The benchmarks and limits above are summaries; the papers and the project
  repositories are the source of truth.

---

## Verification and QA

All five sites are checked locally and the four project sites plus the lab are
checked live after deployment. The scripts live in `_qa/` and are listed with
usage in [`_qa/README.md`](_qa/README.md).

### What each test covers

| Script | What it checks |
|---|---|
| `_qa/lab-qa.mjs` | Loads pages in Playwright/Chrome at 1440×900 or 390×844 (`QA_BASE` overrides the port), scrolls through the whole page, and fails on horizontal overflow, unrevealed scroll elements, broken images, a WebGL object falling back to CSS, console errors or page errors. Saves desktop/mobile screenshots. |
| `_qa/interact.mjs` | Drives every interactive demo: the q-sentinel gate (6 scenarios), the mcp-canary leak detector (7 caught presets, case-insensitive option, 3 default-miss presets), the MPP lineage DAG (5 states), the mcp-guard check-up (6 items, score floors and tallies), and checks every paper PDF returns `200 application/pdf` from its own site (33 checks). |
| `_qa/newtab-test.mjs` | Walks all 9 pages to verify the link policy attribute-by-attribute (35 checks), then clicks through the lab → project, project ↔ technical, project → lab, project → sibling, in-page jumps, external links, and dynamically inserted anchors to confirm what opens a new tab and what stays in the same tab. External hosts are stubbed so it runs offline. |
| `_qa/live-smoke.mjs` | Runs against the live Vercel URLs: loads all five homes and the four technical pages, verifies the WebGL objects draw, checks there is no horizontal overflow, confirms the lab → q-sentinel card opens the q-sentinel site in a new tab and that its Technical notes link stays in the tab, HEADs every live paper PDF, and fails on any real console error (38 checks). |
| `_qa/verify_live.py` | Crawls both pages of each project site plus the lab home, follows every same-site asset, link and cross-site Vercel link, and reports any non-200 response. |
| `_qa/check_split.py` | Static audit of the split sites: every local `href`/`src` exists on disk, no `../` references escape a site, external/PDF anchors carry `target="_blank"` and `rel="noopener noreferrer"`, internal anchors carry no `target` or `rel`. |
| `_qa/pdf_bounds.py` | Opens all four PDFs with PyMuPDF and verifies US Letter page boxes, that text blocks stay inside 1-inch margins, and that footer text is only the centred page number. |
| `_qa/pdfpeek.py` | Renders selected PDF pages to PNG in `_qa/<prefix>_pNN.png` for visual inspection. |

### Results at hand-off (26 December 2026)

- `node _qa/newtab-test.mjs` → **PASS 35 / FAIL 0**.
- `node _qa/live-smoke.mjs` → **PASS 38 / FAIL 0**.
- `node _qa/interact.mjs` → all interaction and PDF checks pass, no JS errors.
- `python _qa/verify_live.py` → **65 unique URLs checked, 0 broken** across
  the five production domains.
- `python _qa/check_split.py` → every page's local files exist and every
  anchor follows the link policy.
- `python _qa/pdf_bounds.py` → q-sentinel 24 p / 824,509 B, mcp-canary 13 p /
  290,320 B, MCP Provenance Protocol 12 p / 258,421 B, mcp-guard 11 p /
  273,440 B; **0 bad text blocks**.
- `node _qa/lab-qa.mjs` on every page → overflow 0, all reveals shown, all
  images loaded, all WebGL objects render, no console/page errors other than
  Chrome's expected software-GL `GPU stall due to ReadPixels` warnings.

Two test-behaviour notes worth knowing: with software GL, Chrome prints
`GPU stall due to ReadPixels` warnings which are not page errors; and the
mcp-guard score counts up over 420 ms, so `interact.mjs` waits 1.1 s before
reading the score.

---

## Local preview

The QA scripts expect the lab on port 4173 and the project sites on 4174–4177.
Start a static server in each folder (five terminals, or background jobs):

```powershell
python -m http.server 4173 --bind 127.0.0.1   # in the repo root (lab site)
python -m http.server 4174 --bind 127.0.0.1   # in sites\q-sentinel
python -m http.server 4175 --bind 127.0.0.1   # in sites\mcp-canary
python -m http.server 4176 --bind 127.0.0.1   # in sites\mcp-provenance-protocol
python -m http.server 4177 --bind 127.0.0.1   # in sites\mcp-guard
```

Then open <http://127.0.0.1:4173/>. Links between sites point at the
production `*.vercel.app` URLs, so local preview of one site does not require
the other four.

For Playwright-based tests, install the single dev dependency (Chrome must be
installed at the standard Windows path):

```powershell
cd _qa
npm install
node newtab-test.mjs
```

---

## Deployment on Vercel

Each of the five sites is a static Vercel project with its own production URL:

| Folder | Vercel project | Production URL |
|---|---|---|
| repository root | `illuscence-labs` | https://illuscence-labs.vercel.app |
| `sites/q-sentinel/` | `q-sentinel` | https://q-sentinel-mcp.vercel.app |
| `sites/mcp-canary/` | `mcp-canary` | https://mcp-canary.vercel.app |
| `sites/mcp-provenance-protocol/` | `mcp-provenance-protocol` | https://mcp-provenance-protocol.vercel.app |
| `sites/mcp-guard/` | `mcp-guard` | https://mcp-guard-one.vercel.app |

Every site has a small `vercel.json` (`framework: null`, empty build and
install commands) so Vercel serves it as static files without trying to detect
a framework. The project links in each `.vercel/project.json` are local
machine state and are git-ignored.

From a fresh clone, link each folder once and deploy:

```powershell
$vc = 'C:\Users\LEGION\AppData\Roaming\npm\node_modules\vercel\dist\vc.js'  # or just `vercel`
vercel link --yes --project illuscence-labs --cwd .
vercel link --yes --project q-sentinel --cwd sites\q-sentinel
vercel link --yes --project mcp-canary --cwd sites\mcp-canary
vercel link --yes --project mcp-provenance-protocol --cwd sites\mcp-provenance-protocol
vercel link --yes --project mcp-guard --cwd sites\mcp-guard

vercel deploy --prod --yes --cwd .
vercel deploy --prod --yes --cwd sites\q-sentinel
vercel deploy --prod --yes --cwd sites\mcp-canary
vercel deploy --prod --yes --cwd sites\mcp-provenance-protocol
vercel deploy --prod --yes --cwd sites\mcp-guard
```

The lab root's `.vercelignore` excludes `sites/`, `_qa/`, README and
`.gitattributes`, so connecting the repository root to the `illuscence-labs`
project would deploy only the homepage and its assets.

### A note on the old Git hookups

When the project sites were moved to their own Vercel projects, the existing
projects remained Git-connected to the source repositories (`q-sentinel` →
`website` branch of `nirbhontop/q-sentinel`; `mcp-canary`, `mcp-guard` and
`mcp-provenance-protocol` → their `main` branches). A push to those branches
can make Vercel redeploy the old in-repo site over the deployment made from
this repository. If this repository should be the only source of truth,
disconnect the Git integration in each Vercel project's settings first.

---

## Credits

Designed, built and written by **Nirbhaya Shiwakoti** ([nirbh](https://github.com/nirbhontop)) at Illuscence Labs, Nepal.

- GitHub: <https://github.com/nirbhontop>
- Email: <nirbhontop@gmail.com>
- Discord: <https://discord.com/users/1242864721967845387>

All four projects are open source under MIT (q-sentinel, mcp-canary,
mcp-guard) or Apache-2.0 (MCP Provenance Protocol); see each repository's
LICENSE file for the exact terms.
