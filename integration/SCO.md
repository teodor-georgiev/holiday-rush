# SCO integration
Official source: https://github.com/intersystems-community/sco-community-setup-example
Official Workbench: https://github.com/intersystems-community/sco-workbench

1. Start SCO CE 2026.1-1.7.3 and Web Gateway from the official Compose project. Bind ports 1972 and 52773 to loopback during development. Do not expose default-credential services.
2. Configure server-only SCO_BASE_URL (HTTPS or HTTP loopback), SCO_NAMESPACE (default SC), SCO_USERNAME, SCO_PASSWORD using deployment secret management. Never commit credentials. /api/sco/health probes the Workbench-documented GET /api/{namespace}/scdata/v1/backend-version and validates the version. A successful probe is not proof of imported data.
3. Stage the 17 original CSV files as a named Workbench sample dataset. Inspect /api/sample-data/tables?folder=NAME with authenticated Workbench access. Compare real SC_Data table/column metadata before transforming headers. Workbench maps UID/ID to uid, plural table names to singular tables, and orders foreign keys. Do not assume every original header is mapped. Record ignored headers, orphan rows, and actual imported counts before claiming parity.
4. Load through the Workbench sample-data loader only in the isolated contest namespace. Reconcile all 17 tables against source CSVs and verify supplier/lot calculations against the frontend snapshot.
5. Implement and verify native cube, business KPI, REST lot API, weather integration and Issue Management. Keep the existing snapshot label until a real data path is tested.

## 2026-12-09 import preflight
The preparation tool integration/prepare_sco.py maps headers against the Workbench reference-schema fixture at revision 2e003fbb2f98327d1b5c00f7d922e74fb4e9c4a8. Staged 17 tables and 30,938 rows, zero known source-reference orphans. Six non-reference columns remain in original data and are reported in sco-import-preflight.json. Live verification remains necessary; no import, cube, KPI, REST deployment or issue creation claimed. The official image pull reached the registry but exceeded the initial 240-second allowance; a private VPS download worker was restarted.

## Native execution candidates (live runtime required)
Run python -m unittest discover -s integration -p "test_native*.py" from the repository. Supply existing private WORKBENCH_URL / WORKBENCH_API_TOKEN and SCO_BASE_URL / SCO_USERNAME / SCO_PASSWORD using server-side configuration, never client input. The scripts default to read-only or draft mode.
- python integration/native_sco.py import --receipt logs/import-preview.json validates installed schema. --apply loads and reconciles every file; ignored headers, orphan rows or count mismatches stop acceptance.
- python integration/native_kpi.py --receipt logs/kpi-draft.json generates the DeepSee cube/KPI candidate. --apply requires SCO_IMPORT_RECEIPT, verified schema, a new cube name, correct fact count, aggregate and six supplier values. Calculated expressions and live member labels still need verification against IRIS.
- python integration/native_sco.py humidity --receipt logs/humidity-preview.json previews an NWS-backed issue. --apply requires import parity and reads back the new or existing native issue. Deterministic daily UID avoids repeated alerts. This external adapter is not yet a native SCO Data Integration production.
