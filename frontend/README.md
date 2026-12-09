# Holiday Rush frontend

**TL;DR:** Operational warehouse dashboard, snapshot-based analytics and optimization. No role-selection screen; / and /login redirect to /dashboard.

Install Node 24, run npm ci, then npm run dev. Open http://localhost:3000/dashboard. Run npm run check and npm run build to validate. For local browser tests, run a separate server and set QA_BASE_URL and QA_CHROME as described in the Playwright configuration.

Native SCO and optional model runtime are explicitly gated; the snapshot remains the source unless live parity is verified. No purchases or privileged warehouse mutations are performed. See ../README.md and ../integration/SCO.md.
