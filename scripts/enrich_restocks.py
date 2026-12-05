#!/usr/bin/env python3
"""Private Supabase restock enrichment. Live parser is tested separately."""
import argparse
import concurrent.futures
import datetime
import os
import re
import time
import unicodedata
from collections import defaultdict
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from test_restock_parser import parse_price, BASE

PROJECT="https://hmambzewodzejdbxarjv.supabase.co"
FIELDS=("officialPriceJPY","referencePriceCNY","priceYear","priceNote",
        "priceTaxIncluded","priceSource","priceCheckedAt")
def norm(s):
    return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(s or ""))).lower().replace("・","")

def name_keys(s):
    key=norm(s)
    variants={key}
    grades=r"(?:HGCE|HGUC|HGAGE|HGAC|HGBF|HGBD|MG|HG|RG|PG|SD|FM|FULLMECHANICS)"
    # Only reduce repeated grade and scale boilerplate; never discard variants.
    for _ in range(2):
        variants|={re.sub(r"^"+grades+r"(?="+grades+r"|1/|[^a-z])","",v,flags=re.I) for v in list(variants)}
    variants|={re.sub(r"^1/(?:144|100|60)","",v) for v in list(variants)}
    variants|={re.sub(r"1/(?:144|100|60)$","",v) for v in list(variants)}
    return {x for x in variants if x}

def core_key(s, grade=""):
    t=unicodedata.normalize("NFKC",str(s or "")).upper()
    g=re.match(r"^(HG[A-Z]*|MG|RG|PG|SD|FM)\b",t)
    grade=(grade or (g.group(1) if g else "")).upper()
    if grade.startswith("HG"):grade="HG"
    if not grade:return None
    t=re.sub(r"^(HG[A-Z]*|MG|RG|PG|SD|FM)\s*","",t)
    t=re.sub(r"1\s*/\s*(144|100|60|48)\b","",t)
    if re.search(r"限定|クリア|メッキ|専用|装備|チタニウム|コーティング",t):return None
    t=re.sub(r"[^A-Z0-9.]","",t)
    if len(re.sub(r"VER\.?[A-Z0-9.]+$","",t))<3:return None
    return grade+"|"+t

def valid_kit(k):
    return k if re.fullmatch(r"k\d{3,8}",str(k or "")) else None

def kit_from_url(url):
    m=re.fullmatch(r"https://gunpla-zukan\.com/kit/(k\d{3,8})/?",str(url or ""))
    return m.group(1) if m else None

def retrieve(url):
    # Requests guesses ISO-8859-1 for these HTML pages; force UTF-8 bytes.
    time.sleep(.20)
    r=requests.get(url,timeout=(8,20),headers={"User-Agent":"Mozilla/5.0 (compatible; GunplaLabCatalog/1.0)"})
    r.raise_for_status()
    return r.content.decode("utf-8",errors="replace")

def enrich_index(rows):
    index=defaultdict(set)
    monthly_prices={}
    cores=defaultdict(set)
    for x in rows:
        k=valid_kit(x.get("kitId")) or kit_from_url(x.get("url")) or (kit_from_url(x.get("priceSource")) if x.get("priceMatchStatus")!="待定" else None)
        if k:
            for n in name_keys(x.get("name")):index[n].add(k)
    urls=sorted({x.get("monthUrl") or x.get("url") for x in rows
                 if (not x.get("kitId") or not x.get("officialPriceJPY")) and str(x.get("monthUrl") or x.get("url") or "").startswith(BASE+"/saihan/")})
    # Full grade indexes complement monthly schedules; only real product links are used.
    urls += [BASE+"/grade/"+g+"/list/" for g in ("hg","mg","rg","pg","sd")]
    for url in urls:
        try:
            soup=BeautifulSoup(retrieve(url),"html.parser")
            found=0
            for el in soup.select("li.row"):
                a=el.select_one('.name a[href*="/kit/k"]')
                if not a:continue
                m=re.search(r"/kit/(k\d{3,8})/",a.get("href",""))
                if not m:continue
                k=m.group(1)
                img=el.select_one("img[alt]")
                grade=el.get("data-grade","")
                scale=el.select_one(".top .data")
                label=a.get_text(" ",strip=True)
                names=[label,grade+" "+(scale.get_text("",strip=True) if scale else "")+" "+label]
                if img:names.append(img.get("alt",""))
                for label in names:
                    for n in name_keys(label):index[n].add(k)
                    c=core_key(label,grade)
                    if c:cores[c].add(k)
                pl=el.select_one(".price-line")
                price=parse_price(str(pl)) if pl else None
                if price:
                    price.update(priceSource=url,priceCheckedAt=datetime.date.today().isoformat(),priceNote=("Gunpla Zukan monthly reference MSRP; tax basis not stated" if "参考定価" in pl.get_text() else "Gunpla Zukan monthly list MSRP; tax basis not stated"))
                    monthly_prices[k]=price
                if k=="k00930":
                    print("FAZZ MONTHLY",k,price,flush=True)
                    if url.rstrip("/").endswith("/2026-12"):
                        assert price and price["officialPriceJPY"]==12540
                found+=1
            for a in soup.select('a[href*="/kit/k"]'):
                href=a.get("href","")
                m=re.search(r"/kit/(k\d{3,8})/?",href)
                if not m:continue
                for n in name_keys(a.get_text(" ",strip=True)):index[n].add(m.group(1))
                found+=1
            print(f"month {url}: index elements={found}",flush=True)
        except Exception as exc:
            print(f"month {url}: ERROR {type(exc).__name__} {str(exc)[:160]}",flush=True)
    return index,monthly_prices,cores

def resolve(row,index):
    k=valid_kit(row.get("kitId")) or kit_from_url(row.get("url")) or (kit_from_url(row.get("priceSource")) if row.get("priceMatchStatus")!="待定" else None)
    if k:return k
    hits=set()
    for name in name_keys(row.get("name")):hits|=index.get(name,set())
    return next(iter(hits)) if len(hits)==1 else None

def fetch_one(k):
    try:
        p=parse_price(retrieve(BASE+"/kit/"+k+"/"))
        if p:
            p.update(priceSource=BASE+"/kit/"+k+"/",priceCheckedAt=datetime.date.today().isoformat())
            return k,p,None
        return k,None,"NO_MSRP_LABEL"
    except Exception as e:
        return k,None,type(e).__name__+":"+str(e)[:100]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--dry-run",action="store_true",help="Fetch and parse samples; never write to DB")
    ap.add_argument("--limit",type=int,default=0,help="Limit unique unpriced product pages")
    ap.add_argument("--require-prices",type=int,default=0,help="Fail if too few sample prices parsed")
    args=ap.parse_args()
    secret=os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    url=os.environ.get("SUPABASE_URL",PROJECT).rstrip("/")
    headers={"apikey":secret}
    if not secret.startswith("sb_secret_"):headers["Authorization"]="Bearer "+secret
    endpoint=url+"/rest/v1/member_restock_feed"
    response=requests.get(endpoint,headers=headers,params={"id":"eq.1","select":"payload"},timeout=35)
    response.raise_for_status()
    payload=response.json()[0]["payload"]
    rows=payload["records"]
    if len(rows)<900:raise RuntimeError("Unexpectedly incomplete private feed: refusing changes")
    original=[dict(x) for x in rows]
    print(f"private feed records={len(rows)}",flush=True)
    pending=[i for i,x in enumerate(rows) if not x.get("officialPriceJPY") or not x.get("thumbnail")]
    print(f"INCREMENTAL completed_skipped={len(rows)-len(pending)} pending={len(pending)}",flush=True)
    if not pending:
        print("No missing price or thumbnail fields; skip source requests",flush=True);return
    index,monthly_prices,cores=enrich_index([rows[i] for i in pending])
    print("MONTHLY LIST PRICES",len(monthly_prices),flush=True)
    mapping={}
    tentative=set()
    unknown=0
    for i in pending:
        x=rows[i]
        k=resolve(x,index)
        if k:mapping[i]=k
        else:
            c=core_key(x.get("name"),x.get("grade") or "")
            hits=cores.get(c,set())
            if len(hits)==1 and (not x.get("officialPriceJPY") or not x.get("thumbnail")):
                mapping[i]=next(iter(hits));tentative.add(i)
            else:unknown+=1
    print("TENTATIVE MATCHES",len(tentative),flush=True)
    print(f"mapped records={len(mapping)} missing or ambiguous={unknown}",flush=True)
    cache=dict(monthly_prices)
    # Completed rows supply stored identity/price evidence without re-matching or network requests.
    for x in rows:
        k=valid_kit(x.get("kitId")) or kit_from_url(x.get("url")) or (kit_from_url(x.get("priceSource")) if x.get("priceMatchStatus")!="待定" else None)
        if k and x.get("officialPriceJPY") and x.get("priceMatchStatus")!="待定":
            cache[k]={field:x[field] for field in FIELDS if field in x}
    for i,k in mapping.items():
        x=rows[i]
        if x.get("officialPriceJPY") and i not in tentative and x.get("priceMatchStatus")!="待定":
            cache[k]={field:x[field] for field in FIELDS if field in x}
    targets=sorted({k for i,k in mapping.items() if not rows[i].get("officialPriceJPY")}-set(cache))
    if args.limit>0:targets=targets[:args.limit]
    success=0;failure={}
    print(f"unique unpriced products to fetch={len(targets)} workers=3",flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for i,(k,p,error) in enumerate(pool.map(fetch_one,targets),1):
            if p:cache[k]=p;success+=1
            else:failure[k]=error
            if i%50==0 or i==len(targets):
                print(f"fetched {i}/{len(targets)} parsed={success} failures={len(failure)}",flush=True)
    print("error samples:",list(failure.items())[:12],flush=True)
    if success<args.require_prices:raise RuntimeError(f"Only {success}/{args.require_prices} sample prices parsed; database unchanged")
    changed=[]
    for i,k in mapping.items():
        x=rows[i]; before=original[i]
        if i not in tentative and not x.get("kitId"):x["kitId"]=k
        if not x.get("thumbnail"):
            x["thumbnail"]=BASE+"/kits/"+k+".webp"
            x["thumbnailSource"]="gunpla-zukan unique core (tentative)" if i in tentative else "gunpla-zukan ID pattern (not image HTTP-verified)"
        if not x.get("officialPriceJPY") and k in cache:
            for field,value in cache[k].items():
                if value is not None and (x.get(field) is None or x.get(field)==""):x[field]=value
        if not before.get("officialPriceJPY") and x.get("officialPriceJPY"):
            x["priceMatchStatus"]="待定" if i in tentative else "确定"
            x["priceMatchMethod"]="unique English core" if i in tentative else "ID or normalized name"
            if i in tentative:x["priceNote"]="[待定：核心名称唯一匹配] "+str(x.get("priceNote") or "")
        if x!=before:changed.append(x)
    print(f"proposed changed rows={len(changed)}, new thumbnail addresses={sum(not o.get('thumbnail') and n.get('thumbnail') is not None for o,n in zip(original,rows))}, new prices={sum(not o.get('officialPriceJPY') and n.get('officialPriceJPY') is not None for o,n in zip(original,rows))}",flush=True)
    if args.dry_run:
        print("DRY RUN: no Supabase writes",flush=True)
        return
    if not changed:
        print("No changes to apply",flush=True);return
    rpc=url+"/rest/v1/rpc/merge_restock_enrichment"
    for start in range(0,len(changed),100):
        batch=changed[start:start+100]
        r=requests.post(rpc,headers=headers,json={"items":batch},timeout=60)
        r.raise_for_status()
        result=r.json()
        if result.get("total")!=len(rows):raise RuntimeError(f"Unexpected merge response: {result}")
        print(f"merged batch {start//100+1}: {len(batch)} records",flush=True)
    r=requests.get(endpoint,headers=headers,params={"id":"eq.1","select":"payload"},timeout=35)
    r.raise_for_status()
    actual=r.json()[0]["payload"]["records"]
    if len(actual)!=len(rows):raise RuntimeError("Record count changed after enrichment")
    key=lambda x:(x.get("date"),x.get("name"),x.get("url"))
    actual_map={key(x):x for x in actual}
    for x in changed:
        a=actual_map.get(key(x))
        if a is None or any(a.get(field)!=x.get(field) for field in ("kitId","thumbnail","officialPriceJPY") if x.get(field) is not None):
            raise RuntimeError(f"Supabase readback disagrees for {key(x)}")
    print(f"SUCCESS verified records={len(actual)} thumbnail_urls={sum(bool(x.get('thumbnail')) for x in actual)} prices={sum(bool(x.get('officialPriceJPY')) for x in actual)}",flush=True)

if __name__=="__main__":
    main()
