Class SC.Data.HolidayRushWeatherReading Extends %Persistent
{
Property uid As %String(MAXLEN=128) [ Required ];
Property warehouseId As %String(MAXLEN=64) [ Required ];
Property issuedAt As %String(MAXLEN=40) [ Required ];
Property forecastAt As %String(MAXLEN=40) [ Required ];
Property relativeHumidity As %Integer(MINVAL=0,MAXVAL=100) [ Required ];
Property highFlag As %Integer(MINVAL=0,MAXVAL=1) [ Required ];
Property dataSource As %String(MAXLEN=80) [ Required ];
Index uidIndex On uid [ Unique ];
}
