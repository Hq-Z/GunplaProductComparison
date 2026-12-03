from test_restock_sources import get
from urllib.parse import urljoin
import re,json,unicodedata
u='https://notify.gunpla-info.net/p?m=2027-02'
s=get(u);rows={}
for a in s.select('a[href]'):
 w=urljoin(u,a['href'])
 m=re.fullmatch(r'https://notify\.gunpla-info\.net/p/(\d{13}|pb\d+)/?',w)
 if not m:continue
 t=unicodedata.normalize('NFKC',a.get_text(' ',strip=True))
 imgs=[urljoin(u,i.get('src') or i.get('data-src') or '') for i in a.select('img') if i.get('src') or i.get('data-src')]
 r={'id':m[1],'text':t,'months':re.findall(r'(\d{4})年\s*(\d{1,2})月',t),'images':imgs,'new':'新作' in t,'pb':'プレバン限定' in t}
 if len(t)>len(rows.get(m[1],{}).get('text','')):rows[m[1]]=r
print('INDEX',len(rows),'JAN',sum(k.isdigit() for k in rows),'PB',sum(k.startswith('pb') for k in rows),'images',sum(bool(r['images']) for r in rows.values()),'months',sum(bool(r['months']) for r in rows.values()),flush=True)
for k in ['4573102698940','4573102629074','4573102635433','4573102567673','4580886844623','4573102640154','pb1000262239','pb1000260403']:
 print('SAMPLE',json.dumps(rows.get(k),ensure_ascii=False),flush=True)
assert all(k in rows for k in ['4573102567673','pb1000262239','pb1000260403'])
assert ('2027','3') in rows['4580886844623']['months']
assert rows['4580886844623']['new']
