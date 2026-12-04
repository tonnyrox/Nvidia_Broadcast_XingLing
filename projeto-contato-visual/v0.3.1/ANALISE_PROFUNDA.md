# Análise Profunda — Contato Visual v0.3

> Data: 2026-12-04. Tudo que não foi testado num PC Windows com webcam real
> está marcado como **NÃO TESTADO**. Nada aqui é promessa de resultado.

## 1. Resumo executivo (em linguagem simples)

O projeto já tem tudo que um programa de contato visual precisa para existir:
detectar o rosto, saber para onde o olho está olhando, mover o olho para a
câmera e mostrar isso como uma câmera virtual na reunião. O modelo base
(`warp.onnx`, herdado do Icontact) foi **verificado**: ele aceita exatamente o
formato que o código envia e responde ao giro. O código novo da v0.3 (modo
Geometric, proteção do reflexo, guarda de oclusão, verificação automática)
**rodou** num teste de fumaça em Linux — mas nenhum deles foi testado num
rosto real, numa webcam real, no Windows.

O maior risco não é o código: é o que ninguém mediu ainda — **se fica natural
num rosto real ao vivo** e **se o Xeon E5-2630 aguenta 30 fps**. O segundo
risco é o modelo pessoal: na v0.2 o número que dizia "melhorou 3%" era
otimista; na v0.3 o teste final é honesto e pode mostrar que o modelo pessoal
não ajuda — e isso é informação, não fracasso.

A ordem certa é: primeiro provar que o modo warp fica natural ao vivo no
Windows; só depois gastar horas coletando e treinando.

## 2. O que funciona no projeto atual

- **Detecção do rosto (MediaPipe Face Landmarker):** modelo pronto do Google,
  478 pontos 3D, roda no processador. É a parte mais madura do projeto.
  **NÃO TESTADO** ao vivo no Windows, mas é tecnologia amplamente usada.
- **Modelo base `warp.onnx`:** verificado em 2026-12-04 — entradas
  `img [1,3,64,96]` float32 e `turn [1,2]` float32; saídas `flow [1,2,64,96]`
  e `bright [1,1,64,96]`; 111 nós, opset 17, 24 initializers; entrada zero
  dá saída zero (identidade). O código chama o modelo no formato certo.
- **Lógica de correção (portada do Icontact):** recorte alinhado pelos cantos
  do olho, calibração de 3 s olhando para a lente, força, alcance e travas
  de segurança (ângulo lateral, cabeça, olho fechado, confiança). As travas
  conferem com o `gate.rs` do Icontact (15/30°, 5/12°, 20/35°, 0,10/0,18,
  0,5/0,8, fade 150 ms). Foi testado em foto no Linux; **NÃO TESTADO** ao vivo.
- **Câmera virtual (pyvirtualcam + OBS):** caminho padrão e conhecido.
  **NÃO TESTADO** no Windows (os arquivos `.bat` nunca rodaram).
- **v0.3 — modo Geometric:** implementado do zero a partir da descrição do
  Open-Broadcast (nenhum código copiado — o repositório não tem licença).
  Teste de fumaça em Linux: roda sem ONNX e muda os pixels dos olhos.
  **NÃO TESTADO** num rosto real.
- **v0.3 — proteção do reflexo:** portada fiel do `highlight.rs` do Icontact
  (abertura morfológica, limiar 34% da largura da íris, FOLLOW 0,5).
  Teste de fumaça: detectou um brilho sintético. **NÃO TESTADO** com óculos reais.
- **v0.3 — guarda de oclusão:** heurística nova (cor de pele na caixa do olho
  vs. bochecha, 4 quadros seguidos). Teste de fumaça: desligou com os olhos
  cobertos por cor de pele sintética. **NÃO TESTADO** com mão/cabelo reais.
- **v0.3 — robustez:** webcam com DSHOW + retorno sem MJPG, câmera virtual
  com `try/except`, modelo pessoal corrompido ignorado com aviso, log em
  arquivo, `verificar.py` com testes automáticos. Tudo isso rodou no teste de
  fumaça em Linux.

## 3. O que é arriscado ou está errado

### 3.1. Bugs encontrados na auditoria (e o que foi feito)

| # | Problema | Gravidade | Estado na v0.3 |
|---|---|---|---|
| 1 | `warp.onnx` nunca tinha sido inspecionado: formato de entrada/saída era suposição | Alta | **Verificado** — formato confirmado (ver §2) |
| 2 | `requirements.txt` sem `pip check`: o conflito scipy 1.11.4 × numpy 2.5.5 (relatado num venv) não tinha explicação | Média | **Esclarecido** — nenhum dos 5 pacotes depende de scipy; o conflito veio de outra coisa no venv. `instalar.bat` e `verificar.bat` agora rodam `pip check` |
| 3 | Proteção do reflexo não portada (a v0.2 dizia isso) | Média | **Portada** (`levantar_reflexo`) |
| 4 | Guarda de oclusão: o PROJETO.md v0.2 pedia para "portar" algo que **não existe** no Icontact — o `gate.rs` diz "NOT BUILT" | Média | **Corrigido** — heurística nova criada aqui, documentada como tal |
| 5 | Treino: a mesma validação escolhia a melhor época **e** decidia se salvava — a métrica de 3% era otimista (a v0.2 admitia) | Alta | **Corrigido** — divisão treino/validação/teste; a decisão usa só o teste final |
| 6 | Sem plano B quando o warp deforma ou fica lento | Média | **Criado** — modo Geometric (tecla V) |
| 7 | Sem verificação antes da reunião: o primeiro teste era dentro de uma chamada | Média | **Criado** — `verificar.bat`/`verificar.py` |
| 8 | Sem log: se fechasse sozinho, não havia como saber por quê | Média | **Criado** — `contato-visual.log` |
| 9 | Erro de tipo no modo Geometric novo: `de_x - x0` virava float64 (x0 é int64) e o `cv2.remap` rejeitava | Alta | **Encontrado e corrigido no teste de fumaça** — subtração agora em float32 |
| 10 | O PROJETO.md v0.2 dizia que o Gazester não existia / link privado | Baixa | **Corrigido** — Gazester existe (amanvicky/Gazester) |
| 11 | O PROJETO.md v0.2 dizia "Xeon E5-2030" | Baixa | **Corrigido** — é E5-2630 v3 |

### 3.2. Suposições não testadas (as mais perigosas)

1. **"O warp fica natural ao vivo."** Testado só em foto. Vídeo ao vivo tem
   piscada, micro-movimento da cabeça, mudança de luz e ruído da webcam.
   O modelo pode tremer ou deformar de um jeito que a foto não mostra.
2. **"O Xeon aguenta 30 fps."** Medido ~18 ms/quadro em 2 núcleos de um
   servidor em 1280×720 com imagem ampliada de foto — não é o Xeon, não é
   webcam real, não é 30 fps garantido. A v0.3 baixa o padrão para 640×480
   e pula quadros, mas **o número real no PC do Tonny ainda não existe**.
3. **"A câmera virtual aparece no Zoom/Teams/Meet."** Nunca testado.
   O OBS Virtual Camera costuma aparecer, mas versões do Teams e do Zoom
   às vezes bloqueiam câmeras virtuais — e a Microsoft já mudou isso antes.
4. **"O modelo pessoal melhora o olho real."** Treinado só com dados
   artificiais, 8 épocas. O treino honesto da v0.3 pode mostrar melhora
   zero — e aí a decisão certa é **não usar** o modelo pessoal.
5. **"A guarda de oclusão acerta."** É um chute educado com cor de pele.
   Óculos de armação grossa, sombra forte ou pele muito clara/escura podem
   desligar a correção sem motivo. O limiar (0,65) é um palpite.
6. **"O reflexo some com óculos."** A proteção foi portada, mas óculos geram
   reflexos grandes e móveis, bem diferentes do reflexo pequeno da córnea.
   Pode não resolver.
7. **"O MediaPipe não falha com óculos e pouca luz."** Os 478 pontos são
   robustos, mas óculos escuros e luz fraca degradam qualquer detector.
   Não há dado real.
8. **Ajuste de exposição/contraste da webcam:** o código não mexe nos
   controles da câmera (brilho, foco, exposição). Uma webcam barata em modo
   automático pode mudar a exposição no meio da reunião e confundir o modelo.

### 3.3. Lacunas vs. NVIDIA Maxine

| Recurso Maxine | Estado aqui | Comentário |
|---|---|---|
| Redesenhar o olho (generativo) | Só desloca pixels (+ Geometric) | Gerar de novo exigiria modelo maior e GPU; fora do alcance do Xeon |
| Alcance ~20° com qualidade | 15–30° total, com deformação a partir de ~15° | O warp pequeno deforma antes; o Geometric é pior nisso |
| Piscada preservada | Correção some ao fechar o olho | Comportamento aceitável, mas não é "preservar" — é desligar |
| Mão/cabelo no olho | Heurística nova, não testada | A Maxine usa o modelo; aqui é cor de pele — frágil |
| Reflexo mantido | Portado do Icontact | Funciona para reflexo pequeno; óculos é outro problema |
| Rastreamento temporal (não tremer) | Suavização simples de força (EMA) | Sem filtro de Kalman nem estabilização de landmarks — pode tremer ao vivo |
| Robustez a óculos/luz | Avisos na coleta; nada no ao vivo | Sem adaptação de exposição nem modelo treinado com óculos |

## 4. Trocas de tecnologia consideradas e decididas

Todas as decisões abaixo são para **Xeon E5-2630 v3 + RX 580, Windows 10/11,
só CPU, sem gastar dinheiro**. O que é "melhor" no geral nem sempre é melhor aqui.

### MediaPipe Face Landmarker vs. OpenFace
- **MediaPipe (escolhido):** Python pronto, 478 pontos 3D, um arquivo só,
  roda em CPU, licença Apache-2.0. Contra: é uma caixa-preta do Google,
  pesado para um núcleo só, e o `__del__` cospe um erro feio ao fechar
  (só na saída, pode ignorar).
- **OpenFace (descartado):** C++, estima olhar e cabeça, mas não corrige
  nada — seria só trocar o detector. Compilar no Windows é trabalho extra
  sem ganho claro, e ele também não resolve óculos/luz.
- **Decisão:** manter o MediaPipe. Se ele falhar com óculos, o plano B é
  coletar dados com óculos, não trocar o detector.

### ONNX Runtime vs. PyTorch (ao vivo)
- **ONNX Runtime (escolhido):** o `warp.onnx` já existe e é pequeno
  (2,5 MB); o runtime é leve, não precisa do PyTorch ao vivo, e roda em
  1–2 threads no Xeon. Contra: modelo fixo, sem treino em tempo real.
- **PyTorch ao vivo (descartado):** pesado para carregar, mais lento para
  iniciar, sem vantagem para um modelo que já está treinado.
- **Decisão:** ONNX ao vivo; PyTorch só no treino, em outro ambiente
  (`requirements-treino.txt`).

### Warp (deslocar pixels) vs. generativo vs. geométrico
- **Warp (principal):** barato (um mapa de fluxo 64×96 por olho), rápido,
  e é o que o Icontact já provou que funciona. Contra: deforma a íris em
  ângulo grande e não cria detalhe que não existe.
- **Generativo (descartado):** é o que a NVIDIA faz — redesenhar o olho.
  Exigiria um modelo muito maior, dados de treino enormes e, na prática,
  GPU. No Xeon seria lento demais.
- **Geométrico (reserva):** mover a íris como um disco é instantâneo e
  nunca "alucina" — mas parece colado e não corrige o branco do olho.
  É o plano B certo para quando o warp falha, não o modo principal.
- **Decisão:** warp como padrão, Geometric como reserva (tecla V), e o
  modelo pessoal como retocador por cima do warp.

### pyvirtualcam + OBS vs. câmera virtual nativa
- **pyvirtualcam + OBS (escolhido):** o OBS já é conhecido do Tonny, a
  câmera virtual dele é estável e aparece nos programas de reunião.
  Contra: exige instalar o OBS.
- **Câmera virtual nativa (descartado):** escrever um driver de câmera
  virtual para Windows (DirectShow/Media Foundation) é um projeto à parte,
  com assinatura de driver e risco de travar o sistema. Não vale o esforço
  quando o OBS resolve.
- **Decisão:** manter OBS + pyvirtualcam. Se o OBS falhar, o programa
  continua só com a prévia (não trava).

### Python vs. Rust
- **Python (escolhido):** o projeto já existe em Python, é fácil de mudar,
  e o Tonny (e outra IA) já mexem nele. Contra: mais lento que Rust e
  depende de um monte de pacotes.
- **Rust (descartado):** é a linguagem do Icontact original e seria mais
  rápida — mas reescrever tudo em Rust para ganhar alguns ms não vale o
  custo, e o Tonny não conseguiria manter o código sozinho.
- **Decisão:** Python. Se um dia o gargalo for o Python e não o modelo,
  a primeira otimização é reduzir a resolução e pular quadros (já feito),
  não reescrever a linguagem.

### Windows 10/11 como único alvo
- O sistema do Tonny é sempre Windows 10 e 11. Projetos de macOS e Linux
  (coreml-eye-contact, Mirada, nvidia-broadcast-linux, FaceRay no macOS)
  servem só como **fonte de ideias e de código para portar para o
  Windows**. Não há port para Mac nesta versão nem no roadmap: adaptar
  para Mac seria trabalho que não serve ao objetivo do Tonny e dividiria
  o esforço de teste.

## 5. O que ainda falta decidir (perguntas abertas)

1. **O warp fica natural ao vivo?** Só o teste no PC real responde.
   Se tremer, o próximo passo é estabilizar os landmarks (filtro temporal),
   não trocar de modelo.
2. **O modelo pessoal vale a pena?** O teste honesto da v0.3 vai dizer.
   Se a melhora no teste final for menor que 3%, a resposta é "não use".
3. **Óculos:** se o Tonny usa óculos nas reuniões, os dados de treino
   precisam ser com óculos — e o reflexo da lente pode ser o limite real
   do projeto.
4. **O Geometric pode virar o modo principal?** Só se o warp deformar
   demais ao vivo. A comparação é feita com a tecla V no teste.

## 6. Roadmap v0.3 → v1.0 (priorizado)

**Fase 1 — Provar que funciona (agora, sem escrever código novo)**
1. Rodar `verificar.bat` e `iniciar.bat` no PC real; medir ms/quadro.
2. Chamada de teste no Zoom/Teams/Meet com a OBS Virtual Camera.
3. Comparar warp × Geometric × desligado ao vivo e anotar.
4. Decidir se a guarda de oclusão ajuda ou atrapalha.

**Fase 2 — Deixar estável (só depois da Fase 1)**
5. Estabilização temporal dos landmarks (reduzir tremor) se o vídeo tremer.
6. Controles de exposição/brilho da webcam (se a luz variar no meio da reunião).
7. Coleta + treino do modelo pessoal com os óculos e a luz reais — e aceitar
   o resultado do teste final, mesmo que seja "não salvei".
8. `.exe` com ícone (PyInstaller), para não depender do Python instalado.

**Fase 3 — Melhorar a qualidade (só se as fases 1 e 2 estiverem boas)**
9. Modelo pessoal maior ou treinado com mais rodadas (mais dados, não mais épocas).
10. Investigar o que o coreml-eye-contact e o nvidia-broadcast-linux fazem de
    diferente no recorte — como ideia para portar, não como dependência.
11. Modo "só quando olha para a tela" mais fino (hoje o alcance já desliga,
    mas a transição pode ficar mais suave).

**Fora do escopo (não fazer):** port para Mac; driver de câmera virtual
próprio; modelo generativo; comprar hardware; usar o modelo da NVIDIA
(proprietário, exige RTX).

## 7. Como foi verificado (para não confundir com teste real)

- `warp.onnx` inspecionado com onnxruntime (entradas, saídas, nós, opset,
  giro zero = identidade, giro 10/5 muda o mapa).
- `requirements.txt` instalado num venv limpo (Python 3.12, Linux):
  `pip check` sem conflito; scipy não é dependência de nenhum dos 5 pacotes.
- `python -m py_compile` em todos os arquivos Python alterados.
- `verificar.py` rodado em Linux: passou em todos os testes de modelo e
  código; webcam e câmera virtual falharam como esperado (não existem
  neste computador).
- Teste direto em imagem sintética: warp muda os pixels e marca
  "corrigindo 78% [warp]"; Geometric muda menos e marca 70%; oclusão
  desliga os dois olhos após 6 quadros cobertos.
- **Nada disso é teste no Windows, com webcam real ou ao vivo.**
  O primeiro teste real é o plano do PROJETO.md, passo a passo.
