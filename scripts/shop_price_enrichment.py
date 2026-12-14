import re,unicodedata,datetime
from collections import defaultdict
from enrich_restocks import enrich_index,core_key,resolve,fetch_one,kit_from_url,valid_kit

def grade_key(g):
    g=str(g or "").upper()
    return "HG" if g.startswith("HG") else "FM" if g=="FULL MECHANICS" else g

def keys(s,g):
    s=unicodedata.normalize("NFKC",str(s or "")).lower()
    g=grade_key(g)
    explicit=re.match(r"^(mgex|mgsd|mg|rg|pg|hg[a-z]*|sd|fm|full mechanics|re/100)(?=\s|$)",s)
    if explicit and grade_key(explicit[1])!=g:return []
    expected={"HG":"144","RG":"144","MG":"100","MGEX":"100","PG":"60","FM":"100","RE/100":"100"}.get(g)
    if expected and any(v!=expected for v in re.findall(r"1\s*/\s*(48|60|100|144)\b",s)):return []
    s=re.sub(r"1\s*/\s*(144|100|60|48)\b","",s).strip()
    s=re.sub(r"^(?:hg[a-z]*(?::r)?|mg|rg|pg|sd|fm|full mechanics|re/100)\s+","",s)
    s=re.sub(r"\b(?:iron.blooded orphans|gundam build fighters|gundam seed destiny|gundam seed freedom|gundam seed|the witch from mercury|universal century)\b","",s)
    exact=re.sub(r"[^a-z0-9\u3040-\u30ff\u4e00-\u9fff]","",s)
    reduced=re.sub(r"\b[a-z]{1,6}-[a-z0-9]+(?:-[a-z0-9]+)*\b",lambda m:"" if any(c.isdigit() for c in m[0]) else m[0],s)
    reduced=re.sub(r"[^a-z0-9]","",reduced)
    return [(grade_key(g),v) for v in dict.fromkeys((exact,) if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]",s) else (exact,reduced)) if len(v)>=4]


import json,time,requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

def valid_jan(v):
    v=str(v or "").strip()
    return bool(re.fullmatch(r"(?:454|457|458|490|491|492|493|494|495|496|497|498|499)\d{10}",v)) and (sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(v[:12]))+int(v[-1]))%10==0

def product_jan(html):
    soup=BeautifulSoup(html,"html.parser")
    candidates=set()
    def add(v):
        v=str(v or "").strip()
        if valid_jan(v):candidates.add(v)
    def walk(v):
        if isinstance(v,dict):
            if "Product" in str(v.get("@type","")):
                for k in ("gtin13","gtin","ean","barcode","sku","mpn"):add(v.get(k))
            for z in v.values():walk(z)
        elif isinstance(v,list):
            for z in v:walk(z)
    for el in soup.select('script[type="application/ld+json"]'):
        try:walk(json.loads(el.get_text()))
        except (ValueError,TypeError):pass
    for el in soup.select('[itemprop="gtin13"],[itemprop="gtin"],[itemprop="sku"],[itemprop="mpn"]'):
        add(el.get("content") or el.get_text(strip=True))
    for el in soup.select("tr"):
        cells=el.select("th,td")
        if len(cells)>=2 and re.search(r"\b(EAN|JAN|GTIN|streckkod|artikelnummer|SKU)\b",cells[0].get_text(" ",strip=True),re.I):
            add(cells[1].get_text(strip=True))
    for el in soup.select(".product.attribute.sku .value"):
        add(el.get_text(strip=True))
    return next(iter(candidates)) if len(candidates)==1 else None

def jan_enrich(rows,catalog,restocks):
    lookup=defaultdict(list)
    for m in catalog:
        i=m.get("identity") or {}
        j=i.get("jan")
        if valid_jan(j) and m.get("officialJPY"):
            lookup[j].append((m["officialJPY"],m.get("officialSource") or i.get("sourceUrl")))
    for x in restocks:
        j=x.get("jan")
        if valid_jan(j) and x.get("officialPriceJPY"):
            lookup[j].append((x["officialPriceJPY"],x.get("priceSource") or x.get("url")))
    # Cache merchant identifiers, including negative observations for this run.
    # Limit new requests per execution; stop on HTTP 429 or 403.
    session=requests.Session()
    session.headers["User-Agent"]="GunplaLabCatalog/1.0"
    missing=[x for x in rows if not x.get("officialPriceJPY")]
    missing.sort(key=lambda x:(x.get("status")!="in_stock",bool(x.get("janCheckedAt")),x.get("janCheckedAt") or "",x.get("url") or ""))
    checked=found=0
    for x in missing:
        j=x.get("jan")
        if not valid_jan(j) and checked<0 and urlparse(x.get("url","")).hostname=="plamo.se":
            try:
                time.sleep(.65)
                res=session.get(x["url"],timeout=(5,12))
                if res.status_code in (403,429):print("SHOP JAN source limited",res.status_code,flush=True);break
                res.raise_for_status()
                j=product_jan(res.content)
                checked+=1
                x["janCheckedAt"]=datetime.date.today().isoformat()
                if valid_jan(j):x["jan"]=j;found+=1
            except requests.RequestException:continue
        if not valid_jan(j):continue
        matches=[(int(p),u) for p,u in lookup.get(j,[]) if p and u]
        if len({p for p,u in matches})==1:
            p,u=matches[0]
            x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=u,priceMatchStatus="确定",priceMatchMethod="exact validated JAN shared cache")
    print("JAN DETAIL",checked,"JAN FOUND",found,"PRICED",sum(bool(x.get("officialPriceJPY")) for x in rows),flush=True)


from urllib.parse import urljoin

def english_index(rows):
    index=defaultdict(list)
    session=requests.Session()
    session.headers["User-Agent"]="GunplaLabCatalog/1.0"
    grades={"HG":["hg"],"MG":["mg","mg-ver-ka","mgex","mgsd"],"RG":["rg"],"PG":["pg"],"SD":["sd"],"FM":["full-mechanics","fm"],"RE/100":["re-100"]}
    for grade in sorted({grade_key(x.get("grade")) for x in rows if not x.get("officialPriceJPY")}):
        for slug in grades.get(grade,[]):
            url="https://www.plamodesk.com/grades/"+slug
            try:
                res=session.get(url,timeout=(8,25))
                if res.status_code in (403,429):
                    print("ENGLISH INDEX stopped",res.status_code,flush=True);return index
                res.raise_for_status()
                soup=BeautifulSoup(res.content.decode("utf-8",errors="replace"),"html.parser")
                count=0
                for tr in soup.select("tr"):
                    a=tr.select_one('a[href*="/kits/"]')
                    if not a:continue
                    cells=tr.select("td")
                    if not cells:continue
                    title=a.get_text(" ",strip=True)
                    text=" ".join(c.get_text(" ",strip=True) for c in cells)
                    m=re.search(r"[¥￥]\s*([\d,]+)\s*(before tax|incl\.?\s*10%\s*tax|including\s*10%\s*tax)",text,re.I)
                    if not m:continue
                    price=int(m[1].replace(",",""))
                    if m[2].lower()=="before tax":price=(price*110+50)//100
                    if not 200<=price<=100000:continue
                    link=urljoin(url,a["href"])
                    for k in keys(title,grade):index[k].append((price,link,title))
                    count+=1
                print("ENGLISH INDEX",slug,"rows",count,flush=True)
                time.sleep(.5)
            except requests.RequestException as e:print("ENGLISH INDEX error",slug,str(e)[:140],flush=True)
    return index

def apply_english(rows):
    index=english_index(rows)
    added=0
    for x in rows:
        if x.get("officialPriceJPY"):continue
        for k in keys(x.get("name"),x.get("grade")):
            matches=list(set(index.get(k,[])))
            if len({v[1] for v in matches})!=1 or len({v[0] for v in matches})!=1:continue
            p,u,n=matches[0]
            x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=u,priceMatchStatus="待定",priceMatchMethod="unique English catalog name",priceTaxIncluded=True,priceNote="PlamoDesk listed Japan price incl tax (pre-tax labels converted at 10%); "+n)
            added+=1
            break
    print("ENGLISH MATCH",added,"PRICED",sum(bool(x.get("officialPriceJPY")) for x in rows),flush=True)


BILINGUAL_URL="https://raw.githubusercontent.com/stevenla/gunpla-db/ad22e468276ce96e5daaeab3c1aa4d2d1776679d/src/lib/data/products.json"
def bilingual_bridge(rows,catalog,restocks):
    try:
        r=requests.get(BILINGUAL_URL,timeout=(8,30));r.raise_for_status()
        products=r.json()
        assert isinstance(products,list) and len(products)>500
        print("BILINGUAL downloaded",len(products),"products",len(r.content),"bytes",flush=True)
    except Exception as e:
        print("BILINGUAL unavailable",str(e)[:160],flush=True);return
    english=defaultdict(dict)
    for p in products:
        if not p.get("nameEn") or not p.get("nameJp"):continue
        for k in keys(p["nameEn"],p.get("brand")):
            english[k][p["id"]]=p
    jp=defaultdict(list)
    for x in restocks:
        if not x.get("officialPriceJPY"):continue
        for k in keys(x.get("name"),x.get("grade")):
            # Exclude lossy ASCII-only keys for Japanese names.
            if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]",k[1]):jp[k].append(x)
    mapped=added=0
    for x in rows:
        if x.get("officialPriceJPY"):continue
        p=None
        for k in keys(x.get("name"),x.get("grade")):
            hits=english.get(k,{})
            if len(hits)==1:p=next(iter(hits.values()));break
        if not p:continue
        mapped+=1
        x["nameJpCandidate"]=p["nameJp"]
        x["bandaiPartNoCandidate"]=p.get("partNo")
        x["identitySource"]=BILINGUAL_URL
        candidates=[]
        for k in keys(p["nameJp"],p.get("brand")):
            candidates.extend(jp.get(k,[]))
        prices={int(v["officialPriceJPY"]) for v in candidates if v.get("officialPriceJPY")}
        if len(prices)!=1:continue
        v=candidates[0];src=v.get("priceSource") or v.get("url")
        if not src:continue
        price=next(iter(prices))
        x.update(officialPriceJPY=price,referencePriceCNY=round(price*.04,2),priceSource=src,priceMatchStatus="待定",priceMatchMethod="unique bilingual Bandai name + cached Japanese restock",referenceThumbnail=v.get("thumbnail"))
        added+=1
    print("BILINGUAL mapped",mapped,"new prices",added,flush=True)

def discover_shop_price_candidates(rows,catalog,restocks):
    lookup=defaultdict(list)
    def add(names,g,price,source,identity,extra):
        if not price or not source:return
        try:price=int(price)
        except (ValueError,TypeError):return
        if not 200<=price<=100000:return
        for n in names:
            for k in keys(n,g):
                lookup[k].append((price,source,identity,extra))
    for m in catalog:
        i=m.get("identity") or {}
        add([m.get("en"),i.get("fullNameEN"),i.get("fullNameJA"),*(i.get("aliases") or [])],m.get("grade"),m.get("officialJPY"),m.get("officialSource") or i.get("sourceUrl"),m["id"],{"catalogId":m["id"],"catalogImage":(m.get("publicImage") or {}).get("path")})
    for x in restocks:
        source=x.get("priceSource") or x.get("url")
        identity=x.get("kitId") or kit_from_url(source) or x.get("jan") or x.get("pbandaiId") or x.get("name")
        add([x.get("name"),x.get("nameEN"),x.get("en")],x.get("grade"),x.get("officialPriceJPY"),source,identity,{"referenceThumbnail":x.get("thumbnail")})
    missing=[x for x in rows if not x.get("officialPriceJPY")]
    for x in missing:
        for k in keys(x.get("name"),x.get("grade")):
            matches=lookup.get(k,[])
            prices={v[0] for v in matches}
            if len(prices)==1 and len({v[2] for v in matches})==1:
                p,src,identity,extra=matches[0]
                x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=src,priceMatchStatus="待定",priceMatchMethod="shared catalog/restock unique normalized price")
                for f,v in extra.items():
                    if v and not x.get(f):x[f]=v
                break
    print("SHARED CACHE",sum(bool(x.get("officialPriceJPY")) for x in rows),"/",len(rows),flush=True)
    bilingual_bridge(rows,catalog,restocks)
    apply_english(rows)
    index,prices,cores=enrich_index(restocks)
    targets=defaultdict(list)
    for x in rows:
        if x.get("officialPriceJPY"):continue
        k=resolve(x,index)
        if not k and x.get("nameJpCandidate"):
            # Reuse the unique bilingual identity with the Japanese Zukan index.
            k=resolve({"name":x["nameJpCandidate"],"grade":x.get("grade")},index)
        if not k:
            hits=cores.get(core_key(x.get("name"),x.get("grade")),set())
            if len(hits)==1:k=next(iter(hits))
        if k:targets[k].append(x)
    for k,items in targets.items():
        p=prices.get(k)
        if not p:
            _,p,_=fetch_one(k)
        if not p or not p.get("officialPriceJPY"):continue
        for x in items:
            x.update(p)
            x.update(referencePriceCNY=round(x["officialPriceJPY"]*.04,2),priceMatchStatus="待定",priceMatchMethod="shared Zukan index",priceSource=p.get("priceSource") or "https://gunpla-zukan.com/kit/"+k+"/")
    print("SHARED INDEX",sum(bool(x.get("officialPriceJPY")) for x in rows),"/",len(rows),flush=True)
    jan_enrich(rows,catalog,restocks)

# 2026-12-12: official evidence is a priority, not a publication gate.
PRICE_FIELDS=("officialPriceJPY","referencePriceCNY","priceSource","priceMatchStatus","priceMatchMethod","priceNote","priceYear","priceTaxIncluded","priceCheckedAt","priceVerifiedOfficial","officialProductName","referenceThumbnail")
def identity_keys(name, grade):
    n=unicodedata.normalize("NFKC",str(name or "")).lower()
    g=grade_key(grade)
    if not g:return []
    explicit=re.match(r"^(mgex|mgsd|mg|rg|pg|hg[a-z]*|sd|fm|full mechanics|re/100)(?=\s|$)",n)
    if explicit and grade_key(explicit[1])!=g:return []
    scales=re.findall(r"1\s*/\s*(48|60|100|144)\b",n)
    expected={"HG":"144","RG":"144","MG":"100","MGEX":"100","PG":"60","FM":"100","RE/100":"100"}.get(g)
    if expected and any(v!=expected for v in scales):return []
    # Keep edition words and model codes in exact keys; the second key removes only model codes.
    return keys(n,g)

def safe_lookup(rows,catalog,restocks):
    idx=defaultdict(list)
    def add(names,g,p,src,ident):
        if not isinstance(p,(int,float)) or not 200<=p<=100000 or not src:return
        for n in names:
            for k in identity_keys(n,g):idx[k].append((int(p),src,ident,n))
    for m in catalog:
        i=m.get("identity") or {}
        add([m.get("en"),i.get("fullNameEN"),i.get("fullNameJA"),*(i.get("aliases") or [])],m.get("grade"),m.get("officialJPY"),m.get("officialSource") or i.get("sourceUrl"),m.get("id"))
    for v in restocks:
        src=v.get("priceSource") or v.get("url")
        add([v.get("name"),v.get("nameEN"),v.get("en")],v.get("grade"),v.get("officialPriceJPY"),src,v.get("kitId") or v.get("jan") or kit_from_url(src or "") or v.get("name"))
    for x in rows:
        if x.get("priceVerifiedOfficial"):continue
        for k in identity_keys(x.get("name"),x.get("grade")):
            hits=idx.get(k,[])
            if not hits or len({v[0] for v in hits})!=1:continue
            if len({v[2] for v in hits})!=1:continue
            p,src,_,n=hits[0]
            x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=src,priceMatchStatus="待定",priceMatchMethod="grade/scale unique shared cache",priceNote="Matched source name: "+str(n),priceVerifiedOfficial=False)
            break

def restore_history(rows):
    for x in rows:
        if x.get("officialPriceJPY"):continue
        old=x.get("priceAuditPrevious") or {}
        p=old.get("officialPriceJPY")
        # Never blindly reinstate an old amount without a source or a source identity.
        n=old.get("officialProductName") or ""
        note=old.get("priceNote") or ""
        if not n and "PlamoDesk listed Japan price" in note:n=note.split("; ",1)[-1]
        if not n and "Matched source name: " in note:n=note.split("Matched source name: ",1)[-1]
        if not n or not old.get("priceSource") or not isinstance(p,(int,float)):continue
        if not set(identity_keys(n,x.get("grade")))&set(identity_keys(x.get("name"),x.get("grade"))):continue
        x.update({k:v for k,v in old.items() if k in PRICE_FIELDS})
        x.update(priceVerifiedOfficial=False,priceMatchStatus="待定",referencePriceCNY=round(p*.04,2))

def apply_official(rows,catalog,restocks):
    with open("data/shop-official-price-evidence.json",encoding="utf-8") as f:
        evidence={}
        for v in json.load(f):
            key=(v["name"],v["grade"])
            official=unicodedata.normalize("NFKC",v["officialName"]).strip()
            m=re.match(r"^(MGEX|MGSD|MG|HGUC|HGCE|HGAC|HGAGE|HGBF|HGBD|HG|RG|PG|SD|FM|FULL MECHANICS|RE/100)\s+",official,re.I)
            grade=grade_key(m.group(1)) if m else None
            if grade!=grade_key(v["grade"]):raise ValueError("Official evidence grade mismatch: "+str(key))
            shop_scale=re.search(r"1\s*/\s*(48|60|100|144)\b",v["name"])
            official_scale=re.search(r"1\s*/\s*(48|60|100|144)\b",official)
            if shop_scale and (not official_scale or shop_scale.group(1)!=official_scale.group(1)):raise ValueError("Official evidence scale mismatch: "+str(key))
            u=urlparse(v["source"])
            if u.scheme!="https" or u.hostname not in {"www.bandaispirits.co.jp","bandaispirits.co.jp","online.bandai-hobby.net","bandai-hobby.net","www.bandai-hobby.net","p-bandai.jp","www.gundam-base.net"}:raise ValueError("Non-official price evidence: "+str(key))
            if key in evidence or type(v["jpy"]) is not int or v["jpy"]<=0:raise ValueError("Invalid or duplicate official price: "+str(key))
            evidence[key]=v
    for x in rows:
        v=evidence.get((x.get("name"),x.get("grade")))
        if x.get("officialPriceJPY") and not x.get("priceVerifiedOfficial"):
            x.setdefault("priceAuditPrevious",{k:x[k] for k in PRICE_FIELDS if k in x})
        if not v and x.get("officialPriceJPY") and not x.get("priceSource"):
            for k in PRICE_FIELDS:x.pop(k,None)
        if v:
            x.update(officialPriceJPY=v["jpy"],referencePriceCNY=round(v["jpy"]*.04,2),priceSource=v["source"],priceMatchStatus="确定",priceMatchMethod="exact product official Bandai evidence",priceNote=v["note"],priceCheckedAt=v["checkedAt"],priceVerifiedOfficial=True,officialProductName=v["officialName"])
    print("OFFICIAL PRIORITY",sum(bool(x.get("priceVerifiedOfficial")) for x in rows),"/",len(rows),flush=True)

def enrich_shop(rows,catalog,restocks,network=True):
    apply_official(rows,catalog,restocks)
    safe_lookup(rows,catalog,restocks)
    restore_history(rows)
    if network and any(not x.get("officialPriceJPY") for x in rows):
        # All missing products enter the bilingual/English source searches.
        bilingual_bridge(rows,catalog,restocks)
        apply_english(rows)
        full_price_index(rows)
        jan_enrich(rows,catalog,restocks)
    for x in rows:
        if x.get("officialPriceJPY"):
            x["referencePriceCNY"]=round(x["officialPriceJPY"]*.04,2)
            x.setdefault("priceMatchStatus","待定")
    owner_quotes(rows,catalog)
    apply_owner_identity(rows)
    apply_researched_prices(rows)
    print("ALL SHOP PRICES",sum(bool(x.get("officialPriceJPY")) for x in rows),"/",len(rows),flush=True)

def owner_quotes(rows,catalog):
    idx=defaultdict(dict)
    for m in catalog:
        i=m.get("identity") or {}
        for n in [m.get("en"),i.get("fullNameEN"),*(i.get("aliases") or [])]:
            for k in identity_keys(n,m.get("grade")):idx[k][m["id"]]=m
    for x in rows:
        for k in identity_keys(x.get("name"),x.get("grade")):
            hits=idx.get(k,{})
            if len(hits)!=1:continue
            m=next(iter(hits.values()))
            valid=[v for v in m.get("prices",[]) if v.get("currency")=="CNY" and isinstance(v.get("amount"),(int,float)) and v["amount"]>0 and (v.get("provenance") or {}).get("sourceType") in ("user_screenshot","owner_screenshot")]
            x["catalogId"]=m["id"]
            ext=[v for v in m.get("externalReferenceQuotes",[]) if v.get("currency")=="CNY" and isinstance(v.get("amount"),(int,float)) and v["amount"]>0]
            if ext:
                q=min(ext,key=lambda v:v["amount"])
                x.update(externalReferenceCNY=q["amount"],externalReferenceSource=q.get("platform"),externalReferenceDate=q.get("date"))
            if valid:
                q=min(valid,key=lambda v:v["amount"])
                x.update(catalogId=m["id"],ownerPriceCNY=q["amount"],ownerPriceSource=q.get("source"),ownerPriceDate=q.get("date"),ownerPricePlatform=q.get("platform"),ownerPriceTrust="最高 · 用户截图")
            break


def apply_owner_identity(rows):
    for x in rows:
        if x.get("grade")=="HG" and x.get("name")=="HG ZGMF-X10A Freedom Gundam 1/144":
            x.update(officialPriceJPY=2200,referencePriceCNY=88.0,priceSource="https://gunpla-zukan.com/",priceMatchStatus="确定",priceMatchMethod="owner confirmed HGCE 192 (2015)",priceVerifiedOfficial=False,officialProductName="HGCE 192 Freedom Gundam 1/144",priceNote="Owner confirmed product identity; JPY 2200 third-party reference",nameJpCandidate="HGCE 1/144 フリーダムガンダム")


# Product-specific source-backed fallback, grade and merchant title preserved.
def apply_researched_prices(rows):
    evidence = json.loads("[{\"name\":\"HG Qubeley 1/144\",\"grade\":\"HG\",\"jpy\":2200,\"src\":\"https://gundam-exvs.online/hguc-qubeley-resale/\",\"model\":\"HGUC 195 Qubeley REVIVE 2015\"},{\"name\":\"HG MSN-00100 Hyaku-Shiki (Type 100) 1/144\",\"grade\":\"HG\",\"jpy\":2200,\"src\":\"https://shopping.ms-plus.com/smp/71638\",\"model\":\"HGUC 200 Hyaku Shiki REVIVE 2016\"},{\"name\":\"HG WD-M01 Turn A Gundam 1/144\",\"grade\":\"HG\",\"jpy\":1760,\"src\":\"https://notify.gunpla-info.net/p/4573102604019\",\"model\":\"HGCC 177 Turn A Gundam\"},{\"name\":\"HG MSN-04 Sazabi 1/144\",\"grade\":\"HG\",\"jpy\":3300,\"src\":\"https://www.bandaispirits.co.jp/products/search/detail.php?grp_id=5325&prd_id=4543112544995000\",\"model\":\"HGUC 88 Sazabi\"},{\"name\":\"HG FD-03 Gustav Karl Type-00 1/144\",\"grade\":\"HG\",\"jpy\":3850,\"src\":\"https://gunpla.blog/kit/4573102720191.html\",\"model\":\"HG Gustav Karl Type-00\"},{\"name\":\"HG Bocata's Gelgoog (GQ) - 1/144\",\"grade\":\"HG\",\"jpy\":2420,\"src\":\"https://www.suruga-ya.jp/product/detail/603211357\",\"model\":\"HG Gelgoog Bocata GQ\"},{\"name\":\"RG Oowashi Akatsuki Gundam 1/144\",\"grade\":\"RG\",\"jpy\":8800,\"src\":\"https://hobbyshop-sunny.co.jp/models/index.php?cPath=6&main_page=product_info&products_id=1743659992\",\"model\":\"RG 41 Akatsuki Oowashi\"},{\"name\":\"RG MS-06S Zaku II Char Aznable Custom Model 1/144\",\"grade\":\"RG\",\"jpy\":3080,\"src\":\"https://www.suruga-ya.jp/product/detail/603151182\",\"model\":\"RG 02 Char Zaku II\"},{\"name\":\"MG GNX-603T GN-X 1/100\",\"grade\":\"MG\",\"jpy\":4400,\"src\":\"https://www.bandaispirits.co.jp/products/search/detail.php?grp_id=5325&prd_id=4543112614179000\",\"model\":\"MG GN-X\"},{\"name\":\"MG OZ-00MS Tallgeese I EW 1/100\",\"grade\":\"MG\",\"jpy\":4620,\"src\":\"https://www.bandaispirits.co.jp/products/search/detail.php?grp_id=5325&prd_id=4543112807595000\",\"model\":\"MG Tallgeese EW\"}]")
    idx={(v["name"],v["grade"]):v for v in evidence}
    for x in rows:
        v=idx.get((x.get("name"),x.get("grade")))
        if not v or x.get("officialPriceJPY"):continue
        x.update(officialPriceJPY=v["jpy"],referencePriceCNY=round(v["jpy"]*.04,2),priceSource=v["src"],priceMatchStatus="待定",priceMatchMethod="source-backed product name / latest standard edition",priceVerifiedOfficial="bandaispirits.co.jp/" in v["src"],officialProductName=v["model"])

def full_price_index(rows):
    # All catalogue pages, not only first page. Keep exact grade and edition.
    from urllib.parse import urljoin
    from test_restock_parser import parse_price
    from enrich_restocks import retrieve
    idx=defaultdict(list)
    def add(name,g,price,src,year):
        if not price or not name:return
        for k in identity_keys(name,g):idx[k].append((year,int(price),src,name))
    for g in sorted({grade_key(x.get("grade")) for x in rows if not x.get("officialPriceJPY")}):
        slug={"RE/100":"re-100","FM":"full-mechanics"}.get(g,g.lower())
        url="https://gunpla-zukan.com/grade/"+slug+"/list/"
        try:
            soup=BeautifulSoup(retrieve(url),"html.parser")
            for el in soup.select("li.row"):
                a=el.select_one('.name a[href*="/kit/k"]')
                pl=el.select_one(".price-line")
                if not a or not pl:continue
                q=parse_price(str(pl))
                if not q:continue
                name=a.get_text(" ",strip=True)
                im=el.select_one("img[alt]")
                year=re.search(r"(19\d{2}|20\d{2})年",el.get_text(" ",strip=True))
                y=int(year[1]) if year else 0
                if y>datetime.date.today().year:continue
                for n in [name,im.get("alt","") if im else ""]:
                    add(n,el.get("data-grade") or g,q.get("officialPriceJPY"),urljoin(url,a["href"]),y)
            print("FULL ZUKAN",g,len(idx),flush=True)
        except Exception as e:print("FULL ZUKAN ERROR",g,str(e)[:150],flush=True)
        url="https://www.plamodesk.com/grades/"+slug
        seen=set()
        for page in range(1,81):
            u=url if page==1 else url+"?page="+str(page)
            try:
                res=requests.get(u,timeout=(8,20))
                if res.status_code in (403,429):break
                res.raise_for_status()
                soup=BeautifulSoup(res.content,"html.parser")
                new=0
                for tr in soup.select("tr"):
                    a=tr.select_one('a[href*="/kits/"]')
                    if not a:continue
                    src=urljoin(u,a["href"])
                    if src in seen:continue
                    seen.add(src);new+=1
                    title=a.get_text(" ",strip=True)
                    cells=tr.select("td")
                    txt=" ".join(c.get_text(" ",strip=True) for c in cells)
                    m=re.search(r"[¥￥]\s*([\d,]+)\s*(before tax|incl\.?\s*10%\s*tax|including\s*10%\s*tax)",txt,re.I)
                    if not m:continue
                    price=int(m[1].replace(",",""))
                    if m[2].lower()=="before tax":price=(price*110+50)//100
                    yr=re.search(r"\b(19\d{2}|20\d{2})\b",txt)
                    y=int(yr[1]) if yr else 0
                    if y>datetime.date.today().year:continue
                    add(title,g,price,src,y)
                if not new:break
                time.sleep(.25)
            except Exception as e:print("FULL ENGLISH ERROR",g,page,str(e)[:120],flush=True);break
        print("FULL ENGLISH",g,len(seen),flush=True)
    for x in rows:
        if x.get("officialPriceJPY"):continue
        for name in (x.get("name"),x.get("nameJpCandidate")):
            for k in identity_keys(name,x.get("grade")):
                hits=list(set(idx.get(k,[])))
                if not hits:continue
                latest=max(v[0] for v in hits)
                best=[v for v in hits if v[0]==latest]
                if len({v[1] for v in best})!=1:continue
                y,p,src,n=best[0]
                x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=src,priceMatchStatus="待定",priceMatchMethod="full grade index / latest matching edition",priceNote="Matched source name: "+n,priceVerifiedOfficial=False)
                break
            if x.get("officialPriceJPY"):break
        if not x.get("officialPriceJPY"):print("UNRESOLVED SHOP",x.get("grade"),x.get("name"),flush=True)
    print("FULL INDEX COVERAGE",sum(bool(x.get("officialPriceJPY")) for x in rows),"/",len(rows),flush=True)
