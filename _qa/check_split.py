import io, os, re, hashlib, sys
sys.path.insert(0, r'E:\projects\coding\_qa')
from newtab_links import classify

SITES = {
    'illuscence-labs': r'E:\projects\coding\illuscence-labs',
    'q-sentinel': r'E:\projects\coding\sites\q-sentinel',
    'mcp-canary': r'E:\projects\coding\sites\mcp-canary',
    'mcp-provenance-protocol': r'E:\projects\coding\sites\mcp-provenance-protocol',
    'mcp-guard': r'E:\projects\coding\sites\mcp-guard',
}
ATTR = re.compile(r'<a\b[^>]*>', re.I | re.S)
HREF = re.compile(r'\bhref\s*=\s*"([^"]*)"', re.I | re.S)
TGT = re.compile(r'\btarget\s*=\s*"([^"]*)"', re.I)
REL = re.compile(r'\brel\s*=\s*"([^"]*)"', re.I)
ALL = re.compile(r'\b(?:href|src)\s*=\s*"([^"]*)"', re.I)

def sha(p):
    h = hashlib.sha256(); h.update(open(p, 'rb').read()); return h.hexdigest()[:12]

for name, root in SITES.items():
    print('=====', name)
    files = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != '.vercel']
        for f in fn: files.append(os.path.relpath(os.path.join(dp, f), root).replace('\\', '/'))
    print('  files:', len(files), 'total bytes:', sum(os.path.getsize(os.path.join(root, f)) for f in files))
    if name == 'illuscence-labs':
        print('  ', sorted(files))
    for rel in sorted(f for f in files if f.endswith('.html')):
        html = io.open(os.path.join(root, rel), encoding='utf-8').read()
        bad = []
        for a in ATTR.findall(html):
            hm = HREF.search(a)
            if not hm: continue
            href = hm.group(1)
            k = classify(href)
            t = TGT.search(a); r = REL.search(a)
            if k in ('external', 'pdf') or href.startswith('assets/') and href.endswith('.pdf'):
                if not t or t.group(1) != '_blank': bad.append('missing target: ' + href)
                if not r or 'noopener' not in r.group(1) or 'noreferrer' not in r.group(1): bad.append('missing rel: ' + href)
            elif k == 'internal' or (k == 'pdf' and href.startswith('assets/')):
                if t: bad.append('internal has target: ' + href)
        for v in ALL.findall(html):
            if v.startswith(('http://', 'https://', '//', 'mailto:', '#')): continue
            p = v.split('#')[0].split('?')[0]
            if not p: continue
            full = os.path.normpath(os.path.join(root, p))
            if not os.path.isfile(full): bad.append('MISSING FILE: ' + v)
        exts = sorted(set(v for v in ALL.findall(html) if v.startswith(('http://', 'https://'))))
        local_pdfs = sorted(set(v for v in ALL.findall(html) if v.endswith('.pdf') and not v.startswith('http')))
        print('  ', rel, '| bad:', bad or 'none')
        if rel in ('index.html',):
            print('      external hosts:', sorted(set(re.sub(r'^(https?://[^/]+).*', r'\1', v) for v in exts)))
        print('      local pdfs:', local_pdfs)
