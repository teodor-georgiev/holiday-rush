import {test,expect} from "@playwright/test";
test("basket recovery scenarios and direct entry",async({page})=>{
 const base=process.env.QA_BASE_URL||"http://127.0.0.1:3052";await page.goto(base+"/");await expect(page).toHaveURL(/\/dashboard$/);
 await page.getByRole("navigation",{name:"Main navigation"}).getByRole("button",{name:"Planning",exact:true}).click();
 await page.getByRole("button",{name:"Optimization",exact:true}).click();
 await expect(page.getByRole("heading",{name:"Basket recovery & purchasing"})).toBeVisible();
 await expect(page.getByText("288/288",{exact:true})).toBeVisible();await expect(page.getByText("$603.00",{exact:true})).toBeVisible();
 await page.getByLabel("Purchase budget",{exact:true}).selectOption("0");await expect(page.getByText("181/288",{exact:true})).toBeVisible();
 await page.getByLabel("Supplier delay",{exact:true}).selectOption("0");await expect(page.getByText("288/288",{exact:true})).toBeVisible();
 await expect(page.getByRole("button",{name:"Administration",exact:true})).toHaveCount(0);
});
