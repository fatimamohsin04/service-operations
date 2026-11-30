# Data dictionary

| Field | Meaning |
| --- | --- |
| ticket_id | Fictional unique request ID |
| opened_at | Naive scenario timestamp in ISO format |
| resolved_at | Resolution timestamp, blank for unresolved |
| priority | urgent or standard; defines the fictional target |
| channel | web, phone or email |

The raw fixture contains an exact duplicate, an invalid calendar date and a resolution before opening. The cleaner keeps the first valid unique ID and records rejected rows in the quarantine log. Unknown channel or priority values are rejected. No personal information is included.
