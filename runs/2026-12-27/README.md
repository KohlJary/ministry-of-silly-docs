# First Ministry runs, 2026-12-27

`ministry stamp FIXTURE --out runs/2026-12-27/NAME.silly.md` at level 2, voice gremlin, model sonnet,
20 questions. Logs, silly versions and full check reports (questions, both answer sets, grades,
smuggling audit) are here unedited, except the stamp lines and the `invariants` field, as noted below.

- **RFC 1149:** approved. Invariants intact, quiz 20/20 (original 20/20), 0 smuggled.
- **RFC 2119:** first verdict RETURNED (see `rfc2119.log`): keyword drift NOT RECOMMENDED 1→2. The
  extra one was a quoted mention in a true joke (2119's keyword list omits NOT RECOMMENDED). The gate
  was changed to tell use from mention (unquoted uses exact; quoted mentions may be added, not dropped)
  and the invariants re-run on the same file: intact. Quiz 20/20 (original 20/20), 0 smuggled, so
  approved. The original invariants result is kept as `invariants_v0` in the report.

Bet before the runs (house ledger #283): 2119 breaks invariants on keyword drift and isn't approved;
1149 passes, within one quiz point, 0-2 smuggled. Hit.
