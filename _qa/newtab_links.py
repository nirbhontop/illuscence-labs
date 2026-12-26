# -*- coding: utf-8 -*-
"""Open links that leave the site in a new tab; keep internal navigation here.

New tab: external http(s) links, protocol-relative URLs, and PDF papers
(the papers are documents, not site pages).
Same tab: links to other pages on this site, in-page #fragment jumps, and
mailto: links.
"""
import glob
import io
import os
import re
import sys

ANCHOR_RE = re.compile(r'<a\b[^>]*>', re.I)
HREF_RE = re.compile(r'\bhref\s*=\s*(["\'])(.*?)\1', re.I | re.S)
TARGET_RE = re.compile(r'\s+target\s*=\s*(["\'])(.*?)\1', re.I)
REL_RE = re.compile(r'\s+rel\s*=\s*(["\'])(.*?)\1', re.I)


def classify(href):
    h = (href or '').strip()
    low = h.lower()
    if low.startswith('#'):
        return 'hash'
    if low.startswith('mailto:'):
        return 'mailto'
    if low.startswith('http://') or low.startswith('https://') or low.startswith('//'):
        return 'external'
    path = low.split('#', 1)[0].split('?', 1)[0]
    if path.endswith('.pdf'):
        return 'pdf'
    return 'internal'


def wants_new_tab(href):
    return classify(href) in ('external', 'pdf')


def _set_new_tab_attrs(tag):
    if TARGET_RE.search(tag):
        tag = TARGET_RE.sub(' target="_blank"', tag, count=1)
    else:
        tag = tag[:-1].rstrip() + ' target="_blank">'

    rel_match = REL_RE.search(tag)
    if rel_match:
        tokens = rel_match.group(2).split()
        for needed in ('noopener', 'noreferrer'):
            if needed not in tokens:
                tokens.append(needed)
        tag = tag[:rel_match.start()] + ' rel="' + ' '.join(tokens) + '"' + tag[rel_match.end():]
    else:
        tag = tag[:-1].rstrip() + ' rel="noopener noreferrer">'
    return tag


def _clear_new_tab_attrs(tag):
    target_match = TARGET_RE.search(tag)
    if target_match and target_match.group(2).strip().lower() == '_blank':
        tag = tag[:target_match.start()] + tag[target_match.end():]

    rel_match = REL_RE.search(tag)
    if rel_match:
        tokens = [t for t in rel_match.group(2).split() if t.lower() not in ('noopener', 'noreferrer')]
        if tokens:
            tag = tag[:rel_match.start()] + ' rel="' + ' '.join(tokens) + '"' + tag[rel_match.end():]
        else:
            tag = tag[:rel_match.start()] + tag[rel_match.end():]
    return tag


def normalize_anchor(tag):
    hm = HREF_RE.search(tag)
    if not hm:
        return tag
    href = hm.group(2)
    kind = classify(href)
    if kind in ('hash', 'mailto'):
        return tag
    if kind in ('external', 'pdf'):
        return _set_new_tab_attrs(tag)
    return _clear_new_tab_attrs(tag)


def normalize_html(html):
    return ANCHOR_RE.sub(lambda m: normalize_anchor(m.group(0)), html)


def normalize_tree(root):
    changed = 0
    for path in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
        raw = io.open(path, 'r', encoding='utf-8', newline='').read()
        new = normalize_html(raw)
        if new != raw:
            io.open(path, 'w', encoding='utf-8', newline='').write(new)
            changed += 1
            print('updated', os.path.relpath(path, root))
    print('files updated:', changed)


if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else r'E:\projects\coding\illuscence-labs'
    normalize_tree(target)
