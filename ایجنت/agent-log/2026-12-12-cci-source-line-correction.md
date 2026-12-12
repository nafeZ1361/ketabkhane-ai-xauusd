# 2026-12-12 — CCI source-line citation correction

- BASE: 5c3bed857ddce3098e211d51c1aad22f2b5b525c on work/guardian-indicator-port-phase11-accepted-20261210.
- Audit review found an erroneous source line reference that was actually a character offset. Corrected the CCI source anchor to Pine lines 1654–1675 and recorded the default source hlc3.
- Formula and implementation unchanged.
- AUDIT BLOB: 78eeb70885c49e734f98879702d33202e63e5c26.
- JSON EVIDENCE BLOB: fa55df127c9d6182586e41b879725b3b58f37fa8.
- CI for CCI tests is running against the preceding code/test commit; this commit is documentation/evidence only.
- No PASS/acceptance claimed; no production wiring, MT5/account/order/DEMO/LIVE action, or merge.
