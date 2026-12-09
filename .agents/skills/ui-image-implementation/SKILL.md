---
name: ui-image-implementation
description: Use when implementing a selected screenshot, mockup or generated UI image as a working frontend.
---
# UI image implementation
1. Recover the exact selected reference and existing repository; preserve unrelated files. Record viewport, regions, spacing, colors, typography, icons and image assets.
2. Split the work into app shell, login, navigation, content, charts, assistant and data integration. Use existing framework; for new web apps prefer Next.js, TypeScript and Turbopack.
3. Build real reusable components; never use an entire screenshot as the interface. Use real semantic forms, accessible buttons, labels and responsive layout. Label demo data and auth explicitly.
4. Implement interactions and use actual data where available. Do not invent business results or claim mock auth is secure.
5. Run typecheck, build, browser interaction tests and screenshots at desktop/mobile sizes. Compare against source at matching viewports; save QA findings and repair material discrepancies.
6. Keep local preview and verified commit receipts. Report blocked QA explicitly. Never claim visual parity based only on build success.
