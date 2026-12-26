# -*- coding: utf-8 -*-
"""Split the single illuscence-labs site into five standalone, self-contained
static sites, each deployable to its own Vercel project:

  illuscence-labs/                    -> Illuscence Labs (lab home only)
  sites/q-sentinel/                   -> https://q-sentinel-mcp.vercel.app
  sites/mcp-canary/                   -> https://mcp-canary.vercel.app
  sites/mcp-provenance-protocol/      -> https://mcp-provenance-protocol.vercel.app
  sites/mcp-guard/                    -> https://mcp-guard-one.vercel.app

Cross-site links become absolute URLs (so they open in a new tab under the
site's link policy); in-site links stay relative and in the same tab.

The untouched monolith is copied to _qa/site_pre_split/ before anything runs
and is the source of truth this script reads from, so it is safe to re-run.
"""
import io
import os
import re
import shutil
import sys

ROOT = r'E:\projects\coding'
SRC = os.path.join(ROOT, 'illuscence-labs')
SITES = os.path.join(ROOT, 'sites')
BACKUP = os.path.join(ROOT, '_qa', 'site_pre_split')
sys.path.insert(0, os.path.join(ROOT, '_qa'))
from newtab_links import classify, normalize_html  # noqa: E402

LAB_URL = 'https://illuscence-labs.vercel.app'
SITE_URLS = {
    'q-sentinel': 'https://q-sentinel-mcp.vercel.app',
    'mcp-canary': 'https://mcp-canary.vercel.app',
    'mcp-provenance-protocol': 'https://mcp-provenance-protocol.vercel.app',
    'mcp-guard': 'https://mcp-guard-one.vercel.app',
}
PDFS = {
    'q-sentinel': 'q-sentinel.pdf',
    'mcp-canary': 'mcp-canary.pdf',
    'mcp-provenance-protocol': 'mcp-provenance-protocol.pdf',
    'mcp-guard': 'mcp-guard.pdf',
}
VERCEL_JSON = '''{
  "framework": null,
  "buildCommand": "",
  "installCommand": ""
}
'''
HREF_RE = re.compile(r'href=(["\'])(.*?)\1', re.I | re.S)


def read(path):
    return io.open(path, 'r', encoding='utf-8', newline='').read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='utf-8', newline='').write(text)


def backup_monolith():
    if os.path.isdir(BACKUP):
        print('backup already present:', BACKUP)
        return
    shutil.copytree(SRC, BACKUP)
    print('backed up monolith ->', BACKUP)


def map_lab(href):
    kind = classify(href)
    if kind in ('hash', 'mailto', 'external'):
        return href
    path, sep, frag = href.partition('#')
    m = re.match(r'^(q-sentinel|mcp-canary|mcp-provenance-protocol|mcp-guard)/(index\.html|technical\.html)$', path)
    if m:
        site, page = m.groups()
        tail = '/' if page == 'index.html' else '/technical.html'
        return SITE_URLS[site] + tail + (('#' + frag) if sep else '')
    m = re.match(r'^assets/papers/(.+)\.pdf$', path)
    if m:
        name = m.group(1) + '.pdf'
        for site, pdf in PDFS.items():
            if pdf == name:
                return SITE_URLS[site] + '/assets/papers/' + pdf + (('#' + frag) if sep else '')
        raise ValueError('unknown paper ' + href)
    if path in ('index.html', '') or path.startswith('assets/'):
        return path + (('#' + frag) if sep else '')
    raise ValueError('unmapped lab link ' + href)


def map_project(href, site):
    kind = classify(href)
    if kind in ('hash', 'mailto', 'external'):
        return href
    if href.startswith('../'):
        rest = href[3:]
        path, sep, frag = rest.partition('#')
        parts = path.split('/')
        first = parts[0]
        tail = '/'.join(parts[1:])
        if first == 'index.html':
            return LAB_URL + '/' + (('#' + frag) if sep else '')
        if first in SITE_URLS:
            if first == site:
                return tail + (('#' + frag) if sep else '')
            if tail == 'index.html':
                tail = ''
            return SITE_URLS[first] + '/' + tail + (('#' + frag) if sep else '')
        if first == 'assets':
            return href[3:]
        raise ValueError('unmapped %s link %s' % (site, href))
    return href


def transform_lab(html):
    html = HREF_RE.sub(lambda m: 'href=' + m.group(1) + map_lab(m.group(2)) + m.group(1), html)
    return normalize_html(html)


def transform_project(html, site):
    # head/script/stylesheet asset paths first (double-quoted in all pages)
    html = html.replace('"../assets/', '"assets/')
    html = HREF_RE.sub(lambda m: 'href=' + m.group(1) + map_project(m.group(2), site) + m.group(1), html)
    return normalize_html(html)


def build_project_sites():
    os.makedirs(SITES, exist_ok=True)
    # Clear previous build output, but keep the Vercel project links (.vercel)
    # and the README next to the site folders.
    for name in os.listdir(SITES):
        p = os.path.join(SITES, name)
        if name in SITE_URLS and os.path.isdir(p):
            for child in os.listdir(p):
                if child == '.vercel':
                    continue
                cp = os.path.join(p, child)
                if os.path.isdir(cp):
                    shutil.rmtree(cp)
                else:
                    os.remove(cp)
    for site, pdf in PDFS.items():
        out = os.path.join(SITES, site)
        for rel in (
            'assets/css/lab.css',
            'assets/css/base.css',
            'assets/css/demos.css',
            'assets/css/notes.css',
            'assets/css/project.css',
            'assets/js/lab.js',
            'assets/js/objects.js',
            'assets/js/site.js',
            'assets/brand/favicon.svg',
        ):
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(BACKUP, rel), dst)
        os.makedirs(os.path.join(out, 'assets', 'papers'), exist_ok=True)
        shutil.copy2(os.path.join(BACKUP, 'assets', 'papers', pdf),
                     os.path.join(out, 'assets', 'papers', pdf))
        for page in ('index.html', 'technical.html'):
            raw = read(os.path.join(BACKUP, site, page))
            new = transform_project(raw, site)
            left = re.findall(r'\.\./[^"\' )]+', new)
            if left:
                raise SystemExit('%s/%s: leftover parent refs: %r' % (site, page, sorted(set(left))))
            write(os.path.join(out, page), new)
        write(os.path.join(out, 'vercel.json'), VERCEL_JSON)
        print('built', out)


def build_lab_site():
    # home page
    raw = read(os.path.join(BACKUP, 'index.html'))
    write(os.path.join(SRC, 'index.html'), transform_lab(raw))
    # keep only the assets the lab home actually uses
    for rel in (
        'assets/css/lab.css',
        'assets/js/lab.js',
        'assets/js/objects.js',
        'assets/brand/favicon.svg',
        'assets/brand/lockup-light.png',
    ):
        dst = os.path.join(SRC, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(BACKUP, rel), dst)
    for d in ('q-sentinel', 'mcp-canary', 'mcp-provenance-protocol', 'mcp-guard', os.path.join('assets', 'papers')):
        p = os.path.join(SRC, d)
        if os.path.isdir(p):
            shutil.rmtree(p)
    for rel in (
        'assets/css/base.css', 'assets/css/demos.css', 'assets/css/notes.css',
        'assets/css/project.css', 'assets/css/home.css',
        'assets/js/site.js',
        'assets/brand/Main@1x.png', 'assets/brand/mark.svg', 'assets/brand/logo.png',
    ):
        p = os.path.join(SRC, rel)
        if os.path.isfile(p):
            os.remove(p)
    write(os.path.join(SRC, 'vercel.json'), VERCEL_JSON)
    print('built lab site', SRC)


def report():
    print('\n== remaining ../ refs in lab home ==')
    print(sorted(set(re.findall(r'\.\./[^"\' )]+', read(os.path.join(SRC, 'index.html'))))))


if __name__ == '__main__':
    backup_monolith()
    build_project_sites()
    build_lab_site()
    report()
