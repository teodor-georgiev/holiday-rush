# Holiday Rush — competition entry draft

## TL;DR
Holiday Rush is a warehouse exception and decision command center for CrunchCo. It combines native SCO analytics, live outdoor weather ingestion, expiry-safe inventory logic, and interactive supply-chain planning. Sam starts with overdue orders, stale supplier ETAs, expiring stock and prioritized actions, then explores recovery options before making decisions. No actual purchase orders are issued by the web app.

## What Sam does on Monday morning
1. Open Overview. The frozen December 11 snapshot contains 94 overdue customer orders (115 unshipped baskets), 48 shipped inbound records with past ETAs, and 69,660 inventory units ineligible under the expiry rule. Past ETA is not proof of actual delay.
2. Open the supplier dashboard: 994 of 1,667 delivered inbound shipments met the committed delivery date (59.628%). Native SCO cube and KPI counts match all six suppliers.
3. Review lot eligibility: the compiled native IRIS class returns the earliest eligible lot with positive unreserved quantity, strictly more than 21 days of shelf life, and warehouse restriction. All 64 reference lookups match. The HTTP application registration is not yet verified, so the native REST task must not be presented as complete.
4. Review the native humidity KPI. The verified historical ingestion batch contained 23 outdoor NWS forecast hours, 13 at or above 80% RH, and a 92% peak. These are batch observations, not current conditions or indoor sensor readings. Native issue creation has not been reconciled; recurring refresh is not enabled.
5. Use Planning to explore a hypothetical seven-day receipt delay and candy-cane quality hold. In the fixed December 18 scenario, $603 additional purchase spend recovers 107 complete baskets (181 to 288), assuming stock arrives by review. This is a feasibility/reservation scenario, not realized profit or a delivery guarantee. Daily and weekly demand/stock forecasts expose uncertainty and policy trade-offs.

## SCO feature mapping
| Official task | Demonstrable evidence | Remaining gap |
|---|---|---|
| Supplier performance | Native DeepSee cube, Business KPI, exact supplier-level parity | None for tested frozen snapshot |
| Next-expiring lot API | Compiled ObjectScript class, 64 reference checks | Authenticated HTTP registration and endpoint acceptance |
| Humidity alerts | Native Business Service, DTL, BPL, weather table, analytics cube, Business KPI | Issue readback and recurring acquisition |
| Dashboard | Installed native 12-tile Workbench dashboard, seven chart queries and five table counts, responsive browser verification | Additional optional secondary analytics remain in the companion web app |

## Installation and evidence
Read [installation](contest-installation.md), [native modules](../integration/iris/README.md), and [Workbench port](../integration/workbench-port/README.md). The native application requires the official SCO CE runtime and an authorized private Workbench connection. The companion web app is available at https://holiday-rush-iota.vercel.app/dashboard and runs from a clean Docker image in snapshot mode. It is not a publicly exposed native database instance. Use the existing source-data import workflow and verify all 30,938 rows in 17 tables. Keep credentials server-side. The original organizer CSV files are unchanged. The IPM candidate installs classes only; actual IPM package load is a separate acceptance gate.

Evidence: [native data and supplier KPI](../integration/workbench-port/native-live-verification.json), [native dashboard](../integration/workbench-port/native-layout-primary-verification.json), [stock and inbound KPIs](../integration/iris/operations-kpi-verification.json), [weather batch](../integration/iris/weather-ingestion-verification.json), [lot parity](../integration/iris/lot-native-parity.json), [clean Docker checks](../integration/workbench-port/clean-docker-verification.json).

Submission draft only. Do not claim a recorded video, completed REST endpoint, automatic alert or IPM bonus without the corresponding verified acceptance receipt. Public source visibility and official entry remain pending.
