param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^COM\d+$')]
    [string]$PortName,

    [ValidateRange(300, 2000000)]
    [int]$BaudRate = 9600,

    [double]$TemperatureOffset = -20,

    [string]$ApiUrl = 'https://cold-chain-telemetry-system-1.onrender.com/api/integrations/arduino/telemetry',

    [string]$DeviceToken = $env:ARDUINO_DEVICE_TOKEN
)

$ErrorActionPreference = 'Stop'
$apiToken = $env:ARDUINO_INGEST_TOKEN
if ([string]::IsNullOrWhiteSpace($apiToken)) {
    $secureToken = Read-Host 'Enter ARDUINO_INGEST_TOKEN' -AsSecureString
    $tokenPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
    try {
        $apiToken = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($tokenPointer)
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($tokenPointer)
    }
    if ([string]::IsNullOrWhiteSpace($apiToken)) { throw 'Arduino API token cannot be empty.' }
}

$serial = [System.IO.Ports.SerialPort]::new($PortName, $BaudRate, [System.IO.Ports.Parity]::None, 8, [System.IO.Ports.StopBits]::One)
$serial.NewLine = "`n"
$serial.ReadTimeout = 1000
$serial.DtrEnable = $false
$serial.RtsEnable = $false

try {
    $serial.Open()
    Write-Host "Arduino USB bridge connected to $PortName at $BaudRate baud. Press Ctrl+C to stop."

    while ($true) {
        try {
            $line = $serial.ReadLine().Trim()
        } catch [System.TimeoutException] {
            continue
        }
        if ([string]::IsNullOrWhiteSpace($line)) { continue }

        $stage = 'JSON'
        try {
            $packet = $line | ConvertFrom-Json
            if ($packet -isnot [pscustomobject]) { throw 'Expected a JSON object.' }
            $temperatureProperty = $packet.PSObject.Properties['temperature']
            if (-not $temperatureProperty) { $temperatureProperty = $packet.PSObject.Properties['temp'] }
            if (-not $temperatureProperty) { throw 'Missing temperature.' }

            $stage = 'VALUE'
            if ($null -eq $temperatureProperty.Value) { throw 'Missing numeric temperature.' }
            $rawTemperature = [double]$temperatureProperty.Value
            $temperature = [Math]::Round($rawTemperature + $TemperatureOffset, 2)
            if ($temperature -lt -100 -or $temperature -gt 100) { throw 'Corrected temperature is outside the accepted -100..100°C range.' }
            $humidityProperty = $packet.PSObject.Properties['humidity']
            $humidity = if ($humidityProperty -and $null -ne $humidityProperty.Value) { [double]$humidityProperty.Value } else { 0 }
            $body = @{ temperature = $temperature; humidity = $humidity }
            $batteryProperty = $packet.PSObject.Properties['battery_percent']
            if ($batteryProperty -and $null -ne $batteryProperty.Value) { $body.battery_percent = [double]$batteryProperty.Value }
            $speedProperty = $packet.PSObject.Properties['speed_kmh']
            if ($speedProperty -and $null -ne $speedProperty.Value) { $body.speed_kmh = [double]$speedProperty.Value }
            if (-not [string]::IsNullOrWhiteSpace($DeviceToken)) { $body.device_token = $DeviceToken }

            $stage = 'HTTP'
            $response = Invoke-RestMethod -Uri $ApiUrl -Method Post -Headers @{ 'x-arduino-token' = $apiToken } `
                -ContentType 'application/json' -Body ($body | ConvertTo-Json -Compress) -TimeoutSec 10
            if (-not $response.success) { throw 'Cold Chain did not accept the telemetry packet.' }
            $batteryText = if ($null -ne $body.battery_percent) { "{0}% battery" -f $body.battery_percent } else { "battery unavailable" }
            $speedText = if ($null -ne $body.speed_kmh) { "{0} km/h" -f $body.speed_kmh } else { "speed unavailable" }
            Write-Host ("Stored telemetry: {0} °C (raw {1} °C, offset {2} °C), {3}% RH, {4}, {5}" -f $temperature, $rawTemperature, $TemperatureOffset, $humidity, $batteryText, $speedText)
        } catch {
            if ($stage -eq 'JSON') {
                Write-Warning 'Invalid serial packet. Send one JSON object per line with a numeric temperature or temp field; check baud rate.'
            } elseif ($stage -eq 'VALUE') {
                Write-Warning 'Invalid temperature value. Check the sensor reading and calibration; the corrected value must be between -100 and 100 C.'
            } else {
                $status = $null
                if ($_.Exception.Response) {
                    try { $status = [int]$_.Exception.Response.StatusCode } catch { }
                }
                if ($null -ne $status) {
                    Write-Warning ("Cold Chain rejected the packet (HTTP {0}). Check token, device configuration and backend logs." -f $status)
                } else {
                    Write-Warning 'Could not submit telemetry. Check API URL, network, Render service and backend logs.'
                }
            }
        }
    }
} finally {
    if ($serial.IsOpen) { $serial.Close() }
    $serial.Dispose()
}
