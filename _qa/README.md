# `_qa` — tests, generators and paper pipeline

Everything in this folder is development tooling for the five Illuscence Labs
sites. None of it is deployed. The scripts were written against Windows with
Python 3.15, Node 26 and Google Chrome installed at the standard path; paths
such as `E:\projects\coding\...` appear in a few generators and are easy to
adjust for another machine.

## Test suite

The Playwright tests use `playwright-core` with the locally installed Chrome
(`C:/Program Files/Google/Chrome/Application/chrome.exe`). Install the one
dependency first:

```powershell
cd _qa
npm install
```

Start local static servers on the ports the tests expect (the lab root on
4173, the project sites on 4174–4177):

```powershell
python -m http.server 4173 --bind 127.0.0.1   # repo root (lab)
python -m http.server 4174 --bind 127.0.0.1   # sites\q-sentinel
python -m http.server 4175 --bind 127.0.0.1   # sites\mcp-canary
python -m http.server 4176 --bind 127.0.0.1   # sites\mcp-provenance-protocol
python -m http.server 4177 --bind 127.0.0.1   # sites\mcp-guard
```

Then from `_qa/`:

| Command | Purpose | Expected |
|---|---|---|
| `node newtab-test.mjs` | Link-policy attributes on all 9 pages plus click-through navigation across the five sites (external hosts are stubbed, so it runs offline) | `RESULT pass=35 fail=0` |
| `node live-smoke.mjs` | End-to-end smoke test against the live Vercel production URLs (needs network) | `RESULT pass=38 fail=0` |
| `node interact.mjs` | Interactive demos: q-sentinel gate (6 scenarios), mcp-canary detector (7 caught presets, case-insensitive option, 3 miss presets), MPP lineage DAG (5 states), mcp-guard check-up (6 items / score / tallies), plus PDF HTTP checks | all `PASS`, `no JS errors` |
| `node lab-qa.mjs <prefix> desktop /path [more paths]` | Layout QA: full-page scroll, horizontal overflow, reveals, broken images, WebGL fallback, console/page errors; writes `_qa/<prefix>__...png` screenshots. Set `QA_BASE` to target a different port. | `overflow=0`, `unrevealed=0`, `no console errors` |
| `node lab-qa.mjs <prefix> mobile /path` | Same at 390×844 | same |
| `python verify_live.py` | Crawls every live page, local asset, cross-site link and PDF on the five production domains | all 200, `RESULT PASS` |
| `python check_split.py` | Static check: local files exist, no `../` leaks, link attributes match the policy | `bad: none` on every page |
| `python pdf_bounds.py` | US Letter page boxes, 1-inch text margins, footer = centred page number | `bad blocks 0` for all four PDFs |
| `python pdfpeek.py <pdf> <prefix> 1,2,3` | Rasterise PDF pages to `_qa/<prefix>_pNN.png` for inspection | PNG files |

Notes:

- Chrome with software WebGL prints `GPU stall due to ReadPixels` warnings in
  the console; `lab-qa.mjs` lists them but they are not page errors.
- The mcp-guard score counts up over 420 ms — `interact.mjs` waits 1.1 s
  before reading it, so a shorter wait can show a transient intermediate value.
- `lab-qa.mjs` and the earlier `il-qa.mjs` predate the split and take paths
  relative to `QA_BASE`; for a project site set e.g.
  `$env:QA_BASE='http://127.0.0.1:4174'` and request `/index.html` and
  `/technical.html`.
- `newtab-test.mjs`, `interact.mjs` and `verify_live.py` have been updated for
  the five-site split.

## Site tooling

| Script | Role |
|---|---|
| `newtab_links.py` | The link policy: classify every `<a href>` and apply `target="_blank" rel="noopener noreferrer"` to external URLs and PDFs, strip it from internal links, leave `#hash` and `mailto:` alone. Importable (`normalize_html`, `classify`) and runnable over a tree. |
| `split_sites.py` | Rebuilds `sites/*` and the stripped lab root from the pre-split monolith backup in `_qa/site_pre_split/` (a local backup, not committed). Keeps `.vercel/` links. Changes old `../` links into local assets, cross-site absolute URLs or lab links. |
| `lab_common.py` | Shared head/topbar/footer chrome for the overview generators; `write_page()` now writes to `sites/<project>/index.html` and runs `transform_project` so regenerated pages match the deployed link policy. |
| `ov_qs.py`, `ov_canary.py`, `ov_mpp.py`, `ov_guard.py` | Sources for the four project overview pages (`python ov_qs.py`, …). |
| `rechrome.py` | Adds the technical-notes CSS, nav entries, paper links and the closing "short version or the paper" CTA; on already-chromed pages it only normalises links. |
| `update_counts.py` | One-off script that updated paper page counts and sizes across the homepage, overview pages and generators after the PDF restyle. |
| `inspect_all.py`, `render_new.py`, `check_split.py` | Small helpers used while checking the PDFs and the split links. |

## Paper pipeline (`papers/`)

The research papers are plain HTML fragments rendered to US Letter PDF by
headless Chrome and finished with PyMuPDF. See the root README for the layout
spec. Workflow:

```powershell
cd papers
python build_canary.py     # -> ../../sites/mcp-canary/assets/papers/mcp-canary.pdf
python build_mpp.py        # -> ../../sites/mcp-provenance-protocol/assets/papers/mcp-provenance-protocol.pdf
python build_guard.py      # -> ../../sites/mcp-guard/assets/papers/mcp-guard.pdf
python build_all.py        # runs all three
```

- `paper.css` — the print stylesheet (US Letter, 1 in margins, Times New Roman
  body, numbered sections, booktabs tables, monochrome SVG figures, Courier
  code, `#0000cc` links, centred footer page number).
- `paper_common.py` — document wrapper (`<article class="paper">`), Chrome
  render call, page numbering (Times-Roman 10 pt at y≈752 pt) and PDF metadata.
- `render.mjs` — the Node/Chrome print launcher (`node render.mjs <in.html> <out.pdf>`),
  US Letter with 1-inch margins and no Chrome header/footer.
- `assemble.py` — joins `*_1..4.html` fragments into one document.
- `unify_fragments.py` — one-time normalisation pass: wraps title blocks,
  numbers sections 1–9, moves table captions above tables, converts bar fills
  to grayscale, recolours SVGs and switches SVG text to Times New Roman.
- `move_fig.py` — helper for moving figure blocks.
- `canary_*.html`, `mpp_*.html`, `guard_*.html` — normalised manuscript
  fragments.
- `_v1_backup/` — copies of the pre-restyle fragments, CSS, common module and
  build scripts, kept so the restyle can be audited or re-run.
- `reference/qs_print.css` — the print CSS extracted from the q-sentinel
  website that served as the style target.

`_qa/papers/out/` holds temporary assembled HTML and is git-ignored.
`q-sentinel.pdf` is the reference paper (24 pages, US Letter) and is copied
into `sites/q-sentinel/assets/papers/q-sentinel.pdf` rather than rebuilt here.

## Not committed

Screenshots, PNG page previews, PDF scratch renders, reference image rips,
`node_modules/`, `__pycache__/`, the assembled `papers/out/` HTML and the
pre-split monolith backup (`_qa/site_pre_split/`) are local artefacts and are
excluded by `.gitignore`.
