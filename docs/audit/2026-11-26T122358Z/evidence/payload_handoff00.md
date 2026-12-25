> **SUPERSEDED — READ THIS BEFORE THE REST OF THE FILE (banner added 2026-11-26).**
>
> This file is **historical**. Everything below was true when written and is kept unedited as
> evidence; it is **not** current operational guidance. Do not act on it.
>
> Current authority for state: `PROJECT_STATE.md` (phase table) + `DECISIONS_LOG.md` +
> `evidence/`. Verified state on 2026-11-26: `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`.
>
> Corrections to the text below:
> - "Phase 3 is **in progress** … Phase 4 and everything after it is **NOT AUTHORIZED**" is
>   obsolete. Phase 3 was accepted under **D-022** (2026-11-20) and Phase 4 under **D-024**
>   (2026-11-21), per `PROJECT_STATE.md`. Phase 4b (Monte Carlo, D-026) is implemented with
>   acceptance still pending; D-008 is a closed candidate awaiting independent review.
> - "The next authorized gate is **S7**" is obsolete: S7 closed inside D-022, and the S7
>   re-review is no longer the next gate.
> - The expected test count "279 passed" and the interpreter `C:\Python311\python.exe` are both
>   stale. Count the tests in the tree you actually have; record the interpreter you actually
>   used. Never reconcile a count by assumption.
> - "`origin/fix/w1-timezone-validation` is in sync as of `f3f6644`" is stale. At the
>   2026-11-26 audit the local checkout was `fix/w1-timezone-validation` @ `a121855` (dirty,
>   21 commits behind origin) and the Phase-5 entry branch
>   `work/guardian-phase5-entry-20261123` @ `58878fd` existed **only on the remote**. Always
>   re-run `git rev-parse --abbrev-ref HEAD` and `git rev-parse HEAD` before trusting any
>   branch statement in this pack.
>
> No historical content was deleted; this banner is the only addition.

