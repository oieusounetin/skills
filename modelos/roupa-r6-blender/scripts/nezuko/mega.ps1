$sp = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Content -Path "$sp\cull_on.py" -Value "import bpy`nbpy.app.driver_namespace['v_cull'] = True`nbpy.app.driver_namespace['v_ct'] = 'TEXTURE'`nbpy.app.driver_namespace['v_light'] = 'STUDIO'`n" -Encoding ascii
& "$sp\bl.ps1" "$sp\cull_on.py" | Out-Null
$L = @(
 @("M01", 90, 6, 7, "(0,0,2.8)"), @("M02", 45, 6, 7, "(0,0,2.8)"), @("M03", 0, 6, 7, "(0,0,2.8)"), @("M04", -45, 6, 7, "(0,0,2.8)"),
 @("M05", -90, 6, 7, "(0,0,2.8)"), @("M06", -135, 6, 7, "(0,0,2.8)"), @("M07", 180, 6, 7, "(0,0,2.8)"), @("M08", 135, 6, 7, "(0,0,2.8)"),
 @("M09", 60, 55, 5, "(0,0,3.4)"), @("M10", -120, 55, 5, "(0,0,3.4)"), @("M11", 30, -15, 6, "(0,0,2.4)"), @("M12", -150, -15, 6, "(0,0,2.4)"),
 @("M13", 30, 30, 2.6, "(1.4,0,3.8)"), @("M14", 150, 30, 2.6, "(-1.4,0,3.8)"), @("M15", 60, -20, 2.4, "(1.5,0,2.2)"), @("M16", -60, -20, 2.4, "(1.5,0,2.2)"),
 @("M17", 90, 3, 2.6, "(0,0.5,2.9)"), @("M18", -90, 3, 2.6, "(0,-0.5,2.6)"), @("M19", 90, 0, 2.6, "(0,0.5,1.0)"), @("M20", 20, 5, 2.2, "(1.0,0.4,2.0)"),
 @("M21", 160, 5, 2.2, "(-1.0,0.4,2.0)"), @("M22", -90, 10, 1.8, "(0,0,4.4)")
)
foreach ($s in $L) { & "$sp\shot.ps1" -Name $s[0] -Az $s[1] -El $s[2] -Dist $s[3] -Tgt $s[4] -Size 640 -Shade SOLID | Out-Null }
Set-Content -Path "$sp\cull_off.py" -Value "import bpy`nbpy.app.driver_namespace['v_cull'] = False`nbpy.app.driver_namespace['v_light'] = 'FLAT'`n" -Encoding ascii
& "$sp\bl.ps1" "$sp\cull_off.py" | Out-Null
"MEGA ok"
