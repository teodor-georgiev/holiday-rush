Class HolidayRush.InventoryAPI Extends %CSP.REST
{
Parameter CONTENTTYPE = "application/json";

XData UrlMap
{
<Routes>
<Route Url="/next-lot/:item" Method="GET" Call="GetNextLot"/>
</Routes>
}

ClassMethod FindLot(item As %String, asOf As %String = "2026-12-11") As %DynamicObject
{
    if ($length(item)<1)||($length(item)>128) { quit {"error":"invalid-item"} }
    set day=-1
    try {
        set day=$zdateh(asOf,3)
    } catch ex {
        set day=-1
    }
    if day<0 { quit {"error":"invalid-date"} }
    if $zdate(day,3)'=asOf { quit {"error":"invalid-date"} }
    set cutoff=$zdate(day+21,3)
    set earliest=$zdate(day+22,3)_" 00:00:00"
    set stmt=##class(%SQL.Statement).%New()
    set stmt.%SelectMode=1
    set sc=stmt.%Prepare("SELECT TOP 1 uid,productId,siteLocationId,quantity,quantityUom,COALESCE(quantityReserved,0) AS reserved,expirationDate,lotNumber FROM SC_Data.ProductInventory WHERE productId=? AND siteLocationId=? AND quantity-COALESCE(quantityReserved,0)>0 AND expirationDate>=CAST(? AS TIMESTAMP) ORDER BY expirationDate,uid")
    if $SYSTEM.Status.IsError(sc) { quit {"error":"query-failed"} }
    set rs=stmt.%Execute(item,"LOC-WARE-001",earliest)
    if rs.%SQLCODE<0 { quit {"error":"query-failed"} }
    set data={"item":(item),"asOf":(asOf),"excludedThrough":(cutoff),"warehouse":"LOC-WARE-001"}
    if rs.%Next() {
        set data.lot={"uid":(rs.%Get("uid")),"lotNumber":(rs.%Get("lotNumber")),"expirationDate":(rs.%Get("expirationDate")),"quantity":(+rs.%Get("quantity")),"available":(rs.%Get("quantity")-rs.%Get("reserved")),"uom":(rs.%Get("quantityUom"))}
    } else {
        do data.%Set("lot","","null")
    }
    quit data
}

ClassMethod GetNextLot(item As %String) As %Status
{
    set asOf=$get(%request.Data("asOf",1),"2026-12-11")
    set data=..FindLot(item,asOf)
    if data.%IsDefined("error") {
        set %response.Status=$select(data.error="query-failed":"500 Internal Server Error",1:"400 Bad Request")
    } else {
        set %response.Status="200 OK"
    }
    do %response.SetHeader("Cache-Control","no-store")
    write data.%ToJSON()
    quit $$$OK
}
}
