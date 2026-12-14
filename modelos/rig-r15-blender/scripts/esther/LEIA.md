# Scripts do rig da Esther

Rodam no Blender sem janela: `blender.exe --background --python <script> -- <args>`.
Antes de usar, troque `<PASTA_SAIDA>` pela pasta de trabalho (onde está `Esther_original.glb`).

| Ordem | Script | Faz |
|---|---|---|
| 1 | `es_probe.py` | Importa o .glb, lista cada peça com tamanho no mundo, salva `Esther_import.blend` |
| 2 | `es_rig.py` | Congela, renomeia, centraliza, cria os 21 ossos, escreve os pesos, salva `Esther_Rig.blend` |
| 3 | `es_pose.py` | `-- <blend> <pasta_fotos> [poses]`: poses de teste (andar, bracos, sentar, sentar2, chute) em 4 vistas |
| 3 | `es_zoom.py` | `-- <blend> <saida.png> <pose> <az> <el> <cx> <cy> <cz> <escala> <es_pose.py>`: close de uma pose |
| 4 | `es_export.py` | Coleções de ossos, pose de repouso, exporta `Esther_Rig.fbx` com as opções do Roblox |
| 5 | `es_verify.py` | Reabre o .fbx do zero e confere ossos, malhas, rig, triângulos, altura e um giro de braço |
