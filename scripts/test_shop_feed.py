import requests,re,json,os,datetime,unicodedata
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse
from shop_price_enrichment import enrich_shop

def parse(c):
    a=c.select_one("a.product-item-link")
    if not a:return None
    name=a.get_text(" ",strip=True)
    grade=re.match(r"^(HG|MG|RG|PG|SD|FM|RE/100)(?:\b|\s)",name)
    if not grade or re.search(r"Option Parts|Amplified IMGN|Ryuoumaru|Decal|Customize",name,re.I):return None
    t=c.get_text(" ",strip=True)
    price_node=c.select_one(".price-box .price, .price-wrapper .price")
    price_text=price_node.get_text(" ",strip=True) if price_node else t.split(name,1)[-1]
    m=re.search(r"(?<!\d)(\d{1,3}(?:[ \u00a0\u202f]\d{3})*|\d+),([0-9]{2})\s*kr",price_text)
    if not m:return None
    price=float(re.sub(r"\s","",m[1])+"."+m[2])
    if not 20<=price<=15000:return None
    buy="Lägg i varukorg" in t
    if "Ej i lager" in t or not buy:status="unavailable"
    elif re.search(r"Förbokning|Förbeställning",t,re.I):status="preorder"
    elif "Beställningsvara" in t:status="order_on_request"
    elif re.search(r"Leveranstid:\s*1\s*[-–]\s*3\s*arbetsdagar",t):status="in_stock"
    else:status="unknown"
    im=c.select_one("img.product-image-photo, img.product-image, img")
    thumb=None
    if im:
        for attr in ("data-src","data-original","src"):
            v=im.get(attr)
            if v and not v.startswith("data:") and "placeholder" not in v.lower():
                thumb=urljoin("https://plamo.se/",v);break
    return dict(name=name,grade=grade[1],merchant="Plamo.se",priceSEK=price,url=urljoin("https://plamo.se/",a["href"]),status=status,availabilityEvidence=t[:300],thumbnail=thumb,thumbnailSource="Plamo product card" if thumb else None)

def main():
    url="https://plamo.se/gundam"
    seen=set();rows={}
    for _ in range(60):
        if not url or url in seen:break
        seen.add(url)
        r=requests.get(url,timeout=30);r.raise_for_status()
        s=BeautifulSoup(r.content,"html.parser")
        cards=s.select("li.product-item")
        assert cards,"No Magento cards"
        for c in cards:
            v=parse(c)
            if v:rows[v["url"]]=v
        nxt=s.select_one("a.action.next, a[rel=next]")
        url=urljoin(url,nxt["href"]) if nxt and nxt.get("href") else None
        if url and urlparse(url).hostname!="plamo.se":break
    for v in rows.values():print("SHOP ROW",json.dumps(v,ensure_ascii=False),flush=True)
    assert any(v["status"]=="in_stock" for v in rows.values()),"No live HG/MG stock examples"
    print("PASS",len(seen),"pages",len(rows),"HG/MG rows",flush=True)
    print("COUNTS",{k:sum(v["status"]==k for v in rows.values()) for k in ("in_stock","preorder","order_on_request","unavailable","unknown")},flush=True)
    if "--write" not in __import__("sys").argv:
        print("READ ONLY; no database writes");return
    key=os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    h={"apikey":key,"Prefer":"return=representation"}
    if not key.startswith("sb_secret_"):h["Authorization"]="Bearer "+key
    endpoint="https://hmambzewodzejdbxarjv.supabase.co/rest/v1/member_shop_feeds"
    def read():
        res=requests.get(endpoint,headers=h,params={"id":"eq.sweden","select":"payload"},timeout=30);res.raise_for_status()
        return res.json()[0]["payload"]
    previous=read()
    def norm(s):
        return re.sub(r"[^a-z0-9]+","",unicodedata.normalize("NFKC",s or "").lower())
    catalog=json.load(open("data/catalog.json",encoding="utf-8"))
    lookup={}
    for m in catalog:
        for name in (m.get("en"),m.get("identity",{}).get("fullNameEN")):
            if name:
                n=re.sub(r"^(HG|MG|RG|PG|SD|FM|RE/100)\s+|1/(144|100|60|48)","",name,flags=re.I).strip()
                lookup.setdefault((m.get("grade"),norm(n)),{})[m["id"]]=m
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
    old={x["url"]:x for x in previous.get("records",[]) if x.get("url")}
    for v in rows.values():
        n=re.sub(r"^(HG|MG|RG|PG|SD|FM|RE/100)\s+|1/(144|100|60|48)","",v["name"],flags=re.I).strip()
        hits=lookup.get((v["grade"],norm(n)),{})
        if len(hits)==1:
            m=next(iter(hits.values()))
            v.update(catalogId=m["id"],catalogImage=m.get("publicImage",{}).get("path"))
        v["firstSeen"]=old.get(v["url"],{}).get("firstSeen",stamp)
        v["checkedAt"]=stamp
        prior=old.get(v["url"],{})
        if not v.get("thumbnail"):v["thumbnail"]=prior.get("thumbnail")
        for field in ("officialPriceJPY","referencePriceCNY","priceSource","priceMatchStatus","priceMatchMethod","priceNote","priceYear","priceTaxIncluded","catalogId","catalogImage","referenceThumbnail","jan","janCheckedAt","nameJpCandidate","bandaiPartNoCandidate","identitySource","priceAuditPrevious","priceVerifiedOfficial","officialProductName","priceCheckedAt","ownerPriceCNY","ownerPriceSource","ownerPriceDate","ownerPricePlatform","ownerPriceTrust","externalReferenceCNY","externalReferenceSource","externalReferenceDate"):
            if not v.get(field) and prior.get(field) is not None:v[field]=prior[field]
    # Keep prior unseen records as stale, not current stock.
    for u,v in old.items():
        if u not in rows:rows[u]={**v,"status":"unknown","stale":True}
    rest=requests.get("https://hmambzewodzejdbxarjv.supabase.co/rest/v1/member_restock_feed",headers=h,params={"id":"eq.1","select":"payload"},timeout=40);rest.raise_for_status()
    enrich_shop(list(rows.values()),catalog,rest.json()[0]["payload"]["records"])
    payload={**previous,"records":list(rows.values()),"checkedAt":stamp,"status":"Plamo.se · 商品目录采集","pages":len(seen)}
    res=requests.post(endpoint.rsplit("/",1)[0]+"/rpc/commit_shop_snapshot",headers=h,json={"expected":previous,"replacement":payload},timeout=60);res.raise_for_status()
    if res.json() is not True:raise RuntimeError("Atomic shop snapshot conflict; retry from fresh read")
    actual=read()
    assert len(actual["records"])==len(rows) and actual["checkedAt"]==stamp
    priced=sum(bool(v.get("officialPriceJPY")) for v in actual["records"])
    print("VERIFIED",len(rows),"rows",sum(bool(v.get("thumbnail") or v.get("catalogImage")) for v in actual["records"]),"image URLs",priced,"JPY prices",flush=True)
    coverage=priced/len(rows)
    print("COVERAGE TARGET", "PASS" if coverage>=.9 else "PARTIAL", f"{coverage:.1%}", "target 90%",flush=True)
    if coverage<.9:
        print("::warning::Japanese price coverage below 90%; verified partial improvements saved",flush=True)
        if "--require-coverage" in __import__("sys").argv:raise SystemExit(1)
if __name__=="__main__":main()
