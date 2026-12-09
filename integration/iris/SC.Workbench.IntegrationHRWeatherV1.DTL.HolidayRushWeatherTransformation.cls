Class SC.Workbench.IntegrationHRWeatherV1.DTL.HolidayRushWeatherTransformation Extends Ens.DataTransformDTL
{

Parameter IGNOREMISSINGSOURCE = 1;

Parameter REPORTERRORS = 1;

XData DTL [ XMLNamespace = "http://www.intersystems.com/dtl" ]
{
<transform sourceClass='SC.Workbench.IntegrationHRWeatherV1.Message.HolidayRushWeatherRequest' targetClass='SC.Data.HolidayRushWeatherReading' create='existing' language='objectscript' >
<assign value='source.uid' property='target.uid' action='set' />
<assign value='source.warehouseId' property='target.warehouseId' action='set' />
<assign value='source.issuedAt' property='target.issuedAt' action='set' />
<assign value='source.forecastAt' property='target.forecastAt' action='set' />
<assign value='source.relativeHumidity' property='target.relativeHumidity' action='set' />
<assign value='source.highFlag' property='target.highFlag' action='set' />
<assign value='source.dataSource' property='target.dataSource' action='set' />
</transform>
}

}
