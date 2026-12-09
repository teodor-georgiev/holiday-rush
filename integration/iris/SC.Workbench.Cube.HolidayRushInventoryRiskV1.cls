/// Warehouse stock eligibility at the December 11 contest snapshot.
Class SC.Workbench.Cube.HolidayRushInventoryRiskV1 Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.ProductInventory, ProcedureBlock ]
{

/// Warehouse stock eligibility at the December 11 contest snapshot.
XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="HolidayRushInventoryRiskV1" displayName="Holiday Rush inventory expiry risk" description="Warehouse stock eligibility at the December 11 contest snapshot." disabled="false" abstract="false" sourceClass="SC.Data.ProductInventory" namedFactNums="false" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false" enableSqlRestrict="false">
  <dimension name="ExpiryD" disabled="false" hasAll="true" allCaption="All ExpiryD" allDisplayName="ExpiryD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Risk" disabled="false" sourceExpression="$select(%source.expirationDate=&quot;&quot;:&quot;UNKNOWN&quot;,$piece(%source.expirationDate,&quot; &quot;,1)]&quot;2027-01-01&quot;:&quot;ELIGIBLE&quot;,1:&quot;RISK&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2">
      </level>
    </hierarchy>
  </dimension>
  <dimension name="ProductD" disabled="false" hasAll="true" allCaption="All ProductD" allDisplayName="ProductD" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Product" disabled="false" sourceProperty="productId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3">
      </level>
    </hierarchy>
  </dimension>
  <measure name="InventoryUnits" disabled="false" sourceProperty="quantity" aggregate="SUM" type="integer" hidden="false" searchable="false">
  </measure>
</cube>
}

Parameter DOMAIN;

}
