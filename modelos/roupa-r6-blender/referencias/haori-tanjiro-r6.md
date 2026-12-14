# Haori R6 (estilo Tanjiro) — passagem de bastão para a próxima IA

> Diário completo do primeiro modelo feito com esta skill (haori estilo Tanjiro, aprovado pelo Netin em 2026-12-14, versão 7.1). A tabela "Arquivos desta pasta" fala da pasta de entrega do haori; no repositório só ficaram os scripts (`../scripts/`) e as fotos e a textura (`../exemplos/haori-tanjiro/`).

Arquivo vivo, e **rascunho de uma futura skill** (o Netin avisou em 2026-12-14 que este .md vai virar skill: escreva regras que sirvam para o próximo modelo de roupa, não só para este). **Quem pegar este projeto: leia tudo antes de mexer, e no fim da sessão acrescente o que aprendeu, o que errou e o que consertou** (seção "Histórico" e, se mudar o estado, "Estado atual"). Última atualização: 2026-12-14 (versão 7.1: barra reta, bones longos, textura pintada à mão, topo dos ombros repintado).

## 1. O dono e o que ele quer

Netin (netinho7x). **Fale com ele sempre em português do Brasil (PT-BR)**, simples, sem jargão — ele pediu isso com todas as letras. Não é modelador: ele aponta o que incomoda por captura de tela e espera que a IA descubra a causa. Ele manda mensagens no meio do trabalho e muda de ideia rápido; a mensagem mais nova vale.

Regras que ele já deu (todas valem):

- **Ir com calma, "muuuuita calma".** Não dizer "pronto" cedo; conferir de perto antes de mostrar. Na pintura: uma camada por vez, foto, só então a próxima.
- **O modelo tem de parecer uma peça só.** Sem borda, friso, faixa em relevo, degrau, vinco nem "remendo" (qualquer lugar onde o xadrez ou a luz mudam de repente).
- **Sem dobra no ombro, sem caimento para trás.** Manga simétrica frente/costas.
- **Não pode ficar quadrado nem gordo.** Ombro baixo, manga justa.
- **Barra reta embaixo** (sem ondinha, sem curvar para dentro), **mas um pouco afastada do corpo** para o tecido ter espaço de balançar.
- **Bones para mexer "igual haori de verdade"**, e ele quer **ver mexendo na hora** (deixar uma animação de teste pronta no Blender).
- **Textura pintada à mão no Texture Paint**, cor bem viva, cartoon e fofo. Identidade de referência: artstation.com/tariqdkf e o modelo dele no Sketchfab (arma low-poly pintada à mão: degradê de luz em cima para sombra embaixo, luz quente e sombra fria, fio de luz nas bordas, pincelada visível).
- **Ele odeia cara de "assado"**: sombra suja por multiplicação, o mesmo relevo/brilho repetido em cada quadrado, verde neon. Disse "tá feio, tá muito assado, a coloração não está boa" quando viu isso.
- **Não gerar textura por código** (numpy etc.). Primeiro ele pediu textura real + ferramenta tipo Substance (foi Ucupaint + Poly Haven, v6); depois mandou **tirar aquela textura** e pintar à mão (v7). Vale a v7.
- **Ser "desenrolado":** fazer UV, topologia e revisão geral sem ele pedir; fazer o que ele não sabe fazer.
- **Manter este .md** para a próxima IA.

Coisas que ele pediu e depois cancelou (não refazer sem ele pedir): gravar a pintura no OBS com o mouse dele imitando um humano ("esquece toda essa ideia de gravar"). O PC continua liberado para uso se precisar.

Limite da IA que ele precisa saber: verificação "confirme que é humano" (CAPTCHA) a IA não clica, nem com o PC liberado. As páginas de cada arte no ArtStation pedem isso; o perfil e o Sketchfab abrem sem.

## 2. Estado atual (v7)

| Arquivo | O que é |
|---|---|
| `Haori_R6.blend` | Cena: rig R6 de referência + 3 peças + 3 armaduras de tecido + material simples com a textura + animação de teste "Vento" |
| `Haori_Torso.obj`, `Haori_Manga_Direita.obj`, `Haori_Manga_Esquerda.obj` | As 3 peças rígidas para o Roblox (1 unidade = 1 stud, frente −Z, cima Y) |
| `Haori_Completo.obj` / `.fbx` | As 3 juntas (só malha) |
| `*_Bones.fbx` | Cada peça com sua armadura de tecido (para SmartBone), sem animação |
| `Haori_Color.png` | Textura final 1024² (atlas), **pintada à mão**. Única textura |
| `EquiparHaori.luau` | Solda as 3 peças no personagem R6 (offsets medidos no Blender) |
| `haori_info.json` | Tamanhos, offsets, lista de bones |
| `scripts/` | Tudo o que gera o modelo, na ordem 1→7 |
| `preview_*.png` | Capturas do estado atual (cor verdadeira da textura, sem luz de cenário) + `preview_vento.png` (um quadro da animação) |

Números: corpo 2.932 triângulos, cada manga 1.376 (total 5.684). Antes da espessura: 688 + 324 + 324 faces, **100% quads**. Atlas a ~153–160 px por stud. Bones: corpo 56 (Base + 11 correntes de 5), cada manga 17 (Base + 4 correntes de 4).

Auditoria (`scripts/5_auditar.py`) na v7: **49 de 49 passam** (malha fechada, sem não-manifold, sem área zero, sem duplicado, sem n-gon, normais para fora, escala 1, UV em 0..1, sem ilhas sobrepostas, densidade uniforme, pele com no máximo 4 ossos e soma 1, ossos em descanso, nada dentro do membro, mangas espelhadas). Conferência da pintura (`scripts/4_conferir_pintura.py`): 0 texels de preto vazando em quadrado verde, 99,9% dos quadrados pretos preenchidos.

### Ainda NÃO testado (dizer isso ao Netin, não fingir)

- **Nada foi aberto no Roblox Studio.** Importação dos .obj/.fbx, escala do FBX (0,01), FBX com bones, `EquiparHaori.luau`, SmartBone: tudo sem teste.
- Os offsets do Luau são centro da caixa da peça menos centro do membro; se o Studio recentrar diferente, ajustar.
- A animação "Vento" é só do Blender (para ver). No Roblox quem mexe os bones é o SmartBone; os valores dele (rigidez, gravidade) ainda não foram escolhidos.
- Braço levantado: a manga é rígida no topo, sobe acima do ombro (limite do R6, esperado). As mangas são curtas e justas, então balançam pouco; manga mais longa balançaria mais (ideia minha, ele não pediu).
- O Netin aprovou a v7 ("gostei do resto") e pediu para melhorar só o topo dos ombros; a v7.1 é esse retoque. Ele ainda não viu a v7.1.

## 3. Rig, escala e conexão com o Blender

- Rig: o `R6IK.blend` que o Netin baixou (caminho no PC dele; para restaurar a pose defina `driver_namespace["r6_rig_path"]`), coleção renomeada `R6_Referencia`. 1 unidade = 1 stud. Torso x ±1, y ±0,5, z 2..4. Braços x ±1..±2. Cabeça z 3,91..5,12. **O rig olha para +Y**, braço direito em +X.
- As malhas `Torso`, `Right Arm`, `Left Arm` seguem ossos por `CHILD_OF`. A armadura de cada peça é filha da malha do membro.
- **Nunca trocar `rotation_mode` nem zerar ossos do rig** (quebrou a pose da cabeça uma vez). Para voltar à pose: `scripts/util_restaurar_pose_r6.py`.
- Blender 5.2.3 com o addon MCP na porta TCP 9876 (`execute_code`, `get_viewport_screenshot`). `python` no PATH é o atalho da Store e trava: falar com a porta pelo PowerShell (`scripts/util_enviar_ao_blender.ps1 arquivo.py`), lendo o script com `[IO.File]::ReadAllText`.
- Os scripts usam `bpy.app.driver_namespace["haori_dir"]` = caminho desta pasta. Definir de novo depois de reabrir o Blender.
- Salvar o .blend cedo (o PC já desligou uma vez no meio).


## 4. Como o modelo é feito (`scripts/1_gerar_haori.py`)

Roupa de R6 = **3 peças rígidas** (R6 não deforma malha): corpo no Torso e uma manga por braço. Para parecer uma só:

- Parede lateral do corpo em x = 1,01 (dentro do braço) e parede interna da manga em x = 0,99 (dentro do torso). Na faixa de 0,02 as duas superfícies são a **mesma superfície**.
- Paredes são anéis da barra até z = 4,005; o "teto" do ombro é uma grade separada `zroof(x,y)`, arco baixo (0,09) com as mesmas amostras em y no corpo e na manga, então o teto das duas peças coincide na emenda.
- Espessura: `Solidify` para dentro (0,04). O Roblox não desenha o verso da face; sem espessura o forro some.
- **v7: paredes retas.** Nada de onda (`A_BODY = A_SLV = 0`) nem de curvar para dentro na barra. Abaixo do peito (z 3,30) a parede abre em **linha reta**: frente/costas +0,085 até a barra (`d_at`, a mesma reta no corpo e nas mangas, para a emenda continuar sendo a mesma superfície), laterais do corpo +0,085 só abaixo das mangas (`w_at`), ponta da manga +0,045. Fileiras igualmente espaçadas (~0,26) para dobrar bem com os bones.

### O xadrez mora no "espaço do tecido", não no 3D nem no atlas

Esta é a ideia que acabou com os remendos. Cada vértice tem uma coordenada de tecido (UV `Padrao`, 1 unidade = 1 quadrado):

- Lado do quadrado `S = (W + D) / 3 = 0,5267`, para meia volta do corpo dar exatamente 6 quadrados (não sobra emenda na lateral).
- Frente, costas e teto: `U = x / S`. Laterais dobram: `U = (W + D·(1 − |y|/D)) / S`.
- `V = ±(ARC + ZB − z) / S` (frente +, costas −): a crista do ombro cai no meio de um quadrado e o padrão continua por cima do ombro.
- Mangas: quadrado 5% mais estreito (`S_SLV = 0,5013`) para a parede de fora ficar centrada num quadrado.
- Barra e punho terminam exatamente numa fileira (`Z_HEM = 1,181`, `Z_CUFF = 2,234`).

### Dois mapas UV

- `UVMap` = atlas único para a textura (painéis desenrolados, forro num retalho de 64 px). É o que vai para o Roblox.
- `Padrao` = coordenada de tecido, usada só para planejar a pintura (as pinceladas são desenhadas nela).
- Atributo de cor `Forro` (branco nas faces de dentro) serve de máscara para pintar o forro.

## 5. Textura: pintura à mão no Texture Paint (`scripts/2_pintar_a_mao.py`)

Toda marca na textura é uma **pincelada do pincel do Texture Paint** (`bpy.ops.paint.image_paint`) dada na vista 3D; o script só decide por onde o pincel passa. Nenhum pixel dentro das ilhas é escrito por código.

**Ideia central:** as pinceladas são planejadas no espaço do tecido (UV `Padrao`), a **mesma lista para todas as peças e espelhada em U**. Cada peça pinta só o pedaço que é dela. Por isso o desenho e o tom continuam iguais ao cruzar a emenda corpo/manga (e a manga esquerda, que divide a ilha com a direita, bate com o lado esquerdo do corpo).

Paleta (sRGB): verde base (40,198,124), luz quente (146,238,142), sombra fria (14,150,128), sombra funda (8,108,116), preto-azulado (20,20,32), forro (10,104,92).

Camadas, na ordem (cada uma é `paint <nome>`):

1. `verde_luz` — passadas largas e fracas, bem sobrepostas, clareando ombro e peito.
2. `verde_sombra` — o mesmo, escurecendo para a barra e para os punhos (a sombra do punho entra um pouco no corpo, como sombra de axila, para não haver degrau na emenda).
3. `dobras` — cada dobra é uma cunha: nasce em ponta lá em cima e abre até a barra (o raio do pincel cresce ao longo da pincelada).
4. `dobras_fundo` — vinco fino e escuro num lado da cunha.
5. `dobras_luz` — crista clara logo depois do vinco.
6. `quadrados` — os quadrados pretos, opacos, **por cima** de tudo: contorno (uma volta) e depois preenchimento em vai e vem.
7. `brilho` — luz azulada somada: aparece nos pretos perto do ombro e some para baixo; passa também pela crista das dobras.
8. `filete_luz` — fio de luz fino na barra, nos punhos e na borda da abertura da frente.
9. `forro` — de dentro de cada peça, pincel grande, cor única.

Retoque do topo dos ombros (v7.1), por cima, **por dentro de uma máscara** (stencil do Texture Paint, a "fita crepe": só os quadrados com `|V| < 1,5` aceitam tinta, então o resto que ele aprovou não muda nem um pixel):

10. `ombro_base` — demão lisa na cor do peito logo abaixo (92,230,158). Apagou as listras das passadas e a faixa escura da beirada do teto (antes o teto tinha listras e a beirada era mais escura que o peito, parecia emenda).
11. `ombro_luz` — luz quente fraca só no meio da crista, vista de cima, sumindo antes da beirada.
12. `ombro_quadrados_borda` / `ombro_quadrados_crista` — os pretos do ombro de novo: os da beirada na cor dos pretos logo abaixo, os da crista um tom acima (pegando luz).
13. `ombro_filete` — refaz o fio de luz da abertura da frente onde a demão passou.
14. Buraco: `util_achar_buraco_na_pintura.py` acha texels que nenhuma pincelada pegou (sobrou o verde base); `util_retocar_buraco.py` cobre com o pincel olhando de frente para a face, máscara aberta só ali. Em 2026-12-14 eram 41 texels numa face torta da quina da manga direita.

Pegadinhas da máscara: no Blender 5.2 o **branco do stencil PROTEGE**; com `invert_stencil = True` o branco libera. A UV da máscara é `mesh.uv_layer_stencil_index` (pôr a `UVMap`). Faces da beirada do teto precisam de **vistas diagonais** (45° de cima) senão a demão não chega nelas. Apagar as imagens de máscara antes de salvar (`util_limpar_mascaras.py`).

Depois: `3_margem_do_atlas.py` (acabamento técnico, **fora** das ilhas: estica a cor da beirada 16 px para a área vazia, senão de longe o fundo do atlas vaza na borda das peças) e `4_conferir_pintura.py` (diz, texel por texel, se há preto em quadrado verde ou preto faltando).

Refazer só uma camada: `util_pintar_camada.ps1 -Cmd "paint dobras"` volta ao retrato de antes daquela camada e repinta; as camadas seguintes precisam ser repintadas também (`paint dobras dobras_fundo …`).

### Regras de pintura que vieram de bronca (valem para qualquer modelo)

- **Luz e sombra são outra COR pintada por cima (mistura normal, pincel macio), nunca "multiplicar".** Multiplicar azul-escuro em cima do verde deixou tudo sujo: foi o "assado".
- **Nada de efeito repetido igual em cada quadrado** (degradê/brilho por quadrado parece ladrilho de plástico assado). A luz é do **casaco inteiro**: clara em cima, escura embaixo.
- **Pinte o tecido como se fosse liso (luz, sombra, dobras) e só depois ponha a estampa opaca por cima.** Assim nenhum pincel macio suja o preto, e não precisa de máscara.
- Dobra fina e ondulada parece minhoca/risco. Dobra boa = forma grande em cunha + um lado nítido + crista clara.
- Verde (24,208,104) é neon demais; (40,198,124) com luz amarelada e sombra azul-esverdeada ficou vivo sem doer.
- Olhar a textura em **Solid + luz Flat + cor Texture** (cor verdadeira). No Material Preview a luz do cenário engana (as costas pareciam lavadas).

### Pegadinhas do pincel por script (custaram tempo)

- Blender 5.2: `image_paint.unified_paint_settings` (não fica mais em `tool_settings`); o elemento de `stroke` não tem `pen_flip`.
- **Cada ponto da lista `stroke` é UM toque do pincel; o Blender não preenche o meio.** Ponto espaçado = linha pontilhada e borda serrilhada. Reamostrar na tela a cada ~20% do tamanho do pincel (`dense`).
- Pressão não muda o tamanho por script; o campo **`size` de cada ponto** muda. É assim que a pincelada afina e engorda.
- **Ligar `use_normal_falloff`** (ângulo 60 para pincel duro, 30 para macio). Desligado, a tinta escorre em faces vistas de raspão: apareceram "presas" pretas penduradas nos quadrados e quadrados inteiros pintados no teto.
- Pincel duro: 9 vistas (4 lados, cima, 4 cantos), cada trecho na vista que o enxerga melhor. Pincel macio: só 5 vistas que se sobrepõem, com ângulo 30 — a queda por ângulo do próprio pincel faz a mistura nos cantos sem mancha dupla.
- `redraw_timer` dentro do mesmo `temp_override` quebra o contexto do próximo `image_paint`; dar a cada pincelada o seu próprio `temp_override`.
- `select_all` falha em modo pintura; selecionar com `select_set`.
- Imagem de 8 bits: `pixels` já vem em sRGB; `brush.color` é linear (converter).
- No modo Solid o Blender desenha um **contorno de objeto**; ele aparece como uma linha fina na emenda corpo/manga e parece remendo. Não é da textura: desligar `shading.show_object_outline` nas fotos.
- `Set-Content -Encoding utf8` do PowerShell 5 põe BOM e o Python do Blender recusa o arquivo; editar com `sed` ou ler com `utf-8-sig`.

### O que foi tentado e descartado na textura

- **v6: Ucupaint 3.0.2 + linho do Poly Haven assado no atlas.** Funcionava, mas o Netin mandou tirar e pintar à mão. O addon continua instalado no Blender dele (não é usado). Se um dia voltar: contexto só com janela/área/região, alvos de bake (`wm.y_bake_all_targets`), valores de modificador nas entradas dos nós, nunca `wm.y_remove_layer` por script.
- **AO assado com as 3 peças juntas:** risca escura na emenda. Separadas, o AO não acrescenta nada. Desligado.
- **Mapa de normal assado:** saiu inclinado e criava diferença de brilho entre corpo e manga. Não é exportado.
- **Textura por numpy (v1–v5):** proibido, e era a origem de vários remendos.
- **Degradê e brilho dentro de cada quadrado, sombras por multiplicação (primeira pintura à mão):** reprovado ("assado").

## 6. Bones de tecido (para SmartBone)

Uma armadura por peça (`<peça>_Rig`), filha da malha do membro: `Base` + correntes que **pendem de baixo do peito (z 3,30) até a borda**.

- Corpo: `Hem_01`…`Hem_11` em volta, 5 ossos cada (`nome`, `_A`, `_B`, `_C`, `_D`) = 56 com a Base.
- Mangas: `Slv_In`, `Slv_Front`, `Slv_Out`, `Slv_Back`, 4 ossos cada = 17.
- Pesos por altura no anel e posição em volta dele, no máximo 4 por vértice, todos com peso. Ombro e gola ficam 100% em `Base`.
- O código aceita qualquer número de ossos por corrente (`SUF`, `JB`, `JS` no script 1).
- **Animação de teste** `scripts/util_animacao_vento.py`: 48 quadros em laço; cada corrente gira **só para fora** (nunca para dentro do corpo) com uma onda que corre em volta da peça e desce pela corrente; o lado da manga colado no corpo não mexe. No Blender: Espaço para tocar.
- Antes de auditar/exportar: `util_animacao_desligar.py` (tira a ação e zera a pose); depois `util_animacao_ligar.py`. O exportador recusa pose fora do descanso.
## 6b. Revisão de topologia e UV (v7.1, `util_revisar_topologia.py`)

- **Triângulos: 5.684 no total** (corpo 2.932, cada manga 1.376), 100% quads antes de triangular. Bem abaixo do limite do Roblox (10 mil por peça como meta, 20 mil o teto). **Não otimizei de propósito**: as fileiras que existem são as que os bones usam para dobrar; tirar fileira deixaria o balanço quebrado em degraus, e o ganho seria nada (já é leve).
- UV: atlas 67% usado, sem ilha sobreposta, densidade uniforme (~157–161 px por stud, mesma nas 3 peças), xadrez sem estiramento (mediana 0,99–1,04).
- Defeitos conhecidos, pequenos e escondidos (não mexidos para não estragar o que ele aprovou; mexer na malha obriga a repintar tudo):
  - 8 quads tortos no corpo, numa tira de 0,01 stud na quina do corpo logo abaixo da manga (onde o canto passa de reto para arredondado). Aparece como um fio claro finíssimo, só olhando entre o braço e o corpo.
  - 2 quads dobrados na borda de espessura do punho, no lado colado ao corpo (só se vê por baixo do braço).
  - 1 quad torto (66°) na quina de cima da manga, perto da ponta: foi ele que deixou o buraco na pintura (já coberto).
  - Conserto futuro, se ele pedir: no gerador, fazer o canto da quina passar de reto para arredondado em 2–3 fileiras em vez de 1, e no canto triplo da manga usar um raio só para teto e lateral.


## 7. Refazer do zero

No Blender, com o rig na cena e `haori_dir` definido: `1_gerar_haori.py` → `2_pintar_a_mao.py` (`setup` e depois `paint` com as 14 camadas, pelo `util_pintar_camada.ps1`) → `util_achar_buraco_na_pintura.py` + `util_retocar_buraco.py` (se achar texel sem tinta) → `util_limpar_mascaras.py` → `3_margem_do_atlas.py` → `4_conferir_pintura.py` → `util_animacao_vento.py` → `util_animacao_desligar.py` → `5_auditar.py` → `6_exportar.py` → `util_animacao_ligar.py` → `7_salvar.py`. Mudou forma ou UV: repintar tudo (a textura depende do atlas; leva uns 3 minutos).

## 8. Histórico: erro → causa → correção

| Versão | O que estava errado | Causa | Correção |
|---|---|---|---|
| v1 | Vinco no ombro, manga caindo para trás, faixa de gola em relevo, xadrez chapado | Chanfros na emenda, manga assimétrica, geometria extra para a gola | Emenda sem chanfro, manga simétrica, sem faixa |
| v1 | Disse "pronto" cedo | Só olhei de longe | Captura de perto em ombro, barra, gola e emenda antes de mostrar |
| v2 | "Muito quadrado" | Caixas retas | Cantos arredondados, barra/punho abrindo |
| v3 | "Braços gordos" | Manga larga demais | Manga justa ao braço (folga ~0,06) |
| v4 | "Remendado" no ombro, vão no pescoço | Tampas do ombro eram geometria separada, pintadas por outra regra | Tampas removidas, frente e costas soldadas na crista |
| v5 | "Está gordo", degrau na crista | Domo de 0,30 de altura | Ombro baixo (arco 0,09), D 0,57, raio menor |
| v5 | Ainda "muito remendo" | Atlas pintado por numpy: quadrados de larguras diferentes, colunas curvas na barra, dentes na crista, degradê por peça | **v6:** topologia de painéis em quads, xadrez no espaço do tecido, textura pintada no Ucupaint |
| v6 | Frente do corpo com 60–100 px/stud (resto 170) | O atlas usava as posições da fileira mais larga (a barra) para todas as fileiras | Cada segmento do anel recebe o maior comprimento entre todas as fileiras (`widest`); agora ~139 px/stud uniforme |
| v6 | Preto saindo verde-escuro | Checker do Ucupaint com cinza 0,8/0,2 | Preto/branco puro |
| v6 | Tudo azulado | Linho do Poly Haven é azul e o modificador de saturação não estava ligado | Religar nós e pôr o valor na entrada do nó |
| v6 | Forro sem cor no atlas | UV do forro era um ponto (área zero) | Forro com ilha pequena de área real no retalho de 64 px |
| v6 | "A parte de baixo deixa reto" | Barra abria e curvava para dentro, com onda de 7 gomos | **v7:** paredes retas, abrindo um pouco em linha reta para ter folga |
| v6 | Só barra e punho mexiam | Correntes de 3 ossos só na borda | Correntes de 5 (corpo) e 4 (manga) desde o peito; animação de vento para ver |
| v7 | "Presas" pretas penduradas nos quadrados, quadrados pretos no teto | Pincel sem queda por ângulo pintando faces vistas de raspão | `use_normal_falloff` ligado |
| v7 | Filete pontilhado, borda dos quadrados serrilhada | Cada ponto do `stroke` é um toque só | Reamostragem densa dos pontos |
| v7 | Dobras parecendo riscos/minhocas | Linha fina e ondulada, largura constante | Cunha com raio crescente + vinco + crista |
| v7 | "Tá feio, muito assado, coloração ruim" | Sombra por multiplicação, degradê/brilho repetido em cada quadrado, verde neon | Paleta nova; luz e sombra como cor; estampa opaca por cima; luz do casaco inteiro |
| v7 | Linha fina na emenda nas fotos | Contorno de objeto do modo Solid (não era a textura) | Desligado nas fotos |
| v7 | Perdi tempo preparando "mouse de verdade + OBS" | Ele cancelou a ideia logo depois | Antes de montar algo grande em cima de um pedido novo e estranho, fazer o mínimo e mostrar |
| v7.1 | "Só melhora em cima dos ombros" | Teto com listras das passadas macias e beirada mais escura que o peito (parecia emenda); pretos da crista mais claros que os de baixo | Demão lisa + luz só na crista + pretos refeitos, tudo dentro de máscara |
| v7.1 | Risquinho verde-escuro na quina da manga | 41 texels de uma face torta que nenhuma pincelada alcançou | Achar texels sem tinta e retocar com o pincel de frente para a face |

## 9. Ideias para depois

- Testar no Studio e ajustar offsets/escala; ligar o SmartBone nos `*_Bones.fbx` e escolher rigidez/gravidade.
- Se ele achar a pintura ainda longe da referência: mais variação de cor dentro do verde (manchas largas de tom), dobras maiores e em menor número, filete de luz mais marcado.
- Gola dobrada / faixa do haori só como pintura (nunca como geometria em relevo, ele não quer borda).
- Manga mais comprida e solta, se ele quiser mais movimento.

## 10. Skills e addons instalados antes

`github.com/kevinbadi/blender-skills` (16 skills em `~/.claude/skills`): vitrine de produto, câmeras, Poly Haven, export three.js. Não ensina modelagem de roupa. Ucupaint 3.0.2 instalado no Blender (sem uso desde a v7).
