# -*- coding: utf-8 -*-
import io, re, collections, sys, os

base = r'E:\projects\coding\illuscence-labs'
for f in ['q-sentinel/technical.html', 'mcp-canary/technical.html', 'mcp-provenance-protocol/technical.html']:
    s = io.open(os.path.join(base, f), encoding='utf-8').read()
    cls = collections.Counter()
    for m in re.finditer(r'class="([^"]+)"', s):
        for c in m.group(1).split():
            cls[c] += 1
    print('=====', f, 'classes:', len(cls))
    print(', '.join('%s(%d)' % (k, v) for k, v in cls.most_common(70)))
    print()
