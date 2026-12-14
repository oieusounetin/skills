---
name: rig-r15-blender
description: Como riggar (pôr esqueleto e pesos) um personagem R15 do Roblox no Blender para um animador conseguir animar, incluindo roupa solta como vestido, saia, cinto, cabelo e acessórios, e exportar em .blend e .fbx com os nomes de ossos que o Roblox reconhece. Use quando o Netin mandar um modelo (.glb, .fbx, .obj, muitas vezes esculpido no Nomad em cima de um boneco R15 "Startercharacter") e pedir rig, quando a pele furar a roupa numa pose, quando a saia rasgar ou abrir buraco ao andar/sentar, ou quando for exportar um personagem riggado para o Roblox Studio.
---

# Rig R15 no Blender (com roupa solta)

Skill viva. Primeiro rig feito com ela: **Esther Mikaelson, 2026-12-14** (diário em `referencias/esther-r15.md`,
fotos em `exemplos/esther/`, scripts em `scripts/esther/`). Cada rig novo ganha uma linha em "Rigs feitos" no fim e,
se ensinou algo, uma regra aqui.

As pastas `exemplos/` guardam só fotos de prévia. Modelos (`.blend`, `.fbx`, `.glb`) e texturas **não** vão para este
repositório (ele é público): ficam só na pasta de entrega.

## 1. Com quem você está falando
Netin, brasileiro. Responda em **português do Brasil, palavras simples, sem jargão**. Ele não é modelador: aponta o que
incomoda numa foto e espera que você ache a causa. Vá com calma, confira de perto antes de mostrar, não chame de pronto cedo.

## 2. O que "rigga apenas" quer dizer
- Só esqueleto + pesos. **Não mude forma, cor nem tamanho.** Pode centralizar o modelo (x=y=0, pé no chão): é só arrastar.
- Nunca edite o arquivo original: copie para a pasta de trabalho e trabalhe na cópia.
- Problemas do modelo que não são do rig (pele furando o cabelo, peça pesada demais): **avise, não conserte** sem pedido.

## 3. Ferramentas
- Blender 5.2 pode rodar sem janela: `blender.exe --background --python script.py -- args`. Não precisa da janela
  nem do MCP, e não atrapalha o Blender que o Netin estiver usando.
- Fotos de conferência: Workbench, luz STUDIO, `color_type='VERTEX'` (modelos do Nomad vêm pintados por vértice),
  cavity ligado, câmera ortográfica. É rápido (menos de 1 s por foto).

## 4. Fluxo, em ordem
1. **Ler o arquivo antes de abrir**: o JSON do .glb diz gerador, peças, vértices, pais, texturas (`scripts/esther/es_probe.py`
   faz o mesmo dentro do Blender, com o tamanho de cada peça no mundo).
2. **Fotos de repouso** (frente, lado, costas, diagonal) para saber qual peça é qual e para onde ela olha.
3. **Congelar**: tirar os pais, aplicar a matriz na malha (`mesh.transform(matrix_world)`), matriz do objeto = identidade.
   Malha compartilhada entre objetos: copiar antes (`o.data = o.data.copy()`).
4. **Dar nome claro às peças** (`LeftUpperArm_Geo`, `Vestido_Geo`...): o animador agradece.
5. **Juntas medidas, não chutadas**: cotovelo = meio da sobreposição braço/antebraço, x/y = centro dos vértices do
   filho naquela faixa. Mesmo jeito para punho, joelho, tornozelo. Ombro: meia largura abaixo do topo do braço.
6. **Esqueleto** (nomes do R15, seção 5), **pesos** (seção 6).
7. **Poses de teste** (seção 7) e close na roupa. Corrigir, repetir.
8. **Exportar** (seção 8) e **reabrir o .fbx do zero** para conferir.
9. Mandar `.blend` + `.fbx` + fotos das poses, e escrever o diário em `referencias/`.

## 5. Esqueleto: nomes que o Roblox reconhece
Da documentação oficial (Creator Docs, especificações de corpo de personagem):
```
Root > HumanoidRootNode > LowerTorso > UpperTorso > Head
                                      UpperTorso > LeftUpperArm > LeftLowerArm > LeftHand   (e Right...)
                          LowerTorso > LeftUpperLeg > LeftLowerLeg > LeftFoot                (e Right...)
```
- Root e HumanoidRootNode **não recebem peso** (o Roblox joga fora).
- Ossos com outros nomes (ex.: `SaiaFrente`) entram no Roblox como Bone comum: pode usar para roupa.
- Máximo **4 ossos por vértice**. Conferir: 0 vértices acima de 4 e 0 sem peso.
- Pose de repouso: I, A ou T servem. Não endireitar o modelo: rig na pose em que ele veio.
- Eixos amigáveis: monte o lado esquerdo com `align_roll` (Z para a frente nos ossos de pé, Z para cima no pé) e
  **crie o lado direito espelhando o esquerdo** (cabeça/ponta com x trocado, `roll = -roll`). Aí X local = dobrar para
  frente/trás com o mesmo sinal nos dois lados, e "colar pose espelhada" do Blender funciona.
- Confira para onde cada giro leva **com números** (posição da ponta do osso depois de girar), não pela foto.
  Uma foto com braço "encolhido" parecia osso errado; era só o sinal do teste que estava trocado.
- Frente do modelo = −Y no Blender; esquerda da personagem = +X.

## 6. Pesos: as regras que evitam pele furando a roupa
1. **Peças do corpo rígidas** (100% no seu osso), como o R15 normal. Cabelo e acessórios da cabeça: 100% Head.
2. **Tudo que fica por baixo de uma roupa dobra igual à roupa.** Se o vestido mistura tronco de cima/baixo na cintura,
   o tronco de pele por baixo usa a mesma mistura; se a saia segue as coxas, o quadril de pele por baixo usa o mesmo
   campo da saia; o topo da coxa (que fica escondido) usa a mesma faixa de dobra. Pesos diferentes entre pele e pano
   = a pele atravessa o pano (manchas e buracos numa linha na altura do quadril).
3. **Escreva os pesos como uma função da posição** (um "campo"), igual para todas as peças que se sobrepõem. Função
   contínua (smoothstep) = sem degrau, sem remendo.
4. **Saia: a dobra fica no quadril.** Logo abaixo do quadril o pano já segue a coxa quase todo (95%), dividido entre as
   pernas pelo x (faixa estreita no meio). Rampa lenta até o joelho parece mais "macia" mas, num giro grande (sentar,
   perna para trás), meio peso puxa o pano para dentro da coxa: aparece pele e abre buraco.
5. **Ossos extras de saia** (frente, trás, lados, filhos do LowerTorso) recebem o pouco que sobra: servem para o
   animador ajeitar o pano em pose difícil (sentar). Por baixo do pano, a pele não recebe esses ossos.
6. **Pescoço**: degradê tronco→cabeça perto da junta.
7. Normalizar e cortar nos 4 maiores pesos por vértice.

## 7. Conferir antes de mostrar
- Poses de teste mínimas: **andar** (perna para frente e para trás, braço balançando, tronco torcido), **braços abertos**,
  **chute alto**, **sentar 85°**. Cada uma de frente, lado, diagonal e **costas** (os buracos da saia apareceram só de costas).
- Close de perto na roupa (câmera ortográfica pequena no quadril). Procurar: manchas de pele no pano, buracos numa
  linha, beirada rasgada, pano entrando na perna.
- Comparar com a foto de repouso: defeito que já existe em repouso é do modelo, não do rig.
- Números: vértices com mais de 4 ossos, vértices sem peso, triângulos por peça.

## 8. Exportar
- `.blend` em pose de repouso (zerar rotação/posição/escala de todos os ossos antes de salvar), ossos em coleções
  ("Corpo", "Saia").
- `.fbx` (passos da documentação do Roblox): só ARMATURE e MESH, `apply_scale_options='FBX_SCALE_UNITS'`,
  `add_leaf_bones=False`, `bake_anim=False`, `use_custom_props=True`, `path_mode='COPY'`, `embed_textures=True`.
- Reabrir o .fbx num Blender vazio: contar ossos e malhas, ver se toda malha tem o modificador de armadura, medir a
  altura e girar um osso para ver a malha mexer (`scripts/esther/es_verify.py`).
- **Limite do Roblox: 20 mil triângulos por peça.** Avisar o Netin das peças acima disso (não reduzir sem pedido).

## Rigs feitos
| Data | Modelo | Resultado | Diário |
|---|---|---|---|
| 2026-12-14 | Esther Mikaelson (Nomad sobre R15): vestido curto com fenda, cinto de laço, salto alto, cabelo. 21 ossos (17 do R15 + 4 de saia) | Entregue (.blend + .fbx) | `referencias/esther-r15.md` |
