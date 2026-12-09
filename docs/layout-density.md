# Layout density regression

1440×900 Brave/Chromium, same frozen data, same navigation; weather failure fixture. Main element measured after rendering. All 19 Playwright tests and 11 adapter tests passed, TypeScript and production Webpack build passed. No page-level horizontal overflow in five measured desktop views.

{
  "overview": {
    "before": 3078,
    "after": 2283,
    "reductionPct": 25.8
  },
  "sales": {
    "before": 1497,
    "after": 1214,
    "reductionPct": 18.9
  },
  "carriers": {
    "before": 1097,
    "after": 825,
    "reductionPct": 24.8
  },
  "planning": {
    "before": 3354,
    "after": 2398,
    "reductionPct": 28.5
  },
  "suppliers": {
    "before": 606,
    "after": 545,
    "reductionPct": 10.1
  }
}

Secondary dataset, integration and forecasting-method details are collapsed, not removed. Charts and grid heights reduced; grids retain internal scrolling, pagination, sorting and export. Responsive planning charts use two columns when sufficient container width exists.
