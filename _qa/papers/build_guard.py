# -*- coding: utf-8 -*-
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_common as pc  # noqa: E402

SLUG = 'guard-paper'
PARTS = ['guard_1.html', 'guard_2.html', 'guard_3.html', 'guard_4.html']
ACCENT = ('#f08a67', '#a8431f', '#fdefe8', '#f1c8b8')
TITLE = 'mcp-guard: Static auditing of MCP server configurations and agent rule files (MG-02)'
PDF = 'mcp-guard.pdf'
FOOTER = 'MG-02 · mcp-guard · Static auditing of MCP configs and agent rule files'

body = '\n'.join(io.open(os.path.join(HERE, p), encoding='utf-8').read() for p in PARTS)
html = pc.doc(SLUG, TITLE, ACCENT, body)
out = os.path.join(pc.OUT, SLUG + '.html')
os.makedirs(pc.OUT, exist_ok=True)
io.open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('assembled', out, len(html), 'chars')
pc.render(out, PDF, FOOTER)
