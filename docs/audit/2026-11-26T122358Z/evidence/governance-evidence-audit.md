# Governance & Evidence-Layer Audit — 2026-11-26T122358Z

**Audit target:** working tree at `a12185544473a57e565a0efde513f7be1d92d3f9`
(branch `fix/w1-timezone-validation`), repo root `C:\Users\icFixer.ir\Desktop\پروژه ایجنت`,
remote `https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git`.

**Reference (read-only, never checked out):** `58878fd86af837f37a4c6e1947d1d6f94eee64ff`
= `origin/work/guardian-phase5-entry-20261123` = **actual head of PR #8**.

**Method:** every hash in this report was recomputed on this machine with
`Get-FileHash -Algorithm SHA256` or `hashlib.sha256`; none is quoted from a document.
Nothing was installed, checked out, committed, pushed, or executed from `legacy/source/`
or `ایجنت/` code. Read-only Python one-liners ran with `PYTHONDONTWRITEBYTECODE=1`.

---

## 0. Headline verdict

| Layer | Verdict | Basis |
|---|---|---|
| Evidence *file integrity* (self-consistency) | **PASS / VERIFIED** | 22/22 `.sha256` sidecars match their targets; 98/98 files tracked; 0 modified (`git status` empty for the evidence dir) |
| Evidence *as a basis for any PASS at local HEAD* | **BLOCKED** | no evidence file names `a121855` as its HEAD; the 17 that pin a commit pin ancestors 6–21 commits behind (one pins a commit absent from this repo). The single exception is the D-008 pair, produced at `234e73e` — a tree identical to `a121855` outside `docs/` |
| `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` digest | **PASS / VERIFIED** (hash) — **BLOCKED** (status) | digest recomputes exactly; but the file is **untracked** and its target `e48729c` is not in local history |
| `WHEELHOUSE.sha256` | **PASS / VERIFIED** | 8/8 wheel files hashed on disk at `C:\GuardianD008\wheelhouse` match; 0 extra, 0 missing |
| `requirements-hashed.lock` | **PASS / VERIFIED** | 8/8 hash rows identical to the manifest (byte-for-byte as a set); lock and manifest agree |
| Approvals | **PASS (chain) / FAILED (record completeness)** | chain `GENESIS→A-08` recomputes 6/6; but README table is stale and A-03's scope is not satisfied in this tree |
| CI at `58878fd` | **PASS / VERIFIED** | 4/4 check-runs `success` (GitHub API, 2026-11-24T19:56Z) |
| CI at `a121855` | **UNVERIFIED empirically / FAILED by inspection** | commit is unknown to GitHub (HTTP 422, never pushed → no run ever existed); and `tests/test_a4_pipeline.py` at that commit opens a gitignored file that is absent |
| Git reconciliation | **VERIFIED** | 3 local commits are unpublished; 85 commits of `58878fd` are absent locally; no local commit is lost |
| F1 target `e48729c` | **VERIFIED relationship** | ancestor of `58878fd` (4 commits behind); **not** an ancestor of `a121855`; PR #8's head is now `58878fd`, so the report's "PR #8 ref = target" line is stale |

---

## 1. Evidence inventory — `ایجنت/xauusd-guardian/evidence/`

**Scope facts (VERIFIED):** 98 files, all tracked (`git ls-files` = 98), no untracked files,
working tree clean for this directory (`git status --porcelain -- <dir>` returned nothing).
22 `.sha256` sidecars; **22/22 recomputed and matched**; 0 mismatches, 0 missing targets.

### 1a. Commit attribution summary

| Last-touching commit | Date | Files | Meaning |
|---|---|---|---|
| `234e73e` "guardian(d008): offline dependency closure candidate" | 2026-11-22 | 2 | local-only commit, **unpublished** |
| `907f4e3` phase4 clock-recheck | 2026-11-21 | 2 | |
| `87084eb` phase3 post-acceptance | 2026-11-21 | 18 | the Phase-3 gate-verify set |
| `204d3cd` S7 close / Phase 3 close | 2026-11-16 | 14 | F1 + S7 set |
| `e56b3a6`, `69e783d`, `3deaf8c`, `2e56ae7` | 2026-11-12/13 | 2 each (8) | S6 migration rounds |
| `78cd69d` "export: XAUUSD Guardian Phase 2" | 2026-11-08 | 54 | **bulk import**, not a run at this HEAD |

> **Load-bearing:** 54 of 98 evidence files were introduced by a single *export* commit
> (`78cd69d`), not by the experiments they describe. Their internal timestamps
> (2026-11-04/05) predate the commit that carries them by 3–4 days, and their internal
> `head:` values belong to a repository whose objects were not carried over (see 1c).

### 1b. Commit pinning — the flagging requirement

17 evidence files pin an explicit commit (`HEAD` / `COMMITTED_HEAD` / `head:`).
(`phase3-bom-correction-20261119T212414Z.txt` matches the word `HEAD` only in the prose
`git show HEAD:<path>`; it is **not** counted as a pin.)

| Pinned commit | Commits behind `a121855` | Files pinning it |
|---|---|---|
| `82ab8b56cd4586ca63da429f427827052b62dfbe` | **object absent** | 1 (`baseline-20261105T103857Z.txt`) |
| `1d489dd` | 8 | 6 |
| `15a210a` | 6 | 1 |
| `e56b3a6` | 15 | 5 |
| `69e783d` | 16 | 1 |
| `3deaf8c` | 17 | 1 |
| `b2057d2` | 18 | 1 |
| `9a3b53a` | 21 | 1 |
| `a121855` (local HEAD) | 0 | **0** |
| `58878fd` (PR head) | — | **0** |

- **VERIFIED:** `git cat-file -t 82ab8b56…` → *fatal: could not get object info*; the commit cited
  as the baseline HEAD does not exist anywhere in this repository.
- **VERIFIED:** every other pinned commit is an ancestor of `a121855` (`git merge-base --is-ancestor` exit 0).
- **Consequence:** no evidence file pins the commit it sits on. Every gate/test artefact in
  `evidence/` was produced between 6 and 21 commits before `a121855` (or on a commit that no longer
  exists). The sole exception is the D-008 pair, covered below. A PASS claim for the *current* tree
  cannot be sourced from the 17 HEAD-pinned artefacts — only from D-008.

### 1c. Full inventory

`Flag` vocabulary: `—` = no anomaly; `STALE-HEAD(n)` = pins an ancestor n commits behind local HEAD;
`DANGLING-HEAD` = pins a commit absent from this repo; `NO-PIN` = no commit recorded at all.

| File | Bytes | SHA-256 | Claims to support | Commit | Flag |
|---|---:|---|---|---|---|
| `d008-closure-20261122T163504Z.txt` | 3135 | `9d79833bf1776cc277877ef62ce04dda5593271c49c3c87470524f1d197f59fe` | D-008 offline closure: hermetic venv, 8-wheel install with `--require-hashes`, **361 passed**, `compileall` 0 | `234e73e` | — |
| `d008-closure-20261122T163504Z.txt.sha256` | 101 | `8d21eca0390bf3ec61e071cf957aae3f3fde1badf35635b0e8d36d00024a39cf` | self-digest of the above (matches) | `234e73e` | — |
| `phase2-clock-recheck-20261121T171004Z.txt` | 956 | `2b298b75022d16f8d4973909e53fa8a0e60fc82fe28709e4f82f73988484cb21` | Phase-2 clock re-check attempt 1 on branch `fix/w1-timezone-validation` | `907f4e3` | STALE-HEAD(6) |
| `phase2-clock-recheck-20261121T171004Z.txt.sha256` | 108 | `f0cb92d66f4ddc3c210ac784532b147b007e56302af93833adf85cfa17b6c4fc` | self-digest (matches) | `907f4e3` | — |
| `gate-verify-20261119T193704Z.txt` | 688 | `5b460f7370accb96c04a4b76c447b106927f40c50ac244c187722aa7f6bd838d` | post-acceptance gate: pytest exit 0, 300 passed | `87084eb` | NO-PIN |
| `gate-verify-20261119T193704Z.txt.sha256` | 100 | `37f4a92bc9c6dd08fcfd910c3a01be61162a55ee7cba42b8e956550ad30669d1` | self-digest (matches) | `87084eb` | — |
| `gate-verify-20261119T194038Z.txt` | 894 | `7dd400b88f8e7c25f6f3ab417704e7b8bd47abc30c8949245e9bb215d03ff6c0` | gate verification post doc-fix: 300 passed | `87084eb` | STALE-HEAD(8) |
| `gate-verify-20261119T194038Z.txt.sha256` | 100 | `298449da5a9b895dc88a2b1c26565480d69d6be1301134d198b42e41967ea879` | self-digest (matches) | `87084eb` | — |
| `gate-verify-20261119T195437Z.txt` | 2159 | `c9d2bfb58af9ba623f3521400084dc676a155c25ae52078ceeecd2dd57dce9f4` | corrected gate verification: 300 passed | `87084eb` | STALE-HEAD(8) |
| `gate-verify-20261119T195437Z.txt.sha256` | 100 | `43d72cd7732e445c7251c57d035aa39854ea2d4ce442aa111c4de968bf709bd7` | self-digest (matches) | `87084eb` | — |
| `phase3-blockers-20261119T212810Z.txt` | 847 | `b030111c0ef627518d8741e7f6656ff667816404ec97f0d358078228421bccbe` | Phase-3 remaining-blockers pass: 302 passed | `87084eb` | STALE-HEAD(8) |
| `phase3-blockers-20261119T212810Z.txt.sha256` | 104 | `030ebbc339b8c35d77f017c65cdeb15fdcacb41aae0d8759543d9364efd1b70a` | self-digest (matches) | `87084eb` | — |
| `phase3-bom-correction-20261119T212414Z.txt` | 1454 | `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388` | supersedes the "BOM restored" claim (correction record) | `87084eb` | NO-PIN |
| `phase3-bom-correction-20261119T212414Z.txt.sha256` | 110 | `5876dec53eca82280a8a18912f3a9728507059de04dd8e7eff71dad892131270` | self-digest (matches) | `87084eb` | — |
| `phase3-docfix-20261120T1045Z.txt` | 3650 | `2eb2a3a0e2ba81085803bc7fdb2147b0ed5b60c75bcbcdcb12ec737e56599093` | owner-authorized doc fixes; HEAD unchanged by this pass | `87084eb` | STALE-HEAD(8) |
| `phase3-docfix-20261120T1045Z.txt.sha256` | 99 | `33ffd87366db9296949be61a2998f8eabde0c345a78375684ffb0b43c5982aea` | self-digest (matches) | `87084eb` | — |
| `phase3-remediation-20261119T211545Z.txt` | 1228 | `f0a9a85a55234170c395659df013b15c4fdec87cd5b4459b61630da8a4c55862` | Phase-3 blocker remediation: 302 passed | `87084eb` | STALE-HEAD(8) |
| `phase3-remediation-20261119T211545Z.txt.sha256` | 107 | `105ba82d060425c1a3942ebc786ab1a35af944b02564bd9b06a9ea8da2ceb655` | self-digest (matches) | `87084eb` | — |
| `phase2-clock-recheck-20261120T133632Z.txt` | 666 | `920cfef637be2fae4d38167afa74d55bf29c82aa03fd4fd5166e687a6d632588` | read-only `estimate_server_offset` probe, exit 0 | `87084eb` | NO-PIN |
| `phase2-clock-recheck-20261120T133632Z.txt.sha256` | 109 | `45f5f0a49a2821504bbc929d022bb626a49c1c076da944c97d25ca7ba514038c` | self-digest (matches) | `87084eb` | — |
| `phase3-w3-20261119T203654Z.txt` | 799 | `bc66f942b83ef026b89bed2ebcd1a3f01a734175213c09fc6360023b22ce06f4` | W3 fix: 301 passed | `87084eb` | STALE-HEAD(8) |
| `phase3-w3-20261119T203654Z.txt.sha256` | 98 | `5183a6fd6da98d694652720336aaf386d8b1c8eaff2227441597d4a71bbbd1c2` | self-digest (matches) | `87084eb` | — |
| `phase3-F1-20261115T192506Z.txt` | 11009 | `6d9aec4ff12e6ea12127902fd54e8aefecf5e2deba0850b334d6c0a3761ea11f` | residual F1 (object-identity provenance), developer-side | `204d3cd` | STALE-HEAD(15) |
| `phase3-F1-20261115T192506Z.txt.sha256` | 97 | `c942cb2fe7a4cfc505ad55b49f8aee1370c574d04f78a2c2935a69943dce2b77` | self-digest (matches) | `204d3cd` | — |
| `phase3-F1-DOCS-20261116T164652Z.txt` | 2000 | `fead181056b6b37afa1bd0694ca697086e19620c42363acedb8214bbc4b6a31d` | F1 documentation findings closed (first run) | `204d3cd` | NO-PIN |
| `phase3-F1-DOCS-20261116T164652Z.txt.sha256` | 102 | `80f9815cbd76598062dbd6f34f7254a774e8ea954758e734a683e75a04862098` | self-digest (matches) | `204d3cd` | — |
| `phase3-F1-DOCS-20261116T171500Z.txt` | 2000 | `6db001cd0209edf5a109f09b051252893c063d57776a773ed9f67c11a6168d9f` | same claim, re-run (supersedes 16T164652Z) | `204d3cd` | NO-PIN |
| `phase3-F1-DOCS-20261116T171500Z.txt.sha256` | 102 | `187c52ee43625ef0968a6810df3f77033bde5c5184119f5512de11ffdbac9c33` | self-digest (matches) | `204d3cd` | — |
| `phase3-F1-OPT3-20261115T201338Z.txt` | 2309 | `cd64bd208efb83c809c7aaecee42d88b4bde5f8d8301897fe6f9d5549f0ff295` | option 3 chosen: automated destructive reverse removed | `204d3cd` | STALE-HEAD(15) |
| `phase3-F1-OPT3-20261115T201338Z.txt.sha256` | 102 | `7f497a48cce840c83a5625afbecada30fc05aa63147d5fcdd7816172d20baffe` | self-digest (matches) | `204d3cd` | — |
| `phase3-S7-20261115T171715Z.txt` | 12711 | `5ed32f383c9b9f445fd301905cc313ddc01e5ff1b5066e839922f22d2d4706c1` | S7 gate round 4 (rounds 1–3 BLOCK) | `204d3cd` | STALE-HEAD(15) |
| `phase3-S7-20261115T171715Z.txt.sha256` | 97 | `5dd63a8fdd52b0686cd32570ccc7297942aa6e29c6a503c655f8e901d27d6b99` | self-digest (matches) | `204d3cd` | — |
| `phase3-S7R5-20261115T174829Z.txt` | 8399 | `9cda697e78ca55d0b38b8565e6afd4949bb6c77a54fbc7d4656009ec2fd0aba3` | S7 round 5 remediation of 3 must-fix findings | `204d3cd` | STALE-HEAD(15) |
| `phase3-S7R5-20261115T174829Z.txt.sha256` | 99 | `83ecb7c05a2611ab2c15912ab290d3ca53b6562f37a7b349acb37f9b75726ab8` | self-digest (matches) | `204d3cd` | — |
| `phase3-S7R7-20261115T184319Z.txt` | 10235 | `f3f761eca51a4a731396648c05cc45a21894e4b97e793fad259d66b930db693c` | S7 round 7: four open items | `204d3cd` | STALE-HEAD(15) |
| `phase3-S7R7-20261115T184319Z.txt.sha256` | 99 | `525c07b959900bc412edcdf6a106bdebea78187768200ccbe7d4fe73eb03b594` | self-digest (matches) | `204d3cd` | — |
| `phase3-S6-20261112T203848Z.txt` | 18424 | `6266b7c7507d5af80aa6aa381e7a6690f0f471424135a0b0681821303794e771` | S6 F1c: measured provenance, 27 passed | `e56b3a6` | STALE-HEAD(16) |
| `phase3-S6-20261112T203848Z.txt.sha256` | 101 | `599096dd1ad616ef1642042dca6a5bf2e5ba3cf179da523d7f45832bed6860eb` | self-digest (matches) | `e56b3a6` | — |
| `phase3-S6-20261112T191535Z.txt` | 15923 | `96a05de862b5db20eed3b5a6bbb005ce1e3c339b04e17560cbf8241f131a5a1d` | S6 F1b: case-insensitive adoption guard, 22 passed | `69e783d` | STALE-HEAD(17) |
| `phase3-S6-20261112T191535Z.txt.sha256` | 101 | `00ff33b74f931fe550defdfbb58114fc8865879c00f705e353961a77b546f16f` | self-digest (matches) | `69e783d` | — |
| `phase3-S6-20261112T182517Z.txt` | 14064 | `3cff38ff185bf67882db229d0525657289b08dcf554782226b95b15cf727519f` | S6: refuse adoption of pre-existing objects, 18 passed | `3deaf8c` | STALE-HEAD(18) |
| `phase3-S6-20261112T182517Z.txt.sha256` | 101 | `2c24faab9d2d0fdda62d309d50c073e9d832f874dba3ad1537f29c5ffc7a789e` | self-digest (matches) | `3deaf8c` | — |
| `phase3-S6-20261109T173019Z.txt` | 12242 | `7a6a7f51ea870e6ef6a9d2c7570b84824302ef9805a1f6da9118b7e4f4fea85a` | S6 migration 0003 additive & reversible, 15 passed (superseded) | `2e56ae7` | STALE-HEAD(21) |
| `phase3-S6-20261109T173019Z.txt.sha256` | 101 | `44c7dbd64439b790529bbb2b286b82576676918dc22f2b474867992f8b3dfb55` | self-digest (matches) | `2e56ae7` | — |
| `baseline-20261105T103857Z.txt` | 862 | `052e604c1b2b5efb5a80aa6b0a930be9fe38b0b36706e92b5a2e523ff1c120d1` | pre-remediation baseline; `dirty: 57`; `head: 82ab8b56…` | `78cd69d` | **DANGLING-HEAD** |
| `a2-fixed-endtoend-20261105T165458Z.txt` | 281 | `24dbe969dc7fe987864cffdcb10f09904726baa439e911533f95860db9279ab7` | A2 window fix end-to-end: attach OK, offset 7200 s, 2116 rows | `78cd69d` | NO-PIN |
| `a2-window-probe-20261105T165215Z.txt` | 325 | `a0120ae3c834d4a1c294cfb5adf36fda2616a1dcb0f6e186bda271762669e211` | A2 clock/window probe (first attempt) | `78cd69d` | NO-PIN |
| `a2-window-probe2-20261105T165243Z.txt` | 310 | `a8bd6de98baf21ccb1bede7360c918e012727d6cf9723bb023bdd404df967652` | A2 window probe, `delta_s=0` | `78cd69d` | NO-PIN |
| `baseline-remediation-20261105T124924Z.txt` | 282 | `bd0b058bc27c7169514e6df906f964c74493b03ac6b72d4ba69644d508ef4d2c` | pytest after baseline remediation | `78cd69d` | NO-PIN |
| `collect-20261104T212634Z.txt` | 1103 | `e405d6d0640a6870389de3b6d6fc418c57df8b4ad91158e52ec0769f1b9d2b2f` | `collect.py --bars M1,M5,H1 --count 2000`, exit 0 | `78cd69d` | NO-PIN |
| `collect-20261104T220059Z.txt` | 485 | `116c86a463adf1bbec1ab8644f419e5bf10413f4f788b9b5f465a7038fc618e1` | `collect --count 3000` **exit 2** (failed run, retained) | `78cd69d` | NO-PIN |
| `collect-20261104T220820Z.txt` | 1179 | `eb6cf9abe0aa040334223563d7794bfe3d1758099617e2504580c62ed0555326` | `collect --count 3000`, exit 0 | `78cd69d` | NO-PIN |
| `collect-20261104T222834Z.txt` | 1179 | `113bf407816586bb182cd70f8f0ef9b29b0e0070d21e6d106f7b8626e3a976c5` | `collect --count 3000`, exit 0 (repeat) | `78cd69d` | NO-PIN |
| `collect-20261105T104123Z.txt` | 815 | `ad72f70cfbf8df797edac064101a012c422cd2ad50368a96e757d856fd91fd06` | `collect --bars M1,M5 --count 1000`, exit 0 | `78cd69d` | NO-PIN |
| `compare-20261105T173033Z.json` | 1851 | `9961a98363a9bed9c8847fc4c5239c5c68b7ed5f84c21032e62b494c5e3deb60` | engine-vs-replay comparison (`run_id e01f4fe7…`) | `78cd69d` | NO-PIN |
| `health-20261104T212634Z.json` | 2085 | `dff7a36ce87035958e0172a288d5dcf6608a424aad89e483e9db54060874d5a9` | `data_health` output | `78cd69d` | NO-PIN |
| `health-20261104T220059Z.json` | 531 | `091706d68e3944837736bf47dd80f3a4fa396eb280a16160128635bd42e88619` | `data_health` output | `78cd69d` | NO-PIN |
| `health-20261104T220820Z.json` | 2095 | `33f578990d0c4b961d304d5b98ef3743c525897adf01ec42633f49272a3eca17` | `data_health` output | `78cd69d` | NO-PIN |
| `health-20261104T222834Z.json` | 2095 | `31fb13966c25488376af44da5f72284c7fb2192e4bb33ddb1d5819313d307abd` | `data_health` output | `78cd69d` | NO-PIN |
| `live-tick-age-20261105T152154Z.txt` | 442 | `05a7ba9367c11aa4b74b52c6808a00c67ab550ab6b4abb68d88aca7c9e804a46` | failed tick-age probe (traceback) | `78cd69d` | NO-PIN |
| `live-tick-age-20261105T152210Z.txt` | 491 | `beddb2045d05bb60151d20226ad01349b80815cb7fd2bcdc0c90a59f446de33f` | tick-age / offset `(7200, 0, 5)` | `78cd69d` | NO-PIN |
| `phase3-S1-20261105T200001Z.txt` | 450 | `75e821995129355640b5832f80d0951e51ac76508ebc3e8e4b55c9ea010fa956` | gate S1: 208 passed | `78cd69d` | NO-PIN |
| `phase3-S2-20261105T200431Z.txt` | 443 | `9acbf486f88b6e1f2a47bdc90bf2aa94a0b978ff1686a8b6ef519a10488c5176` | gate S2: 215 passed | `78cd69d` | NO-PIN |
| `phase3-S2-final-20261105T201904Z.txt` | 521 | `513c508212768ab79d9163bc5ed75420e12aaba858bdf6f81c86e84cac93b795` | gate S2 final: 216 passed | `78cd69d` | NO-PIN |
| `phase3-S3-replay-20261105T202217Z.txt` | 442 | `bb4053bbe6ca985405ae7179e5b4329fdfd7861c76f4d9b900b916308b9eac19` | S3 replay attempt (traceback) | `78cd69d` | NO-PIN |
| `phase3-S3-replay-20261105T202235Z.txt` | 197 | `48440cb1a2a1a1327017976c2a4ed156c6df86ac9f6c80f123c2add00864704c` | S3 replay determinism: `replay_equal: True` | `78cd69d` | NO-PIN |
| `phase3-S4-20261105T203845Z.txt` | 609 | `111d807c8b258732ba03d39cdd6d0949d50b1ae16865fb86c3c6ef860771eb85` | gate S4: 217 passed | `78cd69d` | NO-PIN |
| `phaseA-20261105T172826Z.txt` | 723 | `d2d2f9207d46f1aaec295bc2fac3116674a99076e6e81830d078d708cff09348` | Phase A: 197 passed | `78cd69d` | NO-PIN |
| `phaseA-final-20261105T173855Z.txt` | 723 | `8bfa0d8e60b3924b56d906463ce5e70c11b6feb178854154caed7de11afdde22` | Phase A final: 198 passed | `78cd69d` | NO-PIN |
| `post-quarantine-20261105T173157Z.txt` | 726 | `c342466a5fcb31e0ed7b27c982072a709573b22894acc462743a213ec550b6d2` | quarantine effect: `run_status QUARANTINED`, rows retained | `78cd69d` | NO-PIN |
| `preflight-20261104T163708Z.json` | 1534 | `034d91defc38e46d7987f74e1fa8cab526b5a184a1254056c9eb01e8a027b7b6` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T163752Z.json` | 2217 | `329308a740129ecf1de0698e1f5de0d67a4135a2ddd6ddb61cdddf170a169545` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T172437Z.json` | 2892 | `39d64ae9062eb453946d995c9dc4b46278d46b89682cc49ca21baaadd86a5077` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T174616Z.json` | 2892 | `7fb4d36514cf5c812bb27b5f3e310c21e2a90c39f28eb9ed8e30943d55d477b8` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T180251Z.json` | 2892 | `b7027cf7e32715ede3fcf2d5dbf5ac27c05ec71185de6b1d78a17a60fdcfa332` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T181349Z.json` | 2892 | `603327618f29078c906552430c206becded9dd2f0802a003532f1d2bea55ca15` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261104T192250Z.json` | 2892 | `6c9f6b6ef446b4a082bd9ec65fe3fcea97e040c4a4c3a78ecea278d54823cb83` | preflight snapshot | `78cd69d` | NO-PIN |
| `preflight-20261105T100859Z.json` | 2892 | `efa1b06ba0fcdf0ad6486cc0de278decfe50583892ada9e29d99601ea539c9a4` | preflight snapshot | `78cd69d` | NO-PIN |
| `pytest-20261104T163829Z.txt` | 176 | `52310f615db0655d05bfde39ba0429ce78fe69e3e7c4529896c5e0719c8068f7` | suite: 38 passed | `78cd69d` | NO-PIN |
| `pytest-20261104T172606Z.txt` | 257 | `62950eb6f27111d1a00b1408a19aebcdee57a1457b820bd5ddc3b43c05fb16d5` | suite: 81 passed | `78cd69d` | NO-PIN |
| `pytest-20261104T192237Z.txt` | 257 | `fcb5a8d61027508d8314179a4539fa4b1d0f571fed857f43863d2d56b9ff0369` | suite: 93 passed | `78cd69d` | NO-PIN |
| `pytest-20261104T212634Z.txt` | 340 | `3ce0b0cbfd1580d95d3195d035f66f0380b1dc68b8eb2f0da4afb585c1e3cac0` | suite: 158 passed | `78cd69d` | NO-PIN |
| `pytest-20261104T220059Z.txt` | 350 | `a2b33d4f5cf92a22689a57d879e7025be7f6256915bfdd6c851fa85b6cb3aff2` | suite: 161 passed (92 s) | `78cd69d` | NO-PIN |
| `pytest-20261104T220820Z.txt` | 350 | `d5a2b196344314048414a662b27d01b06f57efd4d0f113d3ba456e10f7016733` | suite: 161 passed (71 s) | `78cd69d` | NO-PIN |
| `pytest-20261104T222834Z.txt` | 340 | `05299d31a9301aa23cc8cc754838b036c5939ec12b0fb37a0c924c10d5236944` | suite: 163 passed | `78cd69d` | NO-PIN |
| `pytest-20261105T104123Z.txt` | 340 | `568614e22704f8b1af95f05c90ec555b45ed2f1c6f7c1a0a3432d06d0e027dc4` | suite: 169 passed | `78cd69d` | NO-PIN |
| `quarantine-cycle-20261105T173116Z.txt` | 3976 | `4617d421cd4d48ea8291c9ccbb7c1a54bf6d01e91e40194eb2d3581c4083ee50` | quarantine cycle, first attempt (usage error) | `78cd69d` | NO-PIN |
| `quarantine-cycle-20261105T173135Z.txt` | 3225 | `76f5f7f8f5b960b7e60900d57b52712ca67ae73dc063175502626cfdd42569cf` | quarantine cycle, status-before/after | `78cd69d` | NO-PIN |
| `recollect-20261105T172902Z.txt` | 518 | `c84ebf1911381dc0a2b9a32bffd53dc8d79e62caa18ba51acbfbb270a94648d7` | recollect into separate evidence DB, status OK | `78cd69d` | NO-PIN |
| `recon-recollect-20261105T171557Z.txt` | 837 | `5d21f1084b0fb163218c80a1cbec28c2c4fb5bb768342ac53ebd18c0bb6d63f8` | DB reconciliation before recollect | `78cd69d` | NO-PIN |
| `remediation-20261105T152109Z.txt` | 314 | `0f340cd5db4a35755fba01162d1a3686b89faf9537721b89b80d2582c32d9039` | pytest after tick-age remediation | `78cd69d` | NO-PIN |
| `remediation-final-20261105T164526Z.txt` | 633 | `ed11160c05ec6a6bef2d1d3021e697e919ffb0f407ecc9d4e7d309b219fc914c` | pytest 173 passed | `78cd69d` | NO-PIN |
| `remediation-final-20261105T164625Z.txt` | 657 | `b0bfc936259aec751c11e872fea71e9d605ba9fcbe7ef890bdd029703853de9b` | pytest 173 passed (re-run) | `78cd69d` | NO-PIN |
| `remediation-final2-20261105T165510Z.txt` | 659 | `26cf6f5da2804626e8197dd50b39e3a5e3b3d419390ee5e9ee8537214a4f067c` | pytest 174 passed | `78cd69d` | NO-PIN |
| `remediation-final3-20261105T165651Z.txt` | 659 | `267d07d4d53c5c8a5e4cc9c7251d52a1e28130e80a7ad58e676cb76591fd869d` | pytest 174 passed (repeat) | `78cd69d` | NO-PIN |
| `remediation-final4-20261105T170215Z.txt` | 659 | `5debb30933b65f87b1a39ff43464926a3088c188451e82155b9f05b0599cb322` | pytest 174 passed (repeat) | `78cd69d` | NO-PIN |
| `ticks-20261105T104123Z.txt` | 590 | `48fbe4ed1e42d80333e88e28e8d7cfc9c8ef88fba4dd100903db0651462dccb0` | `collect --ticks-minutes 10`, exit 0 | `78cd69d` | NO-PIN |
| `ticks2m-20261105T114922Z.txt` | 526 | `23d6bb5f23cc22b6682de8d03fc03cd59b3e71573f16b52c2fa8b3e38f150f92` | 2-minute tick collect, status OK | `78cd69d` | NO-PIN |

**The one exception that matters.** The D-008 pair (`d008-closure-…txt` + sidecar) was produced at
`234e73e`, and `git diff --name-only 234e73e a121855` returns **only 6 agent-log files** — every
non-doc file is identical. So the D-008 evidence *does* describe the code tree at `a121855`,
and only that evidence does. It is engineering evidence, not independent acceptance
(the file itself says `no independent PASS: this is engineering evidence only`).

**Inventory verdict:** integrity **PASS**; provenance **BLOCKED** (see 1b). Note also that
several files are *retained failures* (`collect-…T220059Z` exit 2, two traceback captures) —
that is correct practice (negative results kept), not a defect.

---

## 2. `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` vs its sidecar

| Item | Value | Status |
|---|---|---|
| Report size | 9958 bytes | VERIFIED |
| Recorded in `…md.sha256` | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` | — |
| **Recomputed** (`Get-FileHash -Algorithm SHA256`) | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` | **MATCH — VERIFIED** |
| SHA-256 of the sidecar file itself | `693bf8ece8275a923e154137f836f2f1d679d655fdfcd8497508d1cd679bd853` | VERIFIED |
| Git status of both files | `?? docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md`, `?? …md.sha256` | **untracked** |
| Present at `58878fd`? | no — `fatal: path … exists on disk, but not in '58878fd'` | VERIFIED |

- **Digest: PASS.** The report and its detached digest are byte-consistent.
- **Status: BLOCKED as committed evidence.** Neither file is in any commit, on any branch.
  A `.sha256` proves non-editing *since the digest was taken*, not authorship or provenance.
- Cross-check: the agent-log entry `docs/agent-log/2026-11-24-pr8-f1-e48729c-final-acceptance.md`
  records the detached digest as `693bf8ec…` — that is exactly the SHA-256 of the `.sha256` file
  (recomputed above), so the log, the sidecar and the report are mutually consistent. VERIFIED.
- The F1 report itself states (§8) `F1 remains INDEPENDENT ACCEPTANCE PENDING / 0/10 accepted points`.
  **The report's own text does not claim governance acceptance** — only inspection PASS. This is a
  faithful reading, not a gap.

---

## 3. `WHEELHOUSE.sha256` and `requirements-hashed.lock`

No package was installed. Verification is by hashing the wheels that already exist on disk.

| Check | Result | Status |
|---|---|---|
| Manifest entries | 8 | VERIFIED |
| Wheel files hashed at `C:\GuardianD008\wheelhouse` | **8/8 MATCH**, 0 mismatch, 0 missing, 0 extra | **VERIFIED** |
| `requirements-hashed.lock` rows vs manifest | **8/8 identical** hash values, same 8 distributions | VERIFIED |
| BOM / case drift of the lock between branches | local `MetaTrader5`/`Pygments`; `58878fd` `metatrader5`/`pygments` — **hash values unchanged** | VERIFIED (cosmetic) |

Hashed wheels (name → bytes): `colorama 25,335`, `iniconfig 7,552`, `metatrader5 48,022`,
`numpy 12,608,406`, `packaging 66,469`, `pluggy 27,082`, `pygments 1,250,147`, `pytest 411,776`.

**Cross-check of the evidence's own file table** — `d008-closure-20261122T163504Z.txt` records
SHA-256 for seven files; all seven were recomputed against the files in this tree:

| File | Recorded = recomputed | Status |
|---|---|---|
| `requirements.lock` | `cce39a44…174471` | MATCH |
| `requirements-hashed.lock` | `5213c9e0…0a8284` | MATCH |
| `WHEELHOUSE.sha256` | `2ce366be…c935b0` | MATCH |
| `scripts/build_wheelhouse.py` | `44965ecf…215f07` | MATCH |
| `reports/D008-OFFLINE-CLOSURE.md` | `49a075b4…50d11f` | MATCH |
| `DECISIONS_LOG.md` | `813e569f…5863` | MATCH |
| `PROJECT_STATE.md` | `5dada0c2…eea6bb` | MATCH |

**Interpretation (important):** the wheelhouse is *deliberately* outside git — the evidence says so
(`"wheelhouse stays outside git (numpy wheel 12.6 MB > 5 MB rule); a fresh machine must rebuild or receive it"`).
So "no wheels in the repo" is **not** a defect; it is a documented, rule-driven limitation.
The residual risk is real but disclosed: verification depends on a machine-local directory that
git cannot carry.

**One genuine defect found on the remote side:** the `58878fd` version of the same evidence file
contains a corrupted `packaging` hash — `29572ef2b1f17581046b3a2224c8dfe87ccc2d5dee45947b78e68f499790d7a7`
(the tail of the `iniconfig` hash spliced on), plus a UTF-8 BOM. The local `a121855` version has the
correct `29572ef2b1f17581046b3a2227d5c611fb25ec70ca1ba8554b24b0e69331a484`. Each sidecar matches its own
branch's blob, so both are *internally* consistent but they are **two different artifacts with the
same filename**. `a121855` is the correct one.

---

## 4. Approvals — `ایجنت/xauusd-guardian/approvals/`

**Chain verification:** reimplemented from `scripts/record_approval.py:52`
(`sha256_text(json.dumps(body, sort_keys=True))` with `record_sha256` excluded) without importing
project code. Result: **6/6 `record_sha256` recompute exactly; 6/6 `prev_sha256` links intact,
`GENESIS → A-01 → A-02 → A-03 → A-06 → A-07 → A-08`.** VERIFIED.

| File | Bytes | Grants | Capability present in this tree? |
|---|---:|---|---|
| `A-01.json` | 480 | create project workspace `xauusd-guardian/**` | **Yes** — guardian tree exists |
| `A-02.json` | 607 | isolated venv + pinned deps, local only | **Yes** — `ایجنت/xauusd-guardian/.venv/pyvenv.cfg` exists |
| `A-03.json` | 510 | *"xauusd-guardian/\*\* local repo, no remotes"* | **No** — no `.git` inside guardian; it is a subdirectory of a repo **with** a remote. Scope not satisfiable as written. |
| `A-06.json` | 771 | D-003 exact-identity resolver + ranked-display fixes; live MT5 **read-only** | **Partly** — `src/guardian/` exists; the resolver itself not re-inspected here (out of scope) |
| `A-07.json` | 635 | Phase 2 market data layer | **Yes** — `adapters/mt5_market.py`, `storage/market_store.py`, `scripts/collect.py`, `data_health.py`, `quarantine.py`, `migrations/0001-0002` all present |
| `A-08.json` | 996 | Phase 2 confirmation; *supersedes A-07 as evidence* | **Yes** (same as A-07) |
| `README.md` | 1098 | index | **Stale** — see below |
| *( `A-04` )* | — | read balance/equity | file absent; table says `NOT REQUESTED` |
| *( `A-05` )* | — | DEMO order checks / execution | file absent; table says `NOT REQUESTED` |
| *( `A-09` )* | — | one-time autonomous Phase-12 DEMO execution | **absent from this tree**; present only on `58878fd` (deleted in `58878fd→a121855`) |

**A-09 cross-check (read from `58878fd`, never checked out):** its `record_sha256`
recomputes to `sha256:a9f8d36c…893919` (MATCH) and its `prev_sha256` equals A-08's
`record_sha256` (`d7126270…6acdf9`), so the chain remains well-formed across branches. VERIFIED.
Its guarded capability — any order/execution path — is **not present** in this tree:
no file under `src/` matches `order|execut|trade|firewall`.

**Approvals defects:**
1. `README.md` "Current records" table lists only A-01…A-05 and **omits A-06, A-07, A-08**
   although those three files exist and are in the chain. The index contradicts the directory. **FAILED (documentation).**
2. The table's A-05 wording differs between branches (`NOT REQUESTED` locally vs
   `NOT GRANTED (historical gate unchanged)` on `58878fd`) — a silent softening of status on the local side.
3. `A-03`'s stated scope (a standalone local repo with no remotes) is not what exists.
4. `README.md` itself is last touched at `78cd69d` (2026-11-08) — 3 weeks behind the records it indexes.

---

## 5. CI — `.github/workflows/`

Only one workflow directory exists (repo root); `ایجنت/xauusd-guardian/.github/` does not exist.

| Workflow | Triggers | What it actually runs | Working dir |
|---|---|---|---|
| `ci.yml` ("CI — Test & Evidence Gate") | `push` to **main only**, **all** `pull_request`, `workflow_dispatch` | `python -m pytest` (piped, `pipefail`) → `python scripts/quality.py` (coverage ≥ 80) → `python scripts/check_encoding.py` → emits `ci_evidence.json`; ubuntu-latest × Python {3.10, 3.12}; installs only `pytest==8.3.4` | repo root |
| `guardian-ci.yml` | `push`/`pull_request` **path-filtered** to `ایجنت/xauusd-guardian/**` | `pip install -r requirements.lock` → `python -m pytest -q` → `python -m compileall -q src scripts tests`; windows-latest × Python 3.11 | `ایجنت/xauusd-guardian` |
| `gov-drift.yml` | `push` to main on 5 doc paths; PR on 4 doc paths; **daily cron 06:00**; manual | inline Python: parses `docs/OPEN_ISSUES.md` statuses, compares doc-claimed test counts with `pytest --co` output, checks `vault/STATUS.md` pointer; then `check_encoding.py`; ubuntu | repo root |

### Green at `58878fd` — **VERIFIED**

`GET /repos/nafeZ1361/ketabkhane-ai-xauusd/commits/58878fd…/check-runs`:

| Check | Status | Conclusion | Completed |
|---|---|---|---|
| `test (3.10)` | completed | **success** | 2026-11-24T19:56:14Z |
| `test (3.12)` | completed | **success** | 2026-11-24T19:56:07Z |
| `test` (guardian-ci, PR) | completed | **success** | 2026-11-24T19:56:19Z |
| `test` (guardian-ci, push) | completed | **success** | 2026-11-24T19:56:25Z |

4/4 success. The F1 report's claim of 4/4 at `e48729c` was also independently re-queried and is
**correct** (4/4 success, 2026-11-24T17:49Z). That specific claim survives scrutiny.

### Green at `a121855` — **never ran, and would FAIL**

- `gh` is installed (v2.98.0) but **not authenticated** (`gh auth status` → *not logged into any GitHub hosts*),
  so check-runs were read from the public REST API instead.
- `GET …/commits/a121855…` → **HTTP 422 Unprocessable Entity**; `/check-runs` → 422. The commit is
  **not on the remote** (remote `fix/w1-timezone-validation` = `dfa5c96b`). **No CI has ever run on `a121855`. UNVERIFIED — and unverifiable without a push, which this audit may not perform.**
- **Static inspection shows it could not be green anyway.** At `a121855`, `tests/test_a4_pipeline.py:8`
  is `DATA = "data/sample_300k.tsv"` and both tests call `list(islice(iter_candles(DATA), 20000))`.
  `iter_candles` raises `SchemaError(f"input file not found: {path}")` when the path is not a file
  (`src/xauusd_research/schema.py`, `iter_candles`). `.gitignore:2` is `data/*`, only `data/.gitkeep`
  is tracked (verified: `git ls-tree -r a121855 -- data` → 1 entry), and `data/` on disk contains
  **only `.gitkeep`**. So those two tests error on any clean checkout *and in the current worktree*.
  `ci.yml` runs pytest **before** `quality.py`, so the job fails. → **FAILED by inspection** for `ci.yml`.
- `guardian-ci.yml` at `a121855` is structurally plausible (guardian suite = 361 per D-008 evidence,
  `requirements.lock` present) but **UNVERIFIED** — never executed.
- `gov-drift.yml` is not triggered by either commit's path set; its daily cron result for either
  commit is **UNVERIFIED**.

**Governance gap in `guardian-ci.yml`:** it installs from `requirements.lock` with no
`--require-hashes` and no `--no-index`, i.e. CI does **not** exercise the D-008 hash-pinned path.
The D-008 guarantee is therefore not continuously verified by CI.

---

## 6. Git reconciliation

Local HEAD `a121855`, merge base with `58878fd` = `8a33cdd867d4073a9ee1b280759fc1153abdaa0b`.

| Remote head (`git ls-remote --heads origin`) | Commit | Object present locally | Reachable from local HEAD |
|---|---|---|---|
| `refs/heads/main` | `c667cdb5` | no | no |
| `refs/heads/stage-0/legacy-import` | `11745bdc` | yes | **yes** |
| `refs/heads/export/xauusd-guardian-phase2` | `78cd69d8` | yes | **yes** |
| `refs/heads/feat/institutional-enhancements` | `8a9cdd8c` | yes | **yes** |
| `refs/heads/fix/w1-timezone-validation` | `dfa5c96b` | yes | **no** (local is ahead 3 / behind 21) |
| `refs/heads/fix/xauusd-guardian-w1-timezone` | `76d468ed` | no | no |
| `refs/heads/integration/d008-offline-closure-20261122` | `cc106b55` | yes | **no** |
| `refs/heads/work/guardian-phase5-entry-20261123` | `58878fd8` | yes | **no** |
| `refs/heads/work/guardian-risk-research-second-brain-audit` | `04e95c43` | no | no |
| `refs/heads/docs/ci-gate-state-sync` | `6b39011d` | no | no |
| `refs/heads/feat/a2.5-ledger-metrics` | `27e54d4a` | no | no |
| `refs/heads/feat/ml-v2-geometry-features-dnn` | `5bb82d7d` | no | no |
| `refs/heads/feat/stage8-validation-research` | `3176e4d7` | no | no |
| `refs/heads/stage-0/draft-audit-plan` | `f454b4e6` | no | no |

(Extra local remote-tracking refs found: `refs/remotes/pr/8` = `177cf62` — an *older* PR #8 head,
ancestor of `58878fd`; `refs/remotes/pr8/head` = `58878fd`.)

### What `a121855` lacks relative to `58878fd` — one line

`git diff --stat 58878fd a121855` → **45 files changed, 311 insertions(+), 2118 deletions(-)**:
a121855 lacks the entire F1 firewall (`src/guardian/contracts/firewall.py`, 310 lines;
`tests/unit/test_firewall_contracts.py`, 408 lines), the D-008 wheelhouse test (124 lines),
`approvals/A-09.json`, the external-inspector registration, the Phase 5–12 plan set, and the two
F1 remediation evidence pairs — while adding the D-008 closure commit and its logs.

### Commit accounting (both numbers matter and they are **not** the same)

| Comparison | Count |
|---|---|
| `a121855..58878fd` (commits `58878fd` has that local lacks) | **85** |
| `58878fd..a121855` (commits local has that `58878fd` lacks) | **3** |
| `a121855..dfa5c96` (vs local branch's own remote) | **21** — this is the "21" in the batch brief |
| `dfa5c96..a121855` | **3** |
| `8a33cdd..cc106b5` (integration branch) | 42 |
| `cc106b5..58878fd` | 43 |

> The batch brief's "21 commits" refers to `origin/fix/w1-timezone-validation`, **not** to
> `58878fd`. Relative to the PR #8 head the gap is **85**. Using 21 would understate the missing
> work by a factor of four.

### Is any local commit lost? — **No**

- `234e73e`, `0ff2abb`, `a121855` are reachable from local HEAD and from no `refs/remotes/*`
  (`git for-each-ref --contains` returned empty for each) → **unpublished, but not lost**.
- `8a33cdd` (merge base) *is* on the remote via three refs, so the local line is anchored.
- Local branch `integration/d008-offline-closure-20261122` = `8d7897a`, which is an **ancestor** of
  remote `cc106b5` (behind, not divergent). No force-push or rewrite is indicated anywhere.
- Working tree is **dirty**: 46 porcelain entries at audit time (11 modified, 35 untracked),
  vs 39 in the batch brief — the count grew during this session as parallel audit streams wrote
  `docs/audit/` (this directory is itself one of the untracked entries). No evidence file is modified.

---

## 7. F1 target discrepancy — what `e48729c` actually is

| Fact | Value | Status |
|---|---|---|
| `e48729c` full | `e48729cbd92df86b63d3941d67fdcb8635210bf9` | VERIFIED |
| Subject / date | `docs(guardian): record final F1 remediation and CI evidence` / 2026-11-24 21:18:30 +0330 | VERIFIED |
| `git merge-base --is-ancestor e48729c 58878fd` | exit 0 → **ancestor** | VERIFIED |
| `git merge-base --is-ancestor e48729c a121855` | exit **1** → **not in local history** | VERIFIED |
| `git merge-base e48729c 58878fd` | `e48729c` itself → it *is* the merge base (linear ancestry) | VERIFIED |
| `git rev-list --count e48729c..58878fd` | **4** | VERIFIED |
| `git diff --stat e48729c 58878fd` | 4 files, +66/−2 — `DECISIONS_LOG.md`, `PHASE5_PLAN.md`, `PROJECT_STATE.md`, `evidence/external-inspector/PHASE5-F1-INSPECTION-e48729c-REGISTRATION.md`; **no source, no test** | VERIFIED |
| PR #8 actual head (`GET /pulls/8`) | `58878fd…` (`head.ref = work/guardian-phase5-entry-20261123`) | VERIFIED |
| PR #8 base | `integration/d008-offline-closure-20261122` @ `cc106b5` — **not** `fix/w1-timezone-validation` | VERIFIED |

**The relationship, stated precisely:**

`e48729c` is a **docs-only commit that was PR #8's head at inspection time** (2026-11-24 ~17:49Z).
Four further docs/evidence commits were pushed afterwards; the PR head moved to `58878fd` at
19:55:32Z. So:

- The F1 report's line *"PR #8 ref `refs/pull/8/head` = target"* and the PR body's
  *"Final branch HEAD: `e48729c`"* are **both now stale** — not false when written, false as read today.
  This is a `CLAIMED`-vs-`VERIFIED` conflict resolved in favour of the API: **head = `58878fd`**.
- Faithfulness check that *passes*: the F1 source and tests are **byte-identical** between the
  inspected target and the current PR head. Recomputing the SHA-256 of the git blobs at `58878fd`:
  `firewall.py` = `0a3a8fb88b5c4ef6cdbd9849f792114540d71d30eb0aa2ed77f34e8180c505c8` (310 lines) and
  `test_firewall_contracts.py` = `9377100d74fe660ae38e5e5b86dae5f7c6b36cc5e3fb8a122a27681ea62ddc08`
  (408 lines) — **exactly the values the report records** for `e48729c`. So the PASS still transfers
  to `58878fd` *for the F1 code*, because the 4 intervening commits touch no code. VERIFIED.
- **But the PASS transfers to nothing in the audit target.** `a121855` contains neither file
  (`git cat-file -e 8a33cdd:…firewall.py` → exit 128; absent at the merge base too). The F1 work
  never entered the local line.

The PR body is also candid about the intake limit: *"original report bytes and detached sidecar were
not supplied, so the declared digest was not recomputed"*. This audit closes that specific gap —
the digest **does** recompute to `f8b8ae53…` — while leaving the identity/independence claims
(`DESKTOP-2NLF7CP\GuardianInspector`, SID, session 24) as `CLAIMED`: they rest on the report's own
attestation and on harness logs under `C:\GuardianVerify\…`, which are outside this repository and
were **not** re-verified here.

---

## 8. Unresolved / UNVERIFIED (explicit register)

| # | Item | Why unresolved | Suggested check |
|---|---|---|---|
| U1 | CI at `a121855` | commit not on any remote (HTTP 422); pushing is out of bounds | after publication, re-query `/commits/{sha}/check-runs` |
| U2 | `gov-drift.yml` daily outcome for either commit | cron runs against `main`, not these branches | query Actions runs filtered by workflow + `head_sha` |
| U3 | Inspector identity/independence (`GuardianInspector`, SID, session 24) | attested only by the report; harness lives in `C:\GuardianVerify\` | re-run `whoami /all`-style capture or verify harness logs' hashes |
| U4 | `C:\GuardianVerify\…` artefacts (GI report, pytest logs, manifest) — hashes recorded in the report | outside the repo; not hashed in this audit | hash those paths and compare to §7 table of the report |
| U5 | A-06 resolver correctness | capability presence only; behaviour not re-inspected (out of scope) | read `src/guardian/**` identity-resolver tests |
| U6 | Rule-9 dual agent-log entry for this audit | the task's write boundary forbids writing outside `docs/audit/2026-11-26T122358Z/evidence/` | the orchestrator should copy this report's log entry into `docs/agent-log/` **and** `ایجنت/agent-log/` |
| U7 | `docs/agent-log/README.md` template conformance of the new entry | same boundary | on copy, follow `docs/agent-log/README.md` |

---

## 9. What this audit did **not** do

- No `git checkout/switch/stash/reset/clean/restore`; no `add`, `commit`, `push`, no history rewrite.
- Remote content read only via `git show 58878fd:<path>` and the GitHub REST API.
- No package installed; no MCP enabled; no `legacy/source/` or `ایجنت/` code imported or executed.
- No project test suite run and no script that writes into the repository.
- `graphify-out/GRAPH_REPORT.md` and `graph.html` not read; no graph rebuild.
- Files written: **this file only**.

---

## 10. Evidence log for this audit (commands actually run)

| # | Command | Exit | Note |
|---|---|---:|---|
| 1 | `git rev-parse HEAD` | 0 | `a121855…` |
| 2 | `git status --porcelain=v1` | 0 | 46 entries |
| 3 | `git ls-remote --heads origin` | 0 | 14 heads |
| 4 | `git log --oneline -1 58878fd` / `a121855` | 0 | |
| 5 | `git merge-base a121855 58878fd` | 0 | `8a33cdd` |
| 6 | `git merge-base --is-ancestor a121855 58878fd` | 1 | divergent |
| 7 | `git diff --stat 58878fd a121855` | 0 | 45 files, +311/−2118 |
| 8 | `git rev-list --count a121855..58878fd` | 0 | 85 |
| 9 | `git log -1 e48729c` | 0 | docs commit, 2026-11-24 |
| 10 | `git merge-base --is-ancestor e48729c 58878fd` | 0 | ancestor |
| 11 | `git merge-base --is-ancestor e48729c a121855` | 1 | absent locally |
| 12 | `Get-FileHash -Algorithm SHA256` ×98 + ×22 sidecars | 0 | all recorded above |
| 13 | `hashlib.sha256` over `C:\GuardianD008\wheelhouse\*` ×8 | 0 | 8/8 match |
| 14 | reimplemented `record_sha256` over 6 + 1 approval bodies | 0 | 7/7 match, chain intact |
| 15 | `GET api.github.com/.../commits/58878fd/check-runs` | 200 | 4/4 success |
| 16 | `GET api.github.com/.../commits/e48729c/check-runs` | 200 | 4/4 success |
| 17 | `GET api.github.com/.../commits/a121855` | **422** | commit unknown to GitHub |
| 18 | `GET api.github.com/.../pulls/8` | 200 | head `58878fd`, base `cc106b5` |
| 19 | `gh auth status` | 1 | not logged in → REST API used instead |
| 20 | `git cat-file -e 82ab8b56…` | **128** | object absent from repo |

**Overall audit verdict:** `BLOCK — evidence layer is internally consistent but does not cover the
audited HEAD`. Integrity checks pass; provenance and CI coverage of `a121855` do not exist.
