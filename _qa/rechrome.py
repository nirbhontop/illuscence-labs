# -*- coding: utf-8 -*-
import io, os, re

# Standalone project sites live under E:\projects\coding\sites\<project>\.
BASE = r'E:\projects\coding\sites'

PAGES = {
    'q-sentinel/technical.html': dict(
        pdf='q-sentinel.pdf', label='q-sentinel', repo='q-sentinel', pages='24',
        topic='the gate order, envelope v2, the replay guard, managed mode and the benchmark tables'),
    'mcp-canary/technical.html': dict(
        pdf='mcp-canary.pdf', label='mcp-canary', repo='mcp-canary', pages='13',
        topic='the detector stages, the evidence format, blocking and redaction, and the corpus results'),
    'mcp-provenance-protocol/technical.html': dict(
        pdf='mcp-provenance-protocol.pdf', label='MCP Provenance Protocol', repo='mcp-provenance-protocol', pages='12',
        topic='the envelope fields, the lineage DAG, trust tiers and the six-axis verdict'),
}


def cta(c):
    return f'''  <aside class="notes-cta" aria-label="Paper and overview">
    <div class="wrap notes-cta__inner">
      <div>
        <p class="eyebrow"><span class="dot"></span>Technical notes · {c['label']}</p>
        <h2 class="title-lg">The short version,<br><em>or the paper.</em></h2>
        <p class="notes-cta__text">These notes go deep on {c['topic']}. For the plain-language tour, go back to the project overview; for the full write-up — threat model, design, measured results and limits — read the research paper (PDF, {c['pages']} pages).</p>
      </div>
      <div class="notes-cta__actions">
        <a class="btn btn--light" href="../assets/papers/{c['pdf']}" target="_blank" rel="noopener">Download the paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>
        <a class="btn btn--ghost-light" href="index.html">Back to the overview <span class="arr" aria-hidden="true">→</span></a>
      </div>
    </div>
  </aside>

'''


def sub1(pattern, repl, s, label, flags=0):
    s2, n = re.subn(pattern, repl, s, count=1, flags=flags)
    if n != 1:
        print('  WARN:', label, 'matched', n)
    return s2


for rel, c in PAGES.items():
    path = os.path.join(BASE, rel)
    s = io.open(path, encoding='utf-8').read()
    orig_len = len(s)
    print('===', rel, orig_len)
    if 'class="notes-cta"' in s:
        # already chromed; just make sure links follow the split-site policy
        from split_sites import transform_project
        s = transform_project(s, rel.split('/')[0])
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
        print('  already has notes-cta; links normalised ->', len(s), 'chars')
        continue

    # 1. drop the deleted mint icon reference
    s = sub1(r'[ \t]*<link rel="apple-touch-icon"[^>]*>\r?\n', '', s, 'touch-icon')

    # 2. add notes.css after demos.css
    s = sub1(r'(<link rel="stylesheet" href="\.\./assets/css/demos\.css">)',
             r'\1\n  <link rel="stylesheet" href="../assets/css/notes.css">', s, 'notes.css')

    # 3. nav: Overview + Paper
    s = sub1(r'(<nav class="site-nav" id="site-nav" data-nav aria-label="On this page">\r?\n)',
             r'\1        <a href="index.html">Overview</a>\n        <a href="../assets/papers/' + c['pdf'] + r'" target="_blank" rel="noopener">Paper (PDF) ↗</a>\n',
             s, 'nav')

    # 4. hero actions: paper button after "Read the source"
    pat = r'(<a class="btn btn--ghost" href="https://github\.com/nirbhontop/' + re.escape(c['repo']) + r'"[^>]*>Read the source <span class="arr" aria-hidden="true">↗</span></a>)'
    s = sub1(pat, r'\1\n              <a class="btn btn--ghost" href="../assets/papers/' + c['pdf'] + r'" target="_blank" rel="noopener">Read the paper (PDF) <span class="arr" aria-hidden="true">↗</span></a>', s, 'hero-paper')

    # 5. footer lab anchors
    s = s.replace('href="../index.html#trace">How it fits</a>', 'href="../index.html#fits">How it fits</a>')
    s = s.replace('href="../index.html#principles">Principles</a>', 'href="../index.html#papers">Research papers</a>')

    # 6. CTA before footer
    s = sub1(r'([ \t]*)<footer class="site-footer">', lambda m: m.group(1) + cta(c).lstrip() + '<footer class="site-footer">', s, 'cta')

    # 7. single closing body/html
    s = re.sub(r'(?:\s*</body>\s*</html>\s*)+$', '\n', s)
    s = s.rstrip() + '\n</body>\n</html>\n'

    # 8. standalone-site links: local assets, cross-site absolute URLs, new-tab policy
    from split_sites import transform_project
    s = transform_project(s, rel.split('/')[0])

    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('  ->', len(s), 'chars;'
          ' icon-mint:', s.count('icon-mint'),
          ' overview-nav:', s.count('>Overview</a>'),
          ' paper-links:', s.count('assets/papers/' + c['pdf']),
          ' notes-cta:', s.count('class="notes-cta"'),
          ' body-close:', s.count('</body>'))
