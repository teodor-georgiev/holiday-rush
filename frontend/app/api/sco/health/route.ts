import {NextResponse} from "next/server";
import {checkScoHealth} from "../../../../lib/sco-health.mjs";
export const dynamic="force-dynamic";
export async function GET(){return NextResponse.json(await checkScoHealth(),{headers:{"Cache-Control":"no-store"}})}
