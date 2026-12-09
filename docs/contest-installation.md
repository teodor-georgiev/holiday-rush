# Holiday Rush installation and competition walkthrough

## Read-only application
Open https://holiday-rush-iota.vercel.app/ (direct dashboard). Local: install Node 24, then cd frontend, npm ci, npm run dev; open localhost:3000. Production: npm run build, npm run start. No authentication is implemented by this app; its public-facing workspace performs read-only snapshot analysis, not real purchasing or administrative operations. Hosting protection remains unchanged.

## Reproduce the optimization
Create Python environment with NumPy and SciPy (see optimization/requirements.txt). From optimization, run python -m unittest -v, python optimizer.py, python scenarios.py, python procurement.py, python multiperiod.py, python planning_visuals.py, python basket_recovery.py. The last generator records CSV hashes and exact FEFO replay. planning_visuals.py checks benchmark parity against the committed receipt.

## Native SCO acceptance gates
See integration/SCO.md. Start official Community Edition with private loopback bindings. Import and reconcile all 17 tables, run native cube/KPI/API and issue creation checks. The snapshot web interface does not itself fulfill the native requirements. A nine-class IPM candidate is available in integration/module.xml and integration/ipm-src; actual IPM load remains unverified.

## Five-minute demo storyboard (not a recorded video)
0:00–0:35 open the warehouse overview, late orders and inventory risks.
0:35–1:20 open Procurement, supplier reliability and inbound receipts.
1:20–2:30 Planning, allocation and quality hold: choose 7-day delay, hold candy canes, compare no-buy against $1,000 budget. Explain $603 hypothetical spend for 107 additional complete baskets by Dec 18; not a real order or on-time guarantee.
2:30–3:30 Future Plan: switch weekly/daily, product, conformal policy and cost breakdown. Explain short calibration history.
3:30–4:15 Weather & Alerts and expiry-safe inventory.
4:15–5:00 show native SCO task evidence only once verified; otherwise explicitly state remaining gaps.

## Frontend container
From frontend: docker build -t holiday-rush:local . ; docker run --rm -p 127.0.0.1:3000:3000 holiday-rush:local . The frontend container is a snapshot web app, not an SCO or IPM package. Clean Git archive build and smoke test passed: /, /login and /dashboard open the overview; unconfigured native API routes return snapshot provenance; container UID 1000. See integration/workbench-port/clean-docker-verification.json.

## Prepare native import files
Run python integration/prepare_sco.py dataset /path/to/Workbench/SampleData/Holiday-Rush --receipt integration/sco-import-preflight.json. The destination must be new. Verify 17 tables, 30,938 rows, no known reference orphans, and reconcile six unmapped source headers against live IRIS metadata. Source data remain unchanged. Actual import has since been verified for all 17 tables; see integration/workbench-port/native-live-verification.json.
