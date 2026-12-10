import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3054";
test("overview shows operational exception KPIs and drilldowns",async({page})=>{
 await page.goto(base+"/");await expect(page.getByRole("heading",{name:"Resolve shipping and stock risks first"})).toBeVisible();
 await expect(page.getByRole("button",{name:/Overdue customer orders 94/})).toBeVisible();
 await expect(page.getByRole("button",{name:/Inbound past ETA 48/})).toBeVisible();
 await expect(page.getByRole("button",{name:/Inventory not ship-eligible 56.7%/})).toBeVisible();
 await page.getByRole("button",{name:"Inbound shipments",exact:true}).click();await expect(page.getByRole("columnheader",{name:"Days past ETA"})).toBeVisible();
 await page.getByRole("button",{name:"Review recovery plan",exact:true}).click();await expect(page.getByRole("heading",{name:"Basket recovery & purchasing"})).toBeVisible();
});
test("overview mobile fits and retains exceptions",async({page},testInfo)=>{await page.setViewportSize({width:390,height:844});await page.goto(base+"/");await expect(page.getByRole("heading",{name:"Action queue"})).toBeVisible();await expect(page.getByRole("region",{name:"Urgent exceptions"})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);await page.screenshot({path:testInfo.outputPath("operations-brief-mobile.png"),fullPage:true});});

test("shipping workload partitions backlog and opens order records",async({page})=>{await page.goto(base+"/dashboard");await expect(page.getByRole("heading",{name:"Shipping priorities by due date"})).toBeVisible();await expect(page.getByText("overdue or due through December 18",{exact:true})).toBeVisible();await expect(page.getByRole("img",{name:"115 overdue, 173 due through December 18, 628 later"})).toBeVisible();await page.getByRole("button",{name:"Review customer orders",exact:true}).click();await expect(page.getByRole("heading",{name:"Sales Orders",exact:true})).toBeVisible();});
