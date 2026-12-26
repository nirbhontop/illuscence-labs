# -*- coding: utf-8 -*-
import io, os, re, glob, shutil
HERE = os.getcwd()
BK = os.path.join(HERE, '_v1_backup')
os.makedirs(BK, exist_ok=True)
for f in glob.glob('*.html') + ['paper.css', 'paper_common.py', 'render.mjs', 'build_canary.py', 'build_mpp.py', 'build_guard.py']:
    dst = os.path.join(BK, f)
    if not os.path.exists(dst):
        shutil.copy2(os.path.join(HERE, f), dst)

SVG_MAPS = {
 'canary_2.html': {
   '#1a150c': '#ffffff', '#241c10': '#ffffff', '#221a0f': '#ffffff',
   '#5a4a26': '#000000', '#4b3e22': '#666666',
   '#f3ead6': '#000000', '#c8b890': '#333333', '#b7a67b': '#444444',
   '#f5c451': '#000000', '#ffd98a': '#222222',
 },
 'mpp_2.html': {
   '#4d5fd6': '#000000', '#7d8ff5': '#888888', '#c3cbf3': '#000000',
   '#8796ee': '#000000', '#f3f4fd': '#ffffff', '#f7f7fb': '#ffffff',
   '#e2e5f3': '#888888', '#17171d': '#000000', '#2b2b33': '#000000',
   '#5d5c66': '#333333', '#8a8890': '#555555', '#6a6a75': '#444444', '#6a6f9e': '#444444',
 },
 'guard_2.html': {
   '#241510': '#ffffff', '#1d110c': '#ffffff', '#5a3322': '#000000', '#4b2a1c': '#000000',
   '#f6ebe6': '#000000', '#d6bcae': '#333333', '#bfa294': '#444444',
   '#ffa285': '#000000', '#ffc9b5': '#222222',
 },
}

def recolor_svgs(s, mapping):
    def repl(m):
        svg = m.group(0)
        for a, b in mapping.items():
            svg = re.sub(re.escape(a), b, svg, flags=re.I)
        svg = svg.replace("font-family=\"'IBM Plex Mono', Consolas, monospace\"", "font-family=\"'Times New Roman', Times, serif\"")
        svg = svg.replace('font-family="Archivo, Arial, sans-serif"', 'font-family="Times New Roman, Times, serif"')
        return svg
    return re.sub(r'<svg\b.*?</svg>', repl, s, flags=re.S)

cap_pat = re.compile(r'(?P<table><div class="table-wrap[^"]*">\s*<table>.*?</table>\s*</div>)\s*(?P<cap><p class="table-cap">.*?</p>)', re.S)

for fn in sorted(glob.glob('canary_*.html') + glob.glob('mpp_*.html') + glob.glob('guard_*.html')):
    s = io.open(fn, encoding='utf-8').read()
    orig = s
    if fn.endswith('_1.html'):
        s = s.replace('<div class="paper-meta-row">', '<header class="paper-head">\n<div class="paper-meta-row">', 1)
        i = s.find('<div class="paper-byline">')
        j = s.find('<h3 class="sec">', i)
        assert i > 0 and j > i, fn
        before = s[i:j]
        k = before.rfind('</div>')
        assert k > 0, fn
        before = before[:k] + '</div>\n</header>\n\n'
        s = s[:i] + before + s[j:]

    s = s.replace('<h3 class="sec"><span class="sec-num">00</span> Abstract</h3>', '<h3 class="sec sec--plain">Abstract</h3>')
    s = s.replace('<h3 class="sec"><span class="sec-num">R</span> References</h3>', '<h3 class="sec sec--plain">References</h3>')
    s = s.replace('<h3 class="sec"><span class="sec-num">A</span> Appendix: reproducibility</h3>', '<h3 class="sec sec--plain">Appendix: reproducibility</h3>')
    def secnum(m):
        return '<h3 class="sec"><span class="sec-num">%d</span> %s</h3>' % (int(m.group(1)), m.group(2))
    s = re.sub(r'<h3 class="sec"><span class="sec-num">(0[1-9])</span> ([^<]+)</h3>', secnum, s)

    s, ncap = cap_pat.subn(lambda m: m.group('cap') + '\n' + m.group('table'), s)
    # strip inline colours from bar fills so the stylesheet controls grayscale
    s = re.sub(r'(<span class="bar-fill[^"]*"[^>]*?)background:#[0-9a-fA-F]+;?', r'\1', s)
    # grayscale legend swatches
    if fn == 'canary_3.html':
        s = s.replace('style="color:#c9962a"', 'style="color:#000000"')
        s = s.replace('style="color:#d98b7a"', 'style="color:#666666"')
        s = s.replace('style="color:#dcc582"', 'style="color:#b0b0b0"')
    if fn == 'guard_3.html':
        s = s.replace('style="color:#b8b6ae"', 'style="color:#b8b8b8"')
        s = s.replace('style="color:#e88966"', 'style="color:#000000"')

    if fn in SVG_MAPS:
        s = recolor_svgs(s, SVG_MAPS[fn])

    if s != orig:
        io.open(fn, 'w', encoding='utf-8', newline='\n').write(s)
        print(fn, 'updated; captions moved:', ncap)
    else:
        print(fn, 'unchanged; captions moved:', ncap)
