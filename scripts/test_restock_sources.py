import re, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse,parse_qs,urldefrag
def get(url):
 r=requests.get(url,timeout=25,headers={'User-Agent':'GunplaLab/1.0'});r.raise_for_status()
 return BeautifulSoup(r.content.decode('utf-8',errors='replace'),'html.parser')
def links(s,url,pattern):
 return {urljoin(url,a['href']):a.get_text(' ',strip=True) for a in s.select('a[href]') if re.search(pattern,urljoin(url,a['href']))}
def price(s,label):
 t=s.get_text(' ',strip=True)
 m=re.search(label+r'\s*[:：]?\s*([\d,]+)\s*円',t)
 return int(m[1].replace(',','')) if m else None
def info(month):
 u='https://notify.gunpla-info.net/p?m='+month
 return links(get(u),u,r'^https://notify\.gunpla-info\.net/p/\d{13}/?$')
def bandai(month):
 u='https://online.bandai-hobby.net/products/'+month.replace('-','')+'_shipping/'
 todo=[u];seen=set();products={}
 while todo:
  v=todo.pop(0)
  if v in seen:continue
  if len(seen)>=100:raise RuntimeError('pagination limit reached')
  s=get(v);seen.add(v)
  for a in s.select('a[href]'):
   w=urljoin(v,a['href'])
   if not re.match(r'^https://p-bandai\.jp/item/item-\d+/?(?:\?.*)?
  for a in s.select('a[href]'):
   w=urldefrag(urljoin(v,a['href']))[0]
   if parse_qs(urlparse(w).query).get('page')==['1']:w=u
   if urlparse(w).netloc==urlparse(u).netloc and urlparse(w).path==urlparse(u).path and 'page' in parse_qs(urlparse(w).query) and w not in seen:todo.append(w)
 return products,seen
if __name__=='__main__':
 a=info('2027-02');u='https://notify.gunpla-info.net/p/4573102567673'
 assert any(x.rstrip('/')==u for x in a), 'Dynames detail not found in monthly index'
 s=get(u);t=s.get_text(' ',strip=True)
 assert price(s,'定価')==5610 and '2027年2月' in t and '4573102567673' in t
 print('Gunpla Info PASS',len(a),flush=True)
 b,pages=bandai('2027-02');u='https://p-bandai.jp/item/item-1000261453/'
 print('Bandai pages',sorted(pages),'products',len(b),flush=True)
 assert any(x.split('?')[0].rstrip('/')==u.rstrip('/') for x in b)
 assert len(pages)>=7
 print('Griepe directory record',b.get(u),flush=True)
 assert b[u]['price']==4510
 print('Directory priced',sum(bool(x['price']) for x in b.values()),flush=True)
 print('Bandai PASS',flush=True)
,w):continue
   w=w.split('?')[0].rstrip('/')+'/'
   title=a.get_text(' ',strip=True)
   node=a
   for _ in range(5):
    t=node.get_text(' ',strip=True)
    if re.search(r'価格\s*[:：]?\s*[\d,]+\s*円',t) and len(links(node,v,r'^https://p-bandai\.jp/item/item-\d+'))==1:break
    if not node.parent:break
    node=node.parent
   p=price(node,'価格') if len(links(node,v,r'^https://p-bandai\.jp/item/item-\d+'))==1 else None
   old=products.get(w,{})
   if p or not old:products[w]={'name':title,'price':p,'page':v,'text':node.get_text(' ',strip=True)[:350]}
  for a in s.select('a[href]'):
   w=urldefrag(urljoin(v,a['href']))[0]
   if parse_qs(urlparse(w).query).get('page')==['1']:w=u
   if urlparse(w).netloc==urlparse(u).netloc and urlparse(w).path==urlparse(u).path and 'page' in parse_qs(urlparse(w).query) and w not in seen:todo.append(w)
 return products,seen
if __name__=='__main__':
 a=info('2027-02');u='https://notify.gunpla-info.net/p/4573102567673'
 assert any(x.rstrip('/')==u for x in a), 'Dynames detail not found in monthly index'
 s=get(u);t=s.get_text(' ',strip=True)
 assert price(s,'定価')==5610 and '2027年2月' in t and '4573102567673' in t
 print('Gunpla Info PASS',len(a),flush=True)
 b,pages=bandai('2027-02');u='https://p-bandai.jp/item/item-1000261453/'
 print('Bandai pages',sorted(pages),'products',len(b),flush=True)
 assert any(x.split('?')[0].rstrip('/')==u.rstrip('/') for x in b)
 assert len(pages)>=7
 assert price(get(u),'価格')==4510
 print('Bandai PASS',flush=True)
