"""Compute status changes per card from the Shiptivity dump (plain text parsing).

Rules (same as the Task 3 Part 2 SQL):
- A row is a status change only if oldStatus is not NULL (NULL = card creation)
  and oldStatus != newStatus (priority-only moves do not count).
Reads only the .dump text file; never loads or runs the database.
"""
import json
import re
import sys

DUMP = "/home/hatch/workspace/forage-yc/analytics-starter/shiptivity.dump"
OUT = "/home/hatch/workspace/forage-yc/status_changes.json"

card_re = re.compile(r"INSERT INTO card VALUES\((\d+),'((?:[^']|'')*)','([^']*)',(\d+)\);")
change_re = re.compile(
    r"INSERT INTO card_change_history VALUES\(\d+,(\d+),(NULL|'[^']*'),('[^']*'),\d+,\d+,\d+\);"
)

cards = {}
changes = {}
total_rows = 0
status_change_rows = 0

with open(DUMP, "r", encoding="utf-8") as f:
    for line in f:
        m = card_re.match(line)
        if m:
            cards[int(m.group(1))] = m.group(2).replace("''", "'")
            continue
        m = change_re.match(line)
        if m:
            total_rows += 1
            card_id = int(m.group(1))
            old = m.group(2)
            new = m.group(3)
            if old != "NULL" and old != new:
                status_change_rows += 1
                changes[card_id] = changes.get(card_id, 0) + 1

ranked = sorted(changes.items(), key=lambda kv: (-kv[1], kv[0]))
print(f"cards in table: {len(cards)}")
print(f"change-history rows: {total_rows}")
print(f"status-change rows (oldStatus not NULL, status actually changed): {status_change_rows}")
print(f"cards with at least one status change: {len(changes)}")
print("top 20:")
for card_id, n in ranked[:20]:
    print(f"  {card_id:>3}  {n:>2}  {cards.get(card_id, '?')}")
print(f"all-time max changes for one card: {ranked[0][1] if ranked else 0}")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(
        {
            "total_change_rows": total_rows,
            "status_change_rows": status_change_rows,
            "cards_with_changes": len(changes),
            "top20": [
                {"card_id": cid, "name": cards.get(cid, "?"), "changes": n}
                for cid, n in ranked[:20]
            ],
        },
        f,
        indent=2,
    )
print(f"wrote {OUT}")
