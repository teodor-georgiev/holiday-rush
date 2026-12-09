import {readNativeSupplierKpi} from "../../../../lib/sco-kpi.mjs";
export const dynamic="force-dynamic";
export async function GET(){return Response.json(await readNativeSupplierKpi(),{headers:{"Cache-Control":"no-store"}});}
