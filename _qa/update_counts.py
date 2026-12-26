# -*- coding: utf-8 -*-
import io

def patch(path, pairs, expect=None):
    s = io.open(path, encoding='utf-8', newline='').read()
    orig = s
    for a, b, n in pairs:
        c = s.count(a)
        if expect is not None:
            assert c == n, (path, a, 'found', c, 'expected', n)
        s = s.replace(a, b)
    assert s != orig, path
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('updated', path)

L = r'E:\projects\coding\illuscence-labs'
Q = r'E:\projects\coding\_qa'

patch(L + r'\index.html', [
    ('29 pages \u00b7 1.3 MB PDF', '24 pages \u00b7 0.8 MB PDF', 1),
    ('14 pages \u00b7 1.0 MB PDF', '13 pages \u00b7 0.3 MB PDF', 1),
    ('13 pages \u00b7 1.0 MB PDF', '12 pages \u00b7 0.3 MB PDF', 1),
    ('11 pages \u00b7 0.9 MB PDF', '11 pages \u00b7 0.3 MB PDF', 1),
])
patch(L + r'\q-sentinel\index.html', [('29 pages, PDF.', '24 pages, PDF.', 1)])
patch(L + r'\mcp-canary\index.html', [('14 pages, PDF.', '13 pages, PDF.', 1)])
patch(L + r'\mcp-provenance-protocol\index.html', [('13 pages, PDF.', '12 pages, PDF.', 1)])
patch(L + r'\mcp-guard\index.html', [('11 pages, PDF.', '11 pages, PDF.', 1)]) if False else None

patch(L + r'\q-sentinel\technical.html', [('PDF, 29 pages', 'PDF, 24 pages', 2)])
patch(L + r'\mcp-canary\technical.html', [('PDF, 14 pages', 'PDF, 13 pages', 2)])
patch(L + r'\mcp-provenance-protocol\technical.html', [('PDF, 13 pages', 'PDF, 12 pages', 2)])
# guard stays 11 pages; nothing to change there

patch(Q + r'\ov_qs.py', [('29 pages, PDF.', '24 pages, PDF.', 1)])
patch(Q + r'\ov_canary.py', [('14 pages, PDF.', '13 pages, PDF.', 1)])
patch(Q + r'\ov_mpp.py', [('13 pages, PDF.', '12 pages, PDF.', 1)])
patch(Q + r'\rechrome.py', [
    ("pdf='q-sentinel.pdf', label='q-sentinel', repo='q-sentinel', pages='29'", "pdf='q-sentinel.pdf', label='q-sentinel', repo='q-sentinel', pages='24'", 1),
    ("pdf='mcp-canary.pdf', label='mcp-canary', repo='mcp-canary', pages='14'", "pdf='mcp-canary.pdf', label='mcp-canary', repo='mcp-canary', pages='13'", 1),
    ("pdf='mcp-provenance-protocol.pdf', label='MCP Provenance Protocol', repo='mcp-provenance-protocol', pages='13'", "pdf='mcp-provenance-protocol.pdf', label='MCP Provenance Protocol', repo='mcp-provenance-protocol', pages='12'", 1),
])
