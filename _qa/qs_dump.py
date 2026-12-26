# -*- coding: utf-8 -*-
import io, re, os

base = r'E:\projects\coding\q-sentinel-website'
css = io.open(os.path.join(base, 'assets/paper.css'), encoding='utf-8', errors='replace').read()
i = css.find('/* ---------- Print / PDF')
io.open(r'E:\projects\coding\_qa\qs_print.css', 'w', encoding='utf-8').write(css[i:])
print('print css chars:', len(css) - i)

# structure of paper.html: list top-level structure under <article>
html = io.open(os.path.join(base, 'paper.html'), encoding='utf-8').read()
m = re.search(r'<article[^>]*>(.*?)</article>', html, re.S)
art = m.group(1)
# print element outline for first part (title block + abstract + first sections)
out = []
depth = 0
for tok in re.finditer(r'<(/?)([a-zA-Z0-9]+)([^>]*)>', art):
    close, tag, attrs = tok.group(1), tok.group(2).lower(), tok.group(3)
    if tag in ('br', 'img', 'hr', 'meta', 'link', 'input', 'path', 'circle', 'rect', 'line', 'marker'):
        continue
    if close:
        depth = max(0, depth - 1)
        continue
    cls = re.search(r'class="([^"]*)"', attrs)
    idm = re.search(r'id="([^"]*)"', attrs)
    special = tag in ('section', 'h2', 'h3', 'h4', 'figure', 'table', 'div', 'ol', 'blockquote', 'dl', 'pre') and (cls or idm or tag in ('section', 'h2', 'h3', 'h4', 'figure', 'table'))
    if special and depth <= 8:
        out.append('%s<%s%s%s>' % ('  ' * depth, tag, (' #' + idm.group(1)) if idm else '', (' .' + cls.group(1).replace(' ', '.')) if cls else ''))
    if tag not in ('area', 'base', 'col', 'embed', 'param', 'source', 'track', 'wbr'):
        depth += 1
txt = '\n'.join(out)
io.open(r'E:\projects\coding\_qa\qs_structure.txt', 'w', encoding='utf-8').write(txt)
print('structure lines:', len(out))
print(txt[:2500])
