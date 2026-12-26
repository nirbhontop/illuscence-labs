import io, re, html
s = io.open(r'E:\projects\coding\mcp-guard\docs\paper.html', encoding='utf-8').read()
t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S)
t = re.sub(r'<[^>]+>', ' ', t)
t = html.unescape(re.sub(r'\s+', ' ', t))
for m in re.finditer(r'[^.]*\b(17|fourteen|14|rule[s]?)\b[^.]*\.', t):
    seg = m.group(0).strip()
    if len(seg) < 400:
        print('-', seg)
ids = sorted(set(re.findall(r'\b(?:MCP|SEC|INJ|ENV)-\d{3}\b', t)))
print('IDs found:', ids, len(ids))
for m in re.finditer(r'[^.]*\b(rule set|three groups|four groups|groups)\b[^.]*\.', t):
    print('*', m.group(0).strip()[:400])
