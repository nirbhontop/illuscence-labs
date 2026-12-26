# -*- coding: utf-8 -*-
"""Shared chrome for Illuscence Labs overview pages."""

# Sites are separate: overviews are written to E:\projects\coding\sites\<project>\index.html
# (illuscence-labs itself holds only the lab home page).
OUT = r'E:\projects\coding\sites'

MARK = ('<svg class="brand__mark" viewBox="0 0 222 232" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M66 20H36c-7.7 0-14 6.3-14 14v164c0 7.7 6.3 14 14 14h30"/><path d="M156 20h30c7.7 0 14 6.3 14 14v164c0 7.7-6.3 14-14 14h-30"/><path d="M58 172 164 66"/></g>'
        '<g fill="currentColor"><circle cx="86" cy="68" r="10"/><circle cx="122" cy="68" r="10"/><circle cx="72" cy="112" r="10"/><circle cx="152" cy="112" r="10"/>'
        '<circle cx="100" cy="160" r="10"/><circle cx="136" cy="160" r="10"/><circle cx="58" cy="172" r="19"/><circle cx="110" cy="120" r="19"/><circle cx="164" cy="66" r="19"/></g></svg>')

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..600&display=swap" rel="stylesheet">')


def head(title, desc, og_title=None, og_desc=None):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#f1f0ea">
  <meta property="og:title" content="{og_title or title}">
  <meta property="og:description" content="{og_desc or desc}">
  <meta property="og:type" content="website">
  <link rel="icon" type="image/svg+xml" href="../assets/brand/favicon.svg">
  {FONTS}
  <link rel="stylesheet" href="../assets/css/lab.css">
  <script>document.documentElement.classList.add('js');</script>
</head>'''


def topbar(pill_href='technical.html'):
    return f'''  <a class="skip" href="#main">Skip to content</a>

  <header class="topbar" data-topbar>
    <div class="topbar__inner">
      <a class="brand" href="../index.html" aria-label="Illuscence Labs — home">
        {MARK}
        <span class="brand__name">Illuscence Labs</span>
      </a>
      <nav class="topnav" id="topnav" data-topnav aria-label="Primary">
        <a href="../index.html#projects">Projects</a>
        <a href="../index.html#fits">How it fits</a>
        <a href="../index.html#papers">Papers</a>
        <a href="../index.html#lab">The lab</a>
        <a href="../index.html#contact">Contact</a>
      </nav>
      <div class="topbar__actions">
        <a class="topbar__gh" href="https://github.com/nirbhontop" target="_blank" rel="noopener">GitHub <span aria-hidden="true">↗</span></a>
        <a class="pill pill--sm" href="{pill_href}">Technical notes <span class="arr" aria-hidden="true">→</span></a>
        <button class="burger" type="button" data-burger aria-expanded="false" aria-controls="topnav" aria-label="Open menu"><span></span><span></span></button>
      </div>
    </div>
  </header>'''


def footer(mid, gh_repo=None):
    repo_link = f'<a href="{gh_repo}" target="_blank" rel="noopener">GitHub ↗</a>' if gh_repo else ''
    return f'''  <footer class="footer">
    <div class="wrap">
      <div class="footer__top">
        <div class="footer__sig">
          <a class="footer__brand" href="../index.html">Illuscence Labs</a>
          <br>
          <a class="footer__maker" href="https://github.com/nirbhontop" target="_blank" rel="noopener"><small>by</small> nirbh <span class="arr" aria-hidden="true">↗</span></a>
          <p class="footer__note">Open-source security for the layer where agents call tools. Built and run at home; published with its limits.</p>
        </div>
        <div class="footer__cols">
          <div class="footer__col">
            <span class="kicker">Projects</span>
            <a href="../q-sentinel/index.html">q-sentinel</a>
            <a href="../mcp-canary/index.html">mcp-canary</a>
            <a href="../mcp-provenance-protocol/index.html">MCP Provenance Protocol</a>
            <a href="../mcp-guard/index.html">mcp-guard</a>
          </div>
          <div class="footer__col">
            <span class="kicker">Lab</span>
            <a href="../index.html#projects">Projects</a>
            <a href="../index.html#fits">How it fits</a>
            <a href="../index.html#lab">The lab</a>
            <a href="../index.html#papers">Research papers</a>
            <a href="../index.html#contact">Contact</a>
          </div>
          <div class="footer__col">
            <span class="kicker">Elsewhere</span>
            <a href="mailto:nirbhontop@gmail.com">nirbhontop@gmail.com</a>
            <a href="https://discord.com/users/1242864721967845387" target="_blank" rel="noopener">Discord ↗</a>
            <a href="https://github.com/nirbhontop" target="_blank" rel="noopener">GitHub @nirbhontop ↗</a>
            {repo_link}
          </div>
        </div>
      </div>
      <div class="footer__giant" data-text="Illuscence Labs" aria-hidden="true">Illuscence Labs</div>
      <div class="footer__bottom">
        <span>© 2026 Illuscence Labs</span>
        <span>{mid}</span>
        <span>Built by <a href="https://github.com/nirbhontop" target="_blank" rel="noopener">nirbh</a></span>
      </div>
    </div>
  </footer>

  <script src="../assets/js/lab.js"></script>
  <script src="../assets/js/objects.js"></script>
</body>
</html>
'''


def write_page(folder, html):
    import io, os
    from split_sites import transform_project
    # generator markup uses the old monolith-relative links (../index.html,
    # ../assets/..., sibling ../<project>/index.html); lift them to the
    # standalone site: local assets, cross-site absolute URLs, new-tab policy.
    html = transform_project(html, folder)
    path = os.path.join(OUT, folder, 'index.html')
    io.open(path, 'w', encoding='utf-8', newline='\n').write(html)
    print('wrote', path, len(html))
