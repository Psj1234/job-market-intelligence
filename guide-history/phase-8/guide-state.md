# G.U.I.D.E. State — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

- **Current phase:** v2, Phase 2 of 7 (project phase 8) — User accounts (`users` table), bcrypt password hashing, JWT auth, and `get_current_user`
- **Current stage:** 7. Finish (Deploy) — complete, committed with `phase 8: user accounts and JWT auth`
- **Next stage:** Phase 9 (v2, Phase 3) when started by the student

## Stages completed
- [x] 1. Start (2026-12-29T12:33:02Z) — repo checked at `5d1a98f`, Phase 7 archived to `guide-history/phase-7/`
- [x] 2. Requirements (Discover) — approved (2026-12-29T12:51:33Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-29T12:52:38Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-29T12:54:07Z)
- [x] 6. Code and test run (Build) — all 10 steps done, `50` tests passing, live migration & `curl` auth flow verified
- [x] 7. Finish (Deploy) — audit entry with two-line retrospective written (2026-12-29T16:12:12Z)

## Decisions recorded
- Q1: A (`bcrypt` directly)
- Q2: A (`PyJWT` with `HS256`)
- Q3: A (trim + lowercase email + simple regex validation)
- Q4: A (raise `RuntimeError("JWT_SECRET must be set in .env")` at token create/verify time)
- Q5: A (`201 Created` `{id, email, created_at}`, `409 Conflict` for duplicate emails)
- Q6: A (add `users` to `sql/001_schema.sql` + `sql/004_users.sql` + `scripts/migrate_users.py`)
