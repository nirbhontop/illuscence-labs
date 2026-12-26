# -*- coding: utf-8 -*-
"""Print page count, size and metadata for every paper, and preview page 1-2."""
import os
import pymupdf

SITES = r'E:\projects\coding\sites'
PDFS = {
    'q-sentinel.pdf': 'q-sentinel',
    'mcp-canary.pdf': 'mcp-canary',
    'mcp-provenance-protocol.pdf': 'mcp-provenance-protocol',
    'mcp-guard.pdf': 'mcp-guard',
}
os.makedirs('new', exist_ok=True)
for f, site in PDFS.items():
    p = os.path.join(SITES, site, 'assets', 'papers', f)
    d = pymupdf.open(p)
    print(f, 'pages', d.page_count, 'bytes', os.path.getsize(p), 'size', tuple(round(x, 1) for x in d[0].rect[2:]), 'title', (d.metadata.get('title') or '')[:60])
    for i in [0, 1]:
        d[i].get_pixmap(dpi=80).save(f'new/{f[:-4]}_p{i+1:02d}.png')
