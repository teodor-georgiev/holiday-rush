# Probabilistic bookings and replenishment

1. Forecast 7-day new basket bookings (placed date, not shipment demand). Jointly bootstrap daily 8-product vectors over the last seven observed days to preserve same-day cross-product dependence. Historical final 7-day diagnostic uses strictly earlier data; compare recent-7 and expanding mean, no champion promotion.
2. Add outstanding basket lines due in the next seven days (including overdue); new bookings use a conservative immediate-reservation assumption. No double-counting existing bookings.
3. Convert scenarios via BOM. Eligible initial stock measured at horizon end +21 days. In-transit receipt fractions and unshipped open PO balances due by horizon are explicitly scenario assumptions, deduplicated by PO line; no assumption of observed future arrival.
4. Exact separable integer newsvendor on aggregate component shortfall, with median historical purchase unit costs and assumed shortage=3x, excess=0.2x unit costs. Compare no-buy and mean-shortfall on independent simulated scenarios. No actual ordering, no capacity or supplier MOQ assumptions; not a multi-period service or profit guarantee.
5. Test exact optimum against brute force; test chronological split and no double count; persist hashes, seed, costs and diagnostics; integrate and build.
6. Inspect official SCO bootstrap/runtime and Vercel target; release only verified demo, no secrets or unverified live labels.

Verified: 14 tests, scenario replay and source checksums, typecheck. No real future outcomes.
