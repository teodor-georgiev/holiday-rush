import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("seven workspaces and complete dataset coverage",async({page})=>{
 await page.goto(base+"/dashboard");await expect(page.getByRole("navigation",{name:"Main navigation"}).getByRole("button")).toHaveCount(7);
 await page.getByText("Dataset coverage · 17 files / 30,938 records",{exact:true}).click();await expect(page.getByRole("heading",{name:"Dataset & planning horizon"})).toBeVisible();
 await page.getByText("Explore all source files and date ranges").click();
 await expect(page.locator(".dataset-overview tbody tr")).toHaveCount(17);
 await expect(page.getByText("salesOrderLines.csv",{exact:true})).toBeVisible();
 await page.getByRole("textbox",{name:"Search navigation"}).fill("carrier");await page.getByRole("button",{name:"Carriers",exact:true}).click();await expect(page.getByRole("heading",{name:"Carriers",exact:true})).toBeVisible();
});