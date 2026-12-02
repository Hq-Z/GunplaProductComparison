import os,re,time,datetime,unicodedata
import requests
from bs4 import BeautifulSoup
BASE="https://gunpla-zukan.com"
def norm(s): return re.sub(r"\s+","",unicodedata.normalize("NFKC",s)).lower()
def price(html):
    soup=BeautifulSoup(html,"html.parser")
    for row in soup.select("tr"):
        cells=row.find_all(["th","td"],recursive=False)
        if len(cells)<2 or "定価" not in cells[0].get_text(): continue
        t=cells[1].get_text(" ",strip=True)
        m=re.search(r"([\d,]+)\s*円",t)
        if not m: continue
        y=re.search(r"((?:19|20)\d{2})年",t)
        v=int(m[1].replace(",",""))
        return dict(officialPriceJPY=v,referencePriceCNY=round(v*.04,2),priceYear=int(y[1]) if y else None,priceNote=t,priceTaxIncluded=True if "税込" in t or "税10%込" in t else None)
    return {}
def main():
    key=os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    api=os.environ["SUPABASE_URL"].rstrip("/")+"/rest/v1/member_restock_feed"
    h={"apikey":key}
    if not key.startswith("sb_secret_"): h["Authorization"]="Bearer "+key
    session=requests.Session()
    session.headers["User-Agent"]="GunplaLab catalog maintenance/1.0"
    def get(url):
        time.sleep(.5)
        r=session.get(url,timeout=25);r.raise_for_status();return r.text
    r=requests.get(api,headers=h,params={"id":"eq.1","select":"payload"},timeout=30);r.raise_for_status()
    feed=r.json()[0]["payload"]; rows=feed["records"]
    index={}
    for x in rows:
        m=re.fullmatch(BASE+r"/kit/(k\d+)/?",x.get("url",""))
        if m:index.setdefault(norm(x["name"]),set()).add(m[1])
    for url in sorted({x.get("monthUrl") or x.get("url") for x in rows if not x.get("thumbnail")}):
        if not url or not url.startswith(BASE+"/saihan/"):continue
        try:
            for li in BeautifulSoup(get(url),"html.parser").select("li[data-kit]"):
                k=li.get("data-kit","")
                if not re.fullmatch(r"k\d+",k):continue
                for a in li.select("a"):
                    name=a.get_text(" ",strip=True)
                    if name:index.setdefault(norm(name),set()).add(k)
        except Exception as e: print("month failed",url,type(e).__name__)
    cache={}
    for x in rows:
        m=re.fullmatch(BASE+r"/kit/(k\d+)/?",x.get("url",""))
        if m and x.get("officialPriceJPY"):cache[m[1]]={k:x[k] for k in ("officialPriceJPY","referencePriceCNY","priceYear","priceNote","priceTaxIncluded","priceSource","priceCheckedAt") if k in x}
    attempted=set()
    for x in rows:
        m=re.fullmatch(BASE+r"/kit/(k\d+)/?",x.get("url",""))
        ids=index.get(norm(x["name"]),set())
        k=m[1] if m else next(iter(ids)) if len(ids)==1 else None
        if not k:continue
        url=BASE+"/kit/"+k+"/"
        x["kitId"]=k
        if not x.get("thumbnail"):x.update(thumbnail=BASE+"/kits/"+k+".webp",thumbnailSource="gunpla-zukan ID pattern")
        if k not in cache and k not in attempted:
            attempted.add(k)
            try:
                v=price(get(url))
                if v:cache[k]=dict(v,priceSource=url,priceCheckedAt=datetime.date.today().isoformat())
            except Exception as e:print("kit failed",k,type(e).__name__)
        if k in cache:x.update(cache[k])
    # Optimistic concurrency: avoid overwriting a concurrently refreshed feed.
    original=r.json()[0]["payload"]
    resp=requests.post(os.environ["SUPABASE_URL"].rstrip("/")+"/rest/v1/rpc/merge_restock_enrichment",headers=h,json={"items":rows},timeout=60)
    resp.raise_for_status()
    print("database readback",resp.json())
    print("rows",len(rows),"images",sum(bool(x.get("thumbnail")) for x in rows),"prices",sum(bool(x.get("officialPriceJPY")) for x in rows))
if __name__=="__main__":main()
