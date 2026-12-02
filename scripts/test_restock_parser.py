#!/usr/bin/env python3
"""Read-only live parser smoke test. Never touches Supabase."""
import re
import sys
import requests
from bs4 import BeautifulSoup

BASE="https://gunpla-zukan.com"
CASES={"k00586":4180,"k01399":2090,"k00357":4070}

def parse_price(html):
    soup=BeautifulSoup(html,"html.parser")
    for tag in soup(["script","style","nav","footer"]):
        tag.decompose()
    root=soup.select_one("main") or soup
    text=root.get_text(" ",strip=True)
    # Strict label + value. Do NOT match discount labels like "定価−962円".
    rx=r"定価(?:\s*[（(][^）)]{0,40}[）)])?\s*[:：]?\s*([\d,]{3,8})\s*円"
    m=re.search(rx,text)
    if not m:return None
    v=int(m.group(1).replace(",",""))
    if not 100<=v<=200000:return None
    near=text[m.start():m.end()+120]
    tax=bool(re.match(r"\s*[（(](?:税\d+%込|税込)[）)]",text[m.end():]))
    release=re.search(r"発売日\s*((?:19|20)\d{2})年|((?:19|20)\d{2})年\s*発売",text)
    release_year=int(release.group(1) or release.group(2)) if release else None
    # When tax/current-price basis is unclear, the annotation is release year,
    # not an assertion that the listed figure was the launch MSRP.
    yr=release_year if not tax and release_year and release_year<=2015 else None
    return dict(officialPriceJPY=v,referencePriceCNY=round(v*.04,2),
                priceYear=yr,priceYearMeaning="release_year_not_confirmed_price_year" if yr else None,
                priceTaxIncluded=tax or None,priceNote=near[:250])

def fixture_test():
    assert parse_price("<table><tr><th>定価（税込）</th><td>4,180円</td></tr></table>")["officialPriceJPY"]==4180
    v=parse_price("<dl><dt>定価（公式の表示）</dt><dd>2,090円（2005年発売。発売時の価格か、値上げ後の価格かは区別できません）</dd></dl>")
    assert v["officialPriceJPY"]==2090 and v["priceYear"]==2005
    assert parse_price("<main><p>無関係な文章</p></main>") is None
    assert parse_price("<main><p>定価−962円</p><p>定価 4,180円 （税10%込）</p></main>")["officialPriceJPY"]==4180
    print("Fixture tests: 4/4 PASS",flush=True)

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
