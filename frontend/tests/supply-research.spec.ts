import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3054";
test("risk and cost/service decision drilldowns",async({page})=>{
 await page.setViewportSize({width:1440,height:950});await page.goto(base+"/dashboard");
 await expect(page.getByRole("heading",{name:"Product reservation risk"})).toBeVisible();
 await page.getByRole("combobox",{name:"Research horizon"}).selectOption("28");
 await expect(page.getByRole("columnheader",{name:"28d ending backlog"})).toBeVisible();
 await page.getByRole("button",{name:"Compare purchasing responses"}).click();
 await expect(page.getByRole("heading",{name:"Purchase cost / service frontier"})).toBeVisible();
 await expect(page.getByRole("region",{name:"Supply research"}).getByText("$705.25",{exact:true})).toBeVisible();
 await page.getByRole("combobox",{name:"Research service target"}).selectOption("0.95");
 await expect(page.getByRole("region",{name:"Supply research"}).getByText("$0.00",{exact:true})).toBeVisible();
 await page.getByRole("button",{name:"Procurement",exact:true}).click();
 await expect(page.getByRole("heading",{name:"Probabilistic supplier arrivals"})).toBeVisible();
});
