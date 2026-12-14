---
name: roupa-r6-blender
description: Como modelar, pôr bones, pintar à mão no Texture Paint e exportar uma roupa para personagem R6 do Roblox no Blender (haori, casaco, capa, quimono, colete), no estilo stylized pintado à mão que o Netin aprovou. Use antes de começar qualquer roupa ou acessório de tecido para R6, quando for pintar textura à mão por script no Blender, quando a roupa precisar balançar com bones/SmartBone, ou quando o Netin reclamar de remendo, borda, "assado", cor ruim, ombro ou forma gorda/quadrada.
---

# Roupa R6 no Blender, pintada à mão

Skill viva. Primeiro modelo feito com ela: **haori estilo Tanjiro, aprovado em 2026-12-14** (diário completo em `referencias/haori-tanjiro-r6.md`, fotos em `exemplos/haori-tanjiro/`). Cada modelo novo ganha uma linha em "Modelos feitos" no fim e, se ensinou algo, uma regra aqui.

As pastas `exemplos/` guardam só fotos de prévia. As texturas pintadas e os arquivos de modelo (`.blend`, `.fbx`, `.obj`) **não** vão para este repositório: ficam só na pasta de entrega de cada modelo.

## 1. Com quem você está falando

- **Netin** (netinho7x). **Fale sempre em português do Brasil, simples, sem jargão.**
- Ele não é modelador: manda captura de tela do que incomoda e espera que você ache a causa.
- Muda de ideia rápido; vale a mensagem mais nova. Antes de montar algo grande em cima de um pedido estranho, faça o mínimo e mostre.
- CAPTCHA / "confirme que é humano" você não clica, nem com o PC liberado. Diga que ele mesmo pode clicar.

## 2. O que ele quer (todas valem)

- **Calma.** Não dizer "pronto" cedo. Foto de perto (ombro, barra, gola, emenda, quina) antes de mostrar. Na pintura, uma camada por vez.
- **Parecer uma peça só:** sem borda, friso, faixa em relevo, degrau, vinco, nem "remendo" (lugar onde o padrão ou a luz mudam de repente).
- **Não pode ficar quadrado nem gordo.** Ombro baixo, manga justa.
- **Barra reta**, mas um pouco afastada do corpo para o tecido ter espaço.
- **Bones para mexer de verdade**, e ele quer **ver mexendo** (deixe uma animação de teste tocando no Blender).
- **Pintado à mão no Texture Paint**, cor viva, cartoon e fofo. Identidade: artstation.com/tariqdkf (low-poly stylized hand-painted: luz quente em cima, sombra fria embaixo, fio de luz nas bordas, pincelada visível).
- **Nada de textura gerada por código** (numpy etc.) e nada de cara "assada" (sombra suja por multiplicar, o mesmo brilho repetido em cada quadrado, verde neon).
- **Ser desenrolado:** UV, topologia, revisão e otimização sem ele pedir. Mas **não estragar o que ele já aprovou**: retoque com máscara, não refaça o resto.

## 3. Ferramentas e conexão

- Blender 5.x com o addon MCP na porta 9876. `scripts/util_enviar_ao_blender.ps1 arquivo.py` manda um script e devolve o print. O `python` do PATH no PC dele é o atalho da Store: não use.
- Os scripts usam `bpy.app.driver_namespace["haori_dir"]` = pasta de saída. Defina de novo depois de reabrir o Blender. Salve o .blend cedo.
- Rig de referência: R6IK.blend. **Nunca zere nem troque `rotation_mode` dos ossos do rig** (`util_restaurar_pose_r6.py` conserta; defina `driver_namespace["r6_rig_path"]`).
- Escala: 1 unidade = 1 stud. Torso x ±1, y ±0,5, z 2..4; braços x ±1..±2. O rig olha para +Y.

## 4. Fluxo, em ordem

`1_gerar_haori.py` → `2_pintar_a_mao.py` (`util_pintar_camada.ps1 -Cmd "setup"`, depois `-Cmd "paint <camada> ..."` uma camada por vez, foto entre elas) → `util_achar_buraco_na_pintura.py` + `util_retocar_buraco.py` → `util_limpar_mascaras.py` → `3_margem_do_atlas.py` → `4_conferir_pintura.py` → `util_animacao_vento.py` → `util_animacao_desligar.py` → `5_auditar.py` → `6_exportar.py` → `util_animacao_ligar.py` → `7_salvar.py`.

Mudou forma ou UV: repinte tudo (a textura depende do atlas). Fotos: `util_vista.py` (Solid + luz Flat + cor Texture, sem contorno de objeto = cor verdadeira) e o screenshot do viewport do MCP.

## 5. Modelagem (o que funciona)

- **R6 não deforma malha:** a roupa são peças rígidas, uma por membro (corpo no Torso, manga em cada braço). Para parecer uma só, **na emenda as duas peças são a mesma superfície** (parede do corpo em x = 1,01 dentro do braço, parede da manga em x = 0,99 dentro do torso, teto do ombro com as mesmas amostras nas duas).
- **O padrão mora no "espaço do tecido"** (UV `Padrao`, 1 unidade = 1 quadrado), não no 3D nem no atlas. Escolha o tamanho do quadrado para meia volta dar número inteiro de quadrados e a barra/punho terminarem numa fileira. Isso acabou com os remendos.
- **Duas UVs:** `UVMap` = atlas que vai para o Roblox; `Padrao` = para planejar a pintura.
- Espessura com `Solidify` para dentro (o Roblox não desenha o verso da face).
- Paredes retas; abaixo do peito abrir em **linha reta** um pouco (~0,085) para dar folga. Sem onda, sem curvar a barra para dentro.
- Fileiras igualmente espaçadas (~0,26 stud) para dobrar bem com os bones.

## 6. Bones

- Uma armadura por peça, filha da malha do membro: `Base` + correntes que **pendem de baixo do peito até a borda** (haori: corpo 11 correntes de 5 ossos, manga 4 de 4).
- Pesos por altura e posição em volta, máximo 4 por vértice, todos com peso, ombro/gola 100% na `Base`.
- Animação de teste "Vento" (`util_animacao_vento.py`): cada corrente gira só para fora, onda correndo em volta; o lado da manga colado ao corpo não mexe. **Exporte sempre na pose de descanso** (desligue a animação antes; o exportador recusa pose fora do descanso).

## 7. Pintura à mão por script

Toda marca é uma pincelada do pincel do Texture Paint (`bpy.ops.paint.image_paint(stroke=...)`) na vista 3D; o script só decide por onde o pincel passa. As pinceladas são planejadas no espaço do tecido, **a mesma lista para todas as peças e espelhada**, então o tom continua igual na emenda.

Receita que foi aprovada (camadas do haori; troque a paleta para outra roupa):

1. luz quente larga e fraca no ombro/peito → 2. sombra fria para a barra e os punhos → 3. dobras em cunha (nascem finas em cima, abrem até a barra) → 4. vinco escuro num lado → 5. crista clara → 6. **estampa opaca por cima de tudo** → 7. luz azulada somada nos escuros perto do ombro → 8. fio de luz fino nas bordas → 9. forro → 10+. retoques por dentro de máscara.

Regras que vieram de bronca:

- Luz e sombra são **outra cor pintada por cima** (mistura normal, pincel macio), **nunca multiplicar**.
- A luz é da **roupa inteira** (clara em cima, escura embaixo), nunca um efeito repetido em cada quadrado.
- Pinte o tecido liso primeiro e a estampa opaca depois: nada suja a estampa e não precisa de máscara.
- Dobra boa = forma grande em cunha + um lado nítido + crista clara. Linha fina ondulada parece minhoca.
- Teto do ombro: **demão lisa na cor do peito**, luz só no meio da crista, pretos na mesma cor dos de baixo. Listra de passada ou beirada mais escura no ombro parece emenda.
- Paleta do haori (sRGB): verde (40,198,124), luz (146,238,142), sombra (14,150,128), sombra funda (8,108,116), preto-azulado (20,20,32), forro (10,104,92). Verde (24,208,104) é neon demais.

Pegadinhas do pincel (Blender 5.2):

- `image_paint.unified_paint_settings` (não fica mais em `tool_settings`); o ponto de `stroke` não tem `pen_flip`; `brush.color` é linear, `pixels` de imagem 8 bits já é sRGB.
- **Cada ponto de `stroke` é um toque; o Blender não preenche o meio.** Reamostre a cada ~20% do tamanho do pincel, senão sai pontilhado e serrilhado.
- Pressão não muda o tamanho por script; o campo `size` de cada ponto muda.
- **Ligue `use_normal_falloff`** (60° pincel duro, 30° macio), senão a tinta escorre em faces vistas de raspão ("presas" pretas).
- Pincel duro: várias vistas (4 lados, cima, cantos e diagonais de 45° de cima para beiradas do teto), cada trecho na vista que o enxerga melhor. Pincel macio: 5 vistas que se sobrepõem.
- Cada pincelada no seu próprio `temp_override` (`redraw_timer` no mesmo override quebra o próximo `image_paint`).
- **Máscara (stencil) = fita crepe para retocar sem mexer no resto.** No 5.2 o **branco protege**; com `invert_stencil = True` o branco libera. UV da máscara: `mesh.uv_layer_stencil_index` = `UVMap`. Apague as imagens de máscara antes de salvar.
- Face torta pode ficar sem tinta: procure texels com a cor base intocada e retoque de frente para a face.
- No modo Solid o contorno de objeto aparece como linha na emenda: não é a textura.
- PowerShell 5 `Set-Content -Encoding utf8` põe BOM e o Blender recusa o .py; edite com sed ou leia com `utf-8-sig`.
- **Visibilidade por peça:** antes de cada ponto da pincelada, um raio (BVH da própria peça) confere se nada da mesma peça está na frente. Sem isso, a tinta atravessa uma mecha ou dobra e suja a de trás. Tape falhas de 1 a 2 pontos depois, senão a linha sai picotada.
- **Fita crepe por faces:** quando várias partes dividem a textura (tira, sola, ponta do bambu), selecione só as faces daquela parte e ligue `use_paint_mask` durante a camada.
- **Pincelada que dá a volta (tubo, perneira):** passe o período da volta para o pintor e estenda a linha um pouco além da emenda, senão fica um buraco na emenda.

## 8. Conferir antes de mostrar

- `4_conferir_pintura.py`: estampa vazando ou faltando, texel por texel (meta: 0 vazando).
- `5_auditar.py`: malha fechada, quads, normais, escala, UV em 0..1, ilhas sem sobrepor, densidade uniforme entre peças, pele ≤ 4 ossos, pose em descanso (haori: 49/49).
- `util_revisar_topologia.py`: quads tortos, faces finas, estiramento do padrão.
- **Triângulos:** meta < 10 mil por peça (o Roblox aceita até 20 mil). Haori: 5.684 no total. Só otimize se precisar e **nunca tirando fileiras que os bones usam**.
- `3_margem_do_atlas.py` estica a cor da borda 16 px para fora das ilhas (senão o fundo vaza de longe). É acabamento técnico, fora do desenho.
- **Ilha maior que a textura:** o empacotador tem que recusar (senão ela dá a volta e cobre outra ilha). Rode a checagem de UV em 0..1 depois de gerar.
- **Antes de caçar defeito, pinte o boneco de teste cor de pele** (`nz_skin_dummy.py`): as cores dele aparecem pelas frestas e parecem tinta errada. E o Netin não aceita nada do rig aparecendo.
- **Quina reta do corpo x quina redonda da roupa:** a distância do centro da curva até a quina do corpo tem que ser menor que (raio − espessura), senão a quina fura o pano. Rode o teste de frestas por raio (`nz_expo2.py`); a meta é 0.
- **Mega conferência:** frestas por raio + peças entrando (`nz_clip3.py`) + 22 fotos com faces do avesso escondidas (`mega.ps1`), olhando foto por foto.
- **Atravessamento:** teste com BVH se uma peça entra na outra (cabelo na gola, cordão na cabeça) e no quadro parado (pare o play antes de trocar de quadro).

## 9. Exportar para o Roblox

- OBJ por peça (frente −Z, cima Y), FBX junto e FBX com bones por peça (para SmartBone), `haori_info.json` com tamanhos e offsets, `EquiparHaori.luau` que solda cada peça no membro com o offset medido (centro da peça − centro do membro).
- **Ainda não testado no Roblox Studio** (diga isso ao Netin, não finja): importação, escala do FBX 0,01, FBX com bones, SmartBone, offsets do Luau.

## 10. Para uma roupa nova

**Não mude o tamanho de uma peça já aprovada** (o haori da Nezuko ficou grande e foi rejeitado). Para um personagem com várias peças, use o pintor de vários jobs em `scripts/nezuko/` (uma textura por grupo de peças).

Copie os scripts, renomeie as peças e ajuste no `1_gerar_haori.py` as medidas (largura, profundidade, alturas da barra e do punho, tamanho do quadrado da estampa) e no `2_pintar_a_mao.py` a paleta, a estampa e o plano de dobras. Mantenha as ideias das seções 5 a 8; elas não são do haori, são do R6.

## Modelos feitos

| Data | Modelo | Estado | Onde |
|---|---|---|---|
| 2026-12-14 | Haori estilo Tanjiro (xadrez verde/preto), 3 peças, 90 bones, 5.684 tris | **Aprovado** (v7.1, depois de repintar o topo dos ombros) | `referencias/haori-tanjiro-r6.md`, `exemplos/haori-tanjiro/` |
| 2026-12-14 | Roupa rosa da Nezuko: quimono asanoha com mangas próprias, obi xadrez, saia em 2 abas, mais o bambu pintado como desenho de criança (7 peças). Cabelo, haori, perneiras e sandálias foram cortados a pedido | **Aprovado** pelo Netin ("esse modelo está aprovado") | `referencias/nezuko-r6.md`, `exemplos/nezuko/`, `scripts/nezuko/` |
