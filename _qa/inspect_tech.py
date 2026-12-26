# -*- coding: utf-8 -*-
import io, re

base = r'E:\projects\coding\illuscence-labs'
for f in ['mcp-canary/technical.html', 'mcp-provenance-protocol/technical.html']:
    s = io.open(base + '/' + f, encoding='utf-8').read()
    print('=====', f, '=====')
    i = s.find('<nav class="site-nav"')
    j = s.find('</nav>', i)
    print(s[i:j + 6])
    i = s.find('proj-hero__actions')
    print('--- hero actions ---')
    print(s[i - 30:i + 560])
    i = s.find('footer-cols')
    j = s.find('</footer>', i)
    print('--- footer cols ---')
    print(s[i - 20:j][:1700])
    print('--- ending ---')
    print(repr(s[-120:]))
