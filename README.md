# Holiday Rush — warehouse exception command center

**TL;DR:** A read-only warehouse decision application for the Holiday Rush contest. The current verified release uses the organizer CSV snapshot and includes supplier delays, expiration-safe allocation, basket recovery, probabilistic forecasts and rolling replenishment. Native SCO imports, four Business KPIs and a 12-tile Workbench dashboard are verified. The inventory HTTP registration and humidity issue readback remain outstanding; this is not yet a completed contest submission.

## Run the application

1. Install Node.js 24 and npm, plus Python with the dependencies in `optimization/requirements.txt` if reproducing optimization.
2. From the repository root, run `cd frontend`, then `npm ci`.
3. Run `npm run dev`, then open `http://localhost:3000/dashboard`. The home and login routes redirect directly to the dashboard. There are no demo personas or privileged administrative operations.
4. For a production build, run `npm run build` and `npm run start`. On Windows worktrees with shared dependency junctions, the verified fallback is `npx next build --webpack`.

See [installation and walkthrough](docs/contest-installation.md), [metric definitions](docs/operations-brief.md), and [native SCO acceptance gates](integration/SCO.md). The web release is at https://holiday-rush-iota.vercel.app/dashboard; the production dashboard returned HTTP 200 without authenticated CLI access; formal online-demo bonus requirements still need verification.

## Monday-morning workflow

Open Overview to see late customer orders, stale inbound ETAs, supplier deterioration and stock exclusions. Follow the action queue into relevant records. Planning compares hypothetical shipment delay, quality hold and budget scenarios and forecasts future demand. These are scenario decisions, not real purchase orders or live warehouse measurements. Weather is an outdoor forecast with independent provenance.

## Native integration status

Use the required SCO CE image `2026.1-1.7.3`. Native import verified: 17 tables, 30,938 rows, zero skipped rows, orphans or ignored headers. Four native analytics cubes and Business KPIs are verified, and the 12-tile dashboard is installed. See [native modules](integration/iris/README.md) and [Workbench port](integration/workbench-port/README.md). The lot class passed 64 checks, but HTTP registration is blocked. Native weather ingestion works; automatic issue readback and recurring refresh are not verified. The frontend Docker build and smoke test passed; IPM is packaged but not load-tested.

## Upstream organizer setup reference

# Holiday Rush Programming Challenge

| Path | Contents |
|---|---|
| [CONTEST_DESCRIPTION.md](CONTEST_DESCRIPTION.md) | The challenge |
| [dataset/](dataset/) | CrunchCo sample data
| [setup.sh](setup.sh) | One-step dev setup |

## Dev setup

Requires Docker and git. `--dev` mode also requires Node 22 (via [nvm](https://github.com/nvm-sh/nvm)).

```bash
./setup.sh          # SCO Community Edition + SCO Workbench in Docker
./setup.sh --dev    # SCO Community Edition + SCO Workbench from source
```

The script:
1. Clones [sco-community-setup-example](https://github.com/intersystems-community/sco-community-setup-example) into `sco-ce-setup/`, or updates it if it's already there, then starts SCO Community Edition on ports `52773` and `1972`.
2. Clones [SCO Workbench](https://github.com/intersystems-community/sco-workbench) into `sco-workbench/`, or updates it if it's already there.
3. Creates `sco-workbench/.env` from `.env.example` if it doesn't exist yet.
4. Starts the Workbench at http://localhost:3000, or, with `--dev`, installs it from source (start it with `npm run dev`, then open http://localhost:4300).

The default `.env` values are SCO user `superuser` with password `SYS` and namespace `SC`. Check that they match your Community Edition instance. The AI Assistant is optional and needs a Claude provider; see `sco-workbench/.env.example`.

To stop everything:

```bash
docker compose -f sco-ce-setup/docker-compose.yml down
(cd sco-workbench && docker compose down)
```
