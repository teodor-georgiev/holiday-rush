# Future plan visualization

- Merge analytics and SCO health modules into isolated optimization branch without dropping existing demand and purchasing panels.
- Add optional telemetry to the frozen simulation; keep old receipt unchanged. Record scenario-mean daily demand, arrivals, purchase decisions, purchase receipts, stock, unusable units, backlog, and cost components. Verify all prior metrics exactly and daily/weekly cost conservation.
- Export daily and seven-day blocks (Dec 11 opening/overdue separately, then Dec 12–Jan 31); use scenario-level weekly sums before quantiles, aggregate product demand from joint paths rather than sum marginal quantiles. Display raw bands separately from conformal cumulative horizons.
- Build responsive interactive charts, product/policy/granularity selectors, future plan table, cost breakdown and methodology. No live purchase or claim of real future performance.
- Typecheck, run backend tests, production build and browser smoke test; commit. Preserve existing production version until safe deployment.

Completed: daily/weekly telemetry with exact frozen benchmark parity, source checksums, 21 backend tests, TypeScript, successful Webpack production build, and two passing Playwright desktop/mobile tests. Screenshots produced; direct media read denied by host allowlist.
