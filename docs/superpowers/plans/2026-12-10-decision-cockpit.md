# Decision cockpit implementation plan
Goal: make the warehouse overview action-first, using the existing frozen model artifacts.
- [x] Reconcile due and overdue demand, 18 disruption cases and 3 replenishment policies.
- [x] Add an interactive delay/budget/quality-hold decision matrix with actionable quantities.
- [x] Add a seven-day new-booking forecast and raw uncertainty band, separate from known due orders.
- [x] Add modeled cost/service trade-offs; no claim of actual savings or new forecasts.
- [x] Prioritize actual exception records ahead of hypothetical decisions; remove duplicated recovery card.
- [x] Add contextual sidebar workflow descriptions and active-workspace subviews.
- [x] Add browser acceptance tests and reproducible evidence generation.
- [ ] Run typecheck, production build and full browser regression; fix any issues.
- [ ] Merge only after successful checks and verify live deployment.
Next lane: build product-level stockout and expiry projections with validated lead times, then supplier-level probabilistic receipt forecasts. Preserve chronological evaluation and separate assumptions from facts.
