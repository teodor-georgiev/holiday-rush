# Holiday Rush competition readiness

Assessment date: 2026-12-09; assessed release: 684daf2.

Internal assessment; equal weights chosen by us, not official judging weights or a leaderboard.

## Scorecard: 70/100

- Complexity: 18/20 — Exact allocation, chronological conformal adjustment, multi-period scenario simulation and policy comparison.
- Clarity of instructions: 8/20 — Source setup and engineering plans exist; clean app installation and submission README not yet verified.
- Developer experience: 12/20 — Reproducible CSV receipts, tests and build; native SCO setup and packaging are incomplete.
- Applicability: 15/20 — FEFO, supplier reliability, humidity and purchasing scenarios; native issue creation and complete-basket rolling service unverified.
- Usability: 17/20 — Seven workspaces, interactive charts, mobile and navigation tests; no independent user evaluation.

## Required task gaps

- Supplier KPI: CSV analytics verified; native cube and Business KPI unverified
- Next-expiring lot API: FEFO logic tested; native IRIS REST endpoint unverified
- Humidity alerts: Weather panel implemented; native integration and Issue Management unverified
- Warehouse dashboard: Web demo deployed; native SCO dashboard/KPIs unverified

## Competitor evidence (author reports, not independently verified)

- [ShelfWatch](https://community.intersystems.com/post/watch-shelfwatch-action-2-minutes-sam-monday-morning): Author reports 11 DeepSee cubes, 5 Business KPIs, embedded Python and a weather pipeline.
- [Holiday Rush Cockpit](https://community.intersystems.com/post/holiday-rush-cockpit-helping-sam-decide-what-do-first-monday-morning): Author reports native KPI and lot API, weather issues, basket readiness and Power BI.
- [Freshhold](https://community.intersystems.com/post/building-monday-morning-brief-sco-kpis-data-integration-and-embedded-python): Morning decision brief and native SCO integration.
- [RushProof](https://community.intersystems.com/post/can-single-receipt-recover-more-holiday-orders-sco): Receipt-driven basket recovery with shelf-life checks.
- [Holiday Rush Operations Desk](https://community.intersystems.com/post/what-quality-hold-does-mondays-ready-queue-sco): Quality-hold and dispatch recovery scenarios on SCO.

## Prioritized backlog

- [ ] Verify native SCO dataset import and supplier KPI/cube.
- [ ] Implement and test the IRIS lot API and humidity Issue Management.
- [ ] Add a native SCO dashboard and complete-basket decision replay.
- [ ] Publish an original repository and tested install instructions, then document bonus evidence.

Official rules: https://openexchange.intersystems.com/contest/50
Task requirements: https://community.intersystems.com/post/intersystems-programming-contest-holiday-rush-supply-chain

Production SCO health on assessment: not-configured, snapshot source. No official rank claimed.
