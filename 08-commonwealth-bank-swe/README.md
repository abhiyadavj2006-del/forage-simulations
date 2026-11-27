# Commonwealth Bank — Software Engineering

**Completed:** 19 Nov 2026
**Certificate:** [cba-certificate.pdf](../certificates/cba-certificate.pdf)

## What the simulation covered

All 5 tasks of the CommBank software engineering simulation, in .NET (server) and React/TypeScript (web): adding an icon to goals, wiring an emoji picker, and testing it.

- **Task 1** — `Goal.Icon` field on the server.
- **Task 2** — goal `icon` in the web types, icon on the goal card, emoji picker in GoalManager.
- **Task 3** — `updateGoal` PUT request wired into the emoji picker.
- **Task 4** — `GetForUser` xUnit test.
- **Task 5** — pull requests to the upstream repos.

## Pull requests (open)

- Server: https://github.com/fencer-so/CommBank-Server/pull/428 (fork `abhiyadavj2006-del/CommBank-Server`, branch `icons`, commit `cff1a8b`)
- Web: https://github.com/fencer-so/CommBank-Web/pull/302 (fork `abhiyadavj2006-del/CommBank-Web`, branch `icons`, commit `d6da157`)

## Files

- `task1-server-response.json` — Task 1 server response.
- `task2-GoalManager.tsx` — the GoalManager with the emoji picker (Task 2).
- `task3-lib.ts` — the `updateGoal` wiring (Task 3).
- `task4-GoalControllerTests.cs` — the xUnit test (Task 4).
- `task5-pr-links.md` — the PR links (Task 5).
- `build-notes.md` — build notes for the whole simulation.

Only the files I changed are included here. The starter repositories are Forage-provided; the full `program/`, `server/`, and `web/` trees are not reproduced, and the dependency caches (`mongo-data/`, `nuget-feed/`, `node_modules/`) and build logs are excluded.

## Honest note

The completion quiz for this simulation was not taken (it is mine to take; Forage prohibits AI tools on it).
