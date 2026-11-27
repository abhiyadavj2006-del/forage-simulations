# Y Combinator — Task 3: Analytics, Analyse the Latest Feature Releases

On 2018-06-02, the Kanban Board was released on the Shiptivity app. The queries below use the
`shiptivity.db` SQLite database (`user`, `login_history`, `card`, `card_change_history`).
`login_timestamp` and the `card_change_history.timestamp` are Unix epochs (seconds).

## Part 1 — Daily average users before and after the feature change

Daily active users = distinct users who logged in on that day.

### 1a. Daily active users per day, labelled before/after the release (use this to plot the graph)

```sql
SELECT
    date(login_timestamp, 'unixepoch') AS login_date,
    COUNT(DISTINCT user_id) AS daily_active_users,
    CASE
        WHEN date(login_timestamp, 'unixepoch') < '2018-06-02' THEN 'before'
        ELSE 'after'
    END AS period
FROM login_history
GROUP BY login_date
ORDER BY login_date;
```

### 1b. Average daily active users before vs after the release (one number per period)

```sql
SELECT
    period,
    ROUND(AVG(daily_active_users), 2) AS avg_daily_active_users
FROM (
    SELECT
        date(login_timestamp, 'unixepoch') AS login_date,
        COUNT(DISTINCT user_id) AS daily_active_users,
        CASE
            WHEN date(login_timestamp, 'unixepoch') < '2018-06-02' THEN 'before'
            ELSE 'after'
        END AS period
    FROM login_history
    GROUP BY login_date
)
GROUP BY period;
```

## Part 2 — Number of status changes by card

The first row for each card has `oldStatus` NULL (the card being created), so it is not a status
change. Rows where the status did not actually change (priority-only moves) are excluded as well,
so only real backlog → in-progress → complete moves are counted.

```sql
SELECT
    c.id AS card_id,
    c.name AS card_name,
    COUNT(*) AS status_changes
FROM card_change_history AS h
JOIN card AS c ON c.id = h.cardID
WHERE h.oldStatus IS NOT NULL
  AND h.oldStatus <> h.newStatus
GROUP BY c.id, c.name
ORDER BY status_changes DESC, c.id;
```

## Part 3 — Three actionable ideas to move daily active users

### Idea 1: Daily streak + idle-board nudge

- **Hypothesis:** users who move at least one card a day come back more often, and a visible streak
  makes them not want to break it; users whose board has not moved in 2 days are the ones most
  likely to stop opening the app at all.
- **Expected Impact:** more users return every day, and fewer idle boards go cold, so the daily
  average rises instead of leaking users week by week.
- **What the feature is:** a small streak counter on top of the board ("3-day streak") plus a gentle
  in-app and email nudge when a board has been idle for 2 days ("Your board hasn't moved in 2 days —
  move one card to keep your streak").

### Idea 2: "What changed since you were away" digest

- **Hypothesis:** users return when they can see teammates' progress without opening the app; right
  now there is no reason to check the board unless you already remember it exists.
- **Expected Impact:** daily opens from users who would otherwise forget the board, especially on
  days they have no card of their own to move.
- **What the feature is:** a short morning summary shown on login (cards moved, new cards, cards
  completed since your last visit), optionally sent by email, with one click to jump straight to the
  changed card.

### Idea 3: One-tap quick-add and swipe-to-move on mobile

- **Hypothesis:** adding or moving a card takes too many steps on a phone, so people only use the
  app at their desk on workdays; the daily average is dragged down by weekends and on-the-go days.
- **Expected Impact:** usage on weekends and outside work hours rises, lifting the daily average and
  smoothing the weekly dip.
- **What the feature is:** a big "+ Add card" button and swipe-to-move between swimlanes on mobile,
  plus a daily "What are you working on today?" prompt that creates a card in one tap.
