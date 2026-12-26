# -*- coding: utf-8 -*-
"""Shared helpers for the Illuscence Labs paper series (print-to-PDF sources)."""

import io
import os
import subprocess

HERE = r'E:\projects\coding\_qa\papers'
OUT = os.path.join(HERE, 'out')
PDF_OUT = r'E:\projects\coding\illuscence-labs\assets\papers'

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400..600&display=swap" rel="stylesheet">')


def doc(slug, title, accent, body, extra_css=''):
    """Wrap body HTML in the shared paper shell. accent = (ac, ac_ink, ac_soft, ac_line)."""
    ac, ac_ink, ac_soft, ac_line = accent
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  {FONTS}
  <link rel="stylesheet" href="../paper.css">
  <style>
    :root {{ --ac: {ac}; --ac-ink: {ac_ink}; --ac-soft: {ac_soft}; --ac-line: {ac_line}; }}
    {extra_css}
  </style>
</head>
<body>
{body}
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
    if caption and caption_first:
        return f'<div class="avoid">{cap}{tbl}</div>'
    return tbl + cap


def render(html_path, pdf_name, footer_left):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PDF_OUT, exist_ok=True)
    pdf_path = os.path.join(PDF_OUT, pdf_name)
    cmd = ['node', os.path.join(HERE, 'render.mjs'), html_path, pdf_path, footer_left]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr)
        raise SystemExit(1)
    return pdf_path


def write_html(slug, html, pdf_name=None, footer_left=''):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, slug + '.html')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(html)
    print('wrote', p, len(html))
    if pdf_name:
        render(p, pdf_name, footer_left or slug)
    return p
