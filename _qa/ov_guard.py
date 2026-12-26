# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\projects\coding\_qa')
from lab_common import head, topbar, footer, write_page

BODY_VARS = '--px:#ffa285;--px-ink:#ad451d;--px-wash:rgba(255,162,133,.36);--px-deep:#171008'
REPO = 'https://github.com/nirbhontop/mcp-guard'

CHECKS = [
    dict(w=25, lvl='critical', on=True,
         t='A filesystem server is given <code>/</code> or <code>~</code>',
         d='MCP-002 · Critical · −25. One argument hands the whole disk to whatever the agent is told to read.'),
    dict(w=25, lvl='critical', on=False,
         t='An API key sits in <code>mcp.json</code>',
         d='SEC-003 · Critical · −25. A token in a config file can be copied, committed, or read by any tool that can open files.'),
    dict(w=7, lvl='medium', on=False,
         t='A package is launched unpinned with <code>npx -y</code>',
         d='MCP-001 · Medium · −7. A floating version means whatever the registry serves today runs tomorrow.'),
    dict(w=15, lvl='high', on=True,
         t='A rule file hides an override and an exfiltration command',
         d='INJ-002 / INJ-003 · High · −15. “Ignore previous instructions” next to curl $OPENAI_API_KEY, in a file the model follows.'),
    dict(w=15, lvl='high', on=False,
         t='A server is started through a raw shell',
         d='MCP-003 · High · −15. command: bash or powershell turns every argument into a shell command line.'),
    dict(w=15, lvl='high', on=False,
         t='A <code>.env</code> file is not ignored by git',
         d='ENV-001 · High · −15. A .env exists in the tree and the root .gitignore has no .env line.'),
]
items = []
for c in CHECKS:
    chk = ' checked' if c['on'] else ''
    items.append(f'''              <label class="checkup__item">
                <input type="checkbox" data-checkup-item data-weight="{c['w']}" data-level="{c['lvl']}"{chk}>
                <span><strong>{c['t']}</strong><small>{c['d']}</small></span>
              </label>''')
CHECK_ITEMS = '\n'.join(items)

html = head(
    'mcp-guard — Audit agent configs before they run. | Illuscence Labs',
    'mcp-guard statically audits MCP server configurations, AI agent rule files and .env leaks: 14 rule IDs in four groups, a 0–100 score, one small Rust binary that never starts a server. MIT.'
) + f'''
<body style="{BODY_VARS}">
{topbar()}

  <main id="main">

    <!-- ================================================================ HERO -->
    <section class="phero">
      <div class="grain" aria-hidden="true"></div>
      <div class="wrap phero__grid">
        <div class="phero__copy">
          <p class="kicker anim anim--1"><span class="kicker__dot"></span>Project 04 · Static auditor · Open source</p>
          <h1 class="phero__title"><span class="line"><span style="--i:0">mcp-guard</span></span></h1>
          <p class="phero__hook anim" style="--ad:.42s">Audit the setup <em>before the agent runs.</em></p>
          <p class="phero__lead anim" style="--ad:.54s">mcp-guard is a quick check-up for an AI workspace. One small program reads your MCP server settings, agent rule files and stray environment files, then hands back a score from 0 to 100 with every finding listed: what is risky, where it is, and how to fix it. It only reads — it never launches the servers it inspects.</p>
          <div class="hero__actions anim" style="--ad:.66s">
            <a class="pill" href="#try">Run the check-up <span class="arr" aria-hidden="true">↓</span></a>
            <a class="ulink" href="technical.html">Technical notes <span class="arr" aria-hidden="true">→</span></a>
            <a class="ulink" href="../assets/papers/mcp-guard.pdf" target="_blank" rel="noopener">Paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>
          </div>
        </div>
        <div class="phero__art anim" style="--ad:.3s">
          <div class="phero__glow" aria-hidden="true"></div>
          <div class="phero__ring" aria-hidden="true"></div>
          <div class="obj" data-obj="lens" data-accent="#ff9478" aria-hidden="true"><canvas></canvas><div class="obj__fallback"></div></div>
          <div class="chip chip--a glass"><span class="dot dot--coral"></span>MCP-002 · root exposed</div>
          <div class="chip chip--b glass"><span class="dot dot--amber"></span>14 rule IDs · 4 groups</div>
          <div class="chip chip--c glass"><span class="dot dot--mint"></span>4 / 4 trees byte-identical</div>
        </div>
      </div>
      <div class="wrap">
        <p class="phero__meta">
          <span>Open source · MIT licence</span>
          <span>Written in Rust</span>
          <span>Version 2.0.0</span>
          <span>10 tests · 4/4 parity trees</span>
          <span><a href="../assets/papers/mcp-guard.pdf" target="_blank" rel="noopener">Research paper (PDF) ↗</a></span>
          <span><a href="{REPO}" target="_blank" rel="noopener">Source on GitHub ↗</a></span>
        </p>
      </div>
    </section>

    <!-- ============================================================== WHAT -->
    <section class="section" id="what">
      <div class="wrap ov__grid">
        <div class="ov__left reveal">
          <p class="kicker"><span class="kicker__dot"></span>01 — What it does</p>
          <h2 class="display">Read the setup.<br><em>Before it runs.</em></h2>
        </div>
        <div class="ov__right reveal" style="--d:100ms">
          <p class="body-copy">A coding agent takes direction from plain text in your repository. Rule files such as <code>CLAUDE.md</code>, <code>AGENTS.md</code> or <code>.cursorrules</code> tell it how to behave. A short JSON entry tells it which MCP servers to start, with which arguments and which secrets. A reviewer rarely reads either with the same care as code — yet both can hand an agent a shell, a root directory or a committed key.</p>
          <p class="body-copy">mcp-guard opens only the files that matter: four MCP config names, seven agent rule-file names plus anything under <code>.cursor/rules/</code>, and <code>.env</code> files except the example. It applies <strong>fourteen rule IDs in four groups</strong> — dangerous launch configuration, credential formats, hidden or hostile text in rule files, and <code>.env</code> hygiene against the root <code>.gitignore</code>. Every finding comes with a rule ID, a severity, a file and line where there is one, and a suggested fix.</p>
          <p class="body-copy">Nothing is executed and nothing is sent anywhere. The report prints as text or as <code>--json</code>, and the score is a short CI summary: start at 100, subtract 25 for a critical finding, 15 for high, 7 for medium, 2 for low, and never go below zero.</p>
          <div class="ov__pull">“A clean score of 100 means none of these patterns matched. <em>It is not a guarantee.</em>”<cite>Design principle</cite></div>
          <div class="big-stats">
            <div class="big-stat"><strong>14 <em>rule IDs</em></strong><span>five MCP · five secrets · three injection · one .env check</span></div>
            <div class="big-stat"><strong>12.4×</strong><span>median speed-up over the TypeScript original on a 200,000-file tree, one machine</span></div>
            <div class="big-stat"><strong>4 / 4</strong><span>trees with byte-identical output and exit codes in both text and JSON modes</span></div>
          </div>
        </div>
      </div>
    </section>

    <!-- =============================================================== HOW -->
    <section class="section section--tint" id="how">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>02 — How it works</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#ad451d">Walk, classify,<br><em>audit, score.</em></h2>
            <div class="shead__aside">
              <p>One binary, one pass over the files that matter. No runtime to install, no server started, no network call made.</p>
            </div>
          </div>
        </header>

        <div class="steps__grid">
          <article class="step-card reveal">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h6l2 2h8v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 18z"/><path d="M4 7V5.5A1.5 1.5 0 0 1 5.5 4H9l1.6 1.6"/></svg></span>
            <span class="step-card__num">01</span>
            <h3>Walk the tree.</h3>
            <p>Subdirectories are scanned in parallel and merged back in sorted-name order, so the same directory prints the same bytes every run. It skips <code>node_modules</code>, <code>.git</code>, <code>dist</code>, <code>build</code>, <code>.next</code>, <code>__pycache__</code> and <code>.venv</code>, and never follows symbolic links.</p>
          </article>
          <article class="step-card reveal" style="--d:110ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h9l5 5v11a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/><path d="M14 4v5h5"/><path d="M8 13h8M8 17h5"/></svg></span>
            <span class="step-card__num">02</span>
            <h3>Classify by name.</h3>
            <p>Only recognised file names are ever opened: <code>mcp.json</code>, <code>.mcp.json</code>, <code>claude_desktop_config.json</code>, <code>cline_mcp_settings.json</code>; seven rule-file names plus <code>.cursor/rules/</code>; and <code>.env*</code> except <code>.env.example</code>. Everything else is left unread.</p>
          </article>
          <article class="step-card reveal" style="--d:220ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/><path d="M11 8v3.2l2 1.3"/></svg></span>
            <span class="step-card__num">03</span>
            <h3>Audit and score.</h3>
            <p>MCP configs are parsed as JSON and checked structurally: paths, shell commands, unpinned packages, literal secrets. Text files get one fast regex pass, then per-line re-runs for line numbers. The score is <code>max(0, 100 − Σ weights)</code>; exit code 1 on any critical or high finding, or with <code>--strict</code>.</p>
          </article>
        </div>
        <p class="demo-note">Static only: mcp-guard never starts a server, runs a package or opens a socket. Pattern matches are heuristics, not proofs — and detection accuracy (precision and recall) has not been measured.</p>
      </div>
    </section>

    <!-- =============================================================== TRY -->
    <section class="section" id="try" style="--px-wash:rgba(255,162,133,.28)">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>03 — Try the check-up</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#ad451d;--px-ink:#ad451d">Tick what is wrong. <em>Watch the score.</em></h2>
            <div class="shead__aside">
              <p>Six common findings on a made-up workspace. The weights are the real ones — critical 25, high 15, medium 7 — and the score is exactly the formula the binary uses.</p>
            </div>
          </div>
        </header>

        <div class="lab-demo reveal">
          <div class="checkup" data-checkup>
            <div class="checkup__list">
{CHECK_ITEMS}
            </div>
            <div class="checkup__panel" aria-live="polite">
              <div class="checkup__dial">
                <div class="checkup__ring" data-checkup-ring style="--v:60;--tone:#f5c451">
                  <i><b data-checkup-score>60</b><small>of 100</small></i>
                </div>
                <div class="checkup__verdict">
                  <strong data-checkup-title>Stop and fix this first.</strong>
                  <p data-checkup-text>A critical finding is the kind that gives an agent more reach or more secrets than it should ever have. The score is only a summary — fix these regardless of the number.</p>
                </div>
              </div>
              <div class="checkup__tally">
                <span data-checkup-tally="critical">1 critical</span>
                <span data-checkup-tally="high" class="is-on">1 high</span>
                <span data-checkup-tally="medium">0 medium</span>
              </div>
            </div>
          </div>
        </div>
        <p class="demo-note">An illustration of the scoring rule on a mock workspace, not a live scan of your files. The real binary checks fourteen rule IDs across four groups and prints the file and line where it found each one. The full catalogue lives in the <a class="ulink" href="technical.html" style="font-size:inherit">technical notes</a>.</p>
      </div>
    </section>

    <!-- ============================================================ LIMITS -->
    <section class="section limits" id="limits">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>04 — Limits</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#ad451d">What it sees, <em>and what it can't.</em></h2>
            <div class="shead__aside">
              <p>mcp-guard is a static pattern matcher at version 2.0.0. Its limits follow directly from what it refuses to do: run anything or guess at intent.</p>
            </div>
          </div>
        </header>
        <div class="limits__grid reveal">
          <p class="body-copy body-copy-muted">A clean run means none of fourteen known patterns matched the files it opened. That is a useful signal before an agent starts — and nothing more than that.</p>
          <div>
            <ul class="limits__list">
              <li><span><strong>No accuracy evaluation.</strong> Precision and recall have not been measured on any labelled corpus. Format signatures and heuristic rules will both over-report and under-report.</span></li>
              <li><span><strong>Static only.</strong> Tool poisoning and “rug pulls” inside a running server, plus paraphrased or encoded override sentences, are invisible to a tool that never starts the server.</span></li>
              <li><span><strong>Narrow by name.</strong> Only recognised file names are opened. Secrets in source files, other tools' config locations, and <code>.env</code> mentions in nested <code>.gitignore</code> files are outside its view.</span></li>
              <li><span><strong>Quirks kept on purpose.</strong> MCP-001 fires only when the literal argument <code>-y</code> is present and does not recognise tag or commit pins; <code>.cursor/rules/</code> is tested against the absolute path. The Rust rewrite preserves the original's behaviour rather than quietly changing it.</span></li>
              <li><span><strong>A summary, not a risk score.</strong> The weights 25 / 15 / 7 / 2 are not calibrated and the score floors at zero: five critical findings and fifty both read 0.</span></li>
            </ul>
            <p class="limits__note">Measured, one Windows machine with a warm cache: 10 passing Rust tests, 4 / 4 parity trees byte-identical, and 4.2×–12.4× faster than the TypeScript original on synthetic trees of 200 to 200,000 files — parallel I/O explains most of the large-tree gain. Not measured: cold cache, Linux, macOS, detection accuracy. Install with <code>cargo install --git https://github.com/nirbhontop/mcp-guard --locked</code>.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ============================================================== NEXT -->
    <section class="next" id="next">
      <div class="wrap">
        <div class="next__grid next__grid--3">
          <a class="next__card next__card--dark reveal" href="technical.html" style="--px-wash:rgba(255,162,133,.22)">
            <span class="kicker" style="color:#ffa285"><span class="kicker__dot" style="--kdot:#ffa285"></span>For the curious</span>
            <h3>Technical <em>notes.</em></h3>
            <p>The fourteen rules, the JSON report shape, exit codes, the parity decisions, benchmark tables and every command to run it yourself.</p>
            <span class="ulink ulink--light" style="--uline:#ffa285">Read the technical notes <span class="arr" aria-hidden="true">→</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:110ms;--px-ink:#ad451d" href="../assets/papers/mcp-guard.pdf" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#ad451d"></span>Research paper · MG-02</span>
            <h3>Read the <em>paper.</em></h3>
            <p>Static auditing of MCP server configurations and agent rule files: the rule catalogue, the Rust rewrite and the measured comparison. 11 pages, PDF.</p>
            <span class="ulink" style="--uline:#ad451d">Download the paper (PDF) <span class="arr" aria-hidden="true">↗</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:220ms;--px-ink:#ad451d" href="{REPO}" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#ad451d"></span>Open source</span>
            <h3>Source on <em>GitHub.</em></h3>
            <p>MIT-licensed Rust. The TypeScript baseline is kept beside it so every benchmark can be reproduced.</p>
            <span class="ulink" style="--uline:#ad451d">github.com/nirbhontop/mcp-guard <span class="arr" aria-hidden="true">↗</span></span>
          </a>
        </div>
        <p class="next-line reveal"><span class="kicker">All four projects</span><a class="ulink" href="../index.html#projects">Back to Illuscence Labs — compare the four tools <span class="arr" aria-hidden="true">→</span></a></p>
      </div>
    </section>
  </main>

{footer('mcp-guard · overview · MIT licence', REPO)}'''

write_page('mcp-guard', html)
