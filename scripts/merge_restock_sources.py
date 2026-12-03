import argparse,datetime,json,os,re,unicodedata,time
from urllib.parse import urljoin
import requests
from test_restock_sources import get,bandai
def norm(t):return unicodedata.normalize('NFKC',t or '')
def classify(name):
 name=re.sub(r'^(?:(?:画像なし|🆕\s*新作|プレバン限定|ホビーオンラインショップ|ガンダムベースオンラインショップ)\s*)+','',name)
 if re.search(r'デカール|^GD\s|オプションパーツ|カスタマイズ|ポケモン|聖闘士|ROBOT魂|超合金|フィギュアーツ|ゴルディーマーグ|カルバリーテンプル|ダンバイン|エルガイム|マクロス|エヴァンゲリオン|30MM|30MS|30MF|30MP|Figure-rise',name,re.I):return None,name
 m=re.search(r'(?<![A-Za-z])(MGEX|MGSD|HGUC|HGCE|HGAC|HGAGE|HGBF|HGBD|MG|HG|RG|PG|SD|FULL MECHANICS|RE/100|ENTRY GRADE|EG|BB戦士)(?![A-Za-z])',name)
 if m:
  g=m[1];return ('HG' if g.startswith('HG') else g),name[m.start():]
 if re.match(r'1/100\s+.*ガンダム',name):return 'Other',name
 return None,name
def index(month):
 u='https://notify.gunpla-info.net/p?m='+month
 rows={}
 for a in get(u).select('a[href]'):
  w=urljoin(u,a['href']);m=re.fullmatch(r'https://notify\.gunpla-info\.net/p/(\d{13}|pb\d+)/?',w)
  if not m:continue
  t=norm(a.get_text(' ',strip=True));k=m[1]
  if len(t)<=len(rows.get(k,{}).get('raw','')):continue
  months=sorted(set(f'{y}-{int(n):02}' for y,n in re.findall(r'(\d{4})年\s*(\d{1,2})月',t)))
  if month not in months:continue
  name=re.sub(r'\s+(?:MGEX|MGSD|MG|HG|RG|PG|SD|FULL MECHANICS)・.*$','',t)
  name=re.sub(r'^(?:🆕\s*新作|プレバン限定)\s*','',name)
  grade,name=classify(name)
  if not grade:print('EXCLUDED',name,flush=True);continue
  imgs=[urljoin(u,i.get('src') or i.get('data-src')) for i in a.select('img') if i.get('src') or i.get('data-src')]
  rows[k]=dict(date=month,name=name,grade=grade,url=w,monthUrl=u,source='非官方',provider='gunpla-info',raw=t,releaseMonths=months,newProduct='新作' in t,thumbnail=imgs[0] if imgs else None,**({'pbandaiId':k[2:]} if k.startswith('pb') else {'jan':k}))
 return list(rows.values())
def official(month):
 b,pages=bandai(month);out=[]
 for u,v in b.items():
  t=norm(v['text'])
  is_restock='再販' in t or '再版' in t
  if not is_restock:continue
  name=(norm(v['name']) or t).split('価格')[0].strip()
  grade,name=classify(name)
  if not grade or 'ゴルディーマーグ' in name:print('EXCLUDED OFFICIAL',name,flush=True);continue
  p=v['price'];out.append(dict(date=month,name=name,grade=grade,url=u,monthUrl=v['page'],source='官方',provider='pbandai',pbandaiId=re.search(r'item-(\d+)',u)[1],officialPriceJPY=p,referencePriceCNY=round(p*.04,2) if p else None,priceSource=v['page'],raw=t))
 print('official pages',len(pages),'reissue',len(out),flush=True)
 return out
def ids(x):
 out=set()
 for field in ('catalogId','jan','pbandaiId','kitId'):
  if x.get(field):out.add(field+':'+str(x[field]))
 u=x.get('url') or ''
 for pat,f in [(r'notify\.gunpla-info\.net/p/(\d{13})','jan'),(r'notify\.gunpla-info\.net/p/pb(\d+)','pbandaiId'),(r'p-bandai\.jp/item/item-(\d+)','pbandaiId'),(r'gunpla-zukan\.com/kit/(k\d+)','kitId')]:
  m=re.search(pat,u)
  if m:out.add(f+':'+m[1])
 return out
def namekey(x):
 n=norm(x.get('name')).lower()
 n=re.sub(r'^(?:画像なし|🆕\s*新作|プレバン限定|ホビーオンラインショップ)\s*','',n)
 n=re.sub(r'\s+(?:mgex|mgsd|mg|hg|rg|pg|sd|full mechanics)・.*$','',n)
 n=re.sub(r'(?:【|\[)(?:再販|再版|(?:\d+次[:：])?\s*\d{4}年\d{1,2}月発送)(?:】|\])','',n)
 n=re.sub(r'^(?:hguc|hgce|hgac|hgage|hgbf|hgbd|hg|mg|rg|pg|sd)\s+','',n)
 n=re.sub(r'^1/(?:144|100|60|48)\s+','',n)
 n=re.sub(r'^\d{1,3}\s+','',n)
 return (x.get('grade'),re.sub(r'\s+','',n).strip())
def merge(rows,catalog):
 aliases={}
 for m in catalog:
  i=m.get('identity',{});ks=ids(dict(catalogId=m['id'],jan=i.get('jan'),pbandaiId=i.get('pbandaiId'),kitId=i.get('gunplaZukanId')))
  for k in ks:aliases.setdefault(k,set()).update(ks)
 groups=[]
 for x in rows:
  ks=ids(x)
  for k in list(ks):ks.update(aliases.get(k,set()))
  hits=[g for g in groups if g[0]==x['date'][:7] and ks and g[1]&ks]
  if not hits:groups.append([x['date'][:7],ks,[x]]);continue
  g=hits[0];g[1].update(ks);g[2].append(x)
  for h in hits[1:]:g[1].update(h[1]);g[2].extend(h[2]);groups.remove(h)
 # Conservative exact normalized-name candidates, never merge conflicting IDs.
 buckets={}
 for g in groups:
  keys={namekey(x) for x in g[2]}
  for k in keys:
   if k[0] and len(k[1])>=4:buckets.setdefault((g[0],k),[]).append(g)
 removed=set();matched=0
 for gs in buckets.values():
  gs=[g for g in gs if id(g) not in removed]
  if len(gs)!=2:continue
  a,b=gs
  if not a[1] or not b[1]:continue
  if not any(k.startswith('kitId:') for k in a[1]|b[1]):continue
  if any(len({k for k in a[1]|b[1] if k.startswith(f+':')})>1 for f in ('catalogId','jan','pbandaiId','kitId')):continue
  if {x.get('provider') for x in a[2]} & {x.get('provider') for x in b[2]}:continue
  print('NAME MATCH CANDIDATE',a[0],a[2][0]['name'],b[2][0]['name'],flush=True)
  matched+=1
 print('NAME MATCH CANDIDATES',matched,flush=True)
 out=[]
 for month,ks,items in groups:
  best=max(items,key=lambda x:(x.get('source')=='官方',bool(x.get('officialPriceJPY'))))
  y=dict(best);sources=[]
  for x in items:
   sources.extend(x.get('sources',[]));sources.append({k:x[k] for k in ('url','source','provider','officialPriceJPY','priceSource','raw') if x.get(k) is not None})
   for k,v in x.items():
    if v is not None and not y.get(k):y[k]=v
  for k in ks:
   f,v=k.split(':',1)
   if len([a for a in ks if a.startswith(f+':')])==1:y[f]=v
  y['sources']=list({json.dumps(s,sort_keys=True,ensure_ascii=False):s for s in sources}.values())
  if y.get('officialPriceJPY'):y['referencePriceCNY']=round(y['officialPriceJPY']*.04,2)
  out.append(y)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--month',default='2027-02');ap.add_argument('--write',action='store_true');a=ap.parse_args()
 key=os.environ['SUPABASE_SERVICE_ROLE_KEY'];h={'apikey':key}
 if not key.startswith('sb_secret_'):h['Authorization']='Bearer '+key
 u='https://hmambzewodzejdbxarjv.supabase.co/rest/v1/member_restock_feed'
 def read():
  r=requests.get(u,headers=h,params={'id':'eq.1','select':'payload'},timeout=40);r.raise_for_status();return r.json()[0]['payload']
 p=read();old=p['records'];c=json.load(open('data/catalog.json'))
 incoming=[];errors=[]
 for fn in (index,official):
  try:
   rr=fn(a.month);incoming.extend(rr);print(fn.__name__,len(rr),flush=True)
  except Exception as e:
   errors.append(fn.__name__);print(fn.__name__,'FAILED',str(e),flush=True)
 if not incoming:
  if errors:raise RuntimeError('No source data; failed sources: '+','.join(errors))
  print('EMPTY RESULT',a.month,'both sources returned zero; existing records retained',flush=True);return
 if a.month=='2027-02':
  assert any(x.get('pbandaiId')=='1000261453' and x.get('officialPriceJPY')==4510 for x in incoming), 'Official Griepe regression failed'
  assert any(x.get('jan')=='4573102567673' for x in incoming), 'Info Dynames regression failed'
  assert sum(x.get('source')=='官方' for x in incoming)>=47, 'Official coverage regression'
 # Keep new products separate from reissue list unless already present in prior feed.
 for x in incoming:x['releaseType']='new' if x.get('newProduct') else 'restock'
 rows=merge(old+incoming,c)
 # Reuse only same-month or exact identity cached prices, preserving provenance.
 cache={}
 for x in rows:
  if x.get('officialPriceJPY'):
   for k in ids(x):cache.setdefault(k,[]).append(x)
 for x in rows:
  if x.get('officialPriceJPY'):continue
  candidates=[v for k in ids(x) for v in cache.get(k,[]) if v['date']<=x['date']]
  if candidates:
   v=max(candidates,key=lambda v:(v['date'],v.get('source')=='官方'))
   for k in ('officialPriceJPY','referencePriceCNY','priceSource','priceTaxIncluded','priceCheckedAt'):
    if v.get(k) is not None:x[k]=v[k]
   x['priceNote']='Cached identity price from '+v['date']+'; not a new month-specific confirmation'
 print('new products',sum(bool(x.get('newProduct') or x.get('releaseType')=='new') for x in rows),flush=True)
 print('before',len(old),'incoming',len(incoming),'after',len(rows),'priced',sum(bool(x.get('officialPriceJPY')) for x in rows),flush=True)
 assert len(rows)>0 and all(x.get('date') and x.get('name') for x in rows)
 if not a.write:return
 # Compare original payload to prevent overwriting concurrent maintenance.
 if read()!=p:raise RuntimeError('Concurrent update; retry later')
 q={**p,'records':rows,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 r=requests.patch(u,headers={**h,'Prefer':'return=representation'},params={'id':'eq.1'},json={'payload':q},timeout=60)
 r.raise_for_status()
 if read()['records']!=rows:raise RuntimeError('Write readback mismatch')
 print('VERIFIED',len(rows),flush=True)
 if errors:raise RuntimeError('Partial data saved; failed sources: '+','.join(errors))
if __name__=='__main__':main()
,'',n)
 n=re.sub(r'(?:【|\[)(?:再販|再版|(?:\d+次[:：])?\s*\d{4}年\d{1,2}月発送)(?:】|\])','',n)
 n=re.sub(r'^(?:hguc|hgce|hgac|hgage|hgbf|hgbd|hg|mg|rg|pg|sd)\s+','',n)
 n=re.sub(r'^1/(?:144|100|60|48)\s+','',n)
 n=re.sub(r'^\d{1,3}\s+','',n)
 return (x.get('grade'),re.sub(r'\s+','',n).strip())
def merge(rows,catalog):
 aliases={}
 for m in catalog:
  i=m.get('identity',{});ks=ids(dict(catalogId=m['id'],jan=i.get('jan'),pbandaiId=i.get('pbandaiId'),kitId=i.get('gunplaZukanId')))
  for k in ks:aliases.setdefault(k,set()).update(ks)
 groups=[]
 for x in rows:
  ks=ids(x)
  for k in list(ks):ks.update(aliases.get(k,set()))
  hits=[g for g in groups if g[0]==x['date'][:7] and ks and g[1]&ks]
  if not hits:groups.append([x['date'][:7],ks,[x]]);continue
  g=hits[0];g[1].update(ks);g[2].append(x)
  for h in hits[1:]:g[1].update(h[1]);g[2].extend(h[2]);groups.remove(h)
 out=[]
 for month,ks,items in groups:
  best=max(items,key=lambda x:(x.get('source')=='官方',bool(x.get('officialPriceJPY'))))
  y=dict(best);sources=[]
  for x in items:
   sources.extend(x.get('sources',[]));sources.append({k:x[k] for k in ('url','source','provider','officialPriceJPY','priceSource','raw') if x.get(k) is not None})
   for k,v in x.items():
    if v is not None and not y.get(k):y[k]=v
  for k in ks:
   f,v=k.split(':',1)
   if len([a for a in ks if a.startswith(f+':')])==1:y[f]=v
  y['sources']=list({json.dumps(s,sort_keys=True,ensure_ascii=False):s for s in sources}.values())
  if y.get('officialPriceJPY'):y['referencePriceCNY']=round(y['officialPriceJPY']*.04,2)
  out.append(y)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--month',default='2027-02');ap.add_argument('--write',action='store_true');a=ap.parse_args()
 key=os.environ['SUPABASE_SERVICE_ROLE_KEY'];h={'apikey':key}
 if not key.startswith('sb_secret_'):h['Authorization']='Bearer '+key
 u='https://hmambzewodzejdbxarjv.supabase.co/rest/v1/member_restock_feed'
 def read():
  r=requests.get(u,headers=h,params={'id':'eq.1','select':'payload'},timeout=40);r.raise_for_status();return r.json()[0]['payload']
 p=read();old=p['records'];c=json.load(open('data/catalog.json'))
 incoming=[];errors=[]
 for fn in (index,official):
  try:
   rr=fn(a.month);incoming.extend(rr);print(fn.__name__,len(rr),flush=True)
  except Exception as e:
   errors.append(fn.__name__);print(fn.__name__,'FAILED',str(e),flush=True)
 if not incoming:
  if errors:raise RuntimeError('No source data; failed sources: '+','.join(errors))
  print('EMPTY RESULT',a.month,'both sources returned zero; existing records retained',flush=True);return
 if a.month=='2027-02':
  assert any(x.get('pbandaiId')=='1000261453' and x.get('officialPriceJPY')==4510 for x in incoming), 'Official Griepe regression failed'
  assert any(x.get('jan')=='4573102567673' for x in incoming), 'Info Dynames regression failed'
  assert sum(x.get('source')=='官方' for x in incoming)>=47, 'Official coverage regression'
 # Keep new products separate from reissue list unless already present in prior feed.
 for x in incoming:x['releaseType']='new' if x.get('newProduct') else 'restock'
 rows=merge(old+incoming,c)
 # Reuse only same-month or exact identity cached prices, preserving provenance.
 cache={}
 for x in rows:
  if x.get('officialPriceJPY'):
   for k in ids(x):cache.setdefault(k,[]).append(x)
 for x in rows:
  if x.get('officialPriceJPY'):continue
  candidates=[v for k in ids(x) for v in cache.get(k,[]) if v['date']<=x['date']]
  if candidates:
   v=max(candidates,key=lambda v:(v['date'],v.get('source')=='官方'))
   for k in ('officialPriceJPY','referencePriceCNY','priceSource','priceTaxIncluded','priceCheckedAt'):
    if v.get(k) is not None:x[k]=v[k]
   x['priceNote']='Cached identity price from '+v['date']+'; not a new month-specific confirmation'
 print('new products',sum(bool(x.get('newProduct') or x.get('releaseType')=='new') for x in rows),flush=True)
 print('before',len(old),'incoming',len(incoming),'after',len(rows),'priced',sum(bool(x.get('officialPriceJPY')) for x in rows),flush=True)
 assert len(rows)>0 and all(x.get('date') and x.get('name') for x in rows)
 if not a.write:return
 # Compare original payload to prevent overwriting concurrent maintenance.
 if read()!=p:raise RuntimeError('Concurrent update; retry later')
 q={**p,'records':rows,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 r=requests.patch(u,headers={**h,'Prefer':'return=representation'},params={'id':'eq.1'},json={'payload':q},timeout=60)
 r.raise_for_status()
 if read()['records']!=rows:raise RuntimeError('Write readback mismatch')
 print('VERIFIED',len(rows),flush=True)
 if errors:raise RuntimeError('Partial data saved; failed sources: '+','.join(errors))
if __name__=='__main__':main()
