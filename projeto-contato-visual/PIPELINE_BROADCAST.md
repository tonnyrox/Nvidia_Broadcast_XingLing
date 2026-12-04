# Pipeline do NVIDIA Broadcast Eye Contact (Maxine) — e como adaptar para o nosso projeto CPU

Data: 2026-12-04. Português simples, sem inventar.

**Regra deste documento:** tudo que vem de fonte pública traz a fonte.
Tudo que não foi encontrado em fonte pública está marcado como **DESCONHECIDO**.
Nada do modelo proprietário Maxine foi extraído, copiado ou reutilizado:
os modelos nem estão no instalador do Broadcast v2.3.0 — chegam por OTA
depois de confirmar uma RTX (ver `inspecao-broadcast/INSPECAO_BROADCAST.md`).
O objetivo aqui é entender o **passo a passo** e copiar a **ideia**, não o código.

**Para quem é:** Tonny. PC: Xeon E5-2630 v3, RX 580 8 GB, 16 GB RAM,
Windows 10/11 sempre, sem NPU, sem RTX, não troca a placa.
Nosso projeto: `v0.3.1/` — MediaPipe Face Landmarker + `warp.onnx`
(base icontact) + modo Geometric + câmera virtual do OBS, só CPU.
Meta: abaixo de 33 ms por quadro.

---

## Fontes usadas (o que cada uma realmente diz)

| # | Fonte | O que ela diz (resumo) |
|---|---|---|
| F1 | Blog técnico NVIDIA, "Improve Human Connection in Video Conferences with NVIDIA Maxine Eye Contact", 2023-01-12 — https://developer.nvidia.com/blog/improve-human-connection-in-video-conferences-with-nvidia-maxine-eye-contact/ | A descrição mais completa do pipeline: eye patch, landmarks 2D + pose 6DOF, normalização pela pose, recorte 256×64, encoder-decoder desembaraçado, blending de volta, cone de ~20°, queda suave, piscada/oclusão, latência < 5 ms com TensorRT, treino com ~4 milhões de imagens (25% sintéticas). |
| F2 | Docs NVIDIA Maxine NIM, Eye Contact — Overview — https://docs.nvidia.com/nim/maxine/eye-contact/1.0.0/overview | Mesma arquitetura em resumo: patch extraído pelo face tracking, pose entra na rede, encoder estima o olhar + embeddings, decoder redireciona, blending com transformação inversa. Plataforma: CUDA + TensorRT + Triton. |
| F3 | Docs NVIDIA Maxine AR SDK — Using the AR Features, Eye Contact — https://docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/using-ar-features.html | Como chamar o recurso: `GazeRedirection`, modos Gaze Estimation (só estima, `GazeRedirect=false`) e Gaze Redirection (`=true`, devolve a imagem inteira corrigida). Só **um rosto** por quadro. Saídas: vetor de olhar (pitch, yaw em radianos), landmarks, pose da cabeça (quaternion), translação da cabeça. Look Away aleatório opcional e Range Control. |
| F4 | Docs NVIDIA Maxine AR SDK — Properties for Eye Contact — https://docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/properties.html | Os parâmetros exatos: `BatchSize` máx. 1, landmarks 68 ou 126, `DetectClosure` padrão **ligado**, `EyeSizeSensitivity` 2–5, `UseCudaGraph`, `EnableLookAway`, e todos os limiares de pitch/yaw (ver passo 8). |
| F5 | Docs NVIDIA Maxine NIM — Advanced Usage — https://docs.nvidia.com/nim/maxine/eye-contact/1.0.0/advanced-usage | Os mesmos parâmetros na versão NIM (servidor): `temporal`, `detect_closure` (padrão 0 no NIM), `eye_size_sensitivity` 2–6 (padrão 3), `enable_lookaway`, limiares (ver passo 8). Modelos baixados do NGC na primeira execução do container. |
| F6 | Ganin et al., DeepWarp (ECCV 2016) — https://arxiv.org/abs/1607.07215 | A família "warp": rede que recebe o recorte do olho + ângulo desejado e devolve um **campo de fluxo** (para onde cada pixel vai) + correção de brilho, em grossa-para-fina. É a ideia ancestral do nosso `warp.onnx`. |
| F7 | Isikdogan et al., "Eye Contact Correction using Deep Neural Networks" (ECC-Net, Intel, 2019) — https://ar5iv.labs.arxiv.org/html/1906.05378 | O modelo "warp por olho" feito para CPU: recorte de **um olho só**, redimensionado para **64×32**, rede encoder-decoder estilo U-Net que devolve **campo de fluxo (2 canais) + mapa de brilho (1 canal)**. Sem ângulo de entrada na inferência (o alvo é sempre o centro). Mecanismos de controle (força, distância, pose, abertura do olho) + filtro temporal alfa-beta sobre o campo de fluxo. Treino bidirecional, olho esquerdo espelhado para virar direito. Roda em tempo real em CPU comum. |
| F8 | Hsu et al., "Look at Me!" (2019) — https://people.cs.nycu.edu.tw/~yushuen/data/LookAtMe19.pdf | Variante warp: CNN que calcula o campo de fluxo para deslocar os pixels da região dos olhos, com perdas para preservar a forma do olho/pálpebra e a cor ao redor. |
| F9 | NVIDIA Broadcast 1.4 (jan/2023) — https://www.nvidia.com/en-in/geforce/news/jan-2023-nvidia-broadcast-update/ | Eye Contact lançado no Broadcast 1.4 (beta). "Os olhos mantêm a cor natural e as piscadas, e há um recurso de desligamento caso você olhe para longe demais." |
| F10 | Inspeção local do instalador v2.3.0 — `inspecao-broadcast/INSPECAO_BROADCAST.md` | Instalador 198.199.864 bytes, SHA256 `c59e4bcb…`, 7-Zip SFX, 283 arquivos / ~700 MB descompactados, **nenhum `.onnx`/`.trt`/`.pt`**. Modelos chegam por OTA. UI Electron + `NvBroadcastCore.dll` (3 MB) + câmera virtual própria (~563 KB) + OpenCV 4.10 (72 MB). |

---

## 1. O pipeline do Broadcast / Maxine, passo a passo

São **10 passos**. Os passos 1–6 são "achar o olho e medir para onde ele olha".
Os passos 7–8 são "a rede que corrige". Os passos 9–10 são "devolver e sair".

```
Webcam (até 1920x1080 @ 30 fps, Windows, RTX)
  |
  v
[1] Captura do quadro
  |
  v
[2] Detecção do rosto (face detection) — 1 rosto, o maior
  |
  v
[3] Landmarks 2D (68 ou 126 pontos) + confiança de cada ponto
  |
  v
[4] Pose da cabeça 6DOF (quaternion + translação)
  |
  v
[5] Normalização do rosto pela pose
  |
  v
[6] Recorte do eye patch: 256 x 64 px, UM recorte com os DOIS olhos
  |
  v
[7] Rede encoder-decoder desembaraçada: estima o olhar + embeddings,
      gira SÓ o fator "olhar" e REGENERA o patch inteiro
  |
  v
[8] Controles: faixa de ~20°, queda suave, piscada/oclusão, look away,
      filtro temporal
  |
  v
[9] Blending do patch corrigido de volta no quadro (transformação inversa)
  |
  v
[10] Saída: quadro corrigido -> câmera virtual do Broadcast
       -> Zoom / Meet / Teams / OBS (o app aparece como "NVIDIA Broadcast")
```

### Passo 1 — Captura do quadro

- **Broadcast:** pega o quadro da webcam. A recomendação prática (XDA, guia de uso)
  é **não passar de 1920×1080 a 30 fps**, porque resolução maior pesa na GPU
  junto com o efeito. Requisito oficial: RTX 2060 ou melhor, 8 GB RAM,
  Windows 10/11 64-bit, driver 572.61+. O app em si é grátis.
- **Nosso (v0.3.1):** `cv2.VideoCapture` com DSHOW, padrão **640×480**
  (antes era 1280×720). Motivo: no Xeon, cada pixel a mais custa ms.
  A prévia na tela é reduzida para 640 de largura.
- **Adaptação:** nenhuma mudança aqui — 640×480 é a decisão certa para CPU.
  Só lembrar: a NVIDIA trabalha em 1080p porque a GPU aguenta; nós não.

### Passo 2 — Detecção do rosto

- **Broadcast:** face detection do Maxine. Em vídeo (modo temporal), só
  **um rosto** é devolvido: o maior no primeiro quadro, depois ele é
  **rastreado** nos quadros seguintes (F3). Se nenhum rosto for achado,
  não há correção — o quadro passa intacto.
- **Nosso:** MediaPipe Face Landmarker, `num_faces=1`, modo VIDEO.
  Sem rosto, `corrigir()` devolve o quadro intacto. Na v0.3.1, se o
  detector perder o rosto por até **0,25 s**, seguramos os últimos
  pontos (anti-tremeluzir) — no teste com vídeos, isso subiu a detecção
  de 56% para 82% num vídeo de luz fraca.
- **Adaptação:** já estamos alinhados. A diferença é que o Maxine
  rastreia o rosto entre quadros dentro do próprio detector (temporal);
  nós seguramos os pontos por 0,25 s por fora. Isso é suficiente por
  enquanto — não vale trocar o detector só por isso.

### Passo 3 — Landmarks 2D + confiança

- **Broadcast:** landmarks **2D, 68 ou 126 pontos** (o usuário escolhe o
  tamanho — F4), cada ponto com um valor de **confiança**. É essa
  confiança que depois decide se o olho está visível ou coberto (passo 8).
  Se os landmarks não forem passados, o recurso roda a detecção sozinho
  e pega o maior rosto (F3).
- **Nosso:** MediaPipe devolve **478 pontos 3D** (x, y, z). Usamos:
  cantos dos olhos (33/133 e 362/263), centros das íris (468 e 473),
  pálpebras (159/145 e 386/374) e pontos da cabeça (10, 152, 234, 454).
  O MediaPipe **não** devolve confiança por ponto na nossa chamada —
  por isso a nossa guarda de oclusão é uma heurística (cor de pele),
  não confiança de landmark.
- **Adaptação:** manter os 478 pontos 3D — eles são **mais** informação
  que os 68/126 2D da NVIDIA, e já temos eles de graça. O que falta é
  um sinal de confiança: quando o MediaPipe perder o rosto, já tratamos
  (hold de 0,25 s). Não há nada a copiar aqui.

### Passo 4 — Pose da cabeça 6DOF

- **Broadcast:** a pose da cabeça sai do face tracking como
  **quaternion + translação (x, y, z)** (F3, F4). "6DOF" = 3 rotações
  (pitch = cima/baixo, yaw = lado, roll = inclinação) + 3 translações.
  A pose tem dois usos: (a) normalizar o rosto (passo 5) e (b) entrar
  na rede de eye contact junto com o patch (F2).
- **Nosso:** `angulos_cabeca(p)` calcula pitch e yaw a partir dos
  pontos 3D do MediaPipe (vetor através da face + vetor queixo–testa).
  Roll **não** é calculado separadamente — mas o recorte já é alinhado
  pela linha dos cantos dos olhos, o que corrige o roll na prática.
  Translação (distância) **não** é medida — usamos o tamanho do olho
  em pixels como proxy de distância (aviso "rosto pequeno" abaixo de
  18 px de olho num quadro de 640).
- **Adaptação (v0.4, prioridade média):** calcular a distância
  aproximada (tamanho do olho / tamanho esperado) e usá-la como um
  dos fatores de força, como o ECC-Net faz (F7, seção 7). Hoje só
  avisamos "rosto pequeno"; o ideal é a força cair junto com a
  distância, não só o aviso.

### Passo 5 — Normalização do rosto pela pose

- **Broadcast:** "This head pose is then used to normalize the face
  in the video frame" (F1). Ou seja: antes de recortar, o rosto é
  girado/escalado para uma posição padrão, para a rede sempre ver
  o olho do mesmo jeito, qualquer que seja a pose da cabeça.
  **Como** exatamente é feita essa normalização (qual matriz, qual
  ponto de referência) — **DESCONHECIDO**: o blog e as docs dizem
  *que* normaliza, não *como*.
- **Nosso:** não normalizamos o rosto inteiro. Normalizamos **cada
  olho separadamente**: o recorte é construído ao longo do eixo
  canto–canto do olho (isso tira o roll) e com tamanho proporcional
  à distância entre os cantos (isso tira a escala). A pose da cabeça
  **não** entra no recorte — ela só entra depois, como trava de força
  (cabeça > 20° começa a desligar, > 35° desliga).
- **Adaptação (v0.4, prioridade alta — ver seção 3):** o nosso
  recorte já faz metade da normalização da NVIDIA (roll + escala).
  O que falta é a normalização pela **pose**: girar o recorte para
  compensar o yaw/pitch da cabeça antes de mandar para o `warp.onnx`.
  Isso é um experimento, não uma certeza — o `warp.onnx` foi treinado
  com recortes alinhados pelos cantos, sem normalização de pose.
  Testar em vídeo antes de adotar.

### Passo 6 — O recorte dos olhos (o passo que o Tonny perguntou)

- **Broadcast / Maxine:** **UM recorte só, com os dois olhos juntos:
  256×64 px**, cortado do quadro já normalizado (F1, F2). Proporção
  4:1 (largo e baixo — cabem os dois olhos lado a lado). É esse
  patch único que entra na rede. A rede devolve o patch inteiro
  corrigido, e ele é colado de volta.
- **Nosso (v0.3.1):** **DOIS recortes separados, um por olho:
  96×64 px cada** (`LARG, ALT = 96, 64` em `contato_visual.py`).
  Cada recorte é alinhado pelos cantos daquele olho
  (`recortar()` usa `cv2.remap` em 192×128 e reduz para 96×64).
  A largura do recorte é `distância entre os cantos / 0,55`
  (`FRACAO_CANTOS = 0.55`) — ou seja, o recorte é ~1,8× mais largo
  que o olho. A altura é a largura × 64/96. O olho esquerdo é
  **espelhado** antes de entrar no modelo, porque o modelo só
  conhece um olho (o direito) — e desespelhado depois.
- **A família warp (F6, F7) usa um olho por vez:** o ECC-Net (F7)
  recebe um patch de **um olho só, 64×32 px**, e o DeepWarp (F6)
  também trabalha por olho. O `warp.onnx` herdado do icontact segue
  essa família: entrada `img [1,3,64,96]` + `turn [1,2]`,
  saídas `flow [1,2,64,96]` + `bright [1,1,64,96]`
  (verificado em 2026-12-04). Ou seja: **o nosso recorte por olho
  não é um erro — é a arquitetura warp.** A NVIDIA usa um patch
  único porque a rede dela é **generativa** (passo 7), não warp.
- **O que mudar (detalhado na seção 3):** não trocar o recorte por
  256×64 agora — o `warp.onnx` não aceitaria. O ganho real está
  em (a) normalizar o recorte pela pose, (b) testar um recorte
  único 256×64 só quando houver um modelo generativo próprio,
  (c) manter a proporção e o espelhamento como estão.

### Passo 7 — A rede que corrige (o coração — e a maior diferença)

**Broadcast / Maxine — rede generativa, desembaraçada:**

- Arquitetura **encoder-decoder desembaraçada** (F1, F2). O encoder
  separa ("desembaraça") o conteúdo do patch em fatores latentes:
  (a) fatores que não são da pessoa — iluminação, sombras, balanço
  de branco, matiz, desfoque; (b) fatores da pessoa — cor da pele,
  forma do rosto e do olho, **óculos**, olhar; (c) pose da cabeça.
  Cada fator tem um "estado" (Ri) codificado por ângulo de rotação.
- Para corrigir, a rede **gira só o fator "olhar"** e manda todos os
  fatores (originais + transformado) para o decoder, que
  **regenera o patch inteiro** — ele redesenha os olhos olhando
  para a frente, mantendo luz, cor, óculos e pose.
- Perdas de treino (F1): reconstrução L1 (pixel a pixel),
  perda funcional L2 (diferença nas features, prioriza a posição
  da íris), perda de desembaraço (misturar fatores e recuperar).
- Treino: **~4 milhões de imagens, ~25% sintéticas** (F1).
- Latência: **< 5 ms por quadro** com TensorRT em GPU NVIDIA (F1).
- **Arquitetura exata — DESCONHECIDO:** número de camadas, número
  de parâmetros, tamanho dos embeddings, como o estado Ri é
  calculado — nada disso é público. O modelo em si é fechado e
  chega por OTA.

**Nosso — rede warp, por olho:**

- O `warp.onnx` **não regenera nada**: ele devolve um **campo de
  fluxo** (para onde cada pixel vai, 2 canais) + um **mapa de brilho**
  (1 canal, para clarear o branco do olho que some ao girar).
  É a mesma ideia do ECC-Net (F7) e do DeepWarp (F6): "desloca os
  pixels que já existem, não inventa pixel novo". Vantagens: não
  alucina detalhe (não inventa cílio, não muda a cor do olho),
  é leve, e a força pode ser escalada multiplicando o fluxo.
  Desvantagem: se o olho precisa "aparecer" onde não havia pixel
  (olhar muito para o lado), não há o que deslocar — deforma.
- Entrada: o recorte 96×64 + o giro desejado `turn [pitch, yaw]`
  em graus (nós calculamos o giro a partir da leitura do olhar
  menos a calibração — ver passo 8). Saída: fluxo + brilho.
- Depois do warp, o nosso **modelo pessoal** (U-Net residual,
  treinado com os olhos do Tonny) pode retocar o recorte movido.
  Isso é o mais perto que chegamos do "regenerar" da NVIDIA —
  mas é um retoque, não uma regeneração.
- Latência medida: correção warp **p90 72–76 ms** neste computador
  Linux de teste; Geometric **3–10 ms** no mesmo vídeo
  (`TESTE_VIDEOS.md`). Ou seja: o warp é o gargalo, não o detector.
- **Adaptação:** não dá para virar generativo sem treinar um modelo
  generativo novo (meses de trabalho + dados). O caminho realista
  na v0.4 é: (a) deixar o warp mais rápido (ver seção 5),
  (b) melhorar o modelo pessoal para ele fazer mais do trabalho
  de "regenerar" (treino com mais pares, mais épocas),
  (c) manter o Geometric como plano B rápido.

### Passo 8 — Controles: faixa, queda suave, piscada, oclusão, look away, temporal

É aqui que a NVIDIA e o nosso projeto mais se parecem — e onde os
números dela são públicos e copiáveis.

| Controle | Broadcast / Maxine (fonte) | Nosso v0.3.1 | Adaptação |
|---|---|---|---|
| Faixa de trabalho (olhar) | Cone de **~20°** de pitch e yaw (F1). NIM: `gaze_pitch/yaw_threshold_low` padrão **20°**, `high` padrão **30°** (F5). Abaixo de 20° corrige 100%; de 20° a 30° a correção vai sumindo; acima de 30° desliga. | Perfil "normal": vertical 15° total / 30° zero; lateral 5° total / 12° zero. Perfil "amplo": lateral 10°/20°. Perfil "nvidia": 15°/25°. Ou seja: o nosso lateral é **mais estreito** que o da NVIDIA (12° vs 30°). | **v0.4, prioridade alta:** criar um perfil "nvidia-20-30" com lateral 20°/30° e vertical 20°/30°, igual aos padrões do NIM, e testar em vídeo se deforma menos do que tememos. O medo de deformar a 15° veio de um teste com foto; em vídeo pode ser diferente. |
| Faixa de trabalho (cabeça) | NIM: `head_pitch_threshold_low` **15°**, `high` **25°**; `head_yaw_threshold_low` **25°**, `high` **30°** (F5). | Cabeça: começa a desligar a 20°, desliga a 35° (qualquer direção). | **v0.4:** separar pitch e yaw da cabeça como a NVIDIA faz (pitch 15°/25°, yaw 25°/30°), em vez de um único limite 20°/35°. É só mudar `trava_geral` em `corrigir()`. |
| Queda suave (transição) | "Transition region": o olhar redirecionado vai do centro para o olhar real **aos poucos**, com velocidade parecida com o movimento natural do olho; quando chega perto do olhar real, desliga de vez (F1, "Addressing transitional drop-off"). Sacadas rápidas também entram nessa transição. | `caindo()` = rampa linear entre "total" e "zero" + suavização de 150 ms na força (`passo = dt / 0.15`) + filtro OneEuro no olhar. | Já temos o equivalente. **v0.4, prioridade baixa:** trocar a rampa linear por uma curva em S (como `suavizar_subida`, que já existe no código) nos limiares de olhar/cabeça, para a transição ficar ainda mais parecida com a da NVIDIA. |
| Piscada | "Capable of detecting and preserving eye blinks" (F1). AR SDK: `DetectClosure` padrão **ligado** (F4); NIM: `detect_closure` padrão 0, opcional (F5). | Abertura do olho: correção sobe de 0,10 a 0,18 (`subindo(abertos[i], 0.10, 0.18)`) — olho fechado = força zero. | Alinhado. Nada a mudar. |
| Oclusão (mão/objeto) | "Turns off the gaze redirection effect after detecting an occlusion indicated by the **low confidence of landmark estimation**" (F1). Ou seja: a NVIDIA usa a **confiança dos landmarks** como sinal. | Guarda de oclusão própria: fração de cor de pele na caixa do olho > 0,65 por 4 quadros seguidos (tecla O desliga). Não existe no icontact. | **v0.4, prioridade média:** a nossa heurística é o ponto fraco (pode desligar com armação grossa de óculos). Melhorar: exigir também que a íris suma (diâmetro da íris inválido) antes de desligar — dois sinais em vez de um. |
| Reflexo especular (brilho do olho) | **DESCONHECIDO** para a Maxine: nenhuma fonte pública descreve como ela trata o reflexo. O blog diz que o encoder preserva "iluminação" como fator, mas não diz como o brilho é tratado ao girar. | Portado do icontact na v0.3: tira o brilho antes do giro (abertura morfológica, brilho mais estreito que 34% do diâmetro da íris) e recoloca depois, seguindo **metade** do movimento da íris (tecla H). | Nada a copiar da NVIDIA aqui — o nosso método já é o conhecido na literatura warp. Manter. |
| Óculos | O encoder trata óculos como fator da pessoa, preservado na regeneração (F1). Detalhes de como — **DESCONHECIDO**. | A coleta avisa de reflexo forte; o treino pode incluir óculos (`--oculos`). O warp deforma o reflexo da lente junto com o olho se a proteção H estiver desligada. | Manter H ligado por padrão (já está). |
| Look away (evitar olhar fixo) | Opcional, desligado por padrão: de vez em quando desvia o olhar por um instante para não parecer "olhar fixo". AR SDK: `EnableLookAway`, `LookAwayOffsetMax` padrão 5° (0–10°), intervalo mín. 100 quadros, faixa 250 (F4). NIM: mesmos nomes (F5). | **Não temos.** | **v0.4, prioridade baixa (opcional):** um "look away" leve e opcional (desligado por padrão), só para reuniões longas. Não é o foco do Tonny — deixar para depois da v0.4. |
| Tamanho do olho (sensibilidade) | `EyeSizeSensitivity` 2–5 (AR SDK) / 2–6 (NIM), padrão **3**. Valor maior = região do olho maior (F4, F5). | Aviso "rosto pequeno" se o olho < 18 px num quadro de 640. Sem parâmetro de sensibilidade. | **v0.4, prioridade média:** transformar o 18 px fixo num parâmetro de config (ex. `olho_min_px`, 14–24), equivalente ao `EyeSizeSensitivity` da NVIDIA. |
| Filtro temporal | `Temporal` = otimização temporal dos landmarks; no AR SDK só com `BatchSize=1` (F4). NIM: `temporal` padrão ligado (F5). | OneEuro no olhar (corte mín. 1,0, beta 0,2) + mistura do mapa de fluxo com o anterior (25% + 75% conforme a mudança) + hold de rosto 0,25 s. | Alinhado na ideia (filtrar o **fluxo**, não os pixels — igual ao ECC-Net, F7). Nada a mudar. |
| Estimação sem redirecionar | Modo "gaze estimation-only": devolve pitch/yaw sem corrigir (F1, F3). | Não temos modo só-estimação — mas o `leitura_olhar()` já calcula o olhar; seria só expor na tela. | **v0.4, prioridade baixa:** tecla para mostrar o olhar estimado (pitch/yaw) na tela, útil para calibrar. |

### Passo 9 — Blending de volta no quadro

- **Broadcast:** o patch corrigido volta ao quadro original com a
  **transformação inversa** da normalização (F1, F2). O resto do
  quadro não é tocado — só a região dos olhos muda.
- **Nosso:** `_girar_olho()` aplica o mapa de fluxo nos pixels
  originais da câmera (mantém a nitidez — não usa o recorte
  pequeno), com máscara de borda suave (`borda()` = 1 no meio,
  0 na beirada, curva em S) e soma o mapa de brilho. Depois soma
  o resíduo do modelo pessoal e recoloca o reflexo.
  É o equivalente funcional da "transformação inversa" da NVIDIA,
  feito por olho em vez de por patch único.
- **Adaptação:** nenhuma. O nosso blending já é o correto para
  a arquitetura warp. Só cuidar para a máscara não deixar borda
  visível — já é suave.

### Passo 10 — Saída pela câmera virtual

- **Broadcast:** o quadro corrigido sai pela **câmera virtual
  própria** (`NvVirtualCameraFilter_x64.dll`, ~563 KB, mais a
  versão x86). O usuário escolhe "NVIDIA Broadcast" como câmera
  no Zoom/Meet/Teams/OBS. Tudo local, sem nuvem.
- **Nosso:** `pyvirtualcam` → **OBS Virtual Camera**. O usuário
  escolhe "OBS Virtual Camera" na reunião. Também local, sem nuvem.
  O OBS precisa estar instalado, mas não precisa ficar aberto.
- **Adaptação:** nenhuma — a câmera virtual do OBS é o equivalente
  correto no nosso caso. Criar um driver próprio (como a NVIDIA
  fez) seria meses de trabalho e exigiria assinatura de driver
  no Windows. Não vale.

---

## 2. Diagrama do fluxo — lado a lado

```
BROADCAST / MAXINE (GPU, TensorRT)          NOSSO v0.3.1 (CPU, ONNX Runtime)
─────────────────────────────────          ─────────────────────────────────
Webcam até 1080p30                         Webcam 640x480 (DSHOW)
  |                                          |
  v                                          v
Face detection (1 rosto, maior)            MediaPipe Face Landmarker (1 rosto)
  |                                          |
  v                                          v
Landmarks 2D 68/126 + confiança            Landmarks 3D 478 pontos
  |                                          |
  v                                          v
Pose 6DOF (quaternion+translação)          Pose: pitch/yaw dos pontos 3D
  |                                          |
  v                                          v
Normaliza o rosto pela pose                Normaliza CADA OLHO pelos cantos
  |                                          |  (roll + escala; pose não entra)
  v                                          v
Recorte ÚNICO 256x64 (2 olhos)             Recorte POR OLHO 96x64 (x2)
  |                                          |  (esquerdo espelhado)
  v                                          v
Encoder desembaraçado:                     warp.onnx: fluxo + brilho
  estima olhar + embeddings                   (desloca pixels, não regenera)
  |                                          |
  v                                          v
Decoder REGENERA o patch                   Aplica o fluxo nos pixels
  com olhar para a frente                     originais + brilho
  |                                          |
  v                                          v
Controles: 20°/30°, piscada,               Controles: perfis normal/amplo/
  oclusão por confiança,                     nvidia, piscada 0,10-0,18,
  look away, temporal                        oclusão por cor de pele,
  |                                          hold 0,25 s, OneEuro
  v                                          v
Blending inverso no quadro                 Máscara de borda suave por olho
  |                                          |  (+ modelo pessoal + reflexo)
  v                                          v
Câmera virtual NVIDIA                      OBS Virtual Camera (pyvirtualcam)
  |                                          |
  v                                          v
Zoom / Meet / Teams                        Zoom / Meet / Teams
```

A diferença central, em uma frase: **a NVIDIA regenera os olhos;
nós deslocamos os pixels dos olhos.** Tudo o mais — detecção,
landmarks, pose, recorte, controles, blending, câmera virtual —
é o mesmo desenho, com nomes e números diferentes.

---

## 3. O recorte dos olhos — comparação detalhada e o que mudar

### 3.1 O que a NVIDIA faz (fontes públicas)

| Item | Broadcast / Maxine |
|---|---|
| Quantos recortes | **1 recorte único** com os dois olhos |
| Tamanho | **256 × 64 px** (proporção 4:1) |
| De onde sai | Do quadro **já normalizado pela pose** da cabeça |
| O que entra na rede | O patch 256×64 + a pose da cabeça |
| O que sai da rede | O patch inteiro regenerado, com o olhar para a frente |
| Por que um patch único | A rede generativa precisa ver os dois olhos juntos para manter simetria, óculos e luz coerentes |

### 3.2 O que o nosso faz hoje (v0.3.1, lido do código)

| Item | Contato Visual v0.3.1 |
|---|---|
| Quantos recortes | **2 recortes, um por olho** |
| Tamanho | **96 × 64 px cada** (proporção 3:2) |
| De onde sai | Do quadro original, alinhado pelo eixo canto–canto de cada olho |
| Largura do recorte | Distância entre os cantos / **0,55** → ~1,8× a largura do olho |
| Altura do recorte | Largura × 64/96 |
| Amostragem | `cv2.remap` em 192×128, reduzido para 96×64 (`INTER_AREA`) |
| Espelhamento | Olho esquerdo é espelhado antes do modelo e desespelhado depois (o modelo só conhece o olho direito) |
| O que entra no modelo | Recorte 96×64 RGB (0–1) + giro `turn [pitch, yaw]` em graus |
| O que sai do modelo | `flow [1,2,64,96]` + `bright [1,1,64,96]` |
| Normalização por pose | **Não há** — a pose só entra como trava de força depois |

### 3.3 O que mudar no nosso recorte — e o que NÃO mudar

**NÃO mudar agora:**

1. **Não trocar 2× 96×64 por 1× 256×64.** O `warp.onnx` espera
   exatamente 96×64 por olho. Trocar o recorte sem trocar o modelo
   quebra tudo. Um patch único só faz sentido com um modelo
   generativo novo — que não existe ainda.
2. **Não tirar o espelhamento.** Ele existe porque o modelo foi
   treinado só com o olho direito (mesma decisão do ECC-Net, F7:
   "treinamos só com olhos direitos, espelhando os esquerdos").
   Tirar o espelhamento pioraria a correção horizontal.
3. **Não mudar a proporção 96×64 nem o `FRACAO_CANTOS = 0,55` sem
   testar em vídeo.** Esses números vêm do icontact e funcionam
   nos testes com 7 vídeos (v02/v04 corrigem sem deformar).

**Mudar na v0.4 (experimento, testar em vídeo antes de adotar):**

1. **Normalizar o recorte pela pose (prioridade alta).**
   Hoje o recorte corrige roll (pelo eixo dos cantos) e escala
   (pela distância dos cantos), mas não o yaw/pitch da cabeça.
   A NVIDIA normaliza o rosto inteiro pela pose antes de recortar.
   Experimento: em `recortar()`, girar a caixa do olho pelo yaw
   da cabeça (compensar parte do yaw antes de mandar ao modelo),
   começando com 50% da compensação e medindo em vídeo se a
   deformação diminui quando a cabeça está virada. Se piorar,
   reverter — é um parâmetro, não uma certeza.
2. **Recorte com margem para o branco do olho (prioridade média).**
   O ECC-Net (F7) observa que o mapa de brilho existe porque,
   ao girar, falta branco do olho para recuperar. O nosso recorte
   já é 1,8× o olho, mas vale testar `FRACAO_CANTOS = 0,50`
   (recorte 2× o olho) em vídeo: se a deformação na borda diminuir,
   adotar; se ficar mais lento ou mais borrado, voltar para 0,55.
3. **Patch único como protótipo futuro (prioridade baixa, fora da v0.4).**
   Só quando (e se) treinarmos um modelo generativo próprio:
   aí sim o recorte passa a ser 256×64 único, normalizado pela
   pose, como a NVIDIA. Não é trabalho da v0.4 — é trabalho de
   um modelo novo.

---

## 4. Tabela de adaptação — passo a passo (resumo)

| Passo Broadcast | O que a v0.3.1 faz hoje | O que falta / como adaptar (CPU) | Desconhecido? |
|---|---|---|---|
| 1. Captura | 640×480 DSHOW | Nada — 640×480 é a decisão certa | Não |
| 2. Detecção do rosto | MediaPipe, 1 rosto, hold 0,25 s | Nada | Não |
| 3. Landmarks | 478 pontos 3D | Nada — mais pontos que a NVIDIA | Não |
| 4. Pose 6DOF | Pitch/yaw dos pontos 3D | Medir distância pelo tamanho do olho (v0.4, média) | Não (a pose exata da NVIDIA é quaternion; a nossa é equivalente) |
| 5. Normalização pela pose | Só roll + escala, por olho | Compensar yaw/pitch no recorte (v0.4, alta — experimento) | **DESCONHECIDO:** como a NVIDIA normaliza exatamente |
| 6. Recorte 256×64 único | 2× 96×64 por olho | Não trocar agora; testar margem 0,50 (v0.4, média) | Não |
| 7. Rede generativa | Warp (fluxo+brilho) + Geometric + modelo pessoal | Deixar o warp mais rápido; modelo pessoal fazer mais do "regenerar" (v0.4, alta) | **DESCONHECIDO:** arquitetura, camadas, parâmetros, pesos da Maxine |
| 8a. Faixa olhar 20°/30° | Normal 5°/12°, amplo 10°/20° | Perfil "nvidia-20-30" (v0.4, alta) | Não |
| 8b. Faixa cabeça 15°/25° pitch, 25°/30° yaw | 20°/35° único | Separar pitch e yaw (v0.4, alta) | Não |
| 8c. Queda suave | Rampa linear + 150 ms + OneEuro | Curva em S nos limiares (v0.4, baixa) | Não |
| 8d. Piscada | Abertura 0,10–0,18 | Nada | Não |
| 8e. Oclusão | Cor de pele > 0,65, 4 quadros | Exigir também íris sumida (v0.4, média) | **DESCONHECIDO:** limiar de confiança da NVIDIA |
| 8f. Reflexo | Tira e recoloca (metade do movimento) | Nada — a NVIDIA não documenta isso | **DESCONHECIDO** para a Maxine |
| 8g. Look away | Não temos | Opcional, desligado por padrão (depois da v0.4) | Não |
| 8h. Tamanho do olho | Aviso < 18 px | Parâmetro `olho_min_px` (v0.4, média) | Não |
| 8i. Temporal | OneEuro + mistura do fluxo + hold | Nada | Não |
| 9. Blending | Máscara suave por olho | Nada | Não |
| 10. Câmera virtual | OBS via pyvirtualcam | Nada | Não |
| Motor de inferência | TensorRT + CUDA + Tensor Cores | **ONNX Runtime CPU** — é a troca central, não tem volta | Não |
| Latência | < 5 ms/quadro (GPU) | Warp p90 72–76 ms aqui; meta < 33 ms total no Xeon | Não |

---

## 5. O que NÃO dá para saber (modelo fechado)

Marque estes itens como **DESCONHECIDO** em qualquer discussão futura.
Não invente número para eles.

1. **Código-fonte do Broadcast / Maxine.** Não está no instalador
   (só nomes e tamanhos de arquivos). Não foi desmontado nem será.
2. **Pesos do modelo Eye Contact.** Chegam por OTA após confirmar
   RTX. Não estão no instalador, não foram baixados, não serão copiados.
3. **Arquitetura exata da rede Maxine.** Sabemos que é encoder-decoder
   desembaraçado (F1). Não sabemos: número de camadas, canais,
   tamanho dos embeddings, como o estado Ri é calculado, nem o
   tamanho do modelo em MB.
4. **Como a normalização pela pose é feita.** Sabemos *que* existe
   (F1). Não sabemos a matriz, o ponto de referência, nem quanto
   ela compensa.
5. **Como a Maxine trata o reflexo especular.** Nenhuma fonte pública
   descreve. O nosso método (tirar e recolocar) vem do icontact,
   não da NVIDIA.
6. **Limiar de confiança de landmark para oclusão.** Sabemos que
   existe (F1). Não sabemos o valor.
7. **Por que o Broadcast 2.3.0 não lista o Eye Contact entre os
   efeitos do File Processor.** A NVIDIA não diz. Não assumir.
8. **Latência e qualidade exatas no PC do Tonny.** Só o teste dele
   no Windows com webcam real responde. Os ms deste Linux não valem
   para o Xeon.

---

## 6. Próximas mudanças no nosso código — v0.4, em ordem

Ordem = maior ganho para o objetivo (olhos naturais ao vivo no Xeon),
com menor risco.

### Prioridade 1 — Deixar o warp mais rápido (o gargalo)

- **O quê:** hoje a correção warp tem p90 de 72–76 ms neste Linux;
  o Geometric tem 3–10 ms. O warp sozinho já estoura a meta de 33 ms.
- **Como:** (a) rodar o `warp.onnx` num recorte menor quando o olho
  é pequeno (ex. 64×48 em vez de 96×64, com `cv2.resize` de volta);
  (b) testar `threads=4` no ONNX Runtime no Xeon (hoje o padrão é 2);
  (c) pular a inferência do warp em quadros alternados e reutilizar
  o mapa de fluxo do quadro anterior (o fluxo muda devagar).
- **Motivo:** sem isso, nada mais adianta — o programa não chega
  a 30 fps no Xeon nem com o resto perfeito.
- **Como medir:** `TESTE_VIDEOS.md` de novo, mesmos 7 vídeos,
  comparar p90 do warp antes/depois.

### Prioridade 2 — Perfil "nvidia-20-30" (faixa igual à da NVIDIA)

- **O quê:** novo perfil em `PERFIS` com olhar 20° total / 30° zero
  (pitch e yaw) e cabeça pitch 15°/25°, yaw 25°/30° — os números
  exatos dos padrões do NIM (F5).
- **Motivo:** o nosso perfil "normal" é mais estreito que o da
  NVIDIA no lateral (12° vs 30°). Pode ser que estejamos desligando
  a correção cedo demais por medo de deformar — medo que veio de
  um teste com foto, não de vídeo.
- **Como medir:** mesmos 7 vídeos + teste no PC do Tonny com G
  ligando/desligando. Se deformar, voltar ao perfil normal.

### Prioridade 3 — Normalizar o recorte pela pose (experimento)

- **O quê:** compensar parte do yaw/pitch da cabeça dentro de
  `recortar()`, antes do modelo (ver seção 3.3, item 1).
- **Motivo:** é o passo 5 da NVIDIA que mais nos falta. Pode
  diminuir a deformação com a cabeça virada.
- **Risco:** o `warp.onnx` não foi treinado com essa normalização.
  Por isso é experimento com botão de voltar, não mudança definitiva.

### Prioridade 4 — Oclusão com dois sinais

- **O quê:** só considerar o olho coberto se (a) a fração de pele
  for alta **e** (b) o diâmetro da íris ficar inválido/muito pequeno.
- **Motivo:** a heurística atual pode desligar com armação grossa
  de óculos ou sombra forte. Dois sinais erram menos que um.

### Prioridade 5 — Parâmetro de tamanho mínimo do olho

- **O quê:** trocar o 18 px fixo por `olho_min_px` no `config.json`
  (equivalente ao `EyeSizeSensitivity` 2–6 da NVIDIA).
- **Motivo:** o Tonny pode sentar mais perto ou mais longe; o
  programa deve se adaptar a ele, não o contrário.

### Depois da v0.4 (não agora)

- Look away opcional (desligado por padrão).
- Tecla para mostrar o olhar estimado (pitch/yaw) na tela.
- Patch único 256×64 — só com um modelo generativo novo.
- Treinar um modelo generativo próprio — trabalho de meses, não de uma versão.

---

## 7. Resumo em linguagem simples

O Broadcast faz assim: pega o quadro, acha o rosto, marca 68 ou 126
pontos, mede a posição da cabeça, gira o rosto para uma posição padrão,
recorta **os dois olhos juntos num retângulo de 256×64**, manda esse
retângulo para uma rede que **redesenha os olhos olhando para a câmera**
(mantendo a cor, a luz e os óculos), cola o retângulo de volta no quadro
e manda tudo para a câmera virtual. Se o olhar ou a cabeça passar de
~20°, ele vai desligando aos poucos; se piscar ou a mão tapar o olho,
ele desliga. Tudo isso em menos de 5 ms, porque roda na placa RTX.

Nós fazemos quase o mesmo desenho, mas com as peças trocadas para
caber no Xeon: MediaPipe em vez do detector da NVIDIA, **um recorte
de 96×64 por olho** em vez de um recorte único, e um modelo que
**desloca os pixels** em vez de redesenhar — porque deslocar é leve
e roda em CPU, e redesenhar precisaria da RTX. O que falta copiar
de verdade são os números (faixa de 20°/30°) e a normalização pela
pose — e o que falta resolver de verdade é a velocidade do warp.

O modelo da NVIDIA não está no instalador e não dá para copiar.
O caminho continua sendo o nosso: warp + Geometric + modelo pessoal,
cada versão um pouco mais perto do comportamento dele.
