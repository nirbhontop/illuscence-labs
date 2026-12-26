import pymupdf, os
SITES = r'E:\projects\coding\sites'
PDFS = {
    'q-sentinel.pdf': 'q-sentinel',
    'mcp-canary.pdf': 'mcp-canary',
    'mcp-provenance-protocol.pdf': 'mcp-provenance-protocol',
    'mcp-guard.pdf': 'mcp-guard',
}
for name, site in PDFS.items():
    p = os.path.join(SITES, site, 'assets', 'papers', name)
    d = pymupdf.open(p)
    bad = []
    for i, page in enumerate(d):
        if abs(page.rect.width - 612) > 1 or abs(page.rect.height - 792) > 1:
            bad.append((i+1, 'page size', page.rect))
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0: continue
            x0,y0,x1,y1 = b['bbox']
            if y0 > 730:  # page number
                if not (295 < x0 < 315 and 735 < y1 < 760):
                    bad.append((i+1, 'footer odd', tuple(round(v,1) for v in b['bbox'])))
                continue
            if x1 > 545.5 or x0 < 70.0 or y0 < 70.0 or y1 > 730.0:
                txt = ' '.join(''.join(s['text'] for s in l['spans']) for l in b['lines'])[:50]
                bad.append((i+1, tuple(round(v,1) for v in b['bbox']), txt))
    print(name, 'pages', d.page_count, 'bytes', os.path.getsize(p), 'bad blocks', len(bad))
    for x in bad[:6]: print('   ', x)
