# -*- coding: utf-8 -*-
"""Shared helpers for the Illuscence Labs paper series (print-to-PDF sources).

The print look mirrors q-sentinel-website/q-sentinel-paper.pdf: US Letter,
1in margins, Times New Roman body, booktabs tables, plain code blocks and a
centred page number at the foot of each page.
"""

import datetime
import io
import os
import subprocess

HERE = r'E:\projects\coding\_qa\papers'
OUT = os.path.join(HERE, 'out')
SITES = r'E:\projects\coding\sites'
# Each paper is published inside its own standalone project site.
PDF_OUTS = {
    'q-sentinel.pdf': os.path.join(SITES, 'q-sentinel', 'assets', 'papers'),
    'mcp-canary.pdf': os.path.join(SITES, 'mcp-canary', 'assets', 'papers'),
    'mcp-provenance-protocol.pdf': os.path.join(SITES, 'mcp-provenance-protocol', 'assets', 'papers'),
    'mcp-guard.pdf': os.path.join(SITES, 'mcp-guard', 'assets', 'papers'),
}

META = {
    'mcp-canary.pdf': {
        'title': 'Canary tokens for MCP agents: detecting planted-secret exfiltration across encodings and message fragments — mcp-canary v0.3.0 (CN-03)',
        'author': 'Nirbhaya Shiwakoti',
        'subject': 'Illuscence Labs preprint CN-03: decoy MCP server, transparent stdio monitor, deterministic layered detector and hash-chained evidence in mcp-canary v0.3.0.',
        'keywords': 'mcp-canary, MCP, canary tokens, exfiltration, prompt injection, stdio monitor, hash chain, CN-03',
    },
    'mcp-provenance-protocol.pdf': {
        'title': 'Signed, content-addressed multi-parent data lineage for MCP tool chains — MCP Provenance Protocol (MP-01)',
        'author': 'Nirbhaya Shiwakoti',
        'subject': 'Illuscence Labs paper MP-01: the MCP Provenance Protocol (MPP), a composition protocol for signed, content-addressed multi-parent data lineage over MCP tool chains.',
        'keywords': 'MCP Provenance Protocol, MPP, data lineage, provenance, JCS, Ed25519, BLAKE3, W3C PROV, MP-01',
    },
    'mcp-guard.pdf': {
        'title': 'mcp-guard: Static auditing of MCP server configurations and agent rule files (MG-02)',
        'author': 'Nirbhaya Shiwakoti',
        'subject': 'Illuscence Labs paper MG-02: a deterministic rule catalogue, a single-binary Rust implementation and a measured latency comparison for static auditing of MCP and agent rule files.',
        'keywords': 'mcp-guard, MCP, static analysis, audit, agent rule files, Rust, prompt injection, MG-02',
    },
    'q-sentinel.pdf': {
        'title': 'Fail-closed enforcement for signed MCP JSON-RPC traffic with q-sentinel — Field report QS-05',
        'author': 'Nirbhaya Shiwakoti',
        'subject': 'Field report QS-05 (v0.5.0, commit a141dd1): envelope v2, strict JSON-RPC parsing, durable replay protection, post-quantum TLS, and an audited gate for MCP agent traffic — with dated verification evidence.',
        'keywords': 'q-sentinel, MCP, JSON-RPC, ML-DSA-65, SHA3-256, X25519MLKEM768, replay protection, audit log, post-quantum, field report QS-05',
    },
}


def doc(slug, title, accent, body, extra_css=''):
    """Wrap body HTML in the shared paper shell. accent is accepted for
    compatibility with the old builders and is no longer used on the page."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="../paper.css">
  <style>
    {extra_css}
  </style>
</head>
<body class="paper-body">
<article class="paper">
<div class="manuscript">
{body}
</div>
</article>
</body>
</html>
'''


def titleblock(meta, title, subtitle, author, specs):
    """meta: list[str]; author: HTML; specs: list[(dt, dd)]"""
    meta_html = ''.join(f'<span>{m}</span>' for m in meta)
    spec_html = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in specs)
    return f'''<div class="paper-meta-row">{meta_html}</div>
<h1 class="paper-title">{title}</h1>
<p class="paper-subtitle">{subtitle}</p>
<div class="paper-byline">
  <address>{author}</address>
  <dl class="paper-specs">{spec_html}</dl>
</div>'''


def table(header, rows, caption=None, caption_label=None, widths=None, cls='', wrap_cls='', caption_first=False):
    """header: list of (text, cls) or str; rows: list of lists of cell HTML (str) or (html, cls)."""
    def cell(c, tag):
        if isinstance(c, tuple):
            html, klass = c
        else:
            html, klass = c, ''
        klass = (' class="%s"' % klass) if klass else ''
        return f'<{tag}{klass}>{html}</{tag}>'

    if widths:
        cols = '<colgroup>' + ''.join(f'<col style="width:{w}">' for w in widths) + '</colgroup>'
    else:
        cols = ''
    thead = '<thead><tr>' + ''.join(
        (f'<th class="{h[1]}">{h[0]}</th>' if isinstance(h, tuple) else f'<th>{h}</th>') for h in header
    ) + '</tr></thead>'
    tbody = '<tbody>' + ''.join('<tr>' + ''.join(cell(c, 'td') for c in r) + '</tr>' for r in rows) + '</tbody>'
    tbl = f'<div class="{("table-wrap " + wrap_cls).strip()}">{cols}<table class="{cls}">{thead}{tbody}</table></div>'
    cap = f'<p class="table-cap"><span class="t">{caption_label}</span> {caption}</p>' if caption else ''
    # The restyled papers always place the caption above the table (booktabs style).
    return (cap + tbl) if caption else tbl


def finish_pdf(pdf_path):
    """Add the centred Times-Roman page number and document metadata."""
    import pymupdf
    doc = pymupdf.open(pdf_path)
    name = os.path.basename(pdf_path)
    meta = doc.metadata.copy()
    meta.update(META.get(name, {}))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("D:%Y%m%d%H%M%S+00'00'")
    meta['creator'] = 'Illuscence Labs /papers (Chrome print)'
    meta['producer'] = 'Skia/PDF · PyMuPDF'
    meta['modDate'] = now
    if not meta.get('creationDate'):
        meta['creationDate'] = now
    meta['trapped'] = ''
    doc.set_metadata({k: meta.get(k, '') for k in (
        'title', 'author', 'subject', 'keywords', 'creator', 'producer', 'creationDate', 'modDate', 'trapped')})
    for i, page in enumerate(doc):
        label = str(i + 1)
        width = pymupdf.get_text_length(label, fontname='tiro', fontsize=10)
        page.insert_text((page.rect.width / 2 - width / 2, 752.0), label,
                         fontname='tiro', fontsize=10, color=(0, 0, 0))
    tmp = pdf_path + '.tmp'
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    os.replace(tmp, pdf_path)


def render(html_path, pdf_name, footer_left=''):
    os.makedirs(OUT, exist_ok=True)
    out_dir = PDF_OUTS.get(pdf_name)
    if out_dir is None:
        raise SystemExit('no output folder configured for ' + pdf_name)
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, pdf_name)
    cmd = ['node', os.path.join(HERE, 'render.mjs'), html_path, pdf_path]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr)
        raise SystemExit(1)
    finish_pdf(pdf_path)
    print('numbered + metadata', pdf_path, os.path.getsize(pdf_path), 'bytes')
    return pdf_path


def write_html(slug, html, pdf_name=None, footer_left=''):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, slug + '.html')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(html)
    print('wrote', p, len(html))
    if pdf_name:
        render(p, pdf_name, footer_left or slug)
    return p
