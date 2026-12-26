# -*- coding: utf-8 -*-
"""Assemble paper fragments into one HTML, then render the PDF.

usage: python assemble.py <slug> <pdf_name> <footer_left> <ac> <ac_ink> <ac_soft> <ac_line> <title> <frag1> [frag2 ...]
Fragments are read from _qa/papers/<frag> and concatenated verbatim.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_common as pc  # noqa: E402

slug, pdf_name, footer_left, ac, ac_ink, ac_soft, ac_line, title = sys.argv[1:9]
frags = sys.argv[9:]
parts = []
for f in frags:
    p = os.path.join(HERE, f)
    parts.append(io.open(p, encoding='utf-8').read())
html = pc.doc(slug, title, (ac, ac_ink, ac_soft, ac_line), '\n'.join(parts))
out = os.path.join(pc.OUT, slug + '.html')
os.makedirs(pc.OUT, exist_ok=True)
io.open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('assembled', out, len(html), 'chars from', len(frags), 'fragments')
pc.render(out, pdf_name, footer_left)
