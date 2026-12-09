import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("all analytics modules expose official rows and searchable tables",async({page})=>{
 await page.setViewportSize({width:1440,height:900});await page.goto(base+"/dashboard");
 const modules=[["Sales Orders",3620],["Product Sales",7161],["Outbound Shipments",4204],["Fulfillment Analysis",6625],["Purchase Orders",1510],["Purchasing Analysis",2974],["Inbound Shipments",1777],["Expected Receipts",2786],["Customers",10],["Supplier Scorecards",6],["Locations",17],["Carriers",3],["Demand Plan Details",38]] as const;
 for(const [name,count] of modules){const group=["Sales Orders","Product Sales","Outbound Shipments","Fulfillment Analysis","Customers"].includes(name)?"Sales & fulfillment":["Locations","Carriers"].includes(name)?"Network":name==="Demand Plan Details"?"Planning":"Procurement";await page.getByRole("navigation",{name:"Main navigation"}).getByRole("button",{name:group,exact:true}).click();await page.getByRole("region",{name:"Workspace sections"}).getByRole("button",{name,exact:true}).click();await expect(page.getByRole("heading",{name:name+" records",exact:true})).toBeVisible();await expect(page.getByText(count.toLocaleString("en-US")+" source records",{exact:false})).toBeVisible();}
 await page.getByRole("button",{name:"Sales & fulfillment",exact:true}).click();await page.getByRole("button",{name:"Product Sales",exact:true}).click();
 await page.getByRole("button",{name:"Next",exact:true}).click();await expect(page.getByText("26–50 of 7,161")).toBeVisible();
 await page.getByRole("textbox",{name:"Filter records"}).fill("not-a-real-product-zz");await expect(page.getByText("No matching records.")).toBeVisible();
});
test("mobile analytics navigation and scroll",async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto(base+"/dashboard");await page.getByRole("button",{name:"Open navigation"}).click();await page.getByRole("button",{name:"Network",exact:true}).click();await page.getByRole("button",{name:"Carriers",exact:true}).click();await expect(page.getByRole("heading",{name:"Carriers records"})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
});