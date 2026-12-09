# Submission acceptance — 2026-12-09

Deadline: December 20, 2026. Rules: https://openexchange.intersystems.com/contest/50 and https://community.intersystems.com/post/intersystems-programming-contest-holiday-rush-supply-chain. The task permits one or more business problems, but requires a functional original SCO Community Edition application, open source on GitHub/GitLab, English TL;DR and reproducible install steps plus description or video.

| Gate | Evidence / status |
|---|---|
| Original decision application | Verified snapshot UI, optimizer and tests |
| Native SCO CE 2026.1-1.7.3 | Workbench runs, SCO image acquisition worker alive; no verified SCO container |
| Data import | 17 staged tables, 30,938 rows; native count and column reconciliation pending |
| Supplier cube/KPI | Candidate code, live execution unverified; production health says not-configured and KPI says import-parity-not-verified |
| Lot REST API | Native endpoint not implemented/verified |
| Humidity issues | External adapter candidate; native Data Integration and issue readback not verified |
| Native dashboard | Web dashboard verified, native SCO dashboard not verified |
| README | Updated TL;DR/install/walkthrough; clean installation check pending |
| Public repository | Local branch only; sole git remote is organizer upstream; no verified original public repository or listing |
| Demo | Production HTTP 200 and KPI marker verified without authenticated CLI; formal online-demo bonus not claimed; recorded video optional if detailed description |
| Bonuses | Docker recipe exists, container smoke pending; IPM not complete; no bonus claimed |

Recommendation: do not label submission finished until at least one fully functional native task and reproducible clean installation are verified, and the original source is published. For a strong entry, complete all four task paths. Do not publish to the organizer remote.

## Workbench port update
SCO and gateway are now healthy at the Docker level in the original private Compose project. The configured SCO version API returns HTTP 401; no credentials changed. Native import and task readback remain blocked. An actual guarded Angular Holiday Rush route was compiled in official Workbench 1.1.0; three targeted component tests passed and a six-tile native dashboard layout was validated against the compiled backend schema. The port image is built, not promoted over the existing Workbench, and does not claim live database verification. See integration/workbench-port/README.md.

## Native runtime acceptance update
SCO API HTTP 200, version 1.7.3. All 17 native tables independently reconciled (30,938 rows; zero skipped, orphan or ignored headers). Supplier cube 1,777 facts; raw KPI 994/1667 = 59.628074%, with all six supplier raw counts matching. Primary Workbench at loopback port 3036 serves /holiday-rush using the parallel port-v1-kpi release; browser checks for overview, recovery and planning passed without errors or horizontal overflow. An alternate frontend exact-count candidate is not deployed; the parallel backend precision repair is live. Remaining native lot API, humidity issue flow, full secondary-module port and publication checks are separate gates. See integration/workbench-port/native-live-verification.json.

## Native modules — latest verified state

| Gate | Current evidence |
|---|---|
| Native supplier KPI | 994/1667, six suppliers exact |
| Native lot selection | Compiled, 64/64 data parity; REST web application registration blocked, HTTP not verified |
| Native weather ingestion | Generated four interop classes + target compiled, two enabled hosts, 23 real forecast records reconciled |
| Native humidity KPI | 13/23, peak 92%; external refresh schedule not enabled |
| Native issue workflow | POST malformed JSON; saved status unknown, do not repeat before authorized reconciliation |
| Native stock expiry KPI | 69660/122783, 16 components exact |
| Native inbound stale ETA KPI | 48/110, six suppliers exact |
| Native dashboard | Primary Angular port verified earlier; 12-tile native configuration validated but not installed |
| Submission packaging | Reproducible native module source and receipts committed; clean installation, IPM, public publication and final entry outstanding |

See `integration/iris/README.md` and the machine-readable receipts. The snapshot KPIs and external weather forecast are different time bases. The public web demo has not been redeployed in this cycle.

## Release verification update
Primary 12-tile native dashboard installed and verified: seven live chart queries, five table-count checks, desktop/mobile browser layout passed without overflow or page errors. Clean frontend Docker image built from Git archive at 39d1b0c; smoke checks passed on all three entry routes and both fail-closed native endpoints, running as non-root UID 1000. IPM source-folder layout fixed and 4/4 package tests passed. Actual IPM installation, authenticated lot REST registration, issue readback, recurring refresh and publication remain outstanding.
