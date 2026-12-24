> **PARTIALLY SUPERSEDED — read the marked items before following this protocol
> (banner added 2026-11-26).**
>
> The working discipline below (smallest change, evidence format, stop conditions, mutation
> probes) is still sound and is reinforced by the root `AI_WORK_PROTOCOL.md`. The following
> operational statements are **obsolete** and must not be followed blindly:
> - **§2 Git discipline — "Work on `fix/w1-timezone-validation` unless a human names another
>   branch":** obsolete as a default. At the 2026-11-26 audit the local checkout was that branch
>   @ `a121855` (dirty, 21 commits behind origin) while the Phase-5 entry branch
>   `work/guardian-phase5-entry-20261123` @ `58878fd` existed only on the remote. A human names
>   the branch; you verify it with `git rev-parse` and never switch it yourself.
> - **§2 "in sync with `origin` as of `f3f6644`"** and **"the S5 commit `9a3b53a` … accepted
>   baseline":** historical anchors. Recompute the real upstream relation with
>   `git rev-list --left-right --count @{u}...HEAD`.
> - **§4 "Full suite is ~45 s and 267 tests":** stale count. `PROJECT_STATE.md` records 302
>   (Phase 3) and 331 (Phase 4) and 361 after Monte Carlo. Count the tree you have.
> - **§2's blanket ban on `fetch`:** a read-only `git ls-remote` is permitted for audit purposes;
>   no fetching, merging or pushing without an explicit human request for that exact action.
>
> No historical content was deleted; this banner is the only addition.

