import io, re, urllib.request, urllib.error, sys

SITES = {
    'illuscence-labs': ('https://illuscence-labs.vercel.app', r'E:\projects\coding\illuscence-labs', ['index.html', '']),
    'q-sentinel': ('https://q-sentinel-mcp.vercel.app', r'E:\projects\coding\sites\q-sentinel', ['index.html', 'technical.html']),
    'mcp-canary': ('https://mcp-canary.vercel.app', r'E:\projects\coding\sites\mcp-canary', ['index.html', 'technical.html']),
    'mcp-provenance-protocol': ('https://mcp-provenance-protocol.vercel.app', r'E:\projects\coding\sites\mcp-provenance-protocol', ['index.html', 'technical.html']),
    'mcp-guard': ('https://mcp-guard-one.vercel.app', r'E:\projects\coding\sites\mcp-guard', ['index.html', 'technical.html']),
}
UA = {'User-Agent': 'Mozilla/5.0 illuscence-split-check'}

def get(url, method='GET'):
    req = urllib.request.Request(url, method=method, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read() if method == 'GET' else b''
            return r.status, r.headers.get('Content-Type', ''), len(data), r.geturl(), data
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Content-Type', ''), 0, url, b''
    except Exception as e:
        return 'ERR', str(e)[:60], 0, url, b''

checked = {}
def check(url):
    if url in checked: return checked[url]
    st, ct, ln, final, _ = get(url, 'GET')
    checked[url] = (st, ct, ln, final)
    return checked[url]

ok = True
for name, (base, root, pages) in SITES.items():
    print('=====', name, base)
    for pg in pages:
        url = base + '/' + pg
        st, ct, ln, final, body = get(url)
        title = ''
        if body:
            m = re.search(r'<title>(.*?)</title>', body.decode('utf-8', 'replace'), re.S)
            title = (m.group(1).strip() if m else '')[:62]
        print(f'  {url} -> {st} {ct} {ln}B final={final} title={title!r}')
        if st != 200 or 'text/html' not in ct or not body: ok = False; continue
        html = body.decode('utf-8', 'replace')
        for attr in re.findall(r'\b(?:href|src)="([^"]+)"', html):
            if attr.startswith(('mailto:', '#')): continue
            if attr.startswith(('https://github.com', 'https://discord.com', 'https://fonts.')): continue
            if attr.startswith('https://') and not attr.startswith(tuple(b for b, _, _ in SITES.values())):
                continue
            if attr.startswith('https://'):
                target = attr
            else:
                target = base + '/' + attr.lstrip('./')
            s2, c2, l2, f2 = check(target)
            if s2 != 200:
                ok = False
                print('      BROKEN', s2, target, 'from', pg)
    # key assets
    for asset in ['assets/css/lab.css'] + (['assets/brand/lockup-light.png'] if name == 'illuscence-labs' else ['assets/css/project.css', 'assets/js/site.js']):
        st, ct, ln, final = check(base + '/' + asset)
        print(f'  asset {asset} -> {st} {ct} {ln}B')
        if st != 200: ok = False
print('\nTOTAL unique URLs checked:', len(checked), '| broken:', sum(1 for v in checked.values() if v[0] != 200))
print('RESULT', 'PASS' if ok else 'FAIL')
