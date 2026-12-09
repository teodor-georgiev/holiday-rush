Class SC.Workbench.IntegrationHRWeatherV1.BS.HolidayRushWeatherService Extends Ens.BusinessService
{

Parameter ADAPTER = "EnsLib.File.InboundAdapter";

Method OnInit() As %Status
{
    Set ..Adapter.FilePath = "/external/holiday-rush-weather/inbox/"
    Set ..Adapter.FileSpec = "*.csv"
    Set ..Adapter.DeleteFromServer = 0
    Quit $$$OK
}

Method OnProcessInput(pInput As %FileCharacterStream, Output pOutput As %RegisteredObject) As %Status
{
    Set tSC = $$$OK
    Set tResponse = ""
    Set tOk = 0, tFailed = 0
    Set tBatch = ..WorkbenchBatchBegin(pInput)
    Try {
        Set pInput.LineTerminator = $Char(10)
        While 'pInput.AtEnd {
            Set tLine = $ZStrip(pInput.ReadLine(), "<>WC")
            Continue:tLine=""
            If '$Data(tHeaderMap) {
                For i=1:1:$Length(tLine, ",") {
                    Set tCol = $ZStrip($Piece(tLine, ",", i), "<>WC")
                    Set:tCol'="" tHeaderMap(tCol) = i
                }
                If '$Data(tHeaderMap("uid")) { Set tSC = $$$ERROR($$$GeneralError, "column 'uid' not found in header")  Quit }
                If '$Data(tHeaderMap("warehouseId")) { Set tSC = $$$ERROR($$$GeneralError, "column 'warehouseId' not found in header")  Quit }
                If '$Data(tHeaderMap("issuedAt")) { Set tSC = $$$ERROR($$$GeneralError, "column 'issuedAt' not found in header")  Quit }
                If '$Data(tHeaderMap("forecastAt")) { Set tSC = $$$ERROR($$$GeneralError, "column 'forecastAt' not found in header")  Quit }
                If '$Data(tHeaderMap("relativeHumidity")) { Set tSC = $$$ERROR($$$GeneralError, "column 'relativeHumidity' not found in header")  Quit }
                If '$Data(tHeaderMap("highFlag")) { Set tSC = $$$ERROR($$$GeneralError, "column 'highFlag' not found in header")  Quit }
                If '$Data(tHeaderMap("dataSource")) { Set tSC = $$$ERROR($$$GeneralError, "column 'dataSource' not found in header")  Quit }
                Continue
            }
            Set tRequest = ##class(SC.Workbench.IntegrationHRWeatherV1.Message.HolidayRushWeatherRequest).%New()
            Set tRequest.uid = $ZStrip($Piece(tLine, ",", tHeaderMap("uid")), "<>WC")
            Set tRequest.warehouseId = $ZStrip($Piece(tLine, ",", tHeaderMap("warehouseId")), "<>WC")
            Set tRequest.issuedAt = $ZStrip($Piece(tLine, ",", tHeaderMap("issuedAt")), "<>WC")
            Set tRequest.forecastAt = $ZStrip($Piece(tLine, ",", tHeaderMap("forecastAt")), "<>WC")
            Set tRequest.relativeHumidity = $ZStrip($Piece(tLine, ",", tHeaderMap("relativeHumidity")), "<>WC")
            Set tRequest.highFlag = $ZStrip($Piece(tLine, ",", tHeaderMap("highFlag")), "<>WC")
            Set tRequest.dataSource = $ZStrip($Piece(tLine, ",", tHeaderMap("dataSource")), "<>WC")
            Set tSC = ..SendRequestSync("SC.Workbench.IntegrationHRWeatherV1.BP.HolidayRushWeatherProcess", tRequest, .tResponse)
            If $$$ISOK(tSC) { Set tOk = tOk + 1 } Else { Set tFailed = tFailed + 1 }
            Quit:$$$ISERR(tSC)
        }
        Set:($IsObject(tResponse)) pOutput = tResponse
    } Catch ex {
        Set tSC = ex.AsStatus()
    }
    Do ..WorkbenchBatchEnd(tBatch, tOk, tFailed, tSC)
    Quit tSC
}

/// SCO Workbench batch marker: start one batch row for this file (nothing when the Workbench system classes are absent).
Method WorkbenchBatchBegin(pInput As %RegisteredObject) As %RegisteredObject
{
    Set tBatch = ""
    Try {
        If ##class(%Dictionary.CompiledClass).%ExistsId("SC.Workbench.Integration.Batch") {
            Set tBatch = $ClassMethod("SC.Workbench.Integration.Batch", "Begin", "HRWeatherV1", ..%ConfigName, ..WorkbenchBatchSource(pInput))
        }
    } Catch {
        Set tBatch = ""
    }
    Quit tBatch
}

/// SCO Workbench batch marker: finish the batch (complete or failed, with its counts). Never fails the load.
Method WorkbenchBatchEnd(pBatch As %RegisteredObject, pOk As %Integer, pFailed As %Integer, pStatus As %Status)
{
    Try {
        Do:$IsObject(pBatch) pBatch.End(pOk, pFailed, pStatus)
    } Catch {
        Set pBatch = ""
    }
}

/// The file name of this input: File streams carry Filename, FTP/SFTP streams Attributes("Filename"), S3 inputs Name.
ClassMethod WorkbenchBatchSource(pInput As %RegisteredObject) As %String
{
    Set tName = ""
    Try {
        Set tName = $Get(pInput.Attributes("Filename"))
    } Catch {
        Set tName = ""
    }
    If tName = "" {
        Try {
            Set tName = $Property(pInput, "Filename")
        } Catch {
            Set tName = ""
        }
    }
    If tName = "" {
        Try {
            Set tName = $Property(pInput, "Name")
        } Catch {
            Set tName = ""
        }
    }
    Quit tName
}

}
