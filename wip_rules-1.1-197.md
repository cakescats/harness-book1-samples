## Work In Progress

This project enforces WIP=1.

### Before starting work
1. Read `feature-list.json`.
2. Run `./check-wip.sh`.
3. If a feature has `"state": "active"`, continue working only on that feature.
4. If no feature is active, select exactly one feature with `"state": "not_started"` and change it to `"active"`.
5. Run `./check-wip.sh` again.

### During work
- Work only on the active feature.
- Do not change another feature to `"active"`.
- Do not start implementation of another feature while the current feature is incomplete.
- Run the feature's `verification` command after implementation.

### When verification succeeds
1. Set the feature state to `"passing"`.
2. Record the verification result in `evidence`.
3. Run `./check-wip.sh`.
4. Only then select the next feature.

### When verification fails
- Keep the feature `"active"` or mark it `"failed"`.
- Fix the current feature.
- Run its verification again.
- Do not switch to another feature.
