# 2026-12-12 — CCI fixture correction

- BASE: ef1c8bb1afba3d8a9a1d7d59bc8e6efa536ddc1f on work/guardian-indicator-port-phase11-accepted-20261210.
- Review found the initial short-direction fixture [3,1,1,1,1] did not mathematically cross the -100 threshold; it was corrected to [3,3,3,3,1], which is the mirrored long-side fixture and produces CCI below -100.
- This is a test-fixture correction only; implementation formula unchanged.
- TEST BLOB: a670b24e8c5e394e88a0036c83dcd962982bd0e9.
- Local tests not run; exact-head CI pending.
- No production wiring, MT5/account/order/DEMO/LIVE action, or merge.
