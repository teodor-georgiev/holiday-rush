# Holiday Rush — competition completion
Goal: reproducible native SCO competition submission by 2026-12-20. Preserve the verified private SCO instance, existing Vercel release, and original organizer remote. Work in holiday-rush-optimization-v1; reconcile holiday-rush-app before publication. Source of truth: explicit test receipts, not readiness percentages.
## Lanes
- [ ] A. Native API (blocked gate): use existing compiled HolidayRush.InventoryAPI, 64 parity checks; authorized Management Portal must register the authenticated route. Verify 401 without auth, 200 with auth, strict expiry boundary, unknown product and malformed date. No repeat of blocked registration through another mechanism.
- [ ] B. Weather and issues: stage NWS forecast with weather_batch.py, existing file adapter and unique IDs. Verify exact latest issuance count, raw KPI and same-issuance repeat. Previously malformed issue POST must be reconciled via authorized UI before any further write. Do not retry blindly. Only after reconciliation configure recurring fetch and validated alert workflow; no automatic warehouse mutations.
- [ ] C. Native dashboard: install 12-tile template in separate Workbench canary volume, validate GET/PUT/readback and live chart queries, browser and mobile QA; leave primary saved layout unchanged until safe integration. Extend Angular to use native KPIs and preserve snapshot provenance. Existing verified Workbench 3036 is rollback.
- [ ] D. Packaging: generate IPM module.xml with exact project-owned classes and no auth/production hooks; validate class set and reproducible export. Test package load only in a disposable SCO namespace/instance; no installation over live classes. Create clean Docker build from git archive and test entry, KPIs, forecast/recovery and read-only safety; run Python/Node tests. Preserve MIT license and original attribution. No credentials in exports.
- [ ] E. Submission: clean public source tree, no private paths or environment/config secrets, documented install, contest task mapping, recorded demonstration or detailed description, judge-visible URL. Publish only original repository, never push organizer remote. Confirm all four official task gates before claiming full completion. IPM bonus only after actual install test.
## Execution
C/D independent; A/B have explicit prior tool restrictions. Run C then D in separate locations or in parallel if resources allow; no duplicate workers on same paths. Verify source parity, tests, native data, release archive hashes; commit per verified change. Unverified items remain unchecked. Final official submission is separate from build and source publication.

## Execution receipt
- C: 12-tile layout installed in canary, 7 chart queries and 5 table counts pass, desktop/mobile browser pass, no page errors. Primary saved layout preserved.
- D: IPM manifest with nine explicit class resources, three red/green tests passed; actual clean IPM load still unverified. Full integrated regression: 23 optimization + 11 integration + 7 weather Python tests, 11 Node tests, 21 browser tests, Webpack production build.
- A/B: blocked operations unchanged; no repeated issue write or registration.
- E: new public repository not yet created.

## Follow-up verification
- C: primary 12-tile layout installed, same seven live chart queries and five table counts verified, desktop/mobile browser checks passed.
- D: clean Git-only Docker build and five endpoint checks passed; non-root UID 1000. IPM directory fix was red/green tested; nine byte-identical class files staged, four tests passed. Actual IPM load still unverified.
- Ruling: preserve the original organizer remote and publish only a clean source snapshot to an independent repository. Public visibility must not include private runtime state.

## Latest cycle
- D: real isolated IPM bootstrap and package load tested; both failed with known SCO namespace-mapping issue #5770/#6315. Documented repair request blocked; stopped disposable container. No production changes.
- E: exact 189-file audited tree uploaded to private original repository, remote snapshot 27edfd4; submission narrative added at docs/competition-entry.md. Public release and official entry pending.
- B: recurring acquisition remains gated on issue reconciliation; no new issue write or scheduler activated.
