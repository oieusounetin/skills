param([string]$Name, [double]$Az = -90, [double]$El = 10, [double]$Dist = 11, [string]$Tgt = "(0,0,2.6)", [string]$Shade = "MATERIAL", [int]$Size = 700)
$sp = Split-Path -Parent $MyInvocation.MyCommand.Path
function Send($pl) {
  $c = New-Object System.Net.Sockets.TcpClient("127.0.0.1", 9876); $s = $c.GetStream(); $s.ReadTimeout = 60000
  $b = [Text.Encoding]::UTF8.GetBytes($pl); $s.Write($b,0,$b.Length); $s.Flush()
  $buf = New-Object byte[] 262144; $sb = New-Object Text.StringBuilder
  do { $n = $s.Read($buf,0,$buf.Length); [void]$sb.Append([Text.Encoding]::UTF8.GetString($buf,0,$n)); $ok=$false; try { $r = $sb.ToString() | ConvertFrom-Json; $ok=$true } catch {} } until ($ok -or $n -eq 0)
  $c.Close(); return $r
}
$pre = "import bpy`nns=bpy.app.driver_namespace`nns['v_az']=$Az`nns['v_el']=$El`nns['v_dist']=$Dist`nns['v_tgt']=$Tgt`nns['v_shade']='$Shade'`n" + [IO.File]::ReadAllText("$sp\view.py")
$r = Send (@{ type = "execute_code"; params = @{ code = $pre } } | ConvertTo-Json -Compress)
if ($r.status -ne "success") { $r | ConvertTo-Json -Depth 5 }
$f = "$sp\$Name.png"
$r = Send (@{ type = "get_viewport_screenshot"; params = @{ max_size = $Size; filepath = $f; format = "png" } } | ConvertTo-Json -Compress)
"$($r.status) $f"
