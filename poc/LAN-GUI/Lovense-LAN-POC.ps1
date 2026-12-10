# Local LAN diagnostic GUI. No polling, LAN scan, cloud, or auto-activation.
# Load GUI framework first so initialization errors can be shown without opening a console.
Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
Add-Type -AssemblyName System.Drawing -ErrorAction Stop
# Explicitly load the HTTP assembly before resolving HttpClient types.
$script:HttpReady = $false
try {
    Add-Type -AssemblyName System.Net.Http -ErrorAction Stop
    $null = [System.Net.Http.HttpClient]
    $null = [System.Net.Http.HttpClientHandler]
    $null = [System.Net.Http.StringContent]
    $script:HttpReady = $true
} catch {
    [System.Windows.Forms.MessageBox]::Show(
        "Required .NET HTTP types could not be loaded.`n`n$($_.Exception.GetType().FullName): $($_.Exception.Message)`n`nNo network request was sent. Install/repair a supported Windows .NET Framework, then retry.",
        "Lovense POC - HTTP runtime unavailable",
        [System.Windows.Forms.MessageBoxButtons]::OK,
        [System.Windows.Forms.MessageBoxIcon]::Error
    ) | Out-Null
    throw
}
[System.Windows.Forms.Application]::EnableVisualStyles()
$f=New-Object System.Windows.Forms.Form
$f.Text='Lovense LAN POC - Diagnostic Only'
$f.Size=New-Object System.Drawing.Size(700,470)
$f.StartPosition='CenterScreen'
$l=New-Object System.Windows.Forms.Label; $l.Text='Toy LAN IP/hostname:'; $l.Location=New-Object System.Drawing.Point(15,20); $l.AutoSize=$true; $f.Controls.Add($l)
$h=New-Object System.Windows.Forms.TextBox; $h.Location=New-Object System.Drawing.Point(155,17); $h.Size=New-Object System.Drawing.Size(270,24); $f.Controls.Add($h)
$pl=New-Object System.Windows.Forms.Label; $pl.Text='HTTPS port:'; $pl.Location=New-Object System.Drawing.Point(440,20); $pl.AutoSize=$true; $f.Controls.Add($pl)
$p=New-Object System.Windows.Forms.TextBox; $p.Location=New-Object System.Drawing.Point(520,17); $p.Size=New-Object System.Drawing.Size(70,24); $p.Text='30010'; $f.Controls.Add($p)
$log=New-Object System.Windows.Forms.TextBox; $log.Location=New-Object System.Drawing.Point(15,120); $log.Size=New-Object System.Drawing.Size(650,290); $log.Multiline=$true; $log.ScrollBars='Vertical'; $log.ReadOnly=$true; $f.Controls.Add($log)
function LogLine($s){$log.AppendText((Get-Date -Format o)+' '+$s+[Environment]::NewLine)}
function Get-LocalEndpoint {
    $hostName=$h.Text.Trim(); $port=0
    if(!$hostName -or $hostName -match '[\\s/?#@]'){throw 'Enter a bare LAN IP/hostname.'}
    if(![int]::TryParse($p.Text,[ref]$port) -or $port -lt 1 -or $port -gt 65535){throw 'Invalid HTTPS port.'}
    return ('https://'+$hostName+':'+$port+'/command')
}
function SendLocal($obj){
    if(-not $script:HttpReady){throw 'System.Net.Http was not initialized; refusing network request.'}
    $uri=Get-LocalEndpoint
    $handler=New-Object -TypeName System.Net.Http.HttpClientHandler
    $client=New-Object -TypeName System.Net.Http.HttpClient -ArgumentList $handler
    $client.Timeout=[TimeSpan]::FromSeconds(6)
    try {
        $client.DefaultRequestHeaders.Add('X-platform','Local Multi-Game Lovense Companion POC')
        $body=ConvertTo-Json -Compress $obj
        $content=New-Object -TypeName System.Net.Http.StringContent -ArgumentList @($body,[Text.Encoding]::UTF8,'application/json')
        $response=$client.PostAsync($uri,$content).GetAwaiter().GetResult()
        $text=$response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        LogLine ('HTTP '+[int]$response.StatusCode+'; success='+$response.IsSuccessStatusCode+'; '+$text)
        LogLine 'HTTP response does not verify physical device behavior.'
    } finally {$client.Dispose();$handler.Dispose()}
}
$get=New-Object System.Windows.Forms.Button; $get.Text='Get Toys (read-only)'; $get.Location=New-Object System.Drawing.Point(15,65); $get.Size=New-Object System.Drawing.Size(175,38); $f.Controls.Add($get)
$stop=New-Object System.Windows.Forms.Button; $stop.Text='Emergency Stop'; $stop.Location=New-Object System.Drawing.Point(205,65); $stop.Size=New-Object System.Drawing.Size(175,38); $stop.BackColor=[System.Drawing.Color]::MistyRose; $f.Controls.Add($stop)
$get.Add_Click({try{LogLine 'User initiated GetToys.';SendLocal @{command='GetToys'}}catch{LogLine ('FAILED CLOSED: '+$_.Exception.GetType().FullName+': '+$_.Exception.Message)}})
$stop.Add_Click({if([System.Windows.Forms.MessageBox]::Show('Send explicit Stop now? The documented example may stop all connected toys.','Confirm Stop',[System.Windows.Forms.MessageBoxButtons]::YesNo,[System.Windows.Forms.MessageBoxIcon]::Warning) -ne [System.Windows.Forms.DialogResult]::Yes){LogLine 'Stop cancelled.';return};try{SendLocal @{command='Function';action='Stop';timeSec=0;apiVer=1};LogLine 'Observe toy directly; do not infer physical stop from HTTP response.'}catch{LogLine ('STOP STATE UNCERTAIN: '+$_.Exception.GetType().FullName+': '+$_.Exception.Message)}})
LogLine 'Idle. No request sent. System.Net.Http types loaded successfully.'
LogLine 'Default TLS certificate validation remains enabled.'
[void]$f.ShowDialog()
