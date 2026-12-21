$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$bin = 'C:/Program Files/PostgreSQL/17/bin'
if (!(Test-Path "$bin/initdb.exe")) { throw 'PostgreSQL 17 binaries were not found.' }
foreach ($port in @(55438,55439,55440,59231)) {
    $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
    try { $listener.Start() } catch { throw "QA port $port is already in use." }
    finally { $listener.Stop() }
}
$tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$cluster = Join-Path $tempRoot ("coldchain-test-" + [guid]::NewGuid().ToString('N'))
$started = $false
try {
    New-Item -ItemType Directory -Path $cluster | Out-Null
    Write-Output 'Initializing isolated PostgreSQL...'
    & "$bin/initdb.exe" -D "$cluster/data" -U qa_runner -A trust --encoding=UTF8 --no-locale | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
    Write-Output 'Starting isolated PostgreSQL...'
    & "$bin/pg_ctl.exe" -D "$cluster/data" -l "$cluster/postgres.log" -o '-h 127.0.0.1 -p 55439' -w start
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL startup failed' }
    $started = $true
    $env:PGHOST='127.0.0.1'; $env:PGPORT='55439'; $env:PGUSER='qa_runner'; $env:PGDATABASE='postgres'
    Write-Output 'Preparing QA schema...'
    & "$bin/createdb.exe" coldchain_qa
    if ($LASTEXITCODE -ne 0) { throw 'Database creation failed' }
    $env:PGDATABASE='coldchain_qa'
    & "$bin/psql.exe" -v ON_ERROR_STOP=1 -f "$root/Backend/schema.sql" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Schema failed' }
    Get-ChildItem "$root/Backend/migrations/*.sql" | Sort-Object Name | ForEach-Object {
        & "$bin/psql.exe" -v ON_ERROR_STOP=1 -f $_.FullName | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Migration failed: $($_.Name)" }
    }
    Write-Output 'Running API and browser checks...'
    & node "$PSScriptRoot/run-local-qa.js"
    if ($LASTEXITCODE -ne 0) { throw 'QA runner failed' }
} finally {
    if ($started) {
        & "$bin/pg_ctl.exe" -D "$cluster/data" -m fast -w stop
        if ($LASTEXITCODE -ne 0) { throw 'Temporary PostgreSQL did not stop; cluster retained.' }
    }
    $resolved = [IO.Path]::GetFullPath($cluster)
    if ($resolved.StartsWith($tempRoot, [StringComparison]::OrdinalIgnoreCase) -and
        (Split-Path $resolved -Leaf) -match '^coldchain-test-[a-f0-9]{32}$' -and (Test-Path -LiteralPath $resolved)) {
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }
}
