# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\projects\coding\_qa')
from lab_common import head, topbar, footer, write_page, OUT
import io

BODY_VARS = '--px:#7cf2b0;--px-ink:#0a7a4d;--px-wash:rgba(124,242,176,.34);--px-deep:#0a1511'
REPO = 'https://github.com/nirbhontop/q-sentinel'

CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'

html = head(
    'q-sentinel — The bouncer at the door of every tool call | Illuscence Labs',
    'q-sentinel sits between an AI agent and the tools it calls, checking every request against your policy before anything reaches a server. Open source, MIT, written in Rust.'
) + f'''
<body style="{BODY_VARS}">
{topbar()}

  <main id="main">

    <!-- ================================================================ HERO -->
    <section class="phero">
      <div class="grain" aria-hidden="true"></div>
      <div class="wrap phero__grid">
        <div class="phero__copy">
          <p class="kicker anim anim--1"><span class="kicker__dot"></span>Project 01 · Policy gate · Open source</p>
          <h1 class="phero__title"><span class="line"><span>q-sentinel</span></span></h1>
          <p class="phero__hook anim" style="--ad:.42s">The bouncer at the door <em>of every tool call.</em></p>
          <p class="phero__lead anim" style="--ad:.54s">q-sentinel sits between an AI agent and the servers it calls. Every request has to prove it belongs before it is passed along: a real signature, a key you trust, a tool that key is allowed to use, a request never seen before, and a connection that stayed secure. If a check fails, the answer is no — and the refusal is written down.</p>
          <div class="hero__actions anim" style="--ad:.66s">
            <a class="pill" href="#try">Try the gate <span class="arr" aria-hidden="true">↓</span></a>
            <a class="ulink" href="technical.html">Technical notes <span class="arr" aria-hidden="true">→</span></a>
            <a class="ulink" href="../assets/papers/q-sentinel.pdf" target="_blank" rel="noopener">Paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>
          </div>
        </div>
        <div class="phero__art anim" style="--ad:.3s">
          <div class="phero__glow" aria-hidden="true"></div>
          <div class="phero__ring" aria-hidden="true"></div>
          <div class="obj" data-obj="gate" data-accent="#6fe6a6" aria-hidden="true"><canvas></canvas><div class="obj__fallback"></div></div>
          <div class="chip chip--a glass"><span class="dot dot--mint"></span>signed &amp; fresh</div>
          <div class="chip chip--b glass"><span class="dot dot--red"></span>override refused</div>
          <div class="chip chip--c glass"><span class="dot dot--mint"></span>tool granted</div>
        </div>
      </div>
      <div class="wrap">
        <p class="phero__meta">
          <span>Open source · MIT licence</span>
          <span>Written in Rust</span>
          <span>Version 0.5.0</span>
          <span><a href="../assets/papers/q-sentinel.pdf" target="_blank" rel="noopener">Research paper (PDF) ↗</a></span>
          <span><a href="{REPO}" target="_blank" rel="noopener">Source on GitHub ↗</a></span>
        </p>
      </div>
    </section>

    <!-- ============================================================== WHAT -->
    <section class="section" id="what">
      <div class="wrap ov__grid">
        <div class="ov__left reveal">
          <p class="kicker"><span class="kicker__dot"></span>01 — What it does</p>
          <h2 class="display">A closed door,<br><em>not a suggestion.</em></h2>
        </div>
        <div class="ov__right reveal" style="--d:100ms">
          <p class="body-copy">Most agent stacks simply trust the path between an agent and its tools. q-sentinel doesn't. It is a local proxy: the program sending a request signs it with a private key, and q-sentinel checks that signature against a policy you wrote before anything is forwarded.</p>
          <p class="body-copy">The policy says which keys exist, which tools each key may call, which file paths are out of bounds and how old a request is allowed to be. A request that tries to switch verification off, reuses an old signature, asks for a tool outside its grant, or lets the connection drop to older encryption never reaches the server.</p>
          <p class="body-copy">And it is built to <strong>fail closed</strong>. When something is ambiguous, broken or simply not understood, the answer is no. The boring outcome, on purpose: a refusal you can read in the log, never a quiet exception.</p>
          <div class="ov__pull">“A refusal you can read in the log is worth more than a request you <em>hope</em> was fine.”<cite>Design rule</cite></div>
          <div class="big-stats">
            <div class="big-stat"><strong><span data-count="167">167</span></strong><span>automated tests passing, on Linux and Windows</span></div>
            <div class="big-stat"><strong>46 <em>µs</em></strong><span>to verify one request's signature</span></div>
            <div class="big-stat"><strong>0</strong><span>silent retries when an upstream reply is unclear</span></div>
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
            <h2 class="display" style="--hl:#0a7a4d">Three moves,<br><em>in order.</em></h2>
            <div class="shead__aside">
              <p>Every request walks the same path. Cheap, obvious checks come first; policy comes after identity is proven — so nobody gets to poke at your rules with a malformed request.</p>
            </div>
          </div>
        </header>

        <div class="steps__grid">
          <article class="step-card reveal">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M4 12h10M4 17h7"/><path d="M17 15l2.2 2.2L23 13.4" transform="translate(-2.5 -1.5)"/></svg></span>
            <span class="step-card__num">01</span>
            <h3>Turn away the obvious fakes first.</h3>
            <p>Oversized bodies, override headers, strange request framing and odd web addresses are refused before any cryptography runs. There is no point doing expensive maths for a request that is already misbehaving.</p>
          </article>
          <article class="step-card reveal" style="--d:110ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8.5" cy="14.5" r="4"/><path d="M11.6 11.4L20 3M16 7l3 3M13.5 9.5l2 2"/></svg></span>
            <span class="step-card__num">02</span>
            <h3>Verify one signer, one signature, one moment.</h3>
            <p>The key must be one you enrolled, its signature must cover the whole request, and the request must carry a one-time code never accepted before. Revoked keys lose here, even when the signature itself is genuine.</p>
          </article>
          <article class="step-card reveal" style="--d:220ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 4H6.5A2.5 2.5 0 004 6.5v11A2.5 2.5 0 006.5 20H9"/><path d="M15 4h2.5A2.5 2.5 0 0120 6.5v11a2.5 2.5 0 01-2.5 2.5H15"/><path d="M8.5 12h7"/></svg></span>
            <span class="step-card__num">03</span>
            <h3>Check the grant — and remember it.</h3>
            <p>Only then does the method or tool have to sit inside that key's grants. Accepted requests are written down durably before anyone sees an answer, so the same signed request can never be used twice.</p>
          </article>
        </div>
        <p class="demo-note">Upstream connections are checked at the same time: if a server only offers a weaker TLS group than the policy allows, q-sentinel refuses to forward the request rather than quietly falling back.</p>
      </div>
    </section>

    <!-- =============================================================== TRY -->
    <section class="section" id="try" style="--px-wash:rgba(124,242,176,.26)">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot" style="--kdot:#12905c"></span>03 — Try the gate</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#0a7a4d;--px-ink:#0a7a4d">Six requests arrive <em>at the door.</em></h2>
            <div class="shead__aside">
              <p>Pick one and watch the same five checks run in order. A failure stops everything after it — nothing gets a second chance.</p>
            </div>
          </div>
        </header>

        <div class="lab-demo reveal" data-gate>
          <div class="gate">
            <div class="gate__scenarios" role="group" aria-label="Request scenarios">
              <button class="gate-btn is-active" type="button" data-gate-btn="valid" aria-pressed="true" style="--dot:#12905c"><span class="dot"></span><span><strong>A normal request</strong><small>Signed, allowed, never seen before</small></span></button>
              <button class="gate-btn" type="button" data-gate-btn="override" aria-pressed="false" style="--dot:#e0553e"><span class="dot"></span><span><strong>Tries to skip verification</strong><small>An override header asking for a free pass</small></span></button>
              <button class="gate-btn" type="button" data-gate-btn="revoked" aria-pressed="false" style="--dot:#e0553e"><span class="dot"></span><span><strong>Signed with a revoked key</strong><small>A real signature from a retired key</small></span></button>
              <button class="gate-btn" type="button" data-gate-btn="replay" aria-pressed="false" style="--dot:#e0553e"><span class="dot"></span><span><strong>Replays an old request</strong><small>The same signed request, a second time</small></span></button>
              <button class="gate-btn" type="button" data-gate-btn="tool" aria-pressed="false" style="--dot:#e0553e"><span class="dot"></span><span><strong>Asks for a forbidden tool</strong><small>A valid key, a tool outside its grant</small></span></button>
              <button class="gate-btn" type="button" data-gate-btn="downgrade" aria-pressed="false" style="--dot:#d19616"><span class="dot"></span><span><strong>The server offers older TLS</strong><small>The policy requires a stronger connection</small></span></button>
            </div>
            <div class="gate__stage">
              <div class="gate__verdict" data-gate-verdict data-tone="ok">
                <span class="gate__stamp" data-gate-stamp>Allowed</span>
                <p data-gate-blurb></p>
              </div>
              <ol class="gate__steps" data-gate-steps aria-live="polite"></ol>
              <p class="gate__note" data-gate-note></p>
            </div>
          </div>
        </div>
        <p class="demo-note">A plain-language illustration of the documented pipeline, not the running binary. Status codes, error names, policy fields and timing tables live in the <a class="ulink" href="technical.html#enforce" style="font-size:inherit">technical notes</a>.</p>
      </div>
    </section>

    <!-- ============================================================ LIMITS -->
    <section class="section limits" id="limits">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>04 — Limits</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#0a7a4d">What it won't do <em>for you.</em></h2>
            <div class="shead__aside">
              <p>q-sentinel is one layer of a defence, not the whole of it. Knowing where it stops is as useful as knowing what it catches.</p>
            </div>
          </div>
        </header>
        <div class="limits__grid reveal">
          <p class="body-copy body-copy-muted">It guards one specific road: tool calls spoken to MCP servers over HTTP. It is not a firewall for your machine, and it has no opinion about whether a request the policy allows is a good idea.</p>
          <ul class="limits__list">
            <li><span><strong>Not every kind of traffic.</strong> It only guards MCP JSON-RPC calls over HTTP. Other protocols, other ports and traffic that bypasses the proxy are outside its view.</span></li>
            <li><span><strong>It checks rules, not intentions.</strong> If your policy grants a tool, q-sentinel lets the call through — it does not judge whether the agent should be using it.</span></li>
            <li><span><strong>Local by default.</strong> It listens on loopback only; exposing it to a network is not a supported mode.</span></li>
            <li><span><strong>Young and single-maintainer.</strong> Version 0.5.0 has not had an independent security audit. Tested on Linux and Windows; the usual “no warranty” applies.</span></li>
          </ul>
        </div>
      </div>
    </section>

    <!-- ============================================================== NEXT -->
    <section class="next" id="next">
      <div class="wrap">
        <div class="next__grid next__grid--3">
          <a class="next__card next__card--dark reveal" href="technical.html">
            <span class="kicker" style="color:var(--mint)"><span class="kicker__dot" style="--kdot:#7cf2b0"></span>For the curious</span>
            <h3>Technical <em>notes.</em></h3>
            <p>Policy fields, error names, the managed mode, benchmark tables, architecture and every command you need to run it yourself.</p>
            <span class="ulink ulink--light" style="--uline:#7cf2b0">Read the technical notes <span class="arr" aria-hidden="true">→</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:110ms;--px-ink:#0a7a4d" href="../assets/papers/q-sentinel.pdf" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#12905c"></span>Research paper · QS-05</span>
            <h3>Read the <em>paper.</em></h3>
            <p>Fail-closed enforcement for signed MCP JSON-RPC traffic: envelope v2, strict parsing, replay protection, post-quantum TLS and the audited gate. 24 pages, PDF.</p>
            <span class="ulink" style="--uline:#12905c">Download the paper (PDF) <span class="arr" aria-hidden="true">↗</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:220ms" href="{REPO}" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#12905c"></span>Open source</span>
            <h3>Source on <em>GitHub.</em></h3>
            <p>MIT-licensed Rust. Read the code, open an issue, or send a pull request — it is all public.</p>
            <span class="ulink" style="--uline:#12905c">github.com/nirbhontop/q-sentinel <span class="arr" aria-hidden="true">↗</span></span>
          </a>
        </div>
        <p class="next-line reveal"><span class="kicker">Next project</span><a class="ulink" href="../mcp-canary/index.html">mcp-canary — catch the leak your agent didn't mean <span class="arr" aria-hidden="true">→</span></a></p>
      </div>
    </section>
  </main>

{footer('q-sentinel · overview · MIT licence', REPO)}'''

html = html.replace('<h1 class="phero__title"><span class="line"><span>q-sentinel</span></span></h1>',
                    '<h1 class="phero__title"><span class="line"><span style="--i:0">q-sentinel</span></span></h1>')
write_page('q-sentinel', html)
