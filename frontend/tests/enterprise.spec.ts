import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("enterprise grid sorts and exports actual records",async({page})=>{
 await page.setViewportSize({width:1440,height:900});await page.goto(base+"/dashboard");await page.getByRole("button",{name:"Sales & fulfillment",exact:true}).click();
 await expect(page.locator(".ag-root")).toBeVisible();await page.getByRole("columnheader",{name:"Order value"}).click();
 const first=page.getByRole("grid").getByRole("row").nth(1).getByRole("gridcell").nth(5);await expect(first).toBeVisible();
 const a=await first.textContent();await page.getByRole("columnheader",{name:"Order value"}).click();await expect(first).not.toHaveText(a||"");
 const pending=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV"}).click();const download=await pending;expect(download.suggestedFilename()).toBe("sales-orders.csv");
 await expect(page.getByRole("img",{name:"Order status"})).toBeVisible();await expect(page.locator('canvas')).not.toHaveCount(0);
});
test("network graph uses observed routes and interactive nodes",async({page})=>{
 await page.setViewportSize({width:1440,height:900});await page.goto(base+"/dashboard");await page.getByRole("button",{name:"Network",exact:true}).click();
 await expect(page.getByRole("heading",{name:"Supply chain shipment network"})).toBeVisible();
 await expect(page.getByText(/17 locations · 16 observed routes · 5,981 shipment records/)).toBeVisible();
 await expect(page.locator(".react-flow__node")).toHaveCount(17);await expect(page.locator(".react-flow__edge")).toHaveCount(16);
 await page.locator('.react-flow__node').filter({hasText:"CrunchCo Distribution Center"}).click();await expect(page.getByRole("status").filter({hasText:"5,981 connected shipments"})).toBeVisible();
});
