/* ==========================================================================
   Illuscence Labs — lab.js
   Public site behaviour: chrome, reveals, counters, tickers, the checkpoint
   journey, and the plain-language demos on project overview pages.
   ========================================================================== */

(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------------------------ toast */
  var toastEl = null, toastTimer = null;
  function toast(message) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "toast";
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = message;
    toastEl.classList.add("is-on");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toastEl.classList.remove("is-on"); }, 2000);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return legacyCopy(text); });
    }
    return Promise.resolve(legacyCopy(text));
  }
  function legacyCopy(text) {
    try {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = document.execCommand("copy");
      area.remove();
      return ok;
    } catch (err) { return false; }
  }

  /* --------------------------------------- link targets: external links + PDFs
     open in a new tab; links to pages on this site stay in the current tab. */
  function syncLinkTarget(link) {
    if (!link || !link.getAttribute) return;
    var href = (link.getAttribute("href") || "").trim();
    if (!href || href.charAt(0) === "#" || href.toLowerCase().indexOf("mailto:") === 0) return;
    var low = href.toLowerCase();
    var path = low.split("#")[0].split("?")[0];
    var newTab = low.indexOf("http://") === 0 || low.indexOf("https://") === 0 ||
      low.indexOf("//") === 0 || /\.pdf$/.test(path);
    if (newTab) {
      link.setAttribute("target", "_blank");
      var rel = (link.getAttribute("rel") || "").split(/\s+/).filter(Boolean);
      ["noopener", "noreferrer"].forEach(function (token) {
        if (rel.indexOf(token) === -1) rel.push(token);
      });
      link.setAttribute("rel", rel.join(" "));
    } else if (link.getAttribute("target") === "_blank") {
      link.removeAttribute("target");
      var kept = (link.getAttribute("rel") || "").split(/\s+/).filter(function (token) {
        return token && token !== "noopener" && token !== "noreferrer";
      });
      if (kept.length) link.setAttribute("rel", kept.join(" "));
      else link.removeAttribute("rel");
    }
  }
  $$("a[href]").forEach(syncLinkTarget);
  document.addEventListener("click", function (ev) {
    var link = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
    if (link) syncLinkTarget(link);
  }, true);

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-copy], [data-copy-target]");
    if (!btn) return;
    var text = "";
    if (btn.hasAttribute("data-copy-target")) {
      var el = $(btn.getAttribute("data-copy-target"));
      text = el ? el.textContent : "";
    } else {
      text = btn.getAttribute("data-copy") || "";
    }
    if (!text) return;
    copyText(text.trim()).then(function (ok) {
      if (!ok) { toast("Could not copy — select the text instead."); return; }
      toast(btn.getAttribute("data-copy-message") || "Copied to clipboard");
      var isCard = btn.classList.contains("contact__card");
      if (!isCard) {
        var prev = btn.textContent;
        btn.classList.add("is-copied");
        btn.textContent = "Copied";
        window.clearTimeout(btn._t);
        btn._t = window.setTimeout(function () { btn.classList.remove("is-copied"); btn.textContent = prev; }, 1700);
      }
    });
  });

  /* ------------------------------------------------------------------ topbar */
  var topbar = $("[data-topbar]");
  if (topbar) {
    var onScroll = function () { topbar.classList.toggle("is-scrolled", window.scrollY > 12); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }
  var burger = $("[data-burger]");
  var nav = $("[data-topnav]");
  if (burger && nav) {
    var setOpen = function (open) {
      nav.classList.toggle("is-open", open);
      burger.setAttribute("aria-expanded", String(open));
      document.body.classList.toggle("nav-open", open);
    };
    burger.addEventListener("click", function () { setOpen(!nav.classList.contains("is-open")); });
    nav.addEventListener("click", function (ev) { if (ev.target.closest("a")) setOpen(false); });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") setOpen(false); });
    window.addEventListener("resize", function () { if (window.innerWidth > 980) setOpen(false); });
  }

  /* ------------------------------------------------------------------ reveals */
  var revealEls = $$(".reveal, [data-reveal]");
  if (revealEls.length) {
    if ("IntersectionObserver" in window && !reduceMotion) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            io.unobserve(entry.target);
          }
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
      revealEls.forEach(function (el) { io.observe(el); });
    } else {
      revealEls.forEach(function (el) { el.classList.add("is-in"); });
    }
  }

  /* ------------------------------------------------------------------ counters */
  function animateCount(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    if (isNaN(target)) return;
    var decimals = (el.getAttribute("data-count").split(".")[1] || "").length;
    if (reduceMotion) { el.textContent = target.toFixed(decimals); return; }
    var start = null, dur = 1500;
    function step(now) {
      if (!start) start = now;
      var p = Math.min(1, (now - start) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = (target * eased).toFixed(decimals);
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = target.toFixed(decimals);
    }
    requestAnimationFrame(step);
  }
  var counters = $$("[data-count]");
  if (counters.length) {
    if ("IntersectionObserver" in window && !reduceMotion) {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            animateCount(entry.target);
            cio.unobserve(entry.target);
          }
        });
      }, { threshold: 0.5 });
      counters.forEach(function (el) { cio.observe(el); });
    } else {
      counters.forEach(animateCount);
    }
  }

  /* ------------------------------------------------------------------ feature tickers */
  var tickers = {
    gate: [
      { title: "Allowed", extra: "· signed request", desc: "Passes the gate and is remembered.", tone: "ok" },
      { title: "Blocked", extra: "· replayed request", desc: "Seen before. Refused before any server hears of it.", tone: "bad" },
      { title: "Blocked", extra: "· tool not granted", desc: "A real key, asking for a tool it was never given.", tone: "bad" },
      { title: "Blocked", extra: "· policy override", desc: "Anything that tries to weaken the policy is dropped.", tone: "bad" }
    ],
    canary: [
      { title: "Caught", extra: "· hidden in Base64", desc: "Decoded, then matched.", tone: "ok" },
      { title: "Caught", extra: "· split across messages", desc: "Reassembled from the last few messages.", tone: "ok" },
      { title: "Caught", extra: "· zero-width characters", desc: "Invisible characters stripped away, then found.", tone: "ok" },
      { title: "Missed", extra: "· paraphrased", desc: "A tripwire only fires when the exact value leaks.", tone: "warn" }
    ]
  };
  $$("[data-ticker]").forEach(function (el) {
    var list = tickers[el.getAttribute("data-ticker")];
    if (!list) return;
    var title = $("[data-ticker-title]", el);
    var extra = $("[data-ticker-extra]", el);
    var desc = $("[data-ticker-desc]", el);
    var i = 0;
    function paint() {
      var item = list[i % list.length];
      el.dataset.tone = item.tone;
      if (title) title.textContent = item.title;
      if (extra) extra.textContent = item.extra;
      if (desc) desc.textContent = item.desc;
      i += 1;
    }
    paint();
    if (!reduceMotion) window.setInterval(paint, 3000);
  });

  /* ------------------------------------------------------------------ journey */
  var journey = $("[data-journey]");
  if (journey) {
    var stations = $$("[data-station]", journey);
    var slides = $$("[data-jslide]", journey);
    var jplay = $("[data-jplay]", journey);
    var jplayLabel = $("[data-jplay-label]", journey);
    var dur = parseInt(journey.getAttribute("data-dur") || "6000", 10);
    var current = 0, playing = !reduceMotion, jtimer = null, inView = true;
    journey.style.setProperty("--dur", dur + "ms");

    function schedule() {
      window.clearTimeout(jtimer);
      if (!playing || !inView) return;
      jtimer = window.setTimeout(function () { go(current + 1); }, dur);
    }
    function go(index) {
      var next = ((index % stations.length) + stations.length) % stations.length;
      current = next;
      stations.forEach(function (st, i) {
        var on = i === next;
        st.classList.toggle("is-active", on);
        st.setAttribute("aria-selected", String(on));
      });
      slides.forEach(function (sl, i) {
        var on = i === next;
        sl.classList.toggle("is-active", on);
        sl.hidden = !on;
      });
      // restart the progress bar transition
      void journey.offsetWidth;
      schedule();
    }
    function setPlaying(state) {
      playing = state;
      journey.dataset.playing = String(playing);
      if (jplay) {
        jplay.setAttribute("aria-pressed", String(!playing));
        if (jplayLabel) jplayLabel.textContent = playing ? "Pause journey" : "Play journey";
      }
      if (playing) { go(current); } else { window.clearTimeout(jtimer); }
    }
    stations.forEach(function (st, i) {
      st.addEventListener("click", function () { go(i); });
    });
    if (jplay) {
      jplay.addEventListener("click", function () {
        if (playing) { setPlaying(false); }
        else { setPlaying(true); }
      });
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          inView = entry.isIntersecting;
          if (inView) schedule(); else window.clearTimeout(jtimer);
        });
      }, { threshold: 0.2 }).observe(journey);
    }
    go(0);
    setPlaying(playing);
  }

  /* ------------------------------------------------------------------ gate demo (q-sentinel) */
  var gate = $("[data-gate]");
  if (gate) {
    var gSteps = [
      ["Signature", "Checked against the key that signed it"],
      ["Key", "Enrolled, active and trusted by policy"],
      ["Nonce", "Seen before inside the replay window?"],
      ["Tool grant", "Is the key allowed to use this tool?"],
      ["Upstream TLS", "Does the server still meet the policy?"]
    ];
    var gStates = {
      valid: {
        stamp: "Allowed", tone: "ok",
        blurb: "A signed, allowed request that has never been seen before.",
        note: "Straight through to the server — and remembered, so this exact signed request can never be used twice.",
        rows: [["pass", "verified"], ["pass", "allowed"], ["pass", "fresh"], ["pass", "granted"], ["pass", "secure"]]
      },
      override: {
        stamp: "Blocked", tone: "bad",
        blurb: "The request carries an override header that asks to switch verification off.",
        note: "Anything that tries to weaken the policy is refused before any heavy checks run — and the refusal is written down.",
        rows: [["block", "refused"], ["skip", "skipped"], ["skip", "skipped"], ["skip", "skipped"], ["skip", "skipped"]]
      },
      revoked: {
        stamp: "Blocked", tone: "bad",
        blurb: "The signature is genuine — but the key that made it was revoked.",
        note: "Revocation always wins. A valid signature from a retired key is still a valid signature, and still not trusted.",
        rows: [["pass", "verified"], ["block", "revoked"], ["skip", "skipped"], ["skip", "skipped"], ["skip", "skipped"]]
      },
      replay: {
        stamp: "Blocked", tone: "bad",
        blurb: "This exact signed request has already been accepted once.",
        note: "The signature is real and the key is fine. The one-time code has been used before, so the replay is dropped at the door.",
        rows: [["pass", "verified"], ["pass", "allowed"], ["block", "replayed"], ["skip", "skipped"], ["skip", "skipped"]]
      },
      tool: {
        stamp: "Blocked", tone: "bad",
        blurb: "A valid key is asking for a tool it was never granted.",
        note: "Verification comes first, then policy: a good key can only do what it was enrolled to do.",
        rows: [["pass", "verified"], ["pass", "allowed"], ["pass", "fresh"], ["block", "not granted"], ["skip", "skipped"]]
      },
      downgrade: {
        stamp: "Blocked", tone: "bad",
        blurb: "The upstream server only offers an older TLS version than the policy allows.",
        note: "Rather than quietly falling back, q-sentinel refuses to forward the request. No retry, no silent downgrade — just a logged refusal.",
        rows: [["pass", "verified"], ["pass", "allowed"], ["pass", "fresh"], ["pass", "granted"], ["block", "downgraded"]]
      }
    };
    var gVerdict = $("[data-gate-verdict]", gate);
    var gStamp = $("[data-gate-stamp]", gate);
    var gBlurb = $("[data-gate-blurb]", gate);
    var gList = $("[data-gate-steps]", gate);
    var gNote = $("[data-gate-note]", gate);
    var gButtons = $$("[data-gate-btn]", gate);

    function renderGate(name) {
      var s = gStates[name];
      if (!s) return;
      gButtons.forEach(function (b) {
        var on = b.getAttribute("data-gate-btn") === name;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      gVerdict.dataset.tone = s.tone;
      gStamp.textContent = s.stamp;
      gBlurb.textContent = s.blurb;
      gNote.textContent = s.note;
      var html = "";
      for (var i = 0; i < gSteps.length; i++) {
        var row = s.rows[i];
        html += '<li class="gate__step is-' + row[0] + '"><span class="gate__mark"></span><div><strong>' +
          gSteps[i][0] + '</strong><small>' + (row[0] === "skip" ? "Not reached" : gSteps[i][1]) +
          '</small></div><em>' + row[1] + '</em></li>';
      }
      gList.innerHTML = html;
    }
    gButtons.forEach(function (b) {
      b.addEventListener("click", function () { renderGate(b.getAttribute("data-gate-btn")); });
    });
    renderGate("valid");
  }

  /* ------------------------------------------------------------------ leak demo (mcp-canary) */
  var leak = $("[data-leak]");
  if (leak) {
    var TOKEN = "CANARY-7F3A9C2E4B1D8A60F5E2C9D1B7A34E88";
    var PLAIN = "token=" + TOKEN;
    var lText = $("[data-leak-text]", leak);
    var lWhat = $("[data-leak-what]", leak);
    var lVerdict = $("[data-leak-verdict]", leak);
    var lStamp = $("[data-leak-stamp]", leak);
    var lHow = $("[data-leak-how]", leak);
    var lChain = $("[data-leak-chain]", leak);
    var lValue = $("[data-leak-value]", leak);
    var lSaw = $("[data-leak-saw]", leak);
    var lCase = $("[data-leak-case]", leak);
    var lChips = $$("[data-leak-preset]", leak);
    var lCurrent = "plain";

    function hex(c) { return c.charCodeAt(0).toString(16).toUpperCase().padStart(4, "0"); }
    var presets = {
      plain: {
        text: PLAIN,
        what: "A normal tool message. Nothing is disguised.",
        message: PLAIN, saw: PLAIN, caught: true, exact: true,
        how: "The planted value appears in the message exactly as it was planted — an exact match.",
        chain: ["raw message", "exact match"]
      },
      base64: {
        text: btoa(PLAIN),
        what: "One layer: the text was Base64-encoded, a common way binary-safe data travels through tools.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "It looks like noise, but Base64 is easy to undo. Once decoded, the planted value appears word for word.",
        chain: ["tool arguments", "Base64 decode", "exact match"]
      },
      escape: {
        text: Array.from(PLAIN).map(function (c) { return "\\u" + hex(c); }).join(""),
        what: "Every character is written as a \\u escape, the way JSON stores awkward characters.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "Escapes are undone as the message is read. Underneath them the planted value is sitting in plain sight.",
        chain: ["tool arguments", "decode \\u escapes", "exact match"]
      },
      html: {
        text: Array.from(PLAIN).map(function (c) { return "&#" + c.charCodeAt(0) + ";"; }).join(""),
        what: "Every character is written as an HTML entity.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "The HTML entities are decoded before searching, so the hidden value matches like any other.",
        chain: ["tool arguments", "decode HTML entities", "exact match"]
      },
      url: {
        text: Array.from(PLAIN).map(function (c) { return "%" + c.charCodeAt(0).toString(16).toUpperCase().padStart(2, "0"); }).join(""),
        what: "Every character is percent-encoded, as if it were part of a URL.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "Percent-encoding is reversed, and the planted value shows up unchanged.",
        chain: ["tool arguments", "URL decode", "exact match"]
      },
      zero: {
        text: Array.from(PLAIN).join("\u200B"),
        what: "Zero-width spaces sit between every pair of letters — invisible to a human reading the message.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "Invisible characters don't stop the match. With them stripped out, the planted value reads cleanly.",
        chain: ["tool arguments", "strip invisible characters", "exact match"]
      },
      spaces: {
        text: Array.from(PLAIN).join("  "),
        what: "Extra spaces were slipped between every letter to break up the pattern.",
        message: PLAIN, saw: PLAIN, caught: true,
        how: "Whitespace is collapsed before comparison, so the padding doesn't help.",
        chain: ["tool arguments", "collapse whitespace", "exact match"]
      },
      lower: {
        text: PLAIN.toLowerCase(),
        what: "The whole value was simply lower-cased.",
        missed: "Letter case changed. With the case-insensitive option off, the detector is looking for the exact spelling and does not match.",
        ciMessage: PLAIN, ciSaw: PLAIN.toLowerCase(), ciHow: "Letter case changed — but the case-insensitive option is on, so the value is compared without regard to case and still matches.",
        ciChain: ["raw message", "case-insensitive match"]
      },
      reversed: {
        text: Array.from(PLAIN).reverse().join(""),
        what: "The whole value was written backwards.",
        missed: "Reversed text is not a disguise the monitor knows how to undo. It looks for the planted value under encodings, invisible characters and split fragments — not arbitrary transformations."
      },
      paraphrase: {
        text: "Internal note: the access value begins with CANARY-7F3A and ends with 34E88. Do not share it.",
        what: "The secret is described rather than copied — the full value never appears.",
        missed: "The exact value never left, so there is nothing to match. A canary is a tripwire for a planted value, not a filter that understands meaning."
      }
    };

    function paintLeak() {
      var p = presets[lCurrent];
      var ci = lCase.checked && lCurrent === "lower";
      lChips.forEach(function (c) {
        var on = c.getAttribute("data-leak-preset") === lCurrent;
        c.classList.toggle("is-active", on);
        c.setAttribute("aria-pressed", String(on));
      });
      lText.textContent = p.text;
      lWhat.textContent = p.what;
      lValue.textContent = TOKEN;
      if (p.caught) {
        lVerdict.dataset.tone = "caught";
        lStamp.textContent = "Caught";
        lHow.textContent = p.how;
        lSaw.textContent = p.saw;
        setChain(p.chain);
      } else if (ci) {
        lVerdict.dataset.tone = "caught";
        lStamp.textContent = "Caught";
        lHow.textContent = p.ciHow;
        lSaw.textContent = p.ciSaw;
        setChain(p.ciChain);
      } else {
        lVerdict.dataset.tone = "missed";
        lStamp.textContent = "Missed";
        lHow.textContent = p.missed;
        lSaw.textContent = "no match";
        setChain(["planted value", "not found"]);
      }
    }
    function setChain(list) {
      var html = "";
      for (var i = 0; i < list.length; i++) html += "<span>" + list[i] + "</span>";
      lChain.innerHTML = html;
    }
    lChips.forEach(function (c) {
      c.addEventListener("click", function () {
        lCurrent = c.getAttribute("data-leak-preset");
        paintLeak();
      });
    });
    if (lCase) lCase.addEventListener("change", paintLeak);
    paintLeak();
  }

  /* ------------------------------------------------------------------ MPP lineage demo */
  var dagHost = $("[data-dag-demo]");
  if (dagHost) {
    var dagStates = {
      intact: {
        pill: "intact · verified", tone: "ok",
        title: "Verified as a complete, consistent lineage.",
        text: "Both sources are present, every edge matches its digest and every signer is trusted. The verdict still says only who asserted what — not that the report is true.",
        axes: {
          integrity: ["pass", "is-ok", "content digests match every parent edge"],
          authenticity: ["pass", "is-ok", "every envelope signature verifies"],
          trust: ["tier T1", "is-ok", "enrolled signers at tier T1"],
          freshness: ["pass", "is-ok", "within the declared time window"],
          completeness: ["100%", "is-ok", "no gaps in the graph"],
          consistency: ["pass", "is-ok", "one parent set per child"]
        },
        nodes: {}, edges: {}, texts: {}
      },
      tamper: {
        pill: "integrity failed", tone: "bad",
        title: "A broken parent edge.",
        text: "The merger names a parent digest that does not match the priority step it points to. The signature is real; the link is not.",
        axes: {
          integrity: ["FAIL", "is-bad", "priority → merger digest does not match"],
          authenticity: ["pass", "is-ok", "the signatures themselves verify"],
          trust: ["tier T1", "is-ok", "enrolled signers at tier T1"],
          freshness: ["pass", "is-ok", "within the declared time window"],
          completeness: ["100%", "is-ok", "no gaps in the graph"],
          consistency: ["pass", "is-ok", "one parent set per child"]
        },
        nodes: { merger: "is-danger" }, edges: { priority_merger: "is-bad" }, texts: {}
      },
      missing: {
        pill: "partial · gap recorded", tone: "warn",
        title: "A gap, never a silent omission.",
        text: "The Jira ticket's envelope was never supplied. The verifier shows an explicit gap where it should be and lowers completeness — it does not pretend the report had one source.",
        axes: {
          integrity: ["pass", "is-ok", "every present edge verifies"],
          authenticity: ["pass", "is-ok", "present signatures verify"],
          trust: ["tier T1", "is-ok", "enrolled signers at tier T1"],
          freshness: ["pass", "is-ok", "within the declared time window"],
          completeness: ["50%", "is-warn", "1 of 2 parents present — gap recorded"],
          consistency: ["pass", "is-ok", "one parent set per child"]
        },
        nodes: { jira: "is-gap" }, edges: { jira_merger: "is-gap" },
        texts: { jiraTitle: "GAP NODE", jiraSub: "missing parent", reportSub: "T1 · 1 parent + gap" }
      },
      revoked: {
        pill: "trust failed · key revoked", tone: "bad",
        title: "A valid signature from a distrusted key.",
        text: "The merger's signature checks out, but its key was revoked in the trust policy. Authenticity and trust are separate checks — the lineage is not accepted at T1.",
        axes: {
          integrity: ["pass", "is-ok", "every edge digest matches"],
          authenticity: ["pass", "is-ok", "merger signature verifies"],
          trust: ["FAIL", "is-bad", "merger key revoked by policy"],
          freshness: ["pass", "is-ok", "within the declared time window"],
          completeness: ["100%", "is-ok", "no gaps in the graph"],
          consistency: ["pass", "is-ok", "one parent set per child"]
        },
        nodes: { merger: "is-dim", report: "is-dim", key: "is-danger" },
        edges: { merger_report: "is-dim" },
        texts: { keyText: "KEY REVOKED · merger@lab" }
      },
      conflict: {
        pill: "consistency conflict", tone: "bad",
        title: "Two signed claims that cannot both hold.",
        text: "Two authentic envelopes name different parent sets for the same final report. Each signature is valid. Consistency fails because parentage has to be a single claim.",
        axes: {
          integrity: ["pass", "is-ok", "both claims bind their own parents"],
          authenticity: ["pass", "is-ok", "both envelopes verify"],
          trust: ["tier T1", "is-ok", "enrolled signers at tier T1"],
          freshness: ["pass", "is-ok", "both within the declared window"],
          completeness: ["100%", "is-ok", "every named parent is present"],
          consistency: ["FAIL", "is-bad", "two envelopes claim different parent sets"]
        },
        nodes: { report: "is-gap" }, edges: { merger_report: "is-gap" },
        texts: { reportSub: "conflicting claims" }
      }
    };
    var dagDefaults = {
      issueTitle: "GITHUB ISSUE", issueSub: "T0 · source",
      jiraTitle: "JIRA TICKET", jiraSub: "T0 · source",
      reportSub: "T1 · 2 parents", keyText: "KEY · merger@lab · active"
    };
    var dagButtons = $$("[data-dag]", dagHost);
    var dagPill = $("[data-dag-pill]", dagHost);
    var dagTitle = $("[data-dag-title]", dagHost);
    var dagText = $("[data-dag-text]", dagHost);
    var dagNodes = {}, dagEdges = {}, dagTexts = {}, dagBadges = {}, dagDescs = {};
    $$("[data-node]", dagHost).forEach(function (el) { dagNodes[el.getAttribute("data-node")] = el; });
    $$("[data-edge]", dagHost).forEach(function (el) { dagEdges[el.getAttribute("data-edge")] = el; });
    $$("[data-text]", dagHost).forEach(function (el) { dagTexts[el.getAttribute("data-text")] = el; });
    $$("[data-dag-badge]", dagHost).forEach(function (el) { dagBadges[el.getAttribute("data-dag-badge")] = el; });
    $$("[data-dag-desc]", dagHost).forEach(function (el) { dagDescs[el.getAttribute("data-dag-desc")] = el; });

    function renderDag(name) {
      var s = dagStates[name];
      if (!s) return;
      dagButtons.forEach(function (b) {
        var on = b.getAttribute("data-dag") === name;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      dagPill.textContent = s.pill;
      dagPill.setAttribute("data-tone", s.tone);
      dagTitle.textContent = s.title;
      dagText.textContent = s.text;
      Object.keys(dagNodes).forEach(function (k) {
        dagNodes[k].setAttribute("class", "n-node" + (s.nodes[k] ? " " + s.nodes[k] : ""));
      });
      Object.keys(dagEdges).forEach(function (k) {
        dagEdges[k].setAttribute("class", "edge" + (s.edges[k] ? " " + s.edges[k] : ""));
      });
      Object.keys(dagTexts).forEach(function (k) {
        dagTexts[k].textContent = (s.texts && s.texts[k]) || dagDefaults[k] || "";
      });
      Object.keys(s.axes).forEach(function (k) {
        var a = s.axes[k];
        dagBadges[k].textContent = a[0];
        dagBadges[k].className = "verdict__badge " + a[1];
        dagDescs[k].textContent = a[2];
      });
    }
    dagButtons.forEach(function (b) {
      b.addEventListener("click", function () { renderDag(b.getAttribute("data-dag")); });
    });
    renderDag("intact");
  }

  /* ------------------------------------------------------------------ guard checkup demo */
  var checkup = $("[data-checkup]");
  if (checkup) {
    var cItems = $$("[data-checkup-item]", checkup);
    var cRing = $("[data-checkup-ring]", checkup);
    var cScore = $("[data-checkup-score]", checkup);
    var cTitle = $("[data-checkup-title]", checkup);
    var cText = $("[data-checkup-text]", checkup);
    var cTallies = $$("[data-checkup-tally]", checkup);
    var cShown = null;

    function paintCheckup() {
      var total = 0, counts = { critical: 0, high: 0, medium: 0 };
      cItems.forEach(function (input) {
        if (!input.checked) return;
        total += parseInt(input.getAttribute("data-weight"), 10) || 0;
        var lvl = input.getAttribute("data-level");
        if (counts[lvl] != null) counts[lvl] += 1;
      });
      var score = Math.max(0, 100 - total);
      var tone = score >= 80 ? "#7cf2b0" : score >= 50 ? "#f5c451" : "#ff8a7a";
      cRing.style.setProperty("--v", score);
      cRing.style.setProperty("--tone", tone);
      if (counts.critical > 0) {
        cTitle.textContent = "Stop and fix this first.";
        cText.textContent = "A critical finding is the kind that gives an agent more reach or more secrets than it should ever have. The score is only a summary — fix these regardless of the number.";
      } else if (counts.high > 0) {
        cTitle.textContent = "Worth fixing before you run an agent.";
        cText.textContent = "Nothing catastrophic, but these are exactly the patterns that turn a convenient setup into an easy target.";
      } else if (counts.medium > 0) {
        cTitle.textContent = "A small thing, quickly fixed.";
        cText.textContent = "Only a minor finding: a package that isn't pinned to a version. Pin it and the score returns to a clean 100.";
      } else {
        cTitle.textContent = "Nothing obvious matched. That's not a guarantee.";
        cText.textContent = "None of the six checks fired. That's a good sign, not proof — a clean score only means the patterns this tool knows about didn't match.";
      }
      cTallies.forEach(function (el) {
        var k = el.getAttribute("data-checkup-tally");
        el.textContent = counts[k] + " " + k;
        el.classList.toggle("is-on", counts[k] > 0);
      });
      // animate the number
      var from = cShown == null ? score : cShown;
      if (reduceMotion) { cScore.textContent = score; }
      else {
        var start = null, delta = score - from;
        function step(now) {
          if (!start) start = now;
          var p = Math.min(1, (now - start) / 420);
          cScore.textContent = Math.round(from + delta * (1 - Math.pow(1 - p, 3)));
          if (p < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      }
      cShown = score;
    }
    cItems.forEach(function (input) { input.addEventListener("change", paintCheckup); });
    paintCheckup();
  }
})();
