# Holiday Rush Optimization Implementation Plan

> Execute using superpowers:executing-plans; preserve existing demo and original source data.

**Goal:** maximize feasible reservation value for outstanding baskets as of 2026-12-11.
**Architecture:** one CSV load, outstanding line reconstruction, FEFO replay and sparse integer allocation with nested expiry constraints; publish a versioned JSON receipt to the existing Next.js dashboard.
**Tech stack:** Python 3, SciPy HiGHS MILP, Next.js.
**Spec:** CONTEST_DESCRIPTION.md; optimization is an extra, not official scoring.

## Constraints and acceptance
- Only stock already present at the snapshot; exclude expired/within 21 days at planned ship date. No assumed arrival stock, no double-counted shipments. Open and PartialShip orders only; subtract shipped/delivered units by order-line ID. No new demand assumed.
- Revenue in cents, not profit. Basket-level reservations, not complete-order guarantee; overdue requests reported separately. Optimize gross line value; compare chronological and revenue-priority feasible controls.
- Integer quantities, no negative lots, verify all selected lines by independent FEFO replay. Record solver status, gap, source hashes and timing. No forecast model fit: 22 historical days and sparse product history; no holdout claim.
- Single read and shared demand/stock arrays; sparse constraints per part/date, no GPU because small MILP. Bounded solve 30 seconds; require verified feasible result.

## Backlog
- [x] Add independent tests for expiry boundary, BOM bottleneck, partial shipment, zero stock and exact-vs-greedy.
- [x] Run tests red then implement allocator and run all tests.
- [x] Run official snapshot benchmark, persist receipt and comparison.
- [x] Expose optimization module in existing dashboard; type-check and commit in isolated branch.
- [ ] Add scenario-based arrivals, demand forecast replay, replenishment costs and full order service objective.
- [ ] Connect SCO Analytics Cube/KPI, IRIS REST, humidity integration/issue management and official SCO dashboard.
- [ ] Connect real LLM to read-only optimizer tools, verify user access, deploy and record demo.

Decision: add a service-protected policy with chronological overdue coverage as a minimum, default it in the UI, and retain the pure-revenue policy. Isolated Turbopack build rejected the node_modules junction; TypeScript and Webpack production build passed. No push to upstream organizer repository.
