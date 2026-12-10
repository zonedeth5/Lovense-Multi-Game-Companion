# Local LAN diagnostic GUI. No polling, LAN scan, cloud, or auto-activation.
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Application]::EnableVisualStyles()
$f=New-Object Windows.Forms.Form; $f.Text='Lovense LAN POC'; $f.Size='700,470'; $f.StartPosition='CenterScreen'
$l=New-Object Windows.Forms.Label; $l.Text='Toy LAN IP/hostname:'; $l.Location='15,20'; $l.AutoSize=$true; $f.Controls.Add($l)
$h=New-Object Windows.Forms.TextBox; $h.Location='155,17'; $h.Size='270,24'; $f.Controls.Add($h)
$pl=New-Object Windows.Forms.Label; $pl.Text='HTTPS port:'; $pl.Location='440,20'; $pl.AutoSize=$true; $f.Controls.Add($pl)
$p=New-Object Windows.Forms.TextBox; $p.Location='520,17'; $p.Size='70,24'; $p.Text='30010'; $f.Controls.Add($p)
$log=New-Object Windows.Forms.TextBox; $log.Location='15,120'; $log.Size='650,290'; $log.Multiline=$true; $log.ScrollBars='Vertical'; $log.ReadOnly=$true; $f.Controls.Add($log)
function LogLine($s){$log.AppendText((Get-Date -Format o)+' '+$s+[Environment]::NewLine)}
function SendLocal($obj){$hostName=$h.Text.Trim();$port=0;if(!$hostName -or $hostName -match '[\s/?#@]'){throw 'Enter a bare LAN IP/hostname.'};if(![int]::TryParse($p.Text,[ref]$port) -or $port -lt 1 -or $port -gt 65535){throw 'Invalid HTTPS port.'};$uri='https://'+$hostName+':'+$port+'/command';$handler=New-Object Net.Http.HttpClientHandler;$client=New-Object Net.Http.HttpClient($handler);$client.Timeout=[TimeSpan]::FromSeconds(6);try{$client.DefaultRequestHeaders.Add('X-platform','Local Multi-Game Lovense Companion POC');$body=ConvertTo-Json -Compress $obj;$content=New-Object Net.Http.StringContent($body,[Text.Encoding]::UTF8,'application/json');$response=$client.PostAsync($uri,$content).GetAwaiter().GetResult();$text=$response.Content.ReadAsStringAsync().GetAwaiter().GetResult();LogLine ('HTTP '+[int]$response.StatusCode+' '+$text);LogLine 'HTTP response does not verify physical device behavior.'}finally{$client.Dispose();$handler.Dispose()}}
$get=New-Object Windows.Forms.Button;$get.Text='Get Toys (read-only)';$get.Location='15,65';$get.Size='175,38';$f.Controls.Add($get)
$stop=New-Object Windows.Forms.Button;$stop.Text='Emergency Stop';$stop.Location='205,65';$stop.Size='175,38';$stop.BackColor='MistyRose';$f.Controls.Add($stop)
$get.Add_Click({try{LogLine 'User initiated GetToys.';SendLocal @{command='GetToys'}}catch{LogLine ('FAILED CLOSED: '+$_.Exception.Message)}})
$stop.Add_Click({if([Windows.Forms.MessageBox]::Show('Send explicit Stop now? The documented example may stop all connected toys.','Confirm Stop',[Windows.Forms.MessageBoxButtons]::YesNo,[Windows.Forms.MessageBoxIcon]::Warning) -ne [Windows.Forms.DialogResult]::Yes){LogLine 'Stop cancelled.';return};try{SendLocal @{command='Function';action='Stop';timeSec=0;apiVer=1};LogLine 'Observe toy directly; do not infer physical stop from HTTP response.'}catch{LogLine ('STOP STATE UNCERTAIN: '+$_.Exception.Message)}})
LogLine 'Idle. No request sent. Default TLS certificate validation remains enabled.'
[void]$f.ShowDialog()
