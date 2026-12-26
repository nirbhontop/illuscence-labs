# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\projects\coding\_qa')
from lab_common import head, topbar, footer, write_page

BODY_VARS = '--px:#f5c451;--px-ink:#8c6005;--px-wash:rgba(245,196,81,.36);--px-deep:#17120a'
REPO = 'https://github.com/nirbhontop/mcp-canary'

PRESETS = [
    ('plain', 'Plain'),
    ('base64', 'Base64'),
    ('escape', r'\u escapes'),
    ('html', 'HTML entities'),
    ('url', 'URL-encoded'),
    ('zero', 'Zero-width'),
    ('spaces', 'Spaced out'),
    ('lower', 'Lower-case'),
    ('reversed', 'Reversed'),
    ('paraphrase', 'Paraphrased'),
]
chips = []
for key, label in PRESETS:
    active = ' is-active' if key == 'plain' else ''
    pressed = 'true' if key == 'plain' else 'false'
    chips.append(
        f'<button class="leak-chip{active}" type="button" data-leak-preset="{key}" aria-pressed="{pressed}">{label}</button>'
    )
CHIPS = '\n              '.join(chips)

html = head(
    'mcp-canary — Plant a fake secret. Know the moment it leaves. | Illuscence Labs',
    'mcp-canary plants canary tokens — fake keys that exist only to be stolen — and watches every message between your AI agent and its MCP tools for them. Plain, encoded or split. Local, Rust, MIT.'
) + f'''
<body style="{BODY_VARS}">
{topbar()}

  <main id="main">

    <!-- ================================================================ HERO -->
    <section class="phero">
      <div class="grain" aria-hidden="true"></div>
      <div class="wrap phero__grid">
        <div class="phero__copy">
          <p class="kicker anim anim--1"><span class="kicker__dot"></span>Project 02 · Leak detection · Open source</p>
          <h1 class="phero__title"><span class="line"><span style="--i:0">mcp-canary</span></span></h1>
          <p class="phero__hook anim" style="--ad:.42s">Plant a fake secret. Know the moment <em>it leaves.</em></p>
          <p class="phero__lead anim" style="--ad:.54s">mcp-canary is a tripwire for AI agents. It plants canary tokens — fake keys and passwords that exist only to be stolen — gives them to your agent, and watches every message between that agent and its tools. If a planted value slips out, plain or wrapped in an encoding, the monitor records what was sent, where, and when. Nothing ever leaves your machine.</p>
          <div class="hero__actions anim" style="--ad:.66s">
            <a class="pill" href="#try">Try the detector <span class="arr" aria-hidden="true">↓</span></a>
            <a class="ulink" href="technical.html">Technical notes <span class="arr" aria-hidden="true">→</span></a>
            <a class="ulink" href="../assets/papers/mcp-canary.pdf" target="_blank" rel="noopener">Paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>
          </div>
        </div>
        <div class="phero__art anim" style="--ad:.3s">
          <div class="phero__glow" aria-hidden="true"></div>
          <div class="phero__ring" aria-hidden="true"></div>
          <div class="obj" data-obj="canary" data-accent="#f7c04a" aria-hidden="true"><canvas></canvas><div class="obj__fallback"></div></div>
          <div class="chip chip--a glass"><span class="dot dot--mint"></span>caught · hidden in Base64</div>
          <div class="chip chip--b glass"><span class="dot dot--mint"></span>caught · split across messages</div>
          <div class="chip chip--c glass"><span class="dot dot--amber"></span>missed · paraphrased</div>
        </div>
      </div>
      <div class="wrap">
        <p class="phero__meta">
          <span>Open source · MIT licence</span>
          <span>Written in Rust</span>
          <span>Version 0.3.0</span>
          <span>162 tests · 0 failed</span>
          <span><a href="../assets/papers/mcp-canary.pdf" target="_blank" rel="noopener">Research paper (PDF) ↗</a></span>
          <span><a href="{REPO}" target="_blank" rel="noopener">Source on GitHub ↗</a></span>
        </p>
      </div>
    </section>

    <!-- ============================================================== WHAT -->
    <section class="section" id="what">
      <div class="wrap ov__grid">
        <div class="ov__left reveal">
          <p class="kicker"><span class="kicker__dot"></span>01 — What it does</p>
          <h2 class="display">A tripwire,<br><em>not a filter.</em></h2>
        </div>
        <div class="ov__right reveal" style="--d:100ms">
          <p class="body-copy">When an agent leaks something, it rarely announces it. A canary token is a secret with no other purpose than to be stolen: a fake API key, a decoy password, a unique string that should never appear anywhere outside the place it was planted. If it turns up in outbound text, you know something carrying it walked out — and you know at once.</p>
          <p class="body-copy">mcp-canary ships the whole setup. A real MCP decoy server hands out the bait. A transparent proxy sits between your agent and its real tools, copying every JSON-RPC message as it passes. A layered detector looks for every planted value in the places an agent — or an attacker — might try to hide it: Base64, \\u escapes, HTML entities, URL encoding, invisible characters, or pieces split across fields and recent messages.</p>
          <p class="body-copy">Matches go into a <strong>hash-chained evidence log</strong>. Blocking and redaction are opt-in, and everything runs locally: no cloud, no model, no network calls.</p>
          <div class="ov__pull">“A canary doesn't stop a leak. It tells you the moment one <em>happens.</em>”<cite>Design idea</cite></div>
          <div class="big-stats">
            <div class="big-stat"><strong><span data-count="162">162</span></strong><span>automated tests passing, zero failures</span></div>
            <div class="big-stat"><strong>0</strong><span>network calls or telemetry, ever</span></div>
            <div class="big-stat"><strong>54 <em>of 68</em></strong><span>planted leaks caught in its own test corpus</span></div>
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
            <h2 class="display" style="--hl:#8c6005">From bait to alert,<br><em>in three steps.</em></h2>
            <div class="shead__aside">
              <p>Plant something worth stealing, watch the only road out of the agent, and record what tries to take it. Nothing to configure on the network, no account, no cloud.</p>
            </div>
          </div>
        </header>

        <div class="steps__grid">
          <article class="step-card reveal">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><circle cx="12" cy="12" r="4.2"/></svg></span>
            <span class="step-card__num">01</span>
            <h3>Plant the bait.</h3>
            <p>The decoy MCP server behaves like a real one and answers tool calls with unique, unguessable canary values. They are worth nothing to you — and everything to anyone trying to exfiltrate data.</p>
          </article>
          <article class="step-card reveal" style="--d:110ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h5l2.4-5 3.2 10 2.4-5H21"/></svg></span>
            <span class="step-card__num">02</span>
            <h3>Watch the wire.</h3>
            <p>Point the agent at the transparent stdio proxy instead of the real server. Every line is forwarded unchanged, byte for byte, while a copy is queued for analysis. Analysis stays off the hot path.</p>
          </article>
          <article class="step-card reveal" style="--d:220ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 2.8v5.4c0 4.5-2.8 7.7-7 9.8-4.2-2.1-7-5.3-7-9.8V5.8L12 3z"/><circle cx="12" cy="11.5" r="2.2"/><path d="M12 13.7V16"/></svg></span>
            <span class="step-card__num">03</span>
            <h3>Decode, match, record.</h3>
            <p>The detector undoes the documented disguises in layers and looks for every planted value. A hit lands in the evidence log with message, tool, direction and time — each entry chained to the last.</p>
          </article>
        </div>
        <p class="demo-note">Out of the box mcp-canary is an observer: traffic is forwarded unchanged. Blocking and redaction are opt-in and only stop what the recogniser actually finds.</p>
      </div>
    </section>

    <!-- =============================================================== TRY -->
    <section class="section" id="try" style="--px-wash:rgba(245,196,81,.26)">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>03 — Try the detector</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#8c6005;--px-ink:#8c6005">A planted secret, <em>dressed up.</em></h2>
            <div class="shead__aside">
              <p>Pick a disguise for the same planted value. The monitor knows a fixed list of encodings and splits — and nothing else. Watch which ones get past it.</p>
            </div>
          </div>
        </header>

        <div class="lab-demo reveal" data-leak>
          <div class="leak">
            <div class="leak__left">
              <div class="leak__presets" role="group" aria-label="How the value is disguised">
              {CHIPS}
              </div>
              <label class="leak__toggle"><input type="checkbox" data-leak-case> Compare case-insensitively (--case-insensitive)</label>
              <div class="leak__bubble">
                <small>Tool arguments · about to leave the agent</small>
                <div class="leak__text" data-leak-text>token=CANARY-7F3A9C2E4B1D8A60F5E2C9D1B7A34E88</div>
                <p class="leak__what" data-leak-what>A normal tool message. Nothing is disguised.</p>
              </div>
            </div>
            <div class="leak__right">
              <div class="leak__verdict" data-leak-verdict data-tone="caught">
                <div class="leak__stamp"><i aria-hidden="true"></i><span data-leak-stamp>Caught</span></div>
                <p class="leak__how" data-leak-how>The planted value appears in the message exactly as it was planted — an exact match.</p>
                <div class="leak__chain" data-leak-chain aria-label="What the monitor did"></div>
                <div class="leak__facts">
                  <div><small>Planted value</small><strong data-leak-value>CANARY-7F3A9C2E4B1D8A60F5E2C9D1B7A34E88</strong></div>
                  <div><small>What the monitor saw</small><strong data-leak-saw>token=CANARY-7F3A9C2E4B1D8A60F5E2C9D1B7A34E88</strong></div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <p class="demo-note">A plain-language illustration on a made-up canary value, not the running binary. The full table of recognised transforms, the pipeline stages and the evidence format live in the <a class="ulink" href="technical.html" style="font-size:inherit">technical notes</a>.</p>
      </div>
    </section>

    <!-- ============================================================ LIMITS -->
    <section class="section limits" id="limits">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>04 — Limits</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#8c6005">What it sees, <em>and what it misses.</em></h2>
            <div class="shead__aside">
              <p>Every unsupported transformation below is a corpus case the tests require to stay undetected, so this list cannot silently drift from the code.</p>
            </div>
          </div>
        </header>
        <div class="limits__grid reveal">
          <p class="body-copy body-copy-muted">A canary is a tripwire, not a data-loss filter. It knows the values you planted and the disguises its detector can undo. Everything else passes without a sound.</p>
          <div>
            <ul class="limits__list">
              <li><span><strong>A tripwire, not a DLP.</strong> It catches canary values you planted. It cannot recognise a real secret you never planted, or judge whether a message is sensitive.</span></li>
              <li><span><strong>Known disguises only.</strong> Plain text, up to three nested layers of escapes, Base64, HTML entities and URL encoding, invisible and fullwidth characters, and fragments across fields or recent messages are recognised. Hex, Base32, ROT13, gzip, reversed text, homoglyphs and paraphrases are not.</span></li>
              <li><span><strong>54 of 68.</strong> The corpus catches 54 planted leaks and misses 14 on purpose; 52 clean or near-miss messages stay quiet. A canary has a recognisable CANARY- shape, so anyone who knows the detector is in use can avoid it.</span></li>
              <li><span><strong>stdio only.</strong> HTTP and SSE MCP transports are not monitored; the design notes live in docs/STREAMABLE_HTTP.md.</span></li>
              <li><span><strong>Tamper-evident, not tamper-proof.</strong> A local admin, or anyone who can read the manifest, is outside the threat model. Keep .canary/ out of public repositories.</span></li>
            </ul>
            <p class="limits__note">A leak exits with code 2 from scan; a tampered evidence log exits with code 3 from verify-events. Everything measured: 162 / 162 tests passing, 0 failed.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ============================================================== NEXT -->
    <section class="next" id="next">
      <div class="wrap">
        <div class="next__grid next__grid--3">
          <a class="next__card next__card--dark reveal" href="technical.html" style="--px-wash:rgba(245,196,81,.22)">
            <span class="kicker" style="color:#f5c451"><span class="kicker__dot" style="--kdot:#f5c451"></span>For the curious</span>
            <h3>Technical <em>notes.</em></h3>
            <p>Detector transforms, the pipeline stages, the evidence log, exit codes, the corpus table and every command you need to run it yourself.</p>
            <span class="ulink ulink--light" style="--uline:#f5c451">Read the technical notes <span class="arr" aria-hidden="true">→</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:110ms;--px-ink:#8c6005" href="../assets/papers/mcp-canary.pdf" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#c28a12"></span>Research paper · CN-03</span>
            <h3>Read the <em>paper.</em></h3>
            <p>Canary tokens for MCP agents: detecting planted-secret exfiltration across encodings and message fragments. 13 pages, PDF.</p>
            <span class="ulink" style="--uline:#8c6005">Download the paper (PDF) <span class="arr" aria-hidden="true">↗</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:220ms;--px-ink:#8c6005" href="{REPO}" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#c28a12"></span>Open source</span>
            <h3>Source on <em>GitHub.</em></h3>
            <p>MIT-licensed Rust. Read the detector, run the corpus, or open an issue — it is all public.</p>
            <span class="ulink" style="--uline:#8c6005">github.com/nirbhontop/mcp-canary <span class="arr" aria-hidden="true">↗</span></span>
          </a>
        </div>
        <p class="next-line reveal"><span class="kicker">Next project</span><a class="ulink" href="../mcp-provenance-protocol/index.html">MCP Provenance Protocol — prove how an answer was put together <span class="arr" aria-hidden="true">→</span></a></p>
      </div>
    </section>
  </main>

{footer('mcp-canary · overview · MIT licence', REPO)}'''

write_page('mcp-canary', html)
