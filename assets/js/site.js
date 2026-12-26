/* ==========================================================================
   Illuscence Labs — site.js
   Shared chrome: header, mobile nav, scroll reveal, tabs, copy buttons,
   scroll spy. No dependencies. Page-specific demos live in each page.
   ========================================================================== */

(function () {
  "use strict";

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  /* ---------------------------------------------------------------- toast */
  let toastEl = null;
  let toastTimer = null;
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
    toastTimer = window.setTimeout(() => toastEl.classList.remove("is-on"), 1900);
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (err) {
      /* fall through to the legacy path */
    }
    try {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      const ok = document.execCommand("copy");
      area.remove();
      return ok;
    } catch (err) {
      return false;
    }
  }

  window.Lab = { toast, copyText, $, $$ };

  /* --------------------------------------- link targets: external links + PDFs
     open in a new tab; links to pages on this site stay in the current tab. */
  function syncLinkTarget(link) {
    if (!link || !link.getAttribute) return;
    const href = (link.getAttribute("href") || "").trim();
    if (!href || href.charAt(0) === "#" || href.toLowerCase().indexOf("mailto:") === 0) return;
    const low = href.toLowerCase();
    const path = low.split("#")[0].split("?")[0];
    const newTab = low.startsWith("http://") || low.startsWith("https://") ||
      low.startsWith("//") || /\.pdf$/.test(path);
    if (newTab) {
      link.setAttribute("target", "_blank");
      const rel = new Set((link.getAttribute("rel") || "").split(/\s+/).filter(Boolean));
      rel.add("noopener");
      rel.add("noreferrer");
      link.setAttribute("rel", Array.from(rel).join(" "));
    } else if (link.getAttribute("target") === "_blank") {
      link.removeAttribute("target");
      const kept = (link.getAttribute("rel") || "").split(/\s+/).filter(
        (token) => token && token !== "noopener" && token !== "noreferrer"
      );
      if (kept.length) link.setAttribute("rel", kept.join(" "));
      else link.removeAttribute("rel");
    }
  }
  $$("a[href]").forEach(syncLinkTarget);
  document.addEventListener("click", (event) => {
    const link = event.target && event.target.closest ? event.target.closest("a[href]") : null;
    if (link) syncLinkTarget(link);
  }, true);

  /* --------------------------------------------------------------- header */
  const header = $("[data-header]");
  if (header) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ----------------------------------------------------------- mobile nav */
  const navToggle = $("[data-nav-toggle]");
  const nav = $("[data-nav]");
  if (navToggle && nav) {
    const setOpen = (open) => {
      nav.classList.toggle("is-open", open);
      navToggle.setAttribute("aria-expanded", String(open));
    };
    navToggle.addEventListener("click", () => setOpen(!nav.classList.contains("is-open")));
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("click", (event) => {
      if (!nav.contains(event.target) && !navToggle.contains(event.target)) setOpen(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setOpen(false);
    });
  }

  /* --------------------------------------------------------- scroll reveal */
  const revealEls = $$("[data-reveal]");
  if (revealEls.length) {
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-in");
              io.unobserve(entry.target);
            }
          });
        },
        { rootMargin: "0px 0px -7% 0px", threshold: 0.06 }
      );
      revealEls.forEach((el) => io.observe(el));
    } else {
      revealEls.forEach((el) => el.classList.add("is-in"));
    }
  }

  /* ------------------------------------------------------------------ tabs */
  function initTabs() {
    $$("[data-tabs]").forEach((bar) => {
      const group = bar.getAttribute("data-tabs");
      const tabs = $$('[role="tab"]', bar);
      const panels = $$('[data-tabpanel="' + group + '"]');
      if (!tabs.length) return;
      const label = $('[data-tab-label="' + group + '"]');

      const activate = (tab, focus) => {
        tabs.forEach((t) => {
          const on = t === tab;
          t.setAttribute("aria-selected", String(on));
          t.tabIndex = on ? 0 : -1;
        });
        panels.forEach((panel) => {
          panel.hidden = panel.getAttribute("data-panel") !== tab.getAttribute("data-tab");
        });
        if (label) label.textContent = tab.getAttribute("data-label") || tab.textContent;
        if (focus) tab.focus();
      };

      tabs.forEach((tab, index) => {
        if (!tab.hasAttribute("tabindex")) {
          tab.tabIndex = tab.getAttribute("aria-selected") === "true" ? 0 : -1;
        }
        tab.addEventListener("click", () => activate(tab));
        tab.addEventListener("keydown", (event) => {
          let next = null;
          if (event.key === "ArrowRight") next = tabs[(index + 1) % tabs.length];
          else if (event.key === "ArrowLeft") next = tabs[(index - 1 + tabs.length) % tabs.length];
          else if (event.key === "Home") next = tabs[0];
          else if (event.key === "End") next = tabs[tabs.length - 1];
          if (next) {
            event.preventDefault();
            activate(next, true);
          }
        });
      });

      const initial = tabs.find((t) => t.getAttribute("aria-selected") === "true") || tabs[0];
      activate(initial);
    });
  }
  initTabs();

  /* ---------------------------------------------------------- copy buttons */
  document.addEventListener("click", async (event) => {
    const btn = event.target.closest("[data-copy], [data-copy-panel], [data-copy-target]");
    if (!btn) return;

    let text = "";
    if (btn.hasAttribute("data-copy-panel")) {
      const group = btn.getAttribute("data-copy-panel");
      const panel = $$('[data-tabpanel="' + group + '"]').find((p) => !p.hidden);
      const pre = panel && panel.querySelector("pre, code");
      text = pre ? pre.textContent : "";
    } else if (btn.hasAttribute("data-copy-target")) {
      const el = $(btn.getAttribute("data-copy-target"));
      text = el ? el.textContent : "";
    } else {
      text = btn.getAttribute("data-copy") || "";
    }
    if (!text) return;

    const ok = await copyText(text.trim());
    if (!ok) {
      toast("Could not copy — select the text instead.");
      return;
    }
    const previous = btn.textContent;
    btn.classList.add("is-copied");
    btn.textContent = "Copied";
    toast(btn.getAttribute("data-copy-message") || "Copied to clipboard");
    window.clearTimeout(btn._copyTimer);
    btn._copyTimer = window.setTimeout(() => {
      btn.classList.remove("is-copied");
      btn.textContent = previous;
    }, 1600);
  });

  /* ------------------------------------------------------------ scroll spy */
  const spyLinks = $$('.site-nav a[href^="#"]');
  if (spyLinks.length && "IntersectionObserver" in window) {
    const linkBySection = new Map();
    spyLinks.forEach((link) => {
      const section = document.getElementById(link.getAttribute("href").slice(1));
      if (section) linkBySection.set(section, link);
    });
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          spyLinks.forEach((link) => link.classList.remove("is-active"));
          const link = linkBySection.get(entry.target);
          if (link) link.classList.add("is-active");
        });
      },
      { rootMargin: "-32% 0px -56% 0px", threshold: 0 }
    );
    linkBySection.forEach((link, section) => spy.observe(section));
  }
})();
