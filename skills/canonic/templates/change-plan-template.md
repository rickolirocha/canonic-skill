# ICM Change Plan

## Mode
IMPLEMENT

## Objective
[What will be changed.]

## Current state snapshot
The structure snapshot records paths and hashes, not file contents. Record a separate recovery method under Backup strategy.

- Snapshot path: `[path]`
- Git status checked: [yes/no/not available]

## Observed facts
- [Directly verified fact.]

## Proposed changes
| Type | Path | Change | Reversible | Approval needed |
| --- | --- | --- | --- | --- |
| create | `[path]` | [description] | yes | no |

## Impact (when relevant)
- Owning source and revision: [path / evidence]
- Affected / unaffected consumers: [internal, external, unknown]
- State: [live / legacy / planned / unknown]
- Migration mapping: [old path -> new path, referrers, case/Unicode collisions, symlinks]

## Destructive or risky changes
- [None, or list exact paths and risk.]

## Backup strategy
[Git checkpoint, copied backup, or explanation.]

## Validation plan
- [Content parity, resolved references, cold route, affected behavior; record evidence and revision.]

## Rollback plan
[How to undo, if needed.]

## Human approval needed
[Questions or approval request.]
