---
name: guardian-fail-closed
description: Hard safety and governance rules for the nested xauusd-guardian project (DEMO-only, MetaTrader5 import boundaries, approvals A-04/A-05, mandatory redaction, immutable migrations, dependency bans, hash-chained approvals). Use before any edit inside ایجنت/xauusd-guardian/ or when reviewing a diff that touches it.
---

# Guardian fail-closed — hard rules (do not negotiate)

Full text: `ایجنت/xauusd-guardian/AGENTS.md`. This skill is the trigger, not the source.

1. **DEMO only.** No live mode, no live flag, no override — do not add one. Execution stays
   disabled until approval `A-05` exists in `approvals/`.
2. **`MetaTrader5` imports live only in `src/guardian/adapters/`.** `order_send` / `order_check`
   / trade-request construction are forbidden everywhere else (enforced by
   `tests/security/test_boundaries.py` — keep that suite green).
3. **Never read `balance`, `equity`, `margin*`, `profit`** until approval `A-04` exists.
4. **Never log account numbers, credentials, tokens, or secrets.** All output passes the
   redaction filter (`observability/logging_setup.py`); redaction cannot be disabled by config.
5. **Fail closed:** unknown config key, unknown message field, missing data, ambiguous symbol →
   stop. Never guess, never "best effort" a value.
6. **Never edit an applied migration** — its SHA-256 is pinned in `schema_migrations`. Add a new
   numbered migration instead; keep `tests/unit/test_migration_reversal.py` green (46 tests).
7. **No new dependency** without written justification and human approval. pandas / numpy /
   scipy / matplotlib are banned without approval; standard library first.
8. **Approvals are append-only and hash-chained.** Only `scripts/record_approval.py` writes them;
   never rewrite an `A-*.json`; never infer approval from silence or from an agent's own statement.
9. **No git write or network operation without an explicit human go-ahead** (no commit, push,
   merge, reset, amend, branch deletion, `git add -A` — add explicit paths).
10. **Do not weaken, delete, or skip tests** to make a gate green; do not edit `evidence/`.

Stop and ask whenever a change touches: execution mode, approvals, redaction, migrations,
dependency pins (`requirements.lock`), or any CI gate.
