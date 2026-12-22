# Run as the Windows user who owns the pinned SSH identity and backup directory.
$ErrorActionPreference = 'Stop'
$base = Join-Path $env:LOCALAPPDATA 'RelayNDR\production'
$client = Join-Path $env:WINDIR 'System32\OpenSSH'
if (Test-Path "$env:WINDIR\Sysnative\OpenSSH") { $client = "$env:WINDIR\Sysnative\OpenSSH" }
$target = 'relay-deploy@172.105.40.196'
$options = @('-F','none','-o','IdentitiesOnly=yes','-o','StrictHostKeyChecking=yes',
    '-o','UpdateHostKeys=no','-o','BatchMode=yes','-o','ConnectTimeout=10',
    '-i',"$HOME\.ssh\relay_ndr")
$remote = '/var/backups/relay'
if (!(Test-Path -LiteralPath "$base\recovery.dpapi")) { throw 'Missing backup profile' }
$stamps = @(& "$client\ssh.exe" @options $target "cd $remote && ls -1 */complete")
if ($LASTEXITCODE -ne 0 -or !$stamps.Count) { throw 'Cannot list completed backups' }
foreach ($entry in $stamps) {
    if ($entry -cnotmatch '^([0-9]{8}T[0-9]{6}Z)/complete$') { throw 'Unexpected snapshot name' }
    $stamp = $Matches[1]
    $dest = Join-Path $base $stamp
    if (Test-Path -LiteralPath "$dest\verified") { continue }
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
    $files = @('db.cms','evaluator-db.cms','release')
    $sources = @($files + 'SHA256SUMS' | ForEach-Object { $target + ':' + $remote + '/' + $stamp + '/' + $_ })
    & "$client\scp.exe" -q @options @sources $dest
    if ($LASTEXITCODE -ne 0) { throw 'Backup pull failed' }
    $checks = Get-Content -LiteralPath "$dest\SHA256SUMS"
    foreach ($name in $files) {
        $digest = (Get-FileHash -LiteralPath "$dest\$name" -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($checks -cnotcontains "$digest  $name") { throw 'Backup checksum mismatch' }
    }
    New-Item -ItemType File -Path "$dest\verified" | Out-Null
    Write-Output "Verified encrypted pair $stamp"
}
$latest = [DateTime]::ParseExact($stamp,'yyyyMMddTHHmmssZ',[cultureinfo]::InvariantCulture,
    [Globalization.DateTimeStyles]::AdjustToUniversal)
if ($latest -lt [DateTime]::UtcNow.AddHours(-30)) { throw 'Off-server backup is stale' }
