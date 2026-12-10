# Arrival calibration and economic sensitivity implementation plan

**Goal:** remove false certainty, expose penalty and service trade-offs, and ship the verified dashboard to its existing production project.

- [ ] Compare raw pooled and supplier-shrunk conditional CDFs with fixed Beta(1,1) and Beta(0.5,0.5) smoothing on exactly the existing chronological diagnostic origins; no untouched holdout remains, no operational champion promotion. Use pre-origin mature cohorts, memoized by origin/age/horizon; publish support count and uncertainty interval for every current estimate, monotonic point probabilities, unknown if support absent.
- [ ] Reprice frozen purchasing paths using actual historical median purchase costs, and explicitly hypothetical terminal basket penalty ($0–$50) and basket-day cost ($0–$1). Preserve service targets as configurable thresholds. Select minimum cost among training candidates (optionally constrained by service target), evaluate on existing fixed scenario paths. This is sensitivity/repricing of saved trajectories, not a new independent test. No actual margin, SLA, or shortage penalty in organizer CSV.
- [ ] Add inspectable calibration diagnostics and economic selector to the existing workspace panels; make clear prior simulator inputs remain unchanged until joint revalidation.
- [ ] Run Python parity checks, TypeScript, production build and targeted browser regressions; preserve previous Vercel deployment ID and verify intended project/URL; stage deployment without domain assignment and verify before promotion where supported.
Performance: one CSV read, cached conditional cohort counts, no GPU; reuse saved path summaries, no repeated simulation or model training for economic repricing.
