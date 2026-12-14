param([string]$Cmd)
$sp = "<PASTA_SCRIPTS>"
$py = "import bpy`nbpy.app.driver_namespace['np_cmd'] = '$Cmd'`n"
Set-Content -Path "$sp\np_cmd.py" -Value $py -Encoding ascii
& "$sp\bl.ps1" "$sp\np_cmd.py" | Out-Null
& "$sp\bl_long.ps1" "$sp\nz_paint.py"
