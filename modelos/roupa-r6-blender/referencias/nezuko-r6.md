# Roupa rosa da Nezuko para R6 (2026-12-14), APROVADA

> O Netin aprovou esta versão: "esse modelo está aprovado". Ela é a referência. Não mude tamanho, forma nem pintura sem ele pedir.

## O que o Netin pediu, na ordem (e o que isso ensina)

1. "Com essa mesma identidade que fizemos, faça o cabelo, sapatos, as roupas e o bambu; só não faça as unhas e os olhos."
2. Cabelo: "não gostei dessa curva no cabelo, deixa reto". Depois: **"retire totalmente o cabelo"**.
3. Haori preto: "tá muito grande esse haori". Depois: **"tira esse haori preto"**. Depois "volta o haori" e, por fim, **"remova o haori e faça apenas o modelo da roupa rosa da Nezuko"**.
4. "Bem hand painted, **não copie o haori do Tanjiro**; faça do seu jeito e ache o melhor jeito de ficar bonito."
5. "Deixa esse bambu com hand paint **feito por criança**, algo bem fofinho."
6. "Esse amarelo e verde é do rig: **nunca pode deixar essas coisas aparecendo**."
7. "Faça uma **mega conferência** para ver se não tem nenhum pixel errado ou mal posicionado."

Lição: ele decide olhando. Mostre a forma cedo e não se apegue. Guarde as peças cortadas (coleção escondida `Nezuko_Guardado`, scripts na pasta) em vez de apagar, porque ele pode pedir de volta.

## Entrega final

| Peça | Membro | Bones | Textura |
|---|---|---|---|
| Quimono_Torso (asanoha, obi xadrez com obiage verde e obijime laranja, gola branca em V, ombro fechado até o pescoço) | Torso | - | Nezuko_Roupa_Color |
| Quimono_Manga_Direita / Esquerda (sino suave, barra em curva de pétala) | braços | 33 cada | Nezuko_Roupa_Color |
| Quimono_Saia_Direita / Esquerda (aba esquerda por cima) | pernas | 25 cada | Nezuko_Roupa_Color |
| Bambu (pintura de criança: giz de cera, coração rosa, nós tortinhos) | Head | - | Nezuko_Bambu_Color |
| Cordão vermelho | Head | - | Nezuko_Bambu_Color |

Ficaram guardados, fora da entrega: perneiras, sandálias (`nz_acess.py`), haori preto (`nz_haori.py`) e cabelo (`nz_cabelo.py`).

## Scripts (scripts/nezuko)

- `nz_lib.py`: anéis (`RR`), grades (`Builder`), empacotar atlas (`pack`), espessura (`finish`), bones em corrente (`rig`). Carregue com `nz_setlib.py`.
- `nz_kimono2.py`: o quimono final. `nz_bambu.py`: bambu + cordão em atlas próprio.
- `nz_paint.py` + `nz_plans.py`: pintor de vários jobs. `np.ps1 "setup <job>"`, `np.ps1 "paint <job> <camadas...>"`. Rode `nz_setplans.py` depois de editar os planos ou reabrir o Blender.
- Conferência: `nz_expo2.py` (frestas por raio), `nz_clip3.py` (peça dentro de peça), `mega.ps1` (22 fotos com faces do avesso escondidas). `nz_skin_dummy.py` deixa o boneco de teste cor de pele, só para as fotos.
- `nz_vento.py`: vento de teste. `nz_finish.py`: margem, auditoria, exportação, salvar.
- Troque `<PASTA_SCRIPTS>` e `<PASTA_SAIDA>` pelos caminhos da sua máquina.

## Defeitos achados e como foram resolvidos

- **O corpo do R6 tem quina reta.** Uma roupa com quina redonda deixa a quina do corpo furar o pano (~0,01 stud): aparece um fio de pele ou de cor do rig. Regra: a distância do centro da curva até a quina do corpo tem que ser menor que (raio − espessura). Quimono: HW 1.02, HD 0.53, raio 0.05. Manga: raio 0.04 no ombro. A perna é mais funda (y até 0.525) que o tronco: dê folga na cintura.
- **Teste de frestas por raio:** pontos na pele do boneco (tronco todo, braço na altura da manga, perna na altura da saia) e raios para fora (do lado e de cima). Raio que escapa = fresta. A meta é 0, e chegou a 0.
- **Ilha plana no topo do ombro.** Com U em volta e V pelo arco, a estampa se espreme até virar uma "flor" no centro da tampa. O topo vira uma ilha plana (U = 20 + x, V = y).
- **O U da ilha extra tem que ficar longe do período da volta.** Com U = 10 + x e volta de 6,1, o pintor achou que 10 − 6,1 era o tronco e pintou a estampa duas vezes nas costas, perto do pescoço.
- **Centro da tampa (leque de triângulos) na mesma ilha do topo.** Ilha separada desenha um anelzinho no meio do ombro. Sem bico no centro, senão brilha uma bolinha.
- **Leque com a face virada:** o leque do centro saiu com a face para dentro (normal z −1), virando uma estrelinha de sombra e um borrão escuro, porque o pintor pula face virada. Confira a normal das faces do leque contra a grade vizinha (`flip=True` no `fan`).
- **Linha que cruza a barra:** pare a sombra da aba antes da barra branca, senão fica um risquinho rosa nela.
- **Teste do vento depois de pintar:** o pintor trava os ossos na pose de descanso (`pose_position = REST`). Rode `np.ps1 "pose"` antes de testar o vento; sem isso os ossos giram e o pano não sai do lugar, e o teste de frestas "passa" sem testar nada. Com o vento: 0 frestas no tronco e nas pernas. No braço aparece só o antebraço logo acima do punho quando a manga balança para trás, o que é normal.
- **Boneco de teste:** as cores dele (verde, amarelo, vermelho, azul) parecem defeito nas fotos. Pinte-o cor de pele só para conferir. Debaixo da roupa, no jogo, é o corpo do jogador.
- **Pintura de criança (bambu):** cor chapada viva, rabisco de giz em zigue-zague com inclinação e espaço aleatórios e algumas falhas. Traço grosso e tremido (`amp` 0.010), sombra chapada sem degradê, brilho em tracinhos, um coração. Rabisco regular demais parece listra de melancia.
- Cabelo e haori rejeitados: veja a lista do pedido acima. Não mude o tamanho de peça aprovada e não reaproveite um modelo antigo quando ele pede "do seu jeito".
