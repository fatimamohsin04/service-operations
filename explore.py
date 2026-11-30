import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
raw = pd.read_csv(ROOT / "data/tickets.csv")
raw = raw.drop_duplicates("ticket_id")
raw["opened_at"] = pd.to_datetime(raw["opened_at"], errors="coerce")
raw["resolved_at"] = pd.to_datetime(raw["resolved_at"], errors="coerce")
raw = raw[
    raw.opened_at.notna()
    & (raw.resolved_at.isna() | (raw.resolved_at >= raw.opened_at))
].copy()
cutoff = pd.Timestamp("2026-03-31 23:59:59")
raw["deadline"] = raw.opened_at + pd.to_timedelta(
    raw.priority.map({"urgent": 24, "standard": 48}), unit="h"
)
raw["eligible"] = raw.deadline <= cutoff
raw["closed"] = raw.resolved_at.notna() & (raw.resolved_at <= cutoff)
raw["breach"] = raw.eligible & (~raw.closed | (raw.resolved_at > raw.deadline))
raw["late_closed"] = raw.closed & (raw.resolved_at > raw.deadline)
checks = raw.groupby("channel")[["eligible", "breach", "closed", "late_closed"]].sum()
sql = pd.DataFrame(
    json.loads((ROOT / "outputs/channel-metrics.json").read_text())
).set_index("channel")
for column, expected in [
    ("eligible", "eligible"),
    ("breach", "breaches"),
    ("closed", "closed"),
    ("late_closed", "late_closed"),
]:
    assert checks[column].to_dict() == sql[expected].to_dict(), column
sql[["eligible_breach_pct", "resolved_only_breach_pct"]].plot.bar(
    color=["#1c6257", "#ce8b42"], rot=0
)
plt.ylabel("Requests breaching target (%)")
plt.xlabel("Channel")
plt.legend(["All eligible requests", "Resolved requests only"])
plt.tight_layout()
plt.savefig(ROOT / "outputs/breach-rates.png", dpi=160)
checks.to_csv(ROOT / "outputs/pandas-check.csv")
print("pandas counts match SQL for every channel")
