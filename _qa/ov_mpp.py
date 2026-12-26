# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\projects\coding\_qa')
from lab_common import head, topbar, footer, write_page

BODY_VARS = '--px:#a7b8ff;--px-ink:#3a4fc0;--px-wash:rgba(167,184,255,.44);--px-deep:#0b0f24'
REPO = 'https://github.com/nirbhontop/mcp-provenance-protocol'

html = head(
    'MCP Provenance Protocol — Prove how an answer was put together | Illuscence Labs',
    'MCP Provenance Protocol (MPP) records how a result was assembled across independent MCP servers: signed, content-addressed envelopes, a multi-parent graph and a six-axis verdict. Open specification, Rust and TypeScript, Apache-2.0.'
) + f'''
<body style="{BODY_VARS}">
{topbar()}

  <main id="main">

    <!-- ================================================================ HERO -->
    <section class="phero">
      <div class="grain" aria-hidden="true"></div>
      <div class="wrap phero__grid">
        <div class="phero__copy">
          <p class="kicker anim anim--1"><span class="kicker__dot"></span>Project 03 · Provenance · Open protocol</p>
          <h1 class="phero__title phero__title--long"><span class="line"><span style="--i:0">MCP</span></span> <span class="line"><span style="--i:1">Provenance</span></span> <span class="line"><span style="--i:2"><em>Protocol.</em></span></span></h1>
          <p class="phero__hook anim" style="--ad:.42s">Show your work. <em>Let anyone check it.</em></p>
          <p class="phero__lead anim" style="--ad:.54s">MCP Provenance Protocol is a shared way for independent tools to record how they reached an answer. Every step wraps what it received and what it produced in a signed, content-addressed envelope. Later, anyone can follow those envelopes backwards — without trusting the servers, without re-running the work, and with every missing piece shown as an explicit gap.</p>
          <div class="hero__actions anim" style="--ad:.66s">
            <a class="pill" href="#try">Try the verdict <span class="arr" aria-hidden="true">↓</span></a>
            <a class="ulink" href="technical.html">Technical notes <span class="arr" aria-hidden="true">→</span></a>
            <a class="ulink" href="../assets/papers/mcp-provenance-protocol.pdf" target="_blank" rel="noopener">Paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>
          </div>
        </div>
        <div class="phero__art anim" style="--ad:.3s">
          <div class="phero__glow" aria-hidden="true"></div>
          <div class="phero__ring" aria-hidden="true"></div>
          <div class="obj" data-obj="links" data-accent="#8fa3ff" aria-hidden="true"><canvas></canvas><div class="obj__fallback"></div></div>
          <div class="chip chip--a glass"><span class="dot dot--peri"></span>envelope signed</div>
          <div class="chip chip--b glass"><span class="dot dot--mint"></span>parent digest matches</div>
          <div class="chip chip--c glass"><span class="dot dot--amber"></span>gap recorded</div>
        </div>
      </div>
      <div class="wrap">
        <p class="phero__meta">
          <span>Open source · Apache-2.0</span>
          <span>Rust + TypeScript</span>
          <span>Version 0.1.0</span>
          <span>80 tests · 2 implementations</span>
          <span><a href="../assets/papers/mcp-provenance-protocol.pdf" target="_blank" rel="noopener">Research paper (PDF) ↗</a></span>
          <span><a href="{REPO}" target="_blank" rel="noopener">Source on GitHub ↗</a></span>
        </p>
      </div>
    </section>

    <!-- ============================================================== WHAT -->
    <section class="section" id="what">
      <div class="wrap ov__grid">
        <div class="ov__left reveal">
          <p class="kicker"><span class="kicker__dot"></span>01 — What it does</p>
          <h2 class="display">Logs remember calls.<br><em>They don't prove lineage.</em></h2>
        </div>
        <div class="ov__right reveal" style="--d:100ms">
          <p class="body-copy">A log can tell you a tool was called. It cannot show how a final answer was assembled from everything that came before it — or whether each input really was what someone later claims. Once two or three independent servers feed one agent, trust has to travel with the data.</p>
          <p class="body-copy">MPP gives every step a small, portable record. An envelope names its inputs and its output, commits to the exact content with a digest, and is signed by the step that produced it. Because envelopes point to their parents by digest, they form a graph: one that can branch, merge two sources into a single report, and be checked offline without asking any server to run again.</p>
          <p class="body-copy">A verifier then answers six questions on <strong>separate axes</strong>: are the digests intact, are the signatures real, are the signers trusted by policy, is the claim fresh, is anything missing, and does every child have exactly one parent set. It reports what it can prove — and nothing more.</p>
          <div class="ov__pull">“A signature over a lie is still a valid signature. MPP proves who asserted what — <em>not that it is true.</em>”<cite>Design principle</cite></div>
          <div class="big-stats">
            <div class="big-stat"><strong>6 <em>axes</em></strong><span>integrity · authenticity · trust · freshness · completeness · consistency</span></div>
            <div class="big-stat"><strong><span data-count="80">80</span></strong><span>tests across two implementations: 68 Rust, 12 TypeScript</span></div>
            <div class="big-stat"><strong>T0–T2</strong><span>trust tiers assigned to keys by the verifier's policy</span></div>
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
            <h2 class="display" style="--hl:#3a4fc0">Envelope, graph,<br><em>verdict.</em></h2>
            <div class="shead__aside">
              <p>Three layers, each useful on its own: verify one record, follow a whole graph, then ask your policy what to make of the keys that signed it.</p>
            </div>
          </div>
        </header>

        <div class="steps__grid">
          <article class="step-card reveal">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="14" rx="3"/><path d="M8 10h8M8 14h5"/></svg></span>
            <span class="step-card__num">01</span>
            <h3>Sign every step.</h3>
            <p>An envelope names the step that produced it, its inputs and its output, commits to the content with a digest, and is signed by that step's key. Canonical JSON makes the bytes exact; the signature makes them attributable.</p>
          </article>
          <article class="step-card reveal" style="--d:110ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="5.5" cy="7" r="2.5"/><circle cx="5.5" cy="17" r="2.5"/><circle cx="18.5" cy="12" r="2.7"/><path d="M8 8.2l8 2.8M8 15.8l8-2.8"/></svg></span>
            <span class="step-card__num">02</span>
            <h3>Follow the parents.</h3>
            <p>Envelopes point to their parents by digest. A merge simply lists both sources. A missing parent stays in the graph as an explicit gap; two envelopes claiming different parentage for the same child fail consistency.</p>
          </article>
          <article class="step-card reveal" style="--d:220ms">
            <span class="step-card__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12l5 5L20 6"/><path d="M4 19h9"/></svg></span>
            <span class="step-card__num">03</span>
            <h3>Read the six axes.</h3>
            <p>Integrity, authenticity, trust, freshness, completeness and consistency are reported separately — never collapsed into one opaque score. A genuine signature from a revoked key still fails trust.</p>
          </article>
        </div>
        <p class="demo-note">MPP is a composition protocol: it builds on Ed25519 signatures, JCS canonical JSON, BLAKE3 digests, JWS envelopes and W3C PROV vocabulary, and invents no new cryptographic primitives.</p>
      </div>
    </section>

    <!-- =============================================================== TRY -->
    <section class="section" id="try" style="--px-wash:rgba(167,184,255,.3)">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>03 — Try the verdict</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#3a4fc0;--px-ink:#3a4fc0">Break the chain, <em>watch the verdict.</em></h2>
            <div class="shead__aside">
              <p>A small lineage: two sources, three derived steps, one final report. Pick a failure mode and watch which of the six axes moves — and which stay untouched.</p>
            </div>
          </div>
        </header>

        <div class="dag-demo reveal" data-dag-demo>
          <div class="dag-demo__canvas">
            <div class="dag-demo__bar">
              <span class="dag-demo__legend">Lineage · GitHub issue + Jira ticket → final report</span>
              <span class="dag-pill" data-dag-pill data-tone="ok">intact · verified</span>
            </div>
            <div class="dag-scroll">
              <svg class="dag-svg" viewBox="0 0 680 330" role="img" aria-label="Provenance graph: a GitHub Issue feeds a Classifier, then Priority, then Merger, then Final Report. A Jira Ticket also feeds Merger, and the merger's key is shown separately.">
                <text class="edge-label" x="18" y="16">SOURCE ENVELOPES · T0</text>
                <text class="edge-label" x="186" y="16">DERIVED · T1</text>

                <!-- edges -->
                <path class="edge" data-edge="issue_classifier" d="M150 49 H186"/>
                <path class="edge" data-edge="classifier_priority" d="M252 72 V140"/>
                <path class="edge" data-edge="priority_merger" d="M318 163 H354"/>
                <path class="edge" data-edge="jira_merger" d="M150 277 C 238 277 276 208 354 180"/>
                <path class="edge" data-edge="merger_report" d="M486 163 H530"/>

                <!-- nodes -->
                <g class="n-node" data-node="issue">
                  <rect class="n-box" x="18" y="26" width="132" height="46" rx="12"/>
                  <text class="n-title" x="32" y="46" data-text="issueTitle">GITHUB ISSUE</text>
                  <text class="n-sub" x="32" y="61" data-text="issueSub">T0 · source</text>
                </g>
                <g class="n-node" data-node="classifier">
                  <rect class="n-box" x="186" y="26" width="132" height="46" rx="12"/>
                  <text class="n-title" x="200" y="46">CLASSIFIER</text>
                  <text class="n-sub" x="200" y="61">T1 · signed</text>
                </g>
                <g class="n-node" data-node="jira">
                  <rect class="n-box" x="18" y="254" width="132" height="46" rx="12"/>
                  <text class="n-title" x="32" y="274" data-text="jiraTitle">JIRA TICKET</text>
                  <text class="n-sub" x="32" y="289" data-text="jiraSub">T0 · source</text>
                </g>
                <g class="n-node" data-node="priority">
                  <rect class="n-box" x="186" y="140" width="132" height="46" rx="12"/>
                  <text class="n-title" x="200" y="160">PRIORITY</text>
                  <text class="n-sub" x="200" y="175">T1 · signed</text>
                </g>
                <g class="n-node" data-node="merger">
                  <rect class="n-box" x="354" y="140" width="132" height="46" rx="12"/>
                  <text class="n-title" x="368" y="160">MERGER</text>
                  <text class="n-sub" x="368" y="175">T1 · signed</text>
                </g>
                <g class="n-node" data-node="report">
                  <rect class="n-box" x="530" y="140" width="132" height="46" rx="12"/>
                  <text class="n-title" x="544" y="160">FINAL REPORT</text>
                  <text class="n-sub" x="544" y="175" data-text="reportSub">T1 · 2 parents</text>
                </g>
                <g class="n-node" data-node="key">
                  <rect class="n-box" x="498" y="26" width="164" height="28" rx="14"/>
                  <text class="n-title" x="580" y="43" text-anchor="middle" style="font-size:8px;letter-spacing:.05em" data-text="keyText">KEY · merger@lab · active</text>
                </g>
              </svg>
            </div>
            <p class="dag-demo__legend"><span class="dag-scroll-hint">Swipe the graph sideways · </span>Solid edge = parent digest verified · amber dash = gap or claim conflict · red dash = digest mismatch · dim = distrusted signer</p>
          </div>

          <div class="dag-demo__right">
            <div class="dag-demo__scenarios" role="group" aria-label="Failure mode">
              <button class="scn-btn is-active" type="button" data-dag="intact" aria-pressed="true">Intact chain</button>
              <button class="scn-btn" type="button" data-dag="tamper" aria-pressed="false">Tamper with a digest</button>
              <button class="scn-btn" type="button" data-dag="missing" aria-pressed="false">Omit a parent</button>
              <button class="scn-btn" type="button" data-dag="revoked" aria-pressed="false">Revoke a key</button>
              <button class="scn-btn" type="button" data-dag="conflict" aria-pressed="false">Conflicting claim</button>
            </div>

            <dl class="verdict" aria-live="polite">
              <div class="verdict__axis"><dt>Integrity</dt><dd data-dag-desc="integrity">content digests match every parent edge</dd><span class="verdict__badge is-ok" data-dag-badge="integrity">pass</span></div>
              <div class="verdict__axis"><dt>Authenticity</dt><dd data-dag-desc="authenticity">every envelope signature verifies</dd><span class="verdict__badge is-ok" data-dag-badge="authenticity">pass</span></div>
              <div class="verdict__axis"><dt>Trust</dt><dd data-dag-desc="trust">enrolled signers at tier T1</dd><span class="verdict__badge is-ok" data-dag-badge="trust">tier T1</span></div>
              <div class="verdict__axis"><dt>Freshness</dt><dd data-dag-desc="freshness">within the declared time window</dd><span class="verdict__badge is-ok" data-dag-badge="freshness">pass</span></div>
              <div class="verdict__axis"><dt>Completeness</dt><dd data-dag-desc="completeness">no gaps in the graph</dd><span class="verdict__badge is-ok" data-dag-badge="completeness">100%</span></div>
              <div class="verdict__axis"><dt>Consistency</dt><dd data-dag-desc="consistency">one parent set per child</dd><span class="verdict__badge is-ok" data-dag-badge="consistency">pass</span></div>
            </dl>

            <div class="dag-demo__summary">
              <strong data-dag-title>Verified as a complete, consistent lineage.</strong>
              <span data-dag-text>Both sources are present, every edge matches its digest and every signer is trusted. The verdict still says only who asserted what — not that the report is true.</span>
            </div>
          </div>
        </div>
        <p class="demo-note">An illustrative model of the documented six-axis verdict, not the mpp-verify binary. The real verifier sets bounds on nodes, edges, depth and fan-in and reports each axis on its own terms; normative semantics live in the <a href="https://github.com/nirbhontop/mcp-provenance-protocol/blob/main/docs/PROTOCOL_SEMANTICS.md" target="_blank" rel="noopener">technical notes</a>.</p>
      </div>
    </section>

    <!-- ============================================================ LIMITS -->
    <section class="section limits" id="limits">
      <div class="wrap">
        <header class="shead reveal">
          <p class="kicker"><span class="kicker__dot"></span>04 — Limits</p>
          <div class="shead__row">
            <h2 class="display" style="--hl:#3a4fc0">What MPP will <em>never claim.</em></h2>
            <div class="shead__aside">
              <p>MPP is at version 0.1.0: a specification, six Rust crates, an independent TypeScript SDK, shared conformance vectors and 80 tests. Its value depends on being honest about what it cannot do.</p>
            </div>
          </div>
        </header>
        <div class="limits__grid reveal">
          <p class="body-copy body-copy-muted">A valid signature only proves who asserted something. MPP can show that a report descends from the envelopes it was given, that each parent edge matches its digest, and which signers your policy trusted. Everything else is outside the claim.</p>
          <div>
            <ul class="limits__list">
              <li><span><strong>That the content is true.</strong> Truthfulness of an asserted fact is never claimed — only who signed it and what it points to.</span></li>
              <li><span><strong>That nothing was left out.</strong> Missing parents appear as explicit gaps, but a party controlling every input can simply omit a step and never mention it.</span></li>
              <li><span><strong>What a service did inside.</strong> Transformation correctness — what actually happened to inputs within a step — is out of scope.</span></li>
              <li><span><strong>That data stopped moving.</strong> MPP is a record, not a gate. Flow prevention and deciding who deserves a key are not its job.</span></li>
              <li><span><strong>Anything needing a model.</strong> Verification is deterministic and offline; no LLM is asked to judge whether a lineage is good.</span></li>
            </ul>
            <p class="limits__note">Still on the research queue: MCP middleware adapters, a two-server + third-party verifier demo, SCITT anchoring, and graph benchmarks beyond the current size. The honest ledger is <a href="https://github.com/nirbhontop/mcp-provenance-protocol/blob/main/docs/LIMITATIONS.md" target="_blank" rel="noopener">docs/LIMITATIONS.md</a>.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ============================================================== NEXT -->
    <section class="next" id="next">
      <div class="wrap">
        <div class="next__grid next__grid--3">
          <a class="next__card next__card--dark reveal" href="technical.html" style="--px-wash:rgba(167,184,255,.24)">
            <span class="kicker" style="color:#a7b8ff"><span class="kicker__dot" style="--kdot:#a7b8ff"></span>For the curious</span>
            <h3>Technical <em>notes.</em></h3>
            <p>The envelope shape, six-axis verdict, trust tiers, six crates, conformance vectors, quickstart and the full limitations ledger.</p>
            <span class="ulink ulink--light" style="--uline:#a7b8ff">Read the technical notes <span class="arr" aria-hidden="true">→</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:110ms;--px-ink:#3a4fc0" href="../assets/papers/mcp-provenance-protocol.pdf" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#3a4fc0"></span>Research paper · MP-01</span>
            <h3>Read the <em>paper.</em></h3>
            <p>Signed, content-addressed multi-parent data lineage for MCP tool chains: design, the six-axis verdict, and what the measurements do and do not show. 12 pages, PDF.</p>
            <span class="ulink" style="--uline:#3a4fc0">Download the paper (PDF) <span class="arr" aria-hidden="true">↗</span></span>
          </a>
          <a class="next__card next__card--paper reveal" style="--d:220ms;--px-ink:#3a4fc0" href="{REPO}" target="_blank" rel="noopener">
            <span class="kicker"><span class="kicker__dot" style="--kdot:#3a4fc0"></span>Open source</span>
            <h3>Source on <em>GitHub.</em></h3>
            <p>Apache-2.0 specification, Rust crates and the TypeScript SDK. Read it, implement it, or tell us where the spec bends.</p>
            <span class="ulink" style="--uline:#3a4fc0">github.com/nirbhontop/mcp-provenance-protocol <span class="arr" aria-hidden="true">↗</span></span>
          </a>
        </div>
        <p class="next-line reveal"><span class="kicker">Next project</span><a class="ulink" href="../mcp-guard/index.html">mcp-guard — audit the setup before the agent runs <span class="arr" aria-hidden="true">→</span></a></p>
      </div>
    </section>
  </main>

{footer('MCP Provenance Protocol · overview · Apache-2.0', REPO)}'''

write_page('mcp-provenance-protocol', html)
