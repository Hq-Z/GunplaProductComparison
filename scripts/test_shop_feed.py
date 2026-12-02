import requests,re
from bs4 import BeautifulSoup
url="https://plamo.se/gundam"
r=requests.get(url,timeout=30);r.raise_for_status()
s=BeautifulSoup(r.content,"html.parser")
cards=s.select("li.product-item")
assert cards, "No Magento product cards"
for c in cards:
 a=c.select_one("a.product-item-link")
 if a: print(a.get_text(" ",strip=True),a.get("href"),c.get_text(" ",strip=True)[:350],flush=True)
print("cards",len(cards))
assert any("Förbokning" in c.get_text(" ",strip=True) and c.select_one("button.tocart") for c in cards)
assert any("Leveranstid" in c.get_text(" ",strip=True) and c.select_one("button.tocart") for c in cards)
assert any("Ej i lager" in c.get_text(" ",strip=True) for c in cards)
print("PASS: live stock, preorder, unavailable examples")
