import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("native supplier dashboard accepts complete fresh results and falls back on failures",async({page})=>{
 const ids=["SUP-0001","SUP-0002","SUP-0003","SUP-0004","SUP-0005","SUP-0006"];
 let mode="native";
 await page.route("**/api/sco/kpi",r=>mode==="error"?r.fulfill({status:503,body:"unavailable"}):r.fulfill({json:{source:"native",reason:"native-kpi-verified",rate:73.2,observedAt:new Date().toISOString(),suppliers:ids.map((id,i)=>({id,rate:70+i}))}}));
 await page.goto(base+"/dashboard");await expect(page.getByRole("button",{name:/Supplier on-time 73.2%/})).toBeVisible();await expect(page.getByText("Native SCO KPI · verified read",{exact:false})).toBeVisible();
 mode="error";await page.getByText("Integration status & data sources",{exact:true}).click();await page.getByRole("button",{name:"Refresh connections"}).click();
 await expect(page.getByRole("button",{name:/Supplier on-time 59.6%/})).toBeVisible();await expect(page.getByRole("button",{name:/Supplier on-time 59.6%/})).toBeVisible();
});
test("incomplete or stale native KPI cannot replace snapshot",async({page})=>{
 await page.route("**/api/sco/kpi",r=>r.fulfill({json:{source:"native",reason:"native-kpi-verified",rate:99,observedAt:"2020-01-01T00:00:00Z",suppliers:[{id:"SUP-0001",rate:99}]}}));
 await page.goto(base+"/dashboard");await expect(page.getByRole("button",{name:/Supplier on-time 59.6%/})).toBeVisible();await expect(page.getByRole("button",{name:/Supplier on-time 99.0%/})).toHaveCount(0);
});
