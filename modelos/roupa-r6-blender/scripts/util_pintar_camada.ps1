param([string]$Cmd = "list")
$sp = Split-Path -Parent $MyInvocation.MyCommand.Path
$f = ($sp -replace '\\', '/') + "/2_pintar_a_mao.py"
$tmp = "$sp\hp_tmp.py"
@"
import bpy
bpy.app.driver_namespace["hp_cmd"] = "$Cmd"
exec(compile(open(r"$f", encoding="utf-8-sig").read(), "2_pintar_a_mao", "exec"))
"@ | Set-Content -Encoding utf8 $tmp
((& "$sp\util_enviar_ao_blender.ps1" $tmp) -join "`n") -split "`n" | Where-Object { $_ -cmatch "^(SETUP|CAMADA|ERROR|camadas)" -or $_ -cmatch "Traceback|Error|File " }
((& "$sp\util_enviar_ao_blender.ps1" "$sp\4_conferir_pintura.py") -join "`n") -split "`n" | Where-Object { $_ -cmatch "^(QA| )" }
