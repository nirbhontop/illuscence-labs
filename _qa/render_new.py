# -*- coding: utf-8 -*-
"""Rasterise the three restyled papers into new2/ for visual review."""
import os
import pymupdf

SITES = r'E:\projects\coding\sites'
os.makedirs('new2', exist_ok=True)
for stem, site, f in [('can', 'mcp-canary', 'mcp-canary.pdf'),
                      ('mpp', 'mcp-provenance-protocol', 'mcp-provenance-protocol.pdf'),
                      ('grd', 'mcp-guard', 'mcp-guard.pdf')]:
    d = pymupdf.open(os.path.join(SITES, site, 'assets', 'papers', f))
    for i in range(d.page_count):
        d[i].get_pixmap(dpi=100).save(f'new2/{stem}_p{i+1:02d}.png')
    print(stem, d.page_count)
d = pymupdf.open(os.path.join(SITES, 'mcp-canary', 'assets', 'papers', 'mcp-canary.pdf'))
for b in d[0].get_text('dict')['blocks']:
    if b['type'] == 0 and (b['bbox'][1] > 720 or (b['bbox'][1] > 110 and b['bbox'][1] < 160)):
        print(tuple(round(x, 1) for x in b['bbox']), ' '.join(''.join(s['text'] for s in l['spans']) for l in b['lines'])[:70])
