# Y Combinator — Working as a Software Engineer at a Start Up

**Completed:** 27 Nov 2026
**Certificate:** [yc-certificate.pdf](../certificates/yc-certificate.pdf)

## What the simulation covered

Four tasks on a Kanban-style startup app ("Shiptivity"):

- **Task 1 — Frontend:** drag-and-drop swimlanes with Dragula (`Board.js`).
- **Task 2 — Backend:** a PUT endpoint that persists a card's new position (`server.js`).
- **Task 3 — Analytics:** SQL queries over the card-change history, plus a chart of status changes.
- **Task 4 — Startup notes:** personalised notes to three real YC startups (Crustdata, Contrario, Browser Use).

## Files

- `starter/src/Board.js` — Task 1: `componentDidMount` initialises Dragula over the three swimlane containers; the drop handler maps the target container to a status and moves the card; `componentWillUnmount` destroys the Dragula instance.
- `backend-starter/server.js` — Task 2: the implemented PUT `/api/v1/clients/:id` endpoint (validates status/priority, keeps priorities unique and gapless per status, 1 = top, all in a transaction, returns the full client list).
- `analytics-starter/answer.md` — Task 3: the SQL queries (Forage rejected the `.sql` file, so the same content was re-supplied as `.md`).
- `status-changes-by-card.png`, `status_changes.json` — Task 3: chart and data from the real `card_change_history` (286 status changes across 162 cards; top card Kutch-Mueller with 5).
- `yc-startup-notes.docx` — Task 4: the three startup notes. No YC account was created and no real applications were sent; two of the roles listed are US-only for visas.

## Honest note — code written, NOT run or tested

The Task 1 and Task 2 code in this folder was written by hand and reviewed by reading only. It was **never executed**: no `npm start`, no server run, no test run. The Task 3 SQL was likewise written but not run against a database (the chart data was computed from the dump file as text with Python). Treat this code as written-but-unverified.

The completion quiz for this simulation was not taken (it is mine to take; Forage prohibits AI tools on it).
