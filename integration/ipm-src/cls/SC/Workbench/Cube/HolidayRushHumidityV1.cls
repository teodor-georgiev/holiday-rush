/// High humidity hours among ingested outdoor forecasts, by issuance.
Class SC.Workbench.Cube.HolidayRushHumidityV1 Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.HolidayRushWeatherReading, ProcedureBlock ]
{

/// High humidity hours among ingested outdoor forecasts, by issuance.
XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="HolidayRushHumidityV1" displayName="Holiday Rush forecast humidity" description="High humidity hours among ingested outdoor forecasts, by issuance." disabled="false" abstract="false" sourceClass="SC.Data.HolidayRushWeatherReading" namedFactNums="false" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false" enableSqlRestrict="false">
  <dimension name="HighD" disabled="false" hasAll="true" allCaption="All HighD" allDisplayName="HighD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Risk" disabled="false" sourceExpression="$select(%source.highFlag=1:&quot;HIGH&quot;,1:&quot;NORMAL&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2">
      </level>
    </hierarchy>
  </dimension>
  <dimension name="IssuedD" disabled="false" hasAll="true" allCaption="All IssuedD" allDisplayName="IssuedD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Issued" disabled="false" sourceProperty="issuedAt" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3">
      </level>
    </hierarchy>
  </dimension>
  <measure name="ForecastHours" disabled="false" sourceExpression="1" aggregate="SUM" type="integer" hidden="false" searchable="false">
  </measure>
  <measure name="PeakHumidity" disabled="false" sourceProperty="relativeHumidity" aggregate="MAX" type="integer" hidden="false" searchable="false">
  </measure>
</cube>
}

Parameter DOMAIN;

}
