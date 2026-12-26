import sys
import pymupdf

pdf = sys.argv[1]
prefix = sys.argv[2]
pages = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
d = pymupdf.open(pdf)
print('pages', d.page_count)
print('meta title:', d.metadata.get('title'))
for i in range(d.page_count):
    if pages and (i + 1) not in pages:
        continue
    pix = d[i].get_pixmap(dpi=95)
    pix.save(f'{prefix}_p{i+1:02d}.png')
# report page text lengths
for i in range(d.page_count):
    txt = d[i].get_text().strip()
    lines = [l for l in txt.split('\n') if l.strip()]
    print(f'p{i+1}: {len(txt)} chars, first: {lines[0][:70] if lines else "(empty)"!r}')
