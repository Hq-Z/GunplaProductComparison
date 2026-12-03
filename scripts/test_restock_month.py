import re, json, time, unicodedata
import requests
from test_restock_sources import info,bandai,get,price
def norm(s):return unicodedata.normalize('NFKC',s or '')
def detail(item):
 url,name=item
 try:
  time.sleep(3)
  s=get(url);t=norm(s.get_text(' ',strip=True))
  p=price(s,'定価')
  grade=re.search(r'ブランド\s*[:：]?\s*(HGUC|HGCE|HG|MG|RG|PG|SD|FULL MECHANICS)',t)
  return {'url':url,'name':name,'jan':url.rstrip('/').split('/')[-1],'price':p,'grade':grade[1] if grade else None,'text':t[:500]}
 except requests.HTTPError as e:return {'url':url,'error':str(e),'status':e.response.status_code,'retryAfter':e.response.headers.get('Retry-After')}
 except Exception as e:return {'url':url,'error':str(e)}
def collect(month):
 a=info(month)
 rows=[]
 for item in list(a.items())[:20]:
  row=detail(item);rows.append(row)
  if row.get('status')==429:
   print('RATE LIMITED: stop source; Retry-After',row.get('retryAfter'),flush=True);break
 b,pages=bandai(month)
 official=[{'url':u,**v} for u,v in b.items() if '再販' in norm(v['text']) or '再版' in norm(v['text'])]
 print('MONTH',month,'info',len(rows),'priced',sum(bool(x.get('price')) for x in rows),'errors',sum('error' in x for x in rows),'official pages',len(pages),'all',len(b),'reissues',len(official),'priced',sum(bool(x['price']) for x in official),flush=True)
 for x in rows:
  if 'error' in x:print('ERROR',x,flush=True)
 for x in official:print('OFFICIAL',json.dumps(x,ensure_ascii=False),flush=True)
 for x in rows:print('INFO',json.dumps(x,ensure_ascii=False),flush=True)
 assert rows and official
 assert not any('error' in x for x in rows), 'Partial detail collection; not a full success'
 assert all(x.get('price') for x in rows), 'Missing price in bounded sample'
 assert any('1000261453' in x['url'] and x['price']==4510 for x in official)
if __name__=='__main__':collect('2027-02')
