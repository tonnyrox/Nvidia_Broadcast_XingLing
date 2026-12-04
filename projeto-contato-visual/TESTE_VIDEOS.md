# Teste interno em vídeo — Contato Visual v0.3 → v0.3.1

Data: 2026-12-04. **Teste interno, NÃO ao vivo, NÃO no Windows, NÃO com webcam
real.** Rodado aqui, num computador Linux, sem webcam, com vídeos baixados da
internet. Serve para achar problemas no algoritmo e medir velocidade — não prova
que fica natural ao vivo nem quantos ms dá no Xeon do Tonny.

## Os 7 vídeos

Todos do **Pexels** (licença gratuita do Pexels: pode usar sem pedir permissão e
sem dar crédito). Baixados com o botão de download do próprio site e cortados
para no máximo 20 segundos em 960×540 (o v07 é vertical, 540×960).

| # | Vídeo | Autor | Caso que testa |
|---|---|---|---|
| v01 | [A Man In A Video Conference Using His Laptop](https://www.pexels.com/video/man-laptop-typing-house-4115236/) | cottonbro studio | Reunião: homem de perfil olhando para o laptop |
| v02 | [Shocked Man Looking at the Screen](https://www.pexels.com/video/shocked-man-looking-at-the-screen-6962693/) | Mikhail Nilov | Homem de frente, perto, olhando para a tela |
| v03 | [Man Wearing Headset Using a Laptop by the Window](https://www.pexels.com/video/man-wearing-headset-using-a-laptop-by-the-window-8865641/) | Yan Krukau | Perfil, fone, olhando para baixo |
| v04 | [A Man Talking on the Phone and Looking at a Laptop Screen](https://www.pexels.com/video/a-man-talking-on-the-phone-and-looking-at-a-laptop-screen-6517439/) | RDNE Stock project | Falando ao telefone, olhando para baixo/papel |
| v05 | [A Young Woman Talking while Looking at a Laptop](https://www.pexels.com/video/a-young-woman-talking-while-looking-at-a-laptop-8472396/) | MART PRODUCTION | Mulher de óculos, aula online, rosto longe |
| v06 | [Close-up Video of a Woman's Face](https://www.pexels.com/video/close-up-video-of-a-woman-face-7534290/) | Mikhail Nilov | Mulher de óculos, luz fraca, close extremo, rosto cortado |
| v07 | [Side View of a Corporate Employee Talking to Someone](https://www.pexels.com/video/side-view-of-a-corporate-employee-talking-to-someone-5438940/) | Tima Miroshnichenko | Vista de lado, homem de óculos falando |

Atenção honesta: v01, v03, v06 e v07 **não são câmera de webcam** — são filmagens
de cinema, de lado ou de muito perto, com a pessoa olhando para outro lugar e não
para a câmera que filma. O programa foi feito para webcam de frente. Esses vídeos
servem para ver se o programa **não quebra** fora do caso ideal, não para dizer
que ele deveria corrigir neles.

## Como foi testado

Script `teste_video/testar_videos.py` (dentro da pasta v0.3.1): abre cada vídeo,
pega 1 quadro em cada 5 (no máximo 300 por vídeo), reduz para 640×480 (o padrão
do programa) e roda o Corretor em modo **warp** e em modo **geometric** nos mesmos
quadros e com os mesmos pontos do rosto. Mede:

- **detecção %** — em quantos quadros o MediaPipe achou o rosto;
- **ms rosto / ms correção** — tempo médio e p90 (p90 = 90% dos quadros foram
  mais rápidos que esse valor; mostra os picos de lentidão);
- **corrigindo %** — em quantos quadros com rosto a força passou de 5%;
- **força** — média e máxima (padrão 70% = 0,7);
- **olho mudou** — quanto os pixels da região dos olhos mudaram (média da
  diferença absoluta, e % de pixels que mudaram mais de 10 níveis). Zero = nada mudou.

Os quadros antes/depois estão em `teste_video/quadros/` (arquivos
`*_lado_a_lado.png` = antes | warp | geometric; arquivos `*_olhos.png` = só a
região dos olhos ampliada 3×). Números completos em `teste_video/resultados.json`.

## Resultados (v0.3.1)

| Vídeo | Detecção | Com hold | Rosto pequeno | ms rosto (p90) | ms total warp | ms total geometric | Corrigindo (warp) | Força | Olho mudou warp / geometric |
|---|---|---|---|---|---|---|---|---|---|
| v01 videoconferência | 1,0% | 1,0% | 100% | 26,3 (64,2) | 38,5 | 30,5 | 0% | 0 | 0 / 0 |
| v02 olhando a tela | 98,8% | 98,8% | 0% | 51,3 (84,6) | 80,7 | 58,6 | 98,7% | 0,53 | 2,83 / 1,51 |
| v03 fone na tela | 8,2% | 16,3% | 100% | 23,7 (43,5) | 25,1 | 24,9 | 0% | 0 | 0 / 0 |
| v04 telefone na tela | 98,2% | 100% | 0% | 51,2 (84,9) | 84,8 | 59,2 | 92,9% | 0,51 | 1,90 / 0,90 |
| v05 óculos na tela | 89,0% | 90,0% | 100% | 46,0 (82,5) | 78,0 | 50,8 | 85,6% | 0,50 | 0,71 / 0,31 |
| v06 óculos luz fraca | 56,4% | 82,1% | 0% | 40,5 (74,3) | 45,3 | 48,3 | 0% | 0 | 0 / 0 |
| v07 lado óculos | 25,0% | 42,0% | 0% | 34,1 (70,1) | 40,1 | 37,3 | 0% | 0 | 0 / 0 |

Correção p90 (só a correção, sem o rosto) nos vídeos frontais: warp 72–76 ms,
geometric 3–10 ms. Ou seja: o warp oscila muito; o geometric é estável e leve.

### O que as imagens mostram

- **v02 (antes | warp | geometric, olhos ampliados):** a íris desce para a tela no
  original e sobe para o centro no warp e no geometric. Efeito visível, sutil,
  sem deformar a íris e sem apagar o brilho do olho.
  ![v02 olhos](teste_video/quadros/v02_olhando_tela_q2_olhos.png)
- **v04:** igual ao v02 — olho olhando para baixo no original, olho mais para
  cima no warp e no geometric, sem deformação visível.
  ![v04 olhos](teste_video/quadros/v04_telefone_tela_q2_olhos.png)
- **v05 (óculos, rosto longe):** antes, warp e geometric ficam praticamente
  iguais. O rosto ocupa pouco do quadro (olho com 12 px), então a correção
  não aparece — mesmo o programa dizendo que está "corrigindo 85%".
  ![v05 olhos](teste_video/quadros/v05_oculos_tela_q2_olhos.png)
- **v06 (óculos, luz fraca, olho fechado/para baixo):** os três painéis são
  iguais — a correção ficou desligada porque a cabeça está virada (~41°) e o
  olho está fechado. Comportamento certo: não inventou olho onde não dá para ver.
  ![v06 olhos](teste_video/quadros/v06_oculos_luz_fraca_q2_olhos.png)
- **v07 (lado, óculos com reflexo da janela):** os três painéis são iguais. O
  reflexo da janela cobre o olho — não há o que corrigir, e o programa não
  estragou a imagem.
  ![v07 olhos](teste_video/quadros/v07_lado_oculos_q2_olhos.png)

## Os 3 maiores problemas encontrados

### 1. O warp é lento e oscila muito (o maior risco para os 30 fps)
Nos vídeos frontais, o total ficou em 50–85 ms por quadro **neste computador
Linux** (que é mais fraco que o Xeon e estava dividido com outro trabalho ao
mesmo tempo — ver o aviso sobre os ms abaixo). A correção warp sozinha teve
p90 de 72–76 ms; a geometric, de 3–10 ms. O detector de rosto também oscila
(p90 de 70–85 ms). **O que mudou na v0.3.1:** se continuar lento mesmo pulando
2 quadros, o programa troca sozinho para o modo Geometric (uma vez por sessão,
sem salvar na config; a tecla V volta ao warp). É o mesmo Geometric que já
existia — agora ele também é a saída automática de emergência.

### 2. O rosto some e volta o tempo todo fora do caso ideal
Detecção: v01 1%, v03 8%, v07 25%, v06 56% (e no v06 o detector ligou e desligou
40 vezes). Motivo: perfil, rosto cortado na borda e luz fraca. O programa não
travou e não inventou correção nesses casos (força 0, vídeo limpo) — mas cada
falha curta apagava a força de repente. **O que mudou na v0.3.1:** o Corretor
segura os últimos pontos do rosto por 0,25 s quando o detector perde o rosto.
Resultado: quadros com rosto (com hold) subiram — v06 de 56,4% para 82,1%,
v07 de 25% para 42%, v03 de 8,2% para 16,3%, v04 de 98,2% para 100%.
Nos vídeos bons (v02/v04) quase não fez diferença, porque as falhas lá já
eram raras. O hold não resolve perfil: passado 0,25 s sem rosto, desliga como antes.

### 3. Rosto longe demais = correção invisível
No v05 o rosto é pequeno (olho com 12 px de largura; nos vídeos bons, 23–29 px)
e a correção não aparece nos pixels (diferença média 0,71; 0% dos pixels mudou
mais de 10 níveis), mesmo com força 0,5. Na webcam real isso acontece se o
Tonny sentar longe da câmera. **O que mudou na v0.3.1:** quando o olho fica
abaixo de 18 px de largura (num quadro de 640), a linha de estado mostra
"rosto pequeno: chegue mais perto da camera". O aviso apareceu em 100% dos
quadros com rosto do v01, v03 e v05 — e em 0% dos vídeos v02, v04, v06 e v07.

## O que foi melhorado na v0.3.1 (resumo)

| # | Melhoria | Evidência no teste | Como foi verificado |
|---|---|---|---|
| 1 | Segura o rosto 0,25 s (anti-tremeluzir) | v06: 56,4% → 82,1% com rosto; v07: 25% → 42%; 20 e 17 holds | Teste unitário: hold conta 1× a 0,05 s e 2× a 0,10 s; expira a 0,50 s ("sem rosto"); re-teste nos 7 vídeos |
| 2 | Aviso "rosto pequeno" | v05: olho 12 px, correção invisível | Teste unitário: 80 px = sem aviso, 12 px = com aviso; re-teste: aviso em 100% do v05 e 0% do v02/v04 |
| 3 | Troca automática para Geometric se lento | Warp p90 72–76 ms vs Geometric p90 3–10 ms (v02/v04/v05) | Código revisado + `py_compile`; é política do `main()`, não aparece no teste de vídeo (que não roda o `main`) — precisa do teste no PC do Tonny |

A v0.3 ficou intacta. A v0.3.1 é uma cópia dela com essas 3 mudanças no
`contato_visual.py` (e no `testar_videos.py`, que passou a medir hold e rosto
pequeno). `python -m py_compile` OK em todos os arquivos. O `verificar.py` da
v0.3.1 passou em tudo, menos na webcam — esperado, porque não há webcam neste
computador Linux (o mesmo resultado da v0.3).

## Comparação v0.3 → v0.3.1 (mesmos 7 vídeos)

| Vídeo | Detecção v0.3 → v0.3.1 (com hold) | Corrigindo v0.3 → v0.3.1 | Olho mudou (warp) |
|---|---|---|---|
| v01 | 1,0% → 1,0% | 0% → 0% | 0 → 0 |
| v02 | 98,8% → 98,8% | 98,7% → 98,7% | 2,83 → 2,83 |
| v03 | 8,2% → 16,3% | 0% → 0% | 0 → 0 |
| v04 | 98,2% → 100% | 92,7% → 92,9% | 1,93 → 1,90 |
| v05 | 89,0% → 90,0% | 85,4% → 85,6% | 0,71 → 0,71 |
| v06 | 56,4% → 82,1% | 0% → 0% | 0 → 0 |
| v07 | 25,0% → 42,0% | 0% → 0% | 0 → 0 |

A correção em si não mudou (mesma força, mesma mudança nos pixels) — o hold só
evita o pisca-pisca e o aviso só orienta a posição. Isso é o esperado: as
mudanças são de estabilidade, não de efeito.

> **Aviso sobre os ms:** os ms totais da segunda rodada (v0.3.1) ficaram MAIORES
> que os da primeira (ex.: v02 warp 61,7 → 80,7 ms) — não por causa do código,
> e sim porque outro trabalho (a inspeção do instalador do NVIDIA Broadcast)
> estava rodando ao mesmo tempo neste mesmo computador (carga média 4,25, outro
> processo usando 66% da CPU). **Não compare ms entre as duas rodadas.** O que
> vale é a comparação dentro da mesma rodada (warp vs geometric) e as métricas
> de detecção/hold/rosto pequeno, que não dependem da carga. Além disso, este
> computador tem poucos núcleos compartilhados — o Xeon E5-2630 do Tonny tem 8
> núcleos, então os ms aqui são pessimistas. O número real só existe no PC dele.

## O que continua sem solução

- **Perfil / cabeça muito virada:** o MediaPipe não acha o rosto de lado
  (v01 1%, v03 8%). Não há correção a fazer no código sem trocar o detector —
  e o programa é para webcam de frente, então isso fica como limite conhecido.
- **Óculos com reflexo forte na lente (v07):** o reflexo cobre o olho; nada a
  corrigir. A proteção do reflexo do olho (tecla H) trata do brilho *dentro*
  do olho, não do reflexo da lente dos óculos.
- **Luz fraca (v06):** detecção cai para 56% e a cabeça inclinada desliga a
  correção. Luz de frente continua sendo a recomendação.
- **Rosto longe:** agora há aviso, mas o aviso não aproxima ninguém — é o Tonny
  quem precisa sentar mais perto.
- **Velocidade no Xeon:** os ms deste teste não valem para o PC dele. A meta
  continua sendo abaixo de 33 ms/quadro no PC dele, e a troca automática para
  o Geometric é só um plano B.

## O que ainda só o teste no Windows com webcam real pode provar

- Se fica natural num rosto real ao vivo (aqui só vimos fotos de vídeo).
- Quantos ms/quadro dá no Xeon E5-2630 (não neste servidor).
- Se a OBS Virtual Camera aparece e funciona no Windows dele.
- Óculos, luz fraca, mão/cabelo no olho e cabeça virada na vida real.
- Se a troca automática para o Geometric acontece quando precisa — e se ela
  ajuda ou atrapalha (ela só existe no `main()`, que não foi testado aqui).
- Se o aviso de rosto pequeno aparece na hora certa na prévia.

## Arquivos deste teste

- `teste_video/testar_videos.py` — o harness (abre vídeos, roda warp e geometric,
  mede e salva quadros).
- `teste_video/videos/` — os 7 vídeos cortados (8 MB no total).
- `teste_video/quadros/` — antes/depois e olhos ampliados de cada vídeo.
- `teste_video/resultados.json` — todas as métricas da v0.3.1.
- Os resultados da v0.3 (para comparar) estão em
  `../v0.3/teste_video/resultados.json`.
- `teste_video/venv/` — ambiente Python do teste (só na v0.3, não copiado
  para a v0.3.1; para rodar de novo, use o Python da v0.3 ou crie outro venv
  com o `requirements.txt`).

**NÃO TESTADO no Windows, com webcam real, ao vivo — nem a v0.3, nem a v0.3.1.**
