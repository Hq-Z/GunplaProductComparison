import re,unicodedata,datetime
from collections import defaultdict
from enrich_restocks import enrich_index,core_key,resolve,fetch_one,kit_from_url,valid_kit

def grade_key(g):
    g=str(g or "").upper()
    return "HG" if g.startswith("HG") else "FM" if g=="FULL MECHANICS" else g

def keys(s,g):
    s=unicodedata.normalize("NFKC",str(s or "")).lower()
    s=re.sub(r"^(?:hg[a-z]*|mg|rg|pg|sd|fm|full mechanics|re/100)\s+","",s)
    s=re.sub(r"1\s*/\s*(144|100|60|48)\b","",s)
    s=re.sub(r"\b(?:iron.blooded orphans|gundam build fighters|gundam seed destiny|gundam seed freedom|gundam seed|the witch from mercury|universal century)\b","",s)
    exact=re.sub(r"[^a-z0-9\u3040-\u30ff\u4e00-\u9fff]","",s)
    reduced=re.sub(r"\b[a-z]{1,6}-[a-z0-9]+(?:-[a-z0-9]+)*\b",lambda m:"" if any(c.isdigit() for c in m[0]) else m[0],s)
    reduced=re.sub(r"[^a-z0-9]","",reduced)
    return [(grade_key(g),v) for v in dict.fromkeys((exact,reduced)) if len(v)>=4]

def enrich_shop(rows,catalog,restocks):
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
            if len(prices)==1:
                p,src,identity,extra=matches[0]
                x.update(officialPriceJPY=p,referencePriceCNY=round(p*.04,2),priceSource=src,priceMatchStatus="待定",priceMatchMethod="shared catalog/restock unique normalized price")
                for f,v in extra.items():
                    if v and not x.get(f):x[f]=v
                break
    print("SHARED CACHE",sum(bool(x.get("officialPriceJPY")) for x in rows),"/",len(rows),flush=True)
    index,prices,cores=enrich_index(restocks)
    targets=defaultdict(list)
    for x in rows:
        if x.get("officialPriceJPY"):continue
        k=resolve(x,index)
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
