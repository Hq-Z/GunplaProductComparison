import requests,re,json
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse

def parse(c):
    a=c.select_one("a.product-item-link")
    if not a:return None
    name=a.get_text(" ",strip=True)
    grade=re.match(r"^(HG|MG)\b",name)
    if not grade or re.search(r"Option Parts|Amplified IMGN|Ryuoumaru|Decal|Customize",name,re.I):return None
    t=c.get_text(" ",strip=True)
    price_node=c.select_one(".price-box .price, .price-wrapper .price")
    price_text=price_node.get_text(" ",strip=True) if price_node else t.split(name,1)[-1]
    m=re.search(r"(?<!\d)(\d{1,3}(?:[ \u00a0\u202f]\d{3})*|\d+),([0-9]{2})\s*kr",price_text)
    if not m:return None
    price=float(re.sub(r"\s","",m[1])+"."+m[2])
    assert 20<=price<=15000, (name,price)
    buy="Lägg i varukorg" in t
    if "Ej i lager" in t or not buy:status="unavailable"
    elif re.search(r"Förbokning|Förbeställning",t,re.I):status="preorder"
    elif "Beställningsvara" in t:status="order_on_request"
    elif re.search(r"Leveranstid:\s*1\s*[-–]\s*3\s*arbetsdagar",t):status="in_stock"
    else:status="unknown"
    return dict(name=name,grade=grade[1],merchant="Plamo.se",priceSEK=price,url=a["href"],status=status,availabilityEvidence=t[:300])

def main():
    url="https://plamo.se/gundam"
    seen=set();rows={}
    for _ in range(3):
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
    print("READ ONLY; no database writes")
if __name__=="__main__":main()
