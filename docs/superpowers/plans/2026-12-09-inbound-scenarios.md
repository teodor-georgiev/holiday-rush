# Inbound shipment scenario replay

Goal: quantify how already-shipped receipts could change basket service under explicitly hypothetical delivery and shelf-life conditions.

- Read official snapshot once; join Shipped supply shipments and their lines, no open PO promises or already-delivered stock.
- Replay daily from Dec 11 through Jan 31; arrivals available before allocation, stale ETAs floored at Dec 12; 0/3/7-day additional delay and 30/60-day assumed shelf life. No actual future expiry or delivery is known.
- Allocate eligible lots FEFO with strict 21-day remaining shelf life on actual allocation day. Keep missed lines as backlog. Track basket-level service by requested ship date, eventual reservations, overdue lines served and gross value; no profit inference.
- Matched no-arrival control; chronological versus revenue priority among released lines. No model fits, no protected holdout, no forecast double counting.
- Tests: no early arrival, expiry boundary, overdue carry, no double count, stock conservation, deterministic replay. Shared input, few daily replays, single CPU.
- Integrate scenario receipt into existing dashboard, typecheck, commit locally.

Completed: 12 scenario replays, 11 passing unit tests, TypeScript and Webpack production build, all source hashes verified. Scope limited to shipped receipts and assumed shelf life; no actual future outcomes.
