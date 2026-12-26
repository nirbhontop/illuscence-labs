import io, re
s = io.open(r'E:\projects\coding\mcp-guard\src\rules.rs', encoding='utf-8').read()
print(len(s.splitlines()), 'lines')
for pat in [r'rule_id:\s*"([^"]+)"', r'title:\s*"([^"]+)"', r'Severity::(Critical|High|Medium|Low)']:
    print(pat, re.findall(pat, s))
