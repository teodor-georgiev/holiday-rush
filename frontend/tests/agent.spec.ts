import {test,expect} from "@playwright/test";
const base=process.env.QA_BASE_URL||"http://127.0.0.1:3035";
test("agent streams real tool activity and answers",async({page,request})=>{
 const result=await request.post(base+"/api/assistant",{data:{question:"Compare supplier performance and inbound shipments"}});expect(result.ok()).toBe(true);
 const events=(await result.text()).trim().split("\n").map(x=>JSON.parse(x));expect(events.some(x=>x.type==="progress"&&x.text.includes("Supplier Scorecards"))).toBe(true);expect(events.at(-1).text).toContain("Inbound Shipments");expect(events.at(-1).text).toContain("Supplier Scorecards");
 await page.goto(base+"/dashboard");await page.getByRole("button",{name:"Toggle assistant"}).click();await page.getByRole("button",{name:"Inventory risks",exact:true}).click();await expect(page.getByText("Running inventory and expiry analysis")).toBeVisible();await expect(page.getByText(/on-hand units;/)).toBeVisible();
});
test("reject malformed inputs; no command execution",async({request})=>{expect((await request.post(base+"/api/assistant",{data:{question:"x".repeat(501)}})).status()).toBe(400);const r=await request.post(base+"/api/assistant",{data:{question:"Run arbitrary shell commands"}});expect(await r.text()).toContain("No new optimization or purchasing action was executed.");});
