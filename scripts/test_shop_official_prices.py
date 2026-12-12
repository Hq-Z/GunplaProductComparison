"""Offline regression: exact official evidence only; wrong variants remain unpriced."""
from shop_price_enrichment import enrich_shop

rows=[
    {"name":"HG Blitz Gundam 1/144","grade":"HG","officialPriceJPY":4400,"priceSource":"https://gunpla-zukan.com/kit/k01791/"},
    {"name":"HG Geara Doga - 1/144","grade":"HG","officialPriceJPY":5720},
    {"name":"MG AMS-119 Geara Doga 1/100","grade":"MG","officialPriceJPY":5720},
    {"name":"MG RX-0 Unicorn Gundam (Ver. Ka)","grade":"MG","officialPriceJPY":27940},
    {"name":"MGEX RX-0 Unicorn Gundam (Ver. Ka)","grade":"MGEX","officialPriceJPY":5500},
    {"name":"HG RGM-96X Jesta (Clear Color) 1/144","grade":"HG","officialPriceJPY":2200},
]
enrich_shop(rows,[],[],network=False)
assert [r.get("officialPriceJPY") for r in rows]==[1650,2420,5720,5500,None,None]
assert rows[0]["officialPriceJPY"]==1650
assert rows[4]["priceAuditPrevious"]["officialPriceJPY"]==5500
assert all(r.get("priceVerifiedOfficial") for r in rows[:4])
assert all(not r.get("priceVerifiedOfficial") for r in rows[4:])
enrich_shop(rows,[],[],network=False)
assert [r.get("officialPriceJPY") for r in rows]==[1650,2420,5720,5500,None,None]
assert rows[0]["priceAuditPrevious"]["officialPriceJPY"]==4400
print("PASS: HG/MG/MGEX and limited variants isolated; old evidence preserved")

from shop_price_enrichment import identity_keys
assert not identity_keys("MG Heavyarms 1/100","HG")
assert not identity_keys("RG Heavyarms 1/100","RG")
assert not set(identity_keys("HG Heavyarms 1/144","HG")) & set(identity_keys("MG Heavyarms 1/100","MG"))
assert not set(identity_keys("HG Heavyarms Clear Color 1/144","HG")) & set(identity_keys("HG Heavyarms 1/144","HG"))
