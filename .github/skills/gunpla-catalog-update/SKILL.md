---
name: gunpla-catalog-update
description: Update Gunpla Lab model catalog, photo assets, RG frame generations, future manufacturer restock schedules and data-backed ranks.
---

# Gunpla Lab catalog update

1. Read `docs/MAINTENANCE.md`, the latest `data/catalog.json` and GitHub HEAD first. No TinyFish or new paid services.
2. Identify exact product by grade, scale, edition, model code and box art. Reuse an existing permanent GP number; allocate a new one only when a distinct kit is confirmed. Never erase price history.
3. **Chinese yuan prices come exclusively from the owner's screenshots or approved human submissions.** Record platform, offer type, source screenshot, observed date (distinguish inferred dates), and contributor when approved. Do not fetch alternative CNY prices. Human administrator approves community quotes.
4. Verify official tax-inclusive JPY reference with date and manufacturer source; if unknown, flag pending. Do not use future price before effective date. `四算 = JPY × 0.04`.
5. **RG kits:** independently inspect whether Advanced MS Joint, hybrid parts, or newly designed articulated frame is used. Do not label every release after 2018 Tallgeese as “new frame.” Add source-backed `rgFrame`; if evidence insufficient, leave unknown rather than assert.
6. **Restock search for EVERY model added/updated:** check primary Bandai Hobby/Bandai Spirits and Premium Bandai first; optionally seek independent schedules. Match the precise model, edition, grade, market and shipping period; mark `confirmed` only if official date/shipping plan specifically identifies this SKU. Mark third-party schedules `tentative`, even when specific days are shown. Store `futureRestocks` with date, label, status, source URL, checkedAt and notes. No entry = no known upcoming plan (NOT “will never be reissued”).
7. Crop **owner-supplied** photos to authorized model or box region, compress WebP, hash SHA-256, upload binary GitHub blob and tree, then read GitHub catalogue back to confirm linkage. Do not declare images synced based on placeholder paths.
8. The UI computes score/price rankings dynamically on all qualified models, ties share rank. Missing ratings have no rating rank. Price index is relative JPY MSRP pricing, not overall product quality; present methodology clearly.
9. Maintain concise badges on cards; full source, uncertainties, RG construction notes, past/future restocks go in model detail. Verify front-end syntax, source/date/status, exact persistent IDs and no accidental modifications before commit; use optimistic HEAD update. Re-read remote after commit.
