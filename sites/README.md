# Standalone project sites

The four project websites are self-contained static sites, each deployed to
its own Vercel project and linked to the Illuscence Labs homepage at the
repository root.

| Folder | Vercel project | Production URL | Pages |
|---|---|---|---|
| `q-sentinel/` | `q-sentinel` | https://q-sentinel-mcp.vercel.app | `/`, `/technical.html`, `assets/papers/q-sentinel.pdf` |
| `mcp-canary/` | `mcp-canary` | https://mcp-canary.vercel.app | `/`, `/technical.html`, `assets/papers/mcp-canary.pdf` |
| `mcp-provenance-protocol/` | `mcp-provenance-protocol` | https://mcp-provenance-protocol.vercel.app | `/`, `/technical.html`, `assets/papers/mcp-provenance-protocol.pdf` |
| `mcp-guard/` | `mcp-guard` | https://mcp-guard-one.vercel.app | `/`, `/technical.html`, `assets/papers/mcp-guard.pdf` |

Each folder contains `index.html`, `technical.html`, `vercel.json`, its paper
PDF, and its own copies of the CSS, JavaScript, and favicon it needs. Nothing
in a project site loads assets from another site.

## Links

- Overview ↔ technical notes, in-page section jumps, and the project's own
  paper PDF are handled per the site-wide link policy: internal pages stay in
  the same tab, PDFs open in a new tab.
- Links to the lab site (`https://illuscence-labs.vercel.app/...`) and to
  sibling project sites are absolute URLs and open in a new tab with
  `rel="noopener noreferrer"`.
- The topbar brand always goes back to the lab site in a new tab; the footer
  "Projects" column lists the four sites (own link stays in the tab, the other
  three open in a new tab).

## Local preview

Serve each folder on its own port (the QA scripts in `../_qa/` expect 4173 for
the lab root and 4174–4177 for these four folders):

```powershell
python -m http.server 4174 --bind 127.0.0.1   # in sites\q-sentinel
python -m http.server 4175 --bind 127.0.0.1   # in sites\mcp-canary
python -m http.server 4176 --bind 127.0.0.1   # in sites\mcp-provenance-protocol
python -m http.server 4177 --bind 127.0.0.1   # in sites\mcp-guard
```

## Deploy

Every folder has a `vercel.json` that pins it to static hosting (no framework,
no build step). From a fresh clone:

```powershell
vercel link --yes --project q-sentinel --cwd sites\q-sentinel
vercel deploy --prod --yes --cwd sites\q-sentinel
```

Repeat with `mcp-canary`, `mcp-provenance-protocol`, and `mcp-guard`. The
local `.vercel/` project links created by `vercel link` are git-ignored.

## Source of truth

The prose on these pages is generated/updated from the tooling in `../_qa/`:

- `../_qa/ov_<project>.py` + `../_qa/lab_common.py` build the overview pages.
- `../_qa/rechrome.py` holds the technical-notes CTA / styling pass.
- `../_qa/papers/` builds the paper PDFs that land in
  `<project>/assets/papers/`.
- `../_qa/update_counts.py` keeps page counts in sync with the PDFs.

### Note on the old Git hookups

The four project Vercel projects are still connected to their GitHub source
repositories (`q-sentinel` → `website` branch; the others → `main`). Pushing
to those repositories can make Vercel redeploy the older in-repo site over the
deployment made from this folder. Disconnect the Git integration in each
Vercel project's settings if these folders should be the only source of truth.
