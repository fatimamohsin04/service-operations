import csv
import html
import json
import sqlite3
from datetime import datetime
from pathlib import Path

from generate_data import generate

ROOT = Path(__file__).resolve().parent
CUTOFF = "2026-03-31 23:59:59"
TARGETS = {"urgent": 24, "standard": 48}


def clean(rows):
    kept, rejected, seen = [], [], set()
    for row in rows:
        try:
            identity = row["ticket_id"]
            if identity in seen:
                raise ValueError("duplicate ticket ID")
            opened = datetime.fromisoformat(row["opened_at"])
            resolved = (
                datetime.fromisoformat(row["resolved_at"])
                if row["resolved_at"]
                else None
            )
            if resolved and resolved < opened:
                raise ValueError("resolution before opening")
            if row["channel"] not in {"web", "phone", "email"}:
                raise ValueError("unknown channel")
            target = TARGETS[row["priority"]]
            kept.append(
                (
                    identity,
                    opened.isoformat(" "),
                    resolved.isoformat(" ") if resolved else None,
                    row["priority"],
                    row["channel"],
                    target,
                )
            )
            seen.add(identity)
        except (ValueError, KeyError) as error:
            rejected.append({"row": row, "reason": str(error)})
    return kept, rejected


def database(rows, path=":memory:"):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("DROP TABLE IF EXISTS tickets")
    connection.execute(
        "CREATE TABLE tickets(ticket_id TEXT PRIMARY KEY, opened_at TEXT, resolved_at TEXT, priority TEXT, channel TEXT, target_hours INTEGER)"
    )
    connection.executemany("INSERT INTO tickets VALUES(?,?,?,?,?,?)", rows)
    connection.commit()
    return connection


def metrics(connection, cutoff=CUTOFF):
    return [
        dict(row)
        for row in connection.execute(
            (ROOT / "metrics.sql").read_text(), {"cutoff": cutoff}
        )
    ]


def write_dashboard(rows, path):
    columns = [
        "channel",
        "opened",
        "closed",
        "backlog",
        "eligible",
        "breaches",
        "eligible_breach_pct",
        "resolved_only_breach_pct",
    ]
    heads = "".join(f"<th>{html.escape(c.replace('_', ' '))}</th>" for c in columns)
    body = "".join(
        '<tr data-channel="'
        + row["channel"]
        + '">'
        + "".join(f"<td>{html.escape(str(row[c]))}</td>" for c in columns)
        + "</tr>"
        for row in rows
    )
    path.write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Service operations</title><style>body{font:16px system-ui;color:#173b36;background:#f5f4ed;margin:0;padding:5vw}main{max-width:1100px;margin:auto}h1{font-size:2.4rem}table{border-collapse:collapse;min-width:850px;width:100%;background:white}th,td{text-align:left;padding:14px;border-bottom:1px solid #ccd8d3}th{background:#173b36;color:white}select{font:inherit;padding:8px}section{overflow:auto;margin-top:24px}p{max-width:75ch;line-height:1.6}</style><main><p>OPERATIONS / SCENARIO STUDY</p><h1>Open tickets belong in the SLA report</h1><p>Synthetic requests observed through 31 March 2026. Targets use elapsed hours, not business hours. Eligible requests have a deadline by the cutoff; an unresolved overdue request is a breach.</p><label>Channel <select id="channel"><option value="all">All channels</option><option>email</option><option>phone</option><option>web</option></select></label><section><table><caption>Eligible versus resolved-only breach rates (%)</caption><thead><tr>'
        + heads
        + "</tr></thead><tbody>"
        + body
        + '</tbody></table></section><p>The resolved-only rate hides overdue open requests. Newly opened requests with future deadlines are excluded from the eligible denominator.</p><img src="breach-rates.png" alt="Breach rate comparison by channel" style="width:100%;max-width:850px"></main><script>document.querySelector("select").addEventListener("change",e=>document.querySelectorAll("tbody tr").forEach(row=>row.hidden=e.target.value!=="all"&&row.dataset.channel!==e.target.value));</script></html>',
        encoding="utf-8",
    )


def main():
    raw = ROOT / "data/tickets.csv"
    if not raw.exists():
        generate(raw)
    with raw.open(newline="", encoding="utf-8") as stream:
        rows, rejected = clean(csv.DictReader(stream))
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    with database(rows, str(output / "tickets.sqlite")) as connection:
        result = metrics(connection)
    (output / "channel-metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    (output / "quarantine.json").write_text(json.dumps(rejected, indent=2) + "\n")
    write_dashboard(result, output / "dashboard.html")
    print(
        json.dumps(
            {"accepted": len(rows), "quarantined": len(rejected), "channels": result},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
