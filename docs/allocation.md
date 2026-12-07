# Allocation contract

- One person can enroll in a given normalized module at most once across history and the current plan. Normalization removes combining accents, case-folds and collapses whitespace.
- Eligibility is an explicit synthetic employee/module mapping. Missing eligibility excludes the person, not a fallback. Category rules are reflected in the generated eligibility pairs.
- Sessions are ordered by start date and stable session ID. A person may not attend overlapping inclusive date intervals; all session starts for one person must be at least 15 days apart.
- Seat capacity cannot be exceeded. Existing enrollment seats are reserved before planning.
- Department and team rotation is a deterministic fairness heuristic, with candidates ordered by current enrollment count and ID; it does not guarantee global optimality or equal outcomes.
- A preview returns proposed pairs without writing. Commit recomputes inside a database transaction; repeated sequential commits of unchanged plans must produce no additional enrollments.
- The prototype does not expose session creation or deletion, eligibility editing, or historical completion editing through the API. Existing bookings are assumed to come from the engine and are checked for references, duplicates and capacity.
- Attendance and evaluation are separate from allocation; historical completion is seeded independently.

## MILP extension (v1.0)

One binary variable represents each feasible employee/session pair. Maximize the total assigned seats subject to residual session capacities, at most one occurrence of each normalized module per employee, and pairwise exclusion for overlapping or insufficiently spaced sessions. Historical completions and existing bookings remove infeasible candidates in advance. The objective is occupancy, not fairness; the greedy rotation remains available. The solver has a 20-second default time limit and a zero requested relative gap. A non-certified feasible result is labeled as such; a missing/invalid/worse result falls back to greedy. The 48-person synthetic scenario reaches the same 110-seat optimum as greedy.
