# Projeto Contato Visual (versão 0.3.1)

## Objetivo
Corrigir o olhar **ao vivo** em videoconferências (como o "Eye Contact" do NVIDIA Broadcast
e do Windows Studio Effects), sem NPU e sem placa NVIDIA, no **Windows 10 ou 11**.

> **Foco 100% Windows 10/11.** O sistema do Tonny é sempre Windows 10 e 11.
> Projetos de Mac ou Linux servem só como ideia ou código para portar **para**
> o Windows — nunca o contrário. Não há port para Mac nesta versão nem no
> roadmap.

## Computador alvo
Xeon E5-2630 v3 (a v0.2 dizia "2030" — era erro de digitação), placa X99, 16 GB de RAM,
AMD RX 580 8 GB. O programa usa **só o processador**; a placa de vídeo não é exigida.
O processador precisa ter AVX2 (os Xeon E5 v3 e v4 têm).

## Como funciona
Webcam → pontos do rosto (MediaPipe) → pequeno modelo de IA que redesenha o movimento dos olhos
(`warp.onnx`) → câmera virtual do OBS → Zoom, Meet, Teams etc.

Só a região dos olhos muda. O resto da imagem passa intacto.

## O que mudou na 0.3.1 (teste interno com 7 vídeos — detalhes em TESTE_VIDEOS.md)
1. **Segura o rosto por 0,25 s:** quando o detector perde o rosto por um
   instante (piscada, virada rápida), a correção não apaga na hora. Antes a
   força caía a zero num único quadro. No teste, os quadros com rosto subiram:
   luz fraca de 56% para 82%, vista de lado de 25% para 42%.
2. **Aviso de rosto pequeno:** se o olho fica abaixo de 18 px de largura (num
   quadro de 640), a tela mostra "rosto pequeno: chegue mais perto da camera".
   No teste, a correção ficou invisível com o rosto longe (olho com 12 px).
3. **Troca automática para o Geometric se ficar lento:** se continuar acima de
   40 ms mesmo pulando 2 quadros, o programa troca sozinho para o Geometric
   (uma vez por sessão, sem salvar na config; a tecla V volta ao warp). No
   teste interno, a correção warp oscilou até 76 ms (p90) e a geometric ficou
   em 3 a 10 ms no mesmo vídeo.

## O que mudou na 0.3 (resumo)
1. **Modo Geometric (tecla V):** move a íris por geometria, sem o modelo ONNX.
   É a reserva para quando o warp deformar ou ficar lento. Tecla V alterna
   `warp → geometric → desligado`.
2. **Proteção do reflexo especular (tecla H):** portada do Icontact. O brilho do
   reflexo é retirado antes do giro e recolocado depois, seguindo metade do
   movimento da íris — o olho não fica "morto" sem o brilho.
3. **Guarda de oclusão (tecla O):** quando a mão ou o cabelo cobre o olho, a
   correção desliga sozinha. É uma heurística nova, **não existe no Icontact**
   (o código dele diz que isso ainda não foi feito). Pode falhar: desligue
   com a tecla O se ela atrapalhar.
4. **Mais leve no Xeon:** o programa agora abre em **640×480** por padrão
   (antes 1280×720), pula quadros do detector quando fica lento (automático)
   e mostra o tempo separado: rosto + correção.
5. **Não trava mais à toa:** tudo que pode falhar (webcam, câmera virtual,
   modelo corrompido) agora dá erro claro em português e registra em
   `contato-visual.log`. Modelo pessoal corrompido é ignorado e o programa
   segue com o modelo base.
6. **Treino honesto:** a validação agora é dividida em treino, validação e
   **teste final**. O modelo só é salvo se melhorar no teste final — na v0.2
   o número de 3% era otimista porque a mesma validação escolhia e decidia.
   O treino também ganhou espelho horizontal e contraste como aumento de dados.
7. **Coleta melhor:** o `coletar.bat` avisa na hora se a luz está fraca ou se há
   reflexo forte, e grava se você estava de óculos (`--oculos`).
8. **Verificação:** novo `verificar.bat` — testa os modelos, a webcam e a câmera
   virtual antes de você abrir uma reunião, sem gravar nada.

## O que continua igual
- O modelo base (`warp.onnx`, do Icontact) e a lógica de recorte, calibração e
  travas de segurança.
- As teclas C, G, M, L, R, +, -, Q e o arquivo `config.json` (o da v0.2 continua
  valendo; as opções novas ganham o valor padrão sozinhas).
- Coleta e treino do modelo pessoal, agora com as melhorias acima.
- Tudo fica no seu computador (pasta `dados`).

## Instalação
1. Instale o **Python 3.12.10, 64 bits**: https://www.python.org/downloads/release/python-31210/
2. Instale o **OBS Studio** (gratuito): https://obsproject.com. Ele fornece a câmera virtual.
   Não precisa ficar aberto.
3. Extraia o ZIP numa pasta, por exemplo `C:\ContatoVisual`.
4. Dê dois cliques em `instalar.bat` (precisa de internet). Ele já roda o
   `pip check` no fim e avisa se houver conflito de versões.
5. Dê dois cliques em `verificar.bat` e confira se está tudo OK.
6. Dê dois cliques em `iniciar.bat`.
7. No programa de reunião, escolha a câmera **OBS Virtual Camera**.

> **Aviso sobre versões:** em um teste em 2026-12-04, os 5 pacotes do
> `requirements.txt` (mediapipe 0.10.32, onnxruntime 1.32.0, numpy 2.5.5,
> opencv-contrib-python 5.1.0.95, pyvirtualcam 0.15.0) instalaram juntos no
> Python 3.12 e o `pip check` não apontou conflito. **Nenhum deles depende de
> scipy** — se o `pip check` no seu PC reclamar de scipy 1.11.4 pedindo
> numpy<1.28, esse scipy veio de outra coisa instalada no mesmo ambiente.
> Não baixe o numpy sem testar: rode o `verificar.bat` e veja a mensagem exata.

## Uso
Clique na janela de prévia antes de usar as teclas.

| Tecla | Função |
|---|---|
| C | Calibrar: olhe para a lente da câmera por 3 segundos |
| G | Liga / desliga a correção (bom para comparar) |
| V | Modo: warp → geometric → desligado (volta ao warp) |
| H | Liga / desliga a proteção do reflexo |
| O | Liga / desliga a guarda de oclusão (mão no olho) |
| M | Compara o seu modelo treinado com o modelo base |
| + / - | Aumenta / diminui a força (padrão 70%) |
| L | Alcance: normal → amplo → nvidia (cerca de 20°, com mais risco de deformar) |
| R | Apaga a calibração |
| Q ou Esc | Sair |

**Dicas para ficar natural**
- Calibre sempre que mudar a câmera ou a cadeira de lugar.
- Webcam no centro, logo acima do monitor; janela da reunião logo abaixo dela.
- Luz de frente para o rosto (a coleta avisa se estiver fraca).
- Deixe o rosto voltado para a câmera.
- Se aparecer "rosto pequeno" na tela, sente mais perto da webcam.
- Se o olho parecer "colado" ou deformado no modo warp, aperte **V** e teste
  o modo Geometric. Se os dois ficarem ruins, baixe a força com **-**.

## Seu modelo pessoal (o passo "redesenhar" da NVIDIA)
O modelo base desloca os pixels. Uma segunda rede, pequena (codificador e decodificador),
aprende com **os seus olhos** e retoca o recorte. Tudo fica no seu computador (pasta `dados`).

1. Feche a reunião e o Contato Visual. Luz boa, webcam na posição de sempre.
2. Abra `coletar.bat`. São 8 rodadas: aperte ESPAÇO, olhe para a **lente** quando pedir e depois
   siga os pontos **só com os olhos**, sem mexer a cabeça. Leva alguns minutos.
   - Se estiver de óculos, rode `coletar.bat --oculos` (ou crie um atalho com esse
     parâmetro). Grave de novo se trocar de óculos.
   - O programa avisa na tela se a luz estiver fraca ou se houver reflexo forte.
3. Abra `treinar.bat` (na primeira vez baixa as bibliotecas de treino). Usa só o processador.
   No servidor de teste, cada época com cerca de 1.500 pares levou uns 16 s em 2 núcleos
   (60 épocas: cerca de 16 min). No seu PC pode demorar mais.
4. O modelo só é salvo se ficar pelo menos 3% mais perto do seu olho real que o modelo base
   **no teste final** (uma rodada que nunca foi usada para escolher a melhor época).
   Por isso o número da v0.3 é menor e mais verdadeiro que o da v0.2.
5. Abra o `iniciar.bat`, compare com a tecla **M** e confira `comparacao.png`
   (agora feita com o teste final, não com a validação).
   Como o treino usa o giro completo, experimente também subir a força com **+**.
6. Se ficar pior ao vivo, apague `modelos/meu_modelo.onnx`.

Grave de novo se trocar de óculos, de webcam, de posição ou de iluminação.
Rodar o `coletar.bat` outra vez acrescenta dados e atualiza a calibração.
**Precisa de pelo menos 4 rodadas completas para treinar na v0.3** (antes eram 3):
1 vira teste final, 1 vira validação e o resto vira treino.

## Limites (importante)
- **Olhar muito para o lado não é corrigido.** No modo normal a correção some aos poucos entre
  5° e 12° para os lados (10° a 20° no modo amplo), e entre 15° e 30° no total.
  Com a cabeça virada mais de 20° ela também começa a sumir, e a partir de 35° desliga.
  Segundo monitor ao lado provavelmente ficará fora do alcance.
- Força alta ou ângulo grande deforma a íris. No teste com foto, cerca de 15° para o lado já deformou bastante
  com o modelo base. Por isso o alcance padrão é o normal, mesmo sendo menor que o da NVIDIA.
- Óculos com reflexo e pouca luz não foram testados com webcam real. A proteção do
  reflexo e o aviso de reflexo na coleta ajudam, mas não fazem milagre com óculos.
- A guarda de oclusão é uma heurística (chute educado): pode desligar a correção
  sem necessidade com armação grossa de óculos ou sombra forte. Tecla O desliga.
- O modo Geometric move a íris inteira como um disco: pode parecer mais "colado"
  que o warp. É reserva, não o modo principal.
- A qualidade não é garantida igual à do NVIDIA Broadcast.
- Faça uma chamada de teste antes de atender um cliente.

## Problemas comuns
| Problema | O que fazer |
|---|---|
| "Nao consegui abrir a camera" | Feche outros programas que usam a webcam, ou rode `iniciar.bat --camera 1`. A v0.3 tenta sem MJPG se o MJPG falhar. |
| "camera virtual indisponivel" | Instale o OBS. Se persistir, abra o OBS, clique em "Iniciar câmera virtual", pare e feche. Rode o `verificar.bat` para confirmar. |
| Lento ou travando | O padrão já é 640×480. Se ainda travar, `iniciar.bat --pular 1 --threads 4`. O programa também aumenta o pulo sozinho se passar de 40 ms — e, se continuar lento, troca sozinho para o modo Geometric (uma vez por sessão; aperte V para voltar ao warp). |
| Rosto pequeno na tela | A linha de estado avisa "rosto pequeno: chegue mais perto da camera". Sente mais perto da webcam: o olho precisa ter pelo menos uns 18 px de largura no quadro de 640. |
| Erro de DLL ao iniciar | Instale o "Microsoft Visual C++ Redistributable x64" |
| O programa fecha sozinho | Leia `contato-visual.log` na pasta do projeto — o erro está lá em português |
| Mensagem estranha do MediaPipe ao fechar | Ao sair pode aparecer um erro de `FaceLandmarker.__del__` no fim. É só na hora de fechar e pode ignorar. |

## O que foi testado (v0.3 e v0.3.1)
- **Verificação do `warp.onnx` (2026-12-04, neste computador Linux):** entradas
  `img [1,3,64,96]` float e `turn [1,2]` float; saídas `flow [1,2,64,96]` e
  `bright [1,1,64,96]`; 111 nós, opset 17, 24 initializers. Com entrada zero a
  saída é zero. Isso confirma que o código chama o modelo no formato certo.
  Rode `verificar.bat` no seu PC para repetir esse teste.
- **Teste de fumaça (Linux, sem webcam, 2026-12-04):** o `verificar.py` passou
  em: Python 3.12, arquivos dos modelos, `warp.onnx` abrindo e respondendo ao
  giro, MediaPipe carregando, Corretor sem rosto sem travar, proteção do
  reflexo detectando um brilho sintético, modo Geometric rodando sem ONNX e
  `pip check` sem conflito. A webcam e a câmera virtual falharam como esperado
  (não há câmera nem OBS neste computador) — no seu PC elas devem passar.
- **Teste direto (Linux, imagem sintética):** `corrigir()` no modo warp mudou
  os pixels dos olhos e marcou "corrigindo 78% [warp]"; no modo Geometric
  mudou menos pixels e marcou "corrigindo 70% [geometric]"; cobrir os olhos
  com cor de pele ligou a guarda de oclusão nos dois olhos após 6 quadros.
  Isso prova que o código roda e que os três modos funcionam — **não prova
  que fica natural num rosto real**.
- **Versão 0.2:** coleta com câmera simulada; treino curto (8 épocas) com **dados artificiais**,
  só para ver se o código funciona; programa com o modelo pessoal ligado e desligado.
  **Não há ainda nenhuma prova de que o modelo pessoal melhore olhos reais.**
  O modelo pessoal somou cerca de 10 ms por quadro no servidor de teste.
- **Testado** (em Linux, na nuvem): detecção do rosto e correção em uma foto de uma pessoa sem
  óculos; íris se movendo para cima, baixo, esquerda e direita; programa completo com câmera
  simulada, incluindo calibração e teclas.
- Tempo por quadro: cerca de 18 ms em 2 núcleos do servidor de teste, em 1280×720
  (imagem ampliada a partir da foto). **No seu PC o valor pode ser diferente**; ele aparece na janela.
- **Não testado:** Windows, os arquivos `.bat`, webcam real, câmera virtual do OBS,
  movimento ao vivo, óculos. **Nada da v0.3 foi testado no Windows ainda.**
- **Teste interno com 7 vídeos (Linux, 2026-12-04, v0.3 e v0.3.1 — detalhes em
  TESTE_VIDEOS.md):** vídeos gratuitos do Pexels de pessoas falando e olhando
  para a tela. Nos vídeos de frente e perto, a correção funcionou nos dois
  modos, sutil e sem deformar a íris; o warp muda mais os pixels que o
  Geometric. De lado, com luz fraca ou rosto cortado, o detector falha e a
  correção desliga sem estragar a imagem. Com o rosto longe, a correção fica
  invisível. A v0.3.1 segura o rosto 0,25 s, avisa de rosto pequeno e troca
  sozinha para o Geometric se ficar lenta. **Também não prova nada sobre
  Windows, webcam real ou ao vivo.**

## Análise das referências (corrigida na 0.3)
| Projeto | O que faz | Decisão |
|---|---|---|
| [Icontact](https://github.com/berkayozdemr/icontact) | Modelo de IA próprio, roda no processador; licença aberta; projeto ainda no começo | **Base deste projeto** |
| [Open-Broadcast](https://github.com/amanvicky/Open-Broadcast) | Recorta a íris e cola no centro (modo Geometric); **sem arquivo de licença** | Ideia usada no modo Geometric; **nenhum código copiado** |
| [Gazester](https://github.com/amanvicky/Gazester) | FLX CNN + MediaPipe, Windows, **existe e é público** (a v0.2 dizia que o link não abria) | Não usado como base; sem câmera virtual declarada |
| [FaceRay](https://github.com/aarontran321/FaceRay) | Desloca a região da íris; núcleo em Python, só CPU | Não usado; só foi testado no macOS pelo autor |
| [coreml-eye-contact](https://github.com/KypMon/coreml-eye-contact) | Correção ao vivo no macOS, ONNX com reserva para CPU | Não usado; código macOS, ideia anotada para o futuro |
| [GazeFix](https://github.com/Danya128/GazeFix) | Protótipo; licença não comercial | Código não usado (fotos usadas só no teste) |
| [nvidia-broadcast-linux](https://github.com/Hkshoonya/nvidia-broadcast-linux) | Alternativa ao Broadcast, com contato visual | Não roda no Windows (Linux/macOS); código anotado |
| [EyeTrax](https://github.com/ck-zhang/EyeTrax) | Estima o olhar e tem câmera virtual | Não corrige; a parte da câmera virtual é referência |
| [OpenFace](https://github.com/TadasBaltrusaitis/OpenFace) | Estima olhar e cabeça em C++, sem GPU | Não corrige; alternativa ao MediaPipe se ele falhar |

O Icontact tem versão própria para Windows 11, mas é preciso compilar (Rust e Visual Studio).
Aqui o modelo e a lógica foram portados para Python, usando a câmera do OBS,
para servir também no Windows 10. A proteção do reflexo do olho do Icontact
**foi portada na v0.3** (a guarda de oclusão não existe lá: foi criada aqui).

Licenças e origem dos modelos: pasta `licencas`.

## Plano de teste no seu PC (faça nesta ordem)
1. `instalar.bat` → `verificar.bat`. Anote: deu tudo OK? Se a webcam falhar,
   feche o Zoom/Teams e tente `--camera 1`.
2. `iniciar.bat`. Anote o **ms na tela** (e a divisão rosto/correção) em 640×480.
   Meta: ficar abaixo de 33 ms (30 fps). Se passar de 40 ms, o programa já
   aumenta o pulo sozinho — e, se continuar lento, troca sozinha para o
   Geometric (avisa na tela). Anote se isso aconteceu.
3. Olhe para a tela e depois para a lente, com a tecla **G** ligando e
   desligando. Anote: parece natural? A íris deforma? O reflexo some?
4. Aperte **H** (reflexo) e compare com uma lâmpada atrás de você. Anote.
5. Aperte **V** e compare warp x Geometric no mesmo olhar. Anote qual ficou melhor.
6. Cubra um olho com a mão por 2 segundos: a correção some? Solte: ela volta?
   Se desligar sem motivo, aperte **O** e anote.
7. Faça uma chamada de teste no Zoom/Teams/Meet com a OBS Virtual Camera.
   Anote: a câmera aparece? O outro lado vê o olhar na câmera?
8. Só depois disso: `coletar.bat` (8 rodadas, de preferência com os óculos que
   você usa nas reuniões) → `treinar.bat` → compare com a tecla **M** e veja
   `comparacao.png`. Anote os três erros que o treino mostra (validação e teste).

## Próximos passos
1. Testar no seu PC e anotar: o tempo em ms, a aparência e se a câmera aparece na reunião.
   Depois coletar, treinar e enviar a `comparacao.png`.
2. Ajustar força e limites ao seu rosto (arquivo `config.json`, criado ao calibrar).
3. Criar um `.exe` com ícone, depois que tudo funcionar.
4. Se o warp continuar lento no Xeon: subir o `--pular` e medir de novo antes de
   pensar em trocar qualquer tecnologia.

## Comparação com o método da NVIDIA
Fontes: [blog técnico](https://developer.nvidia.com/blog/improve-human-connection-in-video-conferences-with-nvidia-maxine-eye-contact),
[documentação](https://docs.nvidia.com/nim/maxine/eye-contact/latest/overview.html),
[ficha do modelo](https://build.nvidia.com/nvidia/eyecontact/modelcard).

| Etapa | NVIDIA | Contato Visual 0.3.1 |
|---|---|---|
| Rosto | Pontos 2D e posição da cabeça | Pontos 3D (MediaPipe) |
| Recorte do olho | 256×64, normalizado pela posição da cabeça | 96×64 por olho, alinhado pelos cantos |
| Rede neural | Codificador e decodificador: **gera de novo** o recorte | Modelo pequeno: **desloca os pixels** (+ modo Geometric sem rede) |
| Montagem | Devolve o recorte ao quadro | Mesma ideia, com borda suave |
| Alcance | Cerca de 20°; além disso desliga | Total 15° a 30°; lateral 5° a 12° (10° a 20° com L) |
| Piscada | Preservada | Correção some ao fechar o olho |
| Mão cobrindo o olho | Desliga | Desliga (heurística nova, não testada) |
| Reflexo especular | Mantido | Mantido (portado do Icontact na 0.3) |
| Rosto some por um instante | — | Segura os últimos pontos por 0,25 s (0.3.1) |
| Lento demais | — | Troca sozinha para o Geometric (0.3.1) |
| Hardware | GPU NVIDIA | Processador |

O modelo da NVIDIA é proprietário (a demonstração tem licença de avaliação) e feito para GPU NVIDIA,
por isso não é usado aqui. A página da Microsoft informa os modos e que é preciso NPU,
mas não descreve o método.
