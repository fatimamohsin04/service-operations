import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


def generate(path):
    rng = random.Random(46)
    start = datetime(2026, 1, 1)
    rows = []
    for number in range(1, 1501):
        opened = start + timedelta(hours=rng.randrange(90 * 24))
        priority = rng.choice(["standard", "standard", "urgent"])
        hours = rng.randint(2, 90) if priority == "standard" else rng.randint(1, 40)
        resolved = opened + timedelta(hours=hours) if rng.random() > 0.14 else None
        rows.append(
            [
                f"T{number:04}",
                opened.isoformat(),
                resolved.isoformat() if resolved else "",
                priority,
                rng.choice(["web", "phone", "email"]),
            ]
        )
    rows.append(rows[0].copy())
    rows.append(["BAD1", "2026-03-03T10:00:00", "2026-03-02T10:00:00", "urgent", "web"])
    rows.append(["BAD2", "2026-02-30T10:00:00", "", "standard", "phone"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            ["ticket_id", "opened_at", "resolved_at", "priority", "channel"]
        )
        writer.writerows(rows)


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent / "data/tickets.csv")
