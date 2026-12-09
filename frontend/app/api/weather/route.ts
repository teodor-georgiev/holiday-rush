import {NextResponse} from "next/server";
export const revalidate=900;
const headers={"User-Agent":"HolidayRushDemo (https://holiday-rush-iota.vercel.app)","Accept":"application/geo+json"};
async function get(url:string){const r=await fetch(url,{headers,next:{revalidate:900},signal:AbortSignal.timeout(7000)});if(!r.ok)throw Error("weather upstream unavailable");return r.json()}
export async function GET(){try{
const point=await get("https://api.weather.gov/points/40.2641,-76.7954");
const hourly=point.properties.forecastHourly;if(typeof hourly!=="string"||!hourly.startsWith("https://api.weather.gov/"))throw Error("invalid forecast endpoint");
const forecast=await get(hourly);
const hours=forecast.properties.periods.filter((x:any)=>typeof x.relativeHumidity?.value==="number"&&x.relativeHumidity.value>=0&&x.relativeHumidity.value<=100).slice(0,24).map((x:any)=>({time:x.startTime,humidity:x.relativeHumidity.value,temperature:x.temperature,unit:x.temperatureUnit,condition:x.shortForecast}));
if(!hours.length)throw Error("no humidity data");
return NextResponse.json({source:"US National Weather Service",location:"Harrisburg, PA",issued:forecast.properties.updateTime||forecast.properties.generatedAt,threshold:80,hours},{headers:{"Cache-Control":"public, s-maxage=900, stale-while-revalidate=300"}});
}catch{return NextResponse.json({error:"Weather service temporarily unavailable"},{status:503,headers:{"Cache-Control":"no-store"}})}}
