# 2026-12-12 — Choppiness fixture arithmetic correction

- BASE: 0384992912a8a3d2e7f740bbbdbedffd5422643b on work/guardian-indicator-port-phase11-accepted-20261210.
- Review found the rising-price fixture still has true range greater than candle range because of close-to-next-high gaps; its Choppiness Index is approximately 11.3928402445, not zero.
- Corrected the expected numeric value and made the strict-limit assertion use the exact computed index as the threshold. Production implementation unchanged.
- TEST BLOB: 683c4be74c0516989a37e8c57a213312dfb4f8a7.
- First CI for the initial fixture is pending; this correction is recorded before treating any result as accepted.
- New exact-head CI pending; no PASS claimed.
- No production wiring, MT5/account/order/DEMO/LIVE action, or merge.
