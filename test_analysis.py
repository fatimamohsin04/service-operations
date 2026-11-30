import unittest

from analysis import clean, database, metrics


def row(identity, opened, resolved="", priority="urgent"):
    return {
        "ticket_id": identity,
        "opened_at": opened,
        "resolved_at": resolved,
        "priority": priority,
        "channel": "web",
    }


class SlaTests(unittest.TestCase):
    def test_open_overdue_is_in_denominator(self):
        rows, _ = clean(
            [
                row("a", "2026-03-01T00:00:00"),
                row("b", "2026-03-01T00:00:00", "2026-03-01T03:00:00"),
            ]
        )
        result = metrics(database(rows))[0]
        self.assertEqual(
            (result["eligible"], result["breaches"], result["backlog"]), (2, 1, 1)
        )
        self.assertEqual(result["resolved_only_breach_pct"], 0)

    def test_future_deadline_is_censored(self):
        rows, _ = clean([row("a", "2026-03-31T23:00:00")])
        result = metrics(database(rows))[0]
        self.assertEqual(result["eligible"], 0)
        self.assertIsNone(result["eligible_breach_pct"])

    def test_exact_deadline_is_on_time(self):
        rows, _ = clean([row("a", "2026-03-01T00:00:00", "2026-03-02T00:00:00")])
        self.assertEqual(metrics(database(rows))[0]["breaches"], 0)

    def test_invalid_dates_are_quarantined(self):
        rows, errors = clean(
            [row("a", "2026-02-30"), row("b", "2026-03-02", "2026-03-01")]
        )
        self.assertEqual((len(rows), len(errors)), (0, 2))


if __name__ == "__main__":
    unittest.main()
