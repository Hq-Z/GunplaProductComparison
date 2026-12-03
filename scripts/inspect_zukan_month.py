from enrich_restocks import retrieve
from bs4 import BeautifulSoup
s=BeautifulSoup(retrieve('https://gunpla-zukan.com/saihan/2026-12/'),'html.parser')
for a in s.select('a[href*="k00930"]'):
 print('FAZZ LINK',str(a)[:3000],flush=True)
 for p in list(a.parents)[:4]:
  print('ANCESTOR',p.name,str(p)[:6000],flush=True)
for el in s.select('[data-kit="k00930"]'):
 print('FAZZ DATA',str(el)[:6000],flush=True)
assert s.select('a[href*="k00930"],[data-kit="k00930"]'), 'FAZZ not located'
