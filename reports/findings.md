# Findings

The generated sample has 1,474 requests whose deadlines have passed by the cutoff. Of these, 747 breach their target (50.68%). Among the 1,276 resolved requests, 537 are late (42.08%). Reporting only resolved work understates the breach rate by 8.59 percentage points in this scenario.

The gap comes from overdue open work being left out of the resolved-only calculation. Newly opened tickets with future deadlines are also excluded from the eligible rate, so they are not incorrectly labelled failures. Channel differences reflect random scenario inputs and cannot establish real channel quality.

A real service team would need its contractual calendar, pauses, transfers and reopening rules before using this measure. The current calculation uses elapsed time without pauses.
