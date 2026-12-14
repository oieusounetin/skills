# Esther Mikaelson (R15 com vestido) — diário do rig

Pedido do Netin (2026-12-14): "rigga apenas, para o animador conseguir animar". Modelo vindo do Nomad Sculpt
(`Esther_original.glb`, cópia intocada do arquivo que ele mandou). Não mexer em forma, cor nem tamanho: só rig.

## O que foi entregue
| Arquivo (pasta de entrega, fora do repositório) | O que é |
|---|---|
| `Esther_Rig.blend` | Modelo + esqueleto, em pose de repouso. Ossos em 2 coleções: "Corpo" e "Saia" |
| `Esther_Rig.fbx` | Mesma coisa para o Roblox Studio (3D Importer) ou outro programa |
| `exemplos/esther/` (nesta skill) | Fotos de repouso e das poses de teste |
| `scripts/esther/` (nesta skill) | `es_rig.py` gera tudo do zero a partir do .glb. Trocar `<PASTA_SAIDA>` pela pasta de trabalho |

## O modelo
- Boneco R15 esculpido no Nomad: 15 peças do corpo + vestido, cinto, cabelo, pescoço, brincos. 20 malhas, ~159 mil tris.
- Vem com hierarquia de pais e transformações no .glb: congelar tudo antes (aplicar matriz na malha, tirar pais).
- Estava em y = −1.84; foi só arrastado para o centro (x=y=0, pé no chão). Tamanho igual (5,55 de altura).
- Frente = −Y no Blender. Esquerda da personagem = +X.
- Defeito do próprio modelo (já vem assim): pontinhos de pele da cabeça aparecem na nuca através do cabelo.

## Esqueleto (nomes do R15 do Roblox, conferidos na documentação oficial)
Root > HumanoidRootNode > LowerTorso > UpperTorso > Head / braços; LowerTorso > pernas.
Mais 4 ossos extras de saia, filhos do LowerTorso: SaiaFrente, SaiaTras, SaiaEsquerda, SaiaDireita
(no Roblox viram Bones comuns). Juntas medidas na sobreposição das peças (cotovelo = meio da sobreposição braço/antebraço etc.).
- Eixos: X local = dobrar para frente/trás (mesmo sinal nos dois lados). Lado direito espelhado do esquerdo
  (roll negado), então "colar pose espelhada" do Blender funciona. Z: +Z abre o braço esquerdo, −Z abre o direito.
- Ossos da saia: +X levanta o pano para fora.

## Pesos (lições)
1. Peças do corpo são rígidas (100% no seu osso), como o R15 normal.
2. **Tudo que fica por baixo do vestido tem que dobrar igual ao vestido**, senão a pele fura o pano:
   tronco de cima/baixo com a mesma mistura na cintura; o bumbum (LowerTorso_Geo) com o mesmo campo da saia;
   topo da coxa com a mesma faixa de dobra da saia (zH+0.15 → zH−0.20).
3. Saia: logo abaixo do quadril já segue a coxa (95%), lado decidido pelo x (faixa ±0.12 no meio).
   Rampa lenta (até o joelho) dava buraco e pele aparecendo ao sentar/andar para trás — misturar pela metade
   num giro grande "encolhe" o pano para dentro da coxa.
4. Os 5% que sobram vão para os ossos da saia (e LowerTorso perto da cintura), para o animador ajeitar o pano.
5. Pescoço: degradê UpperTorso→Head perto da junta. Cabelo e brincos 100% Head.
6. Máximo 4 ossos por ponto (regra do Roblox); conferido: 0 acima de 4, 0 sem peso.

## Conferência feita
Poses: andar, braços abertos com tronco torcido, chute 70°, sentar 85° — vistas de frente, lado, diagonal e costas,
com close na saia. Re-import do FBX: 21 ossos, 20 malhas todas com rig, mesma altura, braço mexe a mão.

## Atenção para o Roblox
- Vestido (24 mil tris) e cinto (32 mil tris) passam do limite de 20 mil por peça do Roblox. Para usar no jogo,
  reduzir essas duas peças (não foi feito: o pedido era só o rig).
- No Importer, se o tamanho vier errado, trocar a unidade do arquivo (studs/metros).
