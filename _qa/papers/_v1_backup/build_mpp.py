# -*- coding: utf-8 -*-
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_common as pc  # noqa: E402

SLUG = 'mpp-paper'
PARTS = ['mpp_1.html', 'mpp_2.html', 'mpp_3.html', 'mpp_4.html']
ACCENT = ('#7d8ff5', '#3646b8', '#eceffd', '#c3cbf3')
TITLE = 'Signed, content-addressed multi-parent data lineage for MCP tool chains (MP-01)'
PDF = 'mcp-provenance-protocol.pdf'
FOOTER = 'MP-01 · MCP Provenance Protocol · Multi-parent data lineage for MCP tool chains'

body = '\n'.join(io.open(os.path.join(HERE, p), encoding='utf-8').read() for p in PARTS)
html = pc.doc(SLUG, TITLE, ACCENT, body)
out = os.path.join(pc.OUT, SLUG + '.html')
os.makedirs(pc.OUT, exist_ok=True)
io.open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('assembled', out, len(html), 'chars')
pc.render(out, PDF, FOOTER)
