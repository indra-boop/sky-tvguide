# Agent instructions

## Solo Owner Governance v1

Scope: indra-boop/sky-tvguide (repository ID 1317729799), main. Stop on an identity mismatch.

- Use a branch and PR. Record the reviewed commit, AI findings, test and security results and rollback steps. Recheck after changes. AI cannot approve.
- Zero additional reviews applies only to ordinary owner work where configured. Preserve stricter local rules, independent reviews, required checks and branch protections. Never bypass a gate.
- Merge grants no production permission. The owner must personally authorize each release, rollback or maintenance action on protected current main, bound to the full SHA, target, operation and resource. Never dispatch on behalf of the owner or rerun an approval.
- Require isolated production execution, successful CI for that SHA and verification after release. Keep secrets out of PRs and logs. Stop if safeguards are missing.
- Keep approved recurring data jobs within scope. Before changing protection, verify existing writers and test a PR or dedicated data branch path.
