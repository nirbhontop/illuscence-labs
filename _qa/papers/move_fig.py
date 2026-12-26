import io
p = r'E:\projects\coding\_qa\papers\canary_2.html'
s = io.open(p, encoding='utf-8').read()
a = s.find('<figure>')
b = s.find('</figure>') + len('</figure>')
fig = s[a:b]
s2 = s[:a] + s[b:]
marker = '<h4>3.3 · A transparent stdio monitor</h4>'
i = s2.find(marker)
assert i != -1
s2 = s2[:i] + fig + '\n\n' + s2[i:]
# tidy extra blank lines
while '\n\n\n' in s2:
    s2 = s2.replace('\n\n\n', '\n\n')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s2)
print('moved figure', len(fig), 'chars; new len', len(s2), 'fig at', s2.find('<figure>'), 'h4 3.1 at', s2.find('3.1 ·'), '3.2 at', s2.find('3.2 ·'), '3.3 at', s2.find('3.3 ·'))
