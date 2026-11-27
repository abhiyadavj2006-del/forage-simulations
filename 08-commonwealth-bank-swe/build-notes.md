# Forage — Commonwealth Bank Software Engineering: Build Notes

**Student:** Abhi Yadav (abhiyadavj2006-del) · **Enrolled:** 18 Nov 2026 · **Simulation:** Advanced, 5–6 hrs, 5 tasks (sequential unlock on Forage)
**Working folder:** `~/workspace/forage-cba/` — `server/` (rSERVER), `web/` (rWEB), `program/` (guides/seed data/diagrams)

## Environment (all local, no paid services, no Atlas account)

- .NET SDK 8.0.428 at `~/tools/dotnet` (installed via dotnet-install script; the first extraction failed because /tmp is a 512 MB tmpfs — re-downloaded the tarball to `~/tmp` and extracted with `tar --no-same-owner`). .NET 6.0.36 runtimes (Microsoft.NETCore.App + Microsoft.AspNetCore.App) installed from Microsoft tarballs because the projects target net6.0.
- Node v24.22.1 / npm 10.9.4 (pre-installed). MongoDB 8.0.14 at `~/tools/mongodb` (community tarball) + mongosh 2.5.6 + database-tools 100.10.0 (mongoimport). No Docker on this VM.
- GitHub CLI authenticated as abhiyadavj2006-del (verified with `gh auth status`; no re-auth).

## Big environment workarounds (worth knowing)

1. **NuGet is unreachable from .NET directly** — `dotnet restore` fails with NU1301 (api.nuget.org unreachable through the egress proxy; same ALPN/TLS-intercept root cause as the earlier Java/Maven issue — curl works, .NET/Java do not). Fix: `fetch_nuget.py` resolves the dependency closure from nuspec files and downloads all .nupkg files with curl into `~/workspace/forage-cba/nuget-feed/` (171 packages), then `dotnet restore --source ~/workspace/forage-cba/nuget-feed`. Two bugs fixed along the way: TFM names in nuspecs carry a leading dot (`.NETStandard2.0`), and ungrouped `<dependency>` elements each became their own group so only the first was kept.
2. **`dotnet test` (vstest) cannot run in this sandbox** — the testhost's TCP connection to vstest.console on 127.0.0.1 is intercepted and routed to the egress proxy (`[fd8b:4f84:7d32:99::1]:3128`), proven by vstest `--diag` logs and a manual listener test (a testhost launched by hand never connects to a listener on 127.0.0.1:46867). Unsetting proxy env vars does not help. Fix: run the same xUnit tests with the xUnit console runner 2.4.1 (`xunit-console/runner6/xunit.console.dll`, custom runtimeconfig referencing both net6.0 frameworks so `Microsoft.AspNetCore.Mvc.Core` resolves). Result: **11/11 pass** (see Task 4).
3. **MongoDB died once mid-session** when the runtime service restarted; data is on disk (`mongo-data/`), so a re-fork restored everything. The icon survived a full server restart (proven below).

## Task 1 — Backend: add `Icon` to the Goal model

- Local mongod on 127.0.0.1:27017, dbpath `mongo-data/`. Seeded from `program/data`: Users 1, Accounts 1, Goals 4, Transactions 14, Tags 5. `Secrets.json` points at `mongodb://localhost:27017` (reverted before committing — local-only).
- BEFORE: `GET http://localhost:5203/api/Goal/62a3f587102e921da1253d32` → HTTP 200, `{"id":"62a3f587102e921da1253d32","name":"House Down Payment","targetAmount":100000,"targetDate":"2025-01-08T05:00:00Z","balance":73501.82,"created":"2022-06-11T01:53:10.857Z","transactionIds":null,"tagIds":null,"userId":"62a29c15f4605c4c9fa7f306"}` — no icon field.
- Change: `public string? Icon { get; set; }` in `CommBank-Server/Models/Goal.cs` (only model change).
- AFTER: GET → HTTP 200 with `"icon":null`; `PUT` full goal with `"icon":"🤺"` → HTTP 204; follow-up GET → HTTP 200 with `"icon":"🤺"`, all other fields intact. Saved as `task1-server-response.json`.
- Note: the guide's PUT body is just `{"icon":"🤺"}`, but `GoalService.UpdateAsync` uses `ReplaceOneAsync`, so a partial body would wipe the other fields. The PUT used the full goal object with the icon added (exactly what Task 3's `updateGoal` sends), which is why the expected response matches.

## Task 2 — Frontend: icon on the card + emoji picker

- `src/api/types.ts`: added `icon: string | null` to `Goal`.
- `src/ui/pages/Main/goals/GoalCard.tsx`: added 5.5rem `Icon` styled heading rendering `{goal.icon}`.
- `src/ui/features/goalmanager/GoalManager.tsx`: icon state (`useState<string | null>` + `useEffect` sync from `props.goal.icon`), `hasIcon()`, `addIconOnClick` (opens picker), `pickEmojiOnClick` (stop propagation, set icon, close picker, build updated goal, dispatch Redux `updateGoal`, call API), plus `AddIconButtonContainer` / `GoalIconContainer` / `EmojiPickerContainer` (absolute, top 10rem with icon / 2rem without). Reuses the repo's existing `EmojiPicker.tsx` (emoji-mart v3.0.1, Redux theme), `GoalIcon.tsx`, `AddIconButton.tsx` — those files were already complete in the repo; only the wiring in GoalManager was missing.
- Verification: `npx tsc --noEmit` clean (exit 0); `npm run build` succeeds ("The build folder is ready to be deployed"); production build served over HTTP returns 200, title "CommBank • Goal Tracker".

## Task 3 — Client requests: PUT + persistence

- `src/api/lib.ts` already contained the guide's `updateGoal` (`axios.put(\`${API_ROOT}/api/Goal/${goalId}\`, updatedGoal)`, true/false) — verified present and kept as-is. `GoalManager.tsx` imports it as `updateGoalApi` and calls it from `pickEmojiOnClick` with `updatedGoal = {...props.goal, icon: emoji.native ?? props.goal.icon}`.
- Persistence verified against the running local backend: PUT icon 🤺 → 204; GET → icon 🤺; after a full server restart GET → HTTP 200 with icon 🤺; direct MongoDB check shows the stored document has `Icon: '🤺'`. (The web app's `API_ROOT` still points at the deployed Azure URL, as in the original repo — not changed.)
- Deliverable: `task3-lib.ts` (copy of final `lib.ts`).

## Task 4 — Tests: cover `GetGoalsForUser`

- Filled the empty `GetForUser` stub in `CommBank.Tests/GoalControllerTests.cs` exactly per `program/tasks/4_tests/cover_get_for_user.md` (Arrange with `FakeGoalsService`/`FakeUsersService`, Act via `controller.GetForUser(goals[0].UserId!)`, Assert non-null + `IsAssignableFrom<Goal>` + matching `UserId` per goal).
- `dotnet test` cannot run here (see workaround 2). Ran the identical test assembly with the xUnit console runner: **11/11 Pass, 0 Failed, 0 Errors** — `GoalControllerTests.GetForUser -> Pass`, plus `GetAll`/`Get` for Goal, Account, Tag, Transaction, User controllers. Full per-test list in `logs/xunit-results.xml`.
- Deliverable: `task4-GoalControllerTests.cs`.

## Task 5 — Pull requests

- Forks: https://github.com/abhiyadavj2006-del/CommBank-Server and https://github.com/abhiyadavj2006-del/CommBank-Web
- Branch `icons` on each fork, single commit "Support icons" each, no force-push.
- **Server PR: https://github.com/fencer-so/CommBank-Server/pull/428** (commit `cff1a8b`; 2 files: Goal.cs, GoalControllerTests.cs)
- **Web PR: https://github.com/fencer-so/CommBank-Web/pull/302** (commit `d6da157`; 3 files: types.ts, GoalManager.tsx, GoalCard.tsx)
- Links also in `task5-pr-links.md`. Nothing uploaded to Forage — uploads are a separate browser step.

## Deliverables in `~/workspace/forage-cba/`

| File | What |
|---|---|
| `task1-server-response.json` | GET response after the change (goal with `"icon":"🤺"`) |
| `task2-GoalManager.tsx` | Finished GoalManager.tsx |
| `task3-lib.ts` | api/lib.ts with `updateGoal` |
| `task4-GoalControllerTests.cs` | GoalControllerTests.cs with GetForUser |
| `task5-pr-links.md` | Both PR URLs |
| `build-notes.md` | This file |
| `fetch_nuget.py`, `nuget-feed/` (171 pkgs) | Offline NuGet restore setup |
| `logs/` | server/mongod/vstest/xunit logs |

## Restart cheat-sheet

```bash
~/tools/mongodb/bin/mongod --dbpath ~/workspace/forage-cba/mongo-data --bind_ip 127.0.0.1 --port 27017 --fork --logpath ~/workspace/forage-cba/logs/mongod.log
cd ~/workspace/forage-cba/server/CommBank-Server
PATH=$HOME/tools/dotnet:$PATH dotnet bin/Debug/net6.0/CommBank-Server.dll --urls http://localhost:5203
# frontend dev server:
cd ~/workspace/forage-cba/web && NODE_OPTIONS=--openssl-legacy-provider npm start
```
