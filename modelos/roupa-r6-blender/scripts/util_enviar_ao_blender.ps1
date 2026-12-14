param([string]$File)
$code = [IO.File]::ReadAllText($File)
$payload = @{ type = "execute_code"; params = @{ code = $code } } | ConvertTo-Json -Compress
$c = New-Object System.Net.Sockets.TcpClient("127.0.0.1", 9876)
$s = $c.GetStream(); $s.ReadTimeout = 900000   # pintura demora: 15 min
$b = [Text.Encoding]::UTF8.GetBytes($payload); $s.Write($b, 0, $b.Length); $s.Flush()
$buf = New-Object byte[] 262144; $sb = New-Object Text.StringBuilder
do { $n = $s.Read($buf, 0, $buf.Length); [void]$sb.Append([Text.Encoding]::UTF8.GetString($buf, 0, $n)); $t = $sb.ToString(); $ok = $false; try { $r = $t | ConvertFrom-Json; $ok = $true } catch {} } until ($ok -or $n -eq 0)
$c.Close()
if ($r.status -eq "success") { $r.result.result } else { $t }
