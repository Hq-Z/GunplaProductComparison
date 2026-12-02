#!/usr/bin/env python3
"""Read-only live parser smoke test. Never touches Supabase."""
import re
import sys
import requests
from bs4 import BeautifulSoup

BASE="https://gunpla-zukan.com"
CASES={"k00586":4180,"k01399":2090,"k00357":None}

def parse_price(html):
    soup=BeautifulSoup(html,"html.parser")
    for tag in soup(["script","style","nav","footer"]):
        tag.decompose()
    candidates=[]
    # Table rows, definition lists, paragraphs and section text.
    for el in soup.select("tr, dl, p, li, section, article, div"):
        text=el.get_text(" ",strip=True)
        if "定価" not in text or len(text)>800:continue
        pos=text.find("定価")
        near=text[pos:pos+280]
        m=re.search(r"([\d,]{3,8})\s*円",near)
        if m:candidates.append((len(near),int(m.group(1).replace(",","")),near))
    if not candidates:
        text=soup.get_text(" ",strip=True)
        for m in re.finditer("定価",text):
            near=text[m.end():m.end()+160]
            p=re.search(r"([\d,]{3,8})\s*円",near)
            if p:candidates.append((160,int(p.group(1).replace(",","")),near))
    if not candidates:return None
    _,value,near=min(candidates,key=lambda x:x[0])
    year_match=re.search(r"((?:19|20)\d{2})年\s*発売",near)
    return dict(officialPriceJPY=value,referencePriceCNY=round(value*.04,2),
                priceYear=int(year_match.group(1)) if year_match else None,
                priceYearMeaning="release_year_not_confirmed_price_year" if year_match else None,
                priceNote=near[:250])

def fixture_test():
    assert parse_price("<table><tr><th>定価（税込）</th><td>4,180円</td></tr></table>")["officialPriceJPY"]==4180
    v=parse_price("<dl><dt>定価（公式の表示）</dt><dd>2,090円（2005年発売。発売時の価格か、値上げ後の価格かは区別できません）</dd></dl>")
    assert v["officialPriceJPY"]==2090 and v["priceYear"]==2005
    assert parse_price("<main><p>無関係な文章</p></main>") is None
    print("Fixture tests: 3/3 PASS",flush=True)

def live_test():
    ok=0
    with requests.Session() as session:
        session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; GunplaLabSmokeTest/1.0)"})
        for kit,expected in CASES.items():
            url=f"{BASE}/kit/{kit}/"
            try:
                r=session.get(url,timeout=(8,18))
                decoded=r.content.decode("utf-8",errors="replace")
                parsed=parse_price(decoded) if r.ok else None
                soup=BeautifulSoup(decoded,"html.parser")
                labels=[soup.get_text(" ",strip=True)[max(0,m.start()-20):m.start()+150] for m in list(re.finditer("定価",soup.get_text(" ",strip=True)))[:2]]
                good=r.ok and parsed is not None and (expected is None or parsed["officialPriceJPY"]==expected)
                print(f"{kit}: HTTP={r.status_code} bytes={len(r.content)} title={str(soup.title.get_text(' ',strip=True) if soup.title else '')[:90]!r} parsed={parsed} expected={expected} {'PASS' if good else 'FAIL'}",flush=True)
                if not good:print(f"{kit}: price_label_samples={labels}",flush=True)
                if good:ok+=1
            except requests.RequestException as e:
                print(f"{kit}: REQUEST_ERROR={type(e).__name__} {str(e)[:200]}",flush=True)
        url=BASE+"/saihan/2026-12/"
        try:
            r=session.get(url,timeout=(8,18));soup=BeautifulSoup(r.text,"html.parser")
            a=soup.select('li[data-kit], a[href*="/kit/k"]')
            print(f"month: HTTP={r.status_code} bytes={len(r.content)} kit_elements={len(a)}",flush=True)
        except requests.RequestException as e:
            print(f"month: REQUEST_ERROR={type(e).__name__} {str(e)[:200]}",flush=True)
    if ok!=len(CASES):
        print(f"Live price checks: {ok}/{len(CASES)}. STOP: do not run bulk.",flush=True)
        sys.exit(1)
    print("Live parser checks passed. Bulk may be enabled after review.",flush=True)

if __name__=="__main__":
    fixture_test()
    live_test()
