# -*- coding: utf-8 -*-
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_common as pc  # noqa: E402

SLUG = 'canary-paper'
PARTS = ['canary_1.html', 'canary_2.html', 'canary_3.html', 'canary_4.html']
ACCENT = ('#d99a1a', '#8a5f00', '#fbf4e0', '#ead9a8')
TITLE = 'Canary tokens for MCP agents — mcp-canary v0.3.0 (CN-03)'
PDF = 'mcp-canary.pdf'
FOOTER = 'CN-03 · mcp-canary · Canary tokens for MCP agents'

body = '\n'.join(io.open(os.path.join(HERE, p), encoding='utf-8').read() for p in PARTS)
html = pc.doc(SLUG, TITLE, ACCENT, body)
out = os.path.join(pc.OUT, SLUG + '.html')
os.makedirs(pc.OUT, exist_ok=True)
io.open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('assembled', out, len(html), 'chars')
pc.render(out, PDF, FOOTER)
