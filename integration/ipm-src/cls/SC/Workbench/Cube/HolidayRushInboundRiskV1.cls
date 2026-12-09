/// Shipped inbound records with past estimated arrival at the December 11 contest snapshot.
Class SC.Workbench.Cube.HolidayRushInboundRiskV1 Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.SupplyShipment, ProcedureBlock ]
{

/// Shipped inbound records with past estimated arrival at the December 11 contest snapshot.
XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="HolidayRushInboundRiskV1" displayName="Holiday Rush inbound ETA risk" description="Shipped inbound records with past estimated arrival at the December 11 contest snapshot." disabled="false" abstract="false" sourceClass="SC.Data.SupplyShipment" namedFactNums="false" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false" enableSqlRestrict="false">
  <dimension name="TransitD" disabled="false" hasAll="true" allCaption="All TransitD" allDisplayName="TransitD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Transit" disabled="false" sourceExpression="$select($zconvert(%source.status,&quot;U&quot;)=&quot;SHIPPED&quot;:&quot;SHIPPED&quot;,1:&quot;OTHER&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2">
      </level>
    </hierarchy>
  </dimension>
  <dimension name="EtaD" disabled="false" hasAll="true" allCaption="All EtaD" allDisplayName="EtaD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Eta" disabled="false" sourceExpression="$select(($zconvert(%source.status,&quot;U&quot;)=&quot;SHIPPED&quot;)&amp;($piece(%source.estimatedTimeOfArrival,&quot; &quot;,1)'=&quot;&quot;)&amp;(&quot;2026-12-11&quot;]$piece(%source.estimatedTimeOfArrival,&quot; &quot;,1)):&quot;STALE&quot;,1:&quot;OTHER&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3">
      </level>
    </hierarchy>
  </dimension>
  <dimension name="SupplierD" disabled="false" hasAll="true" allCaption="All SupplierD" allDisplayName="SupplierD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Supplier" disabled="false" sourceProperty="supplierId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="4">
      </level>
    </hierarchy>
  </dimension>
  <measure name="ShipmentCount" disabled="false" sourceExpression="1" aggregate="SUM" type="integer" hidden="false" searchable="false">
  </measure>
</cube>
}

Parameter DOMAIN;

}
