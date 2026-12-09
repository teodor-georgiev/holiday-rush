import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("integration provenance distinguishes native KPI from snapshot and rejects demo model assumption",async({page})=>{
 await page.route("**/api/sco/health",r=>r.fulfill({json:{connected:true,source:"snapshot",version:"1.7.3",reason:"version-verified"}}));
 await page.route("**/api/sco/kpi",r=>r.fulfill({json:{source:"snapshot",reason:"import-parity-not-verified"}}));
 await page.route("**/api/assistant",r=>r.fulfill({json:{mode:"verified-tools",model:null}}));
 await page.goto(base+"/dashboard");await page.getByText("Integration status & data sources",{exact:true}).click();await expect(page.getByRole("heading",{name:"Integration & source status"})).toBeVisible();
 await expect(page.getByText("Version verified",{exact:true})).toBeVisible();
 await expect(page.getByText(/Supplier KPI source: contest snapshot/)).toBeVisible();
 await expect(page.getByText("Read-only tools",{exact:true})).toBeVisible();
 await page.unroute("**/api/sco/kpi");await page.route("**/api/sco/kpi",r=>r.fulfill({json:{source:"native",reason:"native-kpi-verified",rate:59.6,observedAt:new Date().toISOString(),suppliers:[1,2,3,4,5,6].map(i=>({id:"SUP-000"+i,rate:59.6}))}}));
 await page.getByRole("button",{name:"Refresh connections"}).click();
 await expect(page.getByText(/Native supplier on-time KPI:/)).toBeVisible();
});
test("tailwind shadcn cards and grid controls are rendered on desktop",async({page})=>{
 await page.setViewportSize({width:1440,height:900});await page.goto(base+"/dashboard");await page.getByRole("button",{name:"Sales & fulfillment",exact:true}).click();
 await expect(page.locator('[data-slot="card"]')).toHaveCount(5);
 const exportButton=page.getByRole("button",{name:"Export CSV"});await expect(exportButton).toHaveAttribute("data-slot","button");
 await expect(page.getByRole("textbox",{name:"Filter records"})).toHaveAttribute("data-slot","input");
 expect(await page.locator('[data-slot="card"]').first().evaluate(el=>getComputedStyle(el).display)).toBe("flex");
});
