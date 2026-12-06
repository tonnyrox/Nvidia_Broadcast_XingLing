# Plano Mestre — Contato Visual (Tonny)

**Documento único de consulta. Atualizado em 2026-12-04 03:46 -03 com TUDO que já
passamos: objetivo, situação, configuração e limitações do PC, regras de como fazer,
ferramentas, o que já foi feito, o que foi aprendido do Broadcast e do teste com vídeos,
e o fluxo até o objetivo. Quando for verificar ou consultar alguma coisa, buscar AQUI
primeiro — nada pode se perder.**

Tudo aqui é Windows 10/11 — sempre. Linux/Mac só entram como fonte de ideia/código
para converter PARA Windows, nunca como destino.

## 1. Objetivo — só os olhos

- **Único objetivo: contato visual / eye contact AO VIVO na webcam.**
- Não é desfoque de fundo, não é enquadramento automático, não é outro efeito.
- Uso em reuniões (Zoom / Meet / Teams) via câmera virtual do OBS.
- Referência: NVIDIA Broadcast / Maxine Eye Contact — criar o NOSSO sistema com a
  mesma função e a melhor qualidade possível na máquina do Tonny, não copiar o
  modelo fechado da NVIDIA.
- É de extrema importância para o Tonny.
- Regra do Tonny: ele dá autonomia total para inspecionar/entender o Broadcast por
  todos os meios possíveis, mas sempre respeitando as limitações técnicas da máquina
  dele (CPU, sem RTX, sem NPU).

## 2. Configuração e limitações do computador do Tonny — NÃO esquecer

- PC: CPU **Xeon E5-2630 v3** (plataforma X99), **16 GB RAM**, placa de vídeo **AMD RX 580 8 GB**,
  webcam USB comum.
- Sistema operacional base: **sempre Windows 10 e Windows 11** (usa os dois).
- **Sem NPU** — não é Copilot+ PC. Windows Studio Effects exige NPU, por isso não roda
  neste PC, e não adianta atualizar o Windows.
- **Sem placa NVIDIA RTX** — NVIDIA Broadcast Eye Contact exige RTX 2060 ou melhor
  + Tensor Cores. Tonny já testou e confirmou: ao vivo, só funciona estável em RTX.
- **NÃO vai trocar a placa de vídeo.** Não oferecer RTX 2060 como solução.
- **Evitar gastar dinheiro.** Preferência por gratuito / open source / GitHub.
- CPU precisa ter AVX2 (Xeon E5 v3/v4 tem).
- Meta de desempenho: **abaixo de 33 ms por quadro** (para ~30 fps).
- Limite de envio de arquivo: só permite 100 MB — por isso o instalador do Broadcast
  (192-193 MB na lembrança dele, 198,2 MB no real) não pôde ser enviado, e foi baixado
  direto no servidor.
- Perguntas ainda sem resposta (não assumir): CPU exata v3 ou v4? Usa óculos?
  Uso principal é reunião ao vivo ou vídeo gravado?

## 3. Situação — o que já sabemos

- Não existe outro aplicativo maduro, ao vivo, só na CPU, comprovado no Win10 + Win11
  com RX 580. Pesquisa profunda entregue em página "Opções de Contato Visual".
- Dos 50 repositórios GitHub pesquisados, só ~8 são apps de correção ao vivo e só 3-4
  dizem funcionar no Windows só na CPU. O resto é biblioteca, pesquisa, estimativa de
  olhar ou infraestrutura. Nenhum foi testado no PC do Tonny.
- Top 3 gratuitos para testar primeiro (ainda não testados por ele):
  1. amanvicky/Open-Broadcast — sem GPU, Geometric + Neural, Windows setup.bat/run.bat
  2. aarontran321/FaceRay — CPU, MediaPipe, OBS Virtual Camera (só verificado no macOS)
  3. amanvicky/Gazester — Windows install.bat, CNN + MediaPipe (sem saída de câmera virtual declarada)
- Alternativas pagas/hardware já apresentadas (FaceStream AICONTACT, Casablanca,
  Center Cam, PlexiCam, teleprompters) — nenhuma escolhida/testada ainda.

## 4. Nosso projeto — Contato Visual

- Base: **icontact (berkayozdemr/icontact)**, portado de Rust para Python.
- Pipeline nosso: Webcam → MediaPipe Face Landmarker → modelo warp.onnx (desloca pixels
  do olho) → OBS Virtual Camera → Zoom/Meet/Teams. Só a região dos olhos muda.
- Modelo pessoal: U-Net residual, treinado com os próprios olhos do Tonny
  (coletar.py → treinar.py), só é salvo se melhorar de verdade no teste final.
- Original v0.2 em: `~/workspace/projetos/contato-visual/v0.2-original/` — NÃO tocar.
- **v0.3 entregue** em `~/workspace/projetos/contato-visual/v0.3/`:
  modo Geometric (tecla V), proteção de reflexo especular (tecla H),
  guarda de oclusão (tecla O), padrão 640x480, pulo de quadros, verificar.py/bat,
  PROJETO.md v0.3 + ANALISE_PROFUNDA.md.
  Zip: `~/workspace/projetos/contato-visual/contato-visual-v0.3.zip`
- **v0.3.1 entregue** em `~/workspace/projetos/contato-visual/v0.3.1/`:
  3 melhorias após teste com 7 vídeos (ver seção 8): segura o rosto 0,25 s
  (anti-tremeluzir), aviso "rosto pequeno: chegue mais perto da câmera"
  (olho < 18 px a 640), troca automática para o Geometric se continuar lento
  (> 40 ms mesmo pulando 2 quadros). Zip: `contato-visual-v0.3.1.zip`.
- v0.3 e v0.3.1 NÃO foram testadas no Windows com webcam real — só teste interno
  em Linux (fumaça com imagem sintética + 7 vídeos). Primeiro teste no PC do Tonny
  ainda pendente: instalar.bat → verificar.bat → iniciar.bat, anotar ms/quadro.

## 5. Repositórios e ferramentas para usar

- **icontact** — base do projeto (MIT/Apache-2.0).
- **Open-Broadcast** — ideia do modo Geometric (sem licença, NÃO copiar código, só a ideia).
- **FaceRay / Gazester** — referências de CPU + MediaPipe.
- **storytold/craft-anything** — metodologia de inspeção: Study → Build → Check → Ready,
  modos Clean room / Deep, 320 ferramentas, evidência com confiança e limitações.
  Apache-2.0, ~48 mil estrelas, early alpha. Decisão registrada: NÃO clonar/compilar
  o craft-anything-cli aqui (sem toolchain Rust, build grande, pouca RAM livre —
  travaria o trabalho). Usar o checklist dele com ferramentas simples
  (file, strings, PE, listagem 7z).
- **Ghidra / radare2 / Rizin + Cutter** — ferramentas clássicas de engenharia reversa,
  gratuitas, para análise estrutural quando necessário.
- **NVIDIA Broadcast v2.3.0** — referência oficial, NÃO fonte de código/modelo.
  Página: https://www.nvidia.com/pt-br/geforce/broadcasting/broadcast-app/
  Download oficial: https://international.download.nvidia.com/Windows/broadcast/2.3.0/NVIDIA_Broadcast_v2.3.0.71988672.exe

## 6. Regras da engenharia reversa / inspeção do Broadcast — como fazer

- Baixar SÓ do site oficial da NVIDIA, nunca de mirror.
- Inspecionar SEM instalar/rodar (aqui é Linux, sem GPU Nvidia).
- Análise estrutural apenas: tamanho, hash, tipo de instalador, PE, DLLs, strings,
  nomes/tamanhos de arquivos e modelos (metadados).
- **NÃO extrair, copiar, reutilizar ou reconstruir o modelo proprietário Maxine,
  NÃO quebrar licença ou proteção, NÃO burlar verificação de GPU.**
- O que aprender: pipeline, resolução de entrada, etapas, como o Eye Contact
  é organizado — e aplicar as IDEIAS ao nosso projeto open-source.
- Metodologia Craft Anything: Study com evidência (o que foi verificado, confiança,
  cobertura, limitações), "checked, not guessed" — não adivinhar. Tudo que não foi
  encontrado em fonte pública ou na inspeção é marcado como DESCONHECIDO.
- **Confirmação do Tonny (2026-12-04 05:54): FOCO TOTAL 100% no executável
  do Broadcast.** Ele não vai comprar nada, não vai instalar hardware NPU —
  tem que usar a máquina que ele já tem, com as ferramentas disponíveis.
  Antes de mexer em repositórios ou qualquer outra coisa, a primeira coisa
  e mais importante é a engenharia reversa completa do executável
  (configuração, metodologia, como ele utiliza tudo) para ter a base
  completa; se não tem a informação completa, tem que buscar. Seguir à
  risca, com os registros como já estão sendo feitos.

## 7. O que foi aprendido do Broadcast — inspeção + pipeline

### 7.1 Inspeção do instalador (relatório completo em inspecao-broadcast/INSPECAO_BROADCAST.md)

- Baixado do domínio oficial `international.download.nvidia.com`, sem mirror.
- Tamanho exato: **198.199.864 bytes = 189,0 MiB (198,2 MB)**. SHA256:
  `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`.
  Versão 2.3.0, build 71988672. Nada foi instalado, executado ou extraído além
  de listagem por metadados.
- Tipo: auto-extrator **7-Zip SFX**. Casquinha PE32 de 32 bits (~1 MB) que extrai
  para `%temp%\NVIDIAMaxineClient` e roda `setup.exe`.
- Descompactado: **283 arquivos / 733.905.263 bytes (~700 MiB)**.
- **Achado principal: os modelos Maxine NÃO estão no instalador.** Nenhum
  `.onnx`, `.trt`, `.engine`, `.pt` ou `.weights`. Os modelos chegam por OTA
  após a instalação (manifesto `FeatureVersionList.txt` + `NvBroadcastInstallerOTAUtility.exe`
  + libcurl/libssl), só após confirmação de RTX. Ou seja: não existe "arquivo do
  Eye Contact" para copiar — o caminho continua sendo criar o nosso próprio modelo.
- Organização que vale copiar: UI Electron separada do processamento
  (`NVIDIA Broadcast.exe` 201 MB + `app.asar` 104 MB na frente;
  `NvBroadcastCore.dll` de só 3 MB atrás), câmera virtual como peça pequena
  e separada (~563 KB, x64/x86), OpenCV 4.10 empacotado inteiro (72 MB —
  valida nosso uso de OpenCV/biblioteca pronta), configuração fora do código
  (`.bin`/JSONs de config). Manter detecção, correção, reflexo, oclusão e saída
  virtual como peças independentes com liga/desliga.
- A NVIDIA shippa uma Skill para agentes dentro do instalador
  (`skills/nvidia-broadcast/SKILL.md`, 41.930 bytes) e um servidor MCP
  (`NvBroadcastMCP.exe`, 828 KB) — confirma que operar por comandos externos
  e documentar o programa em texto simples é um desenho válido.
- Limite principal: não dá para aprender o comportamento interno do Eye Contact
  nem copiar nada de IA desta inspeção — nada foi rodado (Linux, sem RTX),
  os modelos não estão no pacote, TensorRT/CUDA não aparecem como runtime
  instalável — o processamento de IA depende de runtime baixado depois
  + Tensor Cores, que a RX 580 não tem. É o limite físico do projeto.
  **Atualização 2026-12-04 04:00:** as DLLs pequenas e o `app.asar` JÁ foram
  inspecionados por dentro (strings, cabeçalho PE, cabeçalho JSON do asar) —
  ver §7.4 e `MAPEAMENTO_COMPLETO.md`.

### 7.2 Pipeline do Broadcast / Maxine — 10 passos (detalhes em PIPELINE_BROADCAST.md)

Fontes públicas: blog técnico NVIDIA Maxine Eye Contact (2023-01-12), docs Maxine
NIM + AR SDK, DeepWarp (arXiv:1607.07215), ECC-Net Intel (2019).

1. Captura — até 1920×1080 @ 30 fps, Windows, RTX.
2. Detecção do rosto — 1 rosto, o maior, depois rastreado.
3. Landmarks 2D — 68 ou 126 pontos, cada um com confiança.
4. Pose da cabeça 6DOF (quaternion + translação).
5. Normalização do rosto pela pose.
6. **Recorte do eye patch — um recorte único de 256×64 px com os dois olhos**,
   do quadro normalizado.
7. Rede encoder-decoder desembaraçada: estima o olhar + embeddings, gira só o
   fator "olhar" e **REGENERA o patch inteiro**. Treino: ~4 milhões de imagens,
   25% sintéticas. Latência < 5 ms/quadro com TensorRT.
8. Controles — cone de ~20°, queda suave, piscada/oclusão, look away opcional,
   filtro temporal. Números públicos: olhar 20°/30° (low/high), cabeça pitch
   15°/25° e yaw 25°/30°, piscada via `DetectClosure`, `EyeSizeSensitivity` 2–6
   (padrão 3).
9. Blending do patch de volta com transformação inversa.
10. Saída pela câmera virtual própria do Broadcast → Zoom/Meet/Teams/OBS.

Diferenças centrais para o nosso:
- Recorte: NVIDIA 256×64 único, normalizado pela pose. Nós: dois recortes 96×64
  por olho, alinhados pelos cantos (`FRACAO_CANTOS = 0,55`, olho esquerdo espelhado).
  Não é erro nosso — é a arquitetura warp (ECC-Net/DeepWarp também trabalham por
  olho, 64×32 no ECC-Net). Trocar para 256×64 agora quebraria o `warp.onnx`;
  o ganho real é normalizar o recorte pela pose.
- Modelo: NVIDIA **regenera** os olhos; nós **deslocamos** os pixels
  (fluxo + brilho, como o ECC-Net). Por isso o nosso não inventa detalhes,
  mas deforma quando o olhar é muito grande.
- Controles: nosso perfil "normal" é mais estreito no lateral (5°/12° vs 20°/30°
  da NVIDIA) — provavelmente desligamos cedo demais.
- O que NÃO dá para saber (8 itens DESCONHECIDO no documento): código-fonte,
  pesos, arquitetura exata, como normaliza, como trata reflexo, limiar de
  confiança, etc. **Atualização 2026-12-04 04:00:** mapeamento completo
  concluído (`MAPEAMENTO_COMPLETO.md`) — 2 resolvidos (código-fonte e File
  Processor, ambos negativo verificado), 3 parcialmente (pesos, arquitetura,
  normalização), 3 continuam desconhecidos (reflexo, limiar de oclusão,
  latência no PC do Tonny). Ver §7.4.
  **Atualização 2026-12-04 (segunda rodada):** nova contagem — 2 resolvidos,
  **4 parcialmente** (entra a latência: mecanismo e fórmula exatos do
  Broadcast decodificados do binário — aviso a 110% do orçamento de quadro,
  36,67 ms a 30 fps, evento 25), **2 continuam desconhecidos** (reflexo e
  limiar de oclusão — agora com o motivo: não existem no cliente, vivem no
  modelo por OTA). `nvbcast_vfx_rl` identificado como "Studio lighting
  models". Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`.

### 7.4 Mapeamento completo (2026-12-04 04:00) — fonte principal: o executável

Detalhe completo em `MAPEAMENTO_COMPLETO.md` e em
`BROADCAST_ANALISE.md` (§3.2–3.4, §5, §6, §7, §10). Resumo:

- **Inspeção profunda do binário (extraído do programa):**
  `NvBroadcastCore.dll` (3.209.328 bytes): CUDA 716× nas strings, TensorRT
  3×, `onnx` 0×, `cudnn` 0×, seção `.nv_fatb` 259 KB (kernels CUDA
  embutidos), exports `NVMXNCLT_*` (Maxine Thin Client) e
  `NVAFXPLUGINAPI_*` (Start/StopPipeline), imports `nvcuvid.dll`,
  `nvEncodeAPI64.dll` (NVENC), OpenCV 4.10 (só 11 funções), Media
  Foundation, D3D11. Nome interno do Eye Contact: `GazeRedirection`,
  classe `NvMaxineGazeWarp`, pacote OTA `nvbcast_ar_gw_v0_8`.
  Parâmetros do SDK: `EyeSizeSensitivity` 2–6 (padrão 3),
  `Output_GazeDirection`, `OutputGazeVector`.
  `app.asar` (109.414.492 bytes): cabeçalho JSON de 4.724.563 bytes,
  **17.860 arquivos**; a lógica do Eye Contact NÃO está na UI
  (`eye_contact` 1× no bundle, só em tabela de localização; gateway MCP
  0 menções ao olho; `main.js` ofuscado).
- **Trava RTX é dupla — técnica + intencional (5 camadas, com strings
  exatas do programa):** instalador (`.nvi`: `NvBroadcastSupportedGPUCheck`
  + `NvBroadcastMinDrvCheck`, driver 572.61, mensagem "NVIDIA Broadcast
  does not support your current GPU. An NVIDIA RTX-enabled GPU is
  required."); checagem offline (`isTensorCoreGPU()`); validação OTA por
  GPU ("OTA validation failed for all available tensor-core GPUs.");
  download condicionado ("No Tensor core GPU found!"); em execução ("No
  Nvidia RTX GPU found in active mode."). Critério: Tensor Cores + driver
  ≥ 572.61. "GeForce" aparece 0×; nenhuma lista de GPUs no pacote.
- **Pesos:** NÃO estão no instalador (verificado no programa). Oferecidos
  publicamente em parte: NGC/NIM v1.5.1 e AR SDK (`nvargazeredirection`),
  formato **TensorRT** (não ONNX), conta NGC + chave de API obrigatórias.
  Tamanho DESCONHECIDO. Licença restritiva (destilação proibida) — NÃO
  baixar nem reutilizar; treinar do zero com dados próprios continua sendo
  o caminho.
- **O que muda na v0.4:** manter as prioridades do §7.3 e acrescentar
  parâmetro de sensibilidade de tamanho do olho (2–6, padrão 3), inspirado
  em `EyeSizeSensitivity`; expor/logar o vetor de olhar para debug. O nome
  interno `GazeWarp` confirma que nosso warp está no caminho certo.
  Não procurar lógica de IA no JS da UI; não tentar decifrar os `.bin`.

### 7.5 Terceira rodada (2026-12-04, 04:51–09:00 -03, aprox.) — Ghidra + todas as áreas

Detalhe completo em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`,
`BROADCAST_ANALISE.md` §3.6 e §10.15–10.21, `MAPEAMENTO_COMPLETO.md` §4.5.

- **Ghidra 12.2 instalado de verdade** (OpenJDK 25 — o 21 foi recusado;
  modo headless, heap 768 MB; script próprio `DecompileAddrs.java`).
  DIE 4.0.0 instalado (inventário de compiladores: 3 toolchains no pacote;
  UI Electron com Squirrel 1.0.0-1.9.1). FLOSS 3.2.0 com timeout (600 s,
  sem resultado) e capa 10.0.0 sem regras (não rodou) — tudo registrado
  com erro exato.
- **Descompilação do Core:** setup do GazeWarp é a função real
  `FUN_1801672a0` @ 0x1801672a0 — ordem exata: ModelDir → criar
  GazeRedirection → CUDAStream → **UseCudaGraph = 0 (desligado
  explicitamente)** → Landmarks_Size → EyeSizeSensitivity → EnableLookAway
  → carregar → OutputGazeVector → **OutputHeadTranslation (3 floats) —
  o cliente lê a translação da cabeça** → OutputGazeDirection. Latência é
  a função real `FUN_1801286a0` @ 0x1801286a0 — janela deslizante (ring
  buffer + soma), evento `video-effects-quality-drop-lowend-GPU`,
  callback 25, **cooldown > 120 s confirmado** (relógio em ns).
- **Descompilação do ThinClientExt:** `isTensorCoreGPU()` é
  `FUN_10004ff0` (enumera dispositivos, propriedades 0x20010/0x20050,
  retorna 1 se valor > 351); o portão é `FUN_1000c46c` — se não é Tensor
  Core **OU** driver **< 0xdfad** → "Error in installer extension."
  (linha 751). **Limiar do driver é o inteiro 57261** — "572.61" é só a
  forma de exibição. **O instalador escreve `127.0.0.1
  maxine-plugin-extensions.nvidia.com` no hosts do Windows.**
- **Run 4 do Ghidra — CONCLUÍDA e registrada em tempo real:**
  `isTensorCoreGPU()` usa **NvAPI** (não SetupDi — correção da 2ª
  rodada): `NvAPI_EnumPhysicalGPUs` (0xe5ac921f) +
  `NvAPI_GPU_GetArchInfo` (0xd8265d24) + `NvAPI_GPU_GetGPUInfo`
  (0xafd1b02c) + `NvAPI_SYS_GetDriverAndBranchVersion` (0x2926aaad),
  resolvidas dinamicamente por `nvapi_QueryInterface` (IDs confirmados
  na tabela oficial `NVIDIA/nvapi`, MIT). **0x20010/0x20050/351
  RESOLVIDOS:** 0x20010 = `NV_GPU_ARCH_INFO_V2` (arquitetura, offset 4),
  0x20050 = `NV_GPU_INFO_V2` (`tensorCores`, offset 20), limiar 351 =
  Turing (0x160) ou mais novo; lógica: `tensorCores != 0` **E**
  `architecture_id > 351`. Prova em assembly: `mov %eax,%esi` após o
  `call isTensorCoreGPU` + tail-jmp p/ `FUN_1000c46c` — o ESI do portão
  É o retorno. `FUN_1000c563` é epílogo de sucesso (não gatilho OTA).
  Novos desconhecidos: 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c,
  0x593e8644) e o nome da função do 2º local de chamada (0x1000b6df).
- **Arquivo completado com todas as áreas** (não só os olhos): fundo
  virtual, áudio/voz (driver `.inf` completo — USB falso
  `USB\VID_0956&PID_9001`, "RTX-Audio Point", microfone e alto-falante
  virtuais; `DriverVer` 08/06/2026 1.1.0.1 diverge do `.nvi` 1.0.1.42),
  enquadramento, luz virtual (5 HDRs `vkl_*` no pacote base),
  processamento de arquivos (`eyeContact` ausente — reforça o negativo),
  telemetria (única URL nvidia.com no Core é de telemetria),
  dispositivos/resolução + Stream Deck/S2S/LivePortrait (12 ferramentas
  MCP: 10 de agente + 2 do Stream Deck). Arquitetura thin client → servidor
  Maxine por UDP com **Opus/SRTP**.
- **Contagem mantida: 2 resolvidos, 4 parcialmente, 2 desconhecidos (5 e
  6)** — com provas mais fortes (bateria nova de palavras
  blink/glasses/reflect/iris/pupil/sclera/eyelid/wink = 0 no cliente).
  Novos desconhecidos: valores de `minimumTensorCores` (só os nomes dos
  campos existem); 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c,
  0x593e8644) e o nome da função do 2º local de chamada de
  `isTensorCoreGPU()` (0x1000b6df). **Resolvidos na run 4:**
  significado de 0x20010/0x20050/351 e o papel de `FUN_1000c563()`.
- **O que muda na v0.4 (novo):** expor/logar a translação da cabeça
  (como o vetor de olhar); aviso de latência alta no limiar 110%
  (36,67 ms a 30 fps) em vez de só trocar para Geometric em silêncio;
  `UseCudaGraph = 0` é só nota (não usamos CUDA).

### 7.6 Quarta rodada (2026-12-04, 05:43–) — `CheckConstraint`, init NvAPI, fim dos 2 desconhecidos

Detalhe completo em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md`,
`BROADCAST_ANALISE.md` §3.7, `MAPEAMENTO_COMPLETO.md` §1 e §5.

- **2º local de chamada RESOLVIDO: `CMaxineThinClientExtSite::CheckConstraint`**
  (`FUN_1000b520` @ 0x1000b520, Ghidra run 5a). Avaliador genérico de
  **6 constraints** por nome, com out-param 1 (passou) ou **7**
  (arquitetura incompatível): `NvBroadcastMinDrvCheck` (driver >= 57261),
  `NvBroadcastSupportedGPUCheck` (portão RTX pela via genérica),
  **`RTXVoiceRemovalCheck` (nome NOVO — só no código, em nenhum `.nvi`)**,
  `OemInfNbxInstallSupportCheck`, `NvBroadcastOfflineGpuArchCheck`,
  `NvBroadcastInstallerArchCheck`. Arquivo-fonte embutido:
  `MaxineThinClientExtSite.cpp`, linhas 570–571.
- **Init NvAPI descompilado** (`FUN_10077a20`/`FUN_10077970`/`FUN_10077b60`):
  carrega `nvapi.dll` **ou `nvpowerapi.dll`** (índice 1, nunca usado aqui);
  resolve `nvapi_QueryInterface` ou `nvapi_pepQueryInterface`; modo 1
  chama `0xad298d3f(1)` (nunca usado aqui — código morto neste build).
  **Hooks de tracing em volta de TODA chamada NvAPI** (4 thunks):
  `hook1(funcId, &slot8bytes)` antes, `hook2(funcId, &slot, status)`
  depois; só mantidos se ambos resolverem (objdump-verificado — o Ghidra
  tinha invertido um teste). **17 variantes de hash, 0 acertos: IDs NvAPI
  não são deriváveis do nome** — brute-force por nome é beco sem saída.
  As duas cópias do ThinClientExt são o mesmo código (562 bytes
  diferentes, todos fora do código — só assinatura).
- **DESCONHECIDO nº 5 (reflexo) — RESOLVIDO (negativo documentado):**
  nenhum parâmetro de reflexo no AR SDK nem no NIM; "eyeglasses" é fator
  latente do sujeito que o modelo preserva; reflexo forte só degrada o
  efeito (StoryCut/NIM oficial).
- **DESCONHECIDO nº 6 (oclusão) — PARCIALMENTE RESOLVIDO:** não há limiar
  numérico — é a flag **`DetectClosure`**, padrão **On** no AR SDK
  (padrão 0 no NIM 1.0.0 — divergência registrada); o cliente nunca
  ajusta → ligada no Broadcast.
- **Contagem nova: 3 resolvidos (1, 5, 7), 5 parcialmente (2, 3, 4, 6, 8),
  0 desconhecidos** — primeira vez sem nenhum dos 8 totalmente
  desconhecido. Ressalva: "parcial" não é "100% rastreado" — o que falta
  continua no modelo por OTA ou só existe no PC do Tonny com RTX.
- **Novos itens p/ v0.4:** transição **linear** entre Low e High (não
  corte seco) no perfil "nvidia-20-30"; oclusão como flag de fechamento,
  não limiar numérico; `EyeSizeSensitivity` aceitar 2–6 e documentar a
  divergência (NIM 2–6 vs AR SDK latest 2–5); `MultiPerson` (até 8
  faces) e `GazeRedirect` (estimation-only) só registrar, não copiar.
- **capa com regras oficiais:** zip baixou (1.057 regras), mas a execução
  travou (timeout 300 s, EXIT=124) — mesma classe de falha do FLOSS.
  Telemetria do gateway MCP lida por completo (**não vaza caminhos de
  arquivo**). `.rsrc` do instalador/`setup.exe` extraído. Divergência
  VAD confirmada (`.inf` 1.1.0.1 vs `.nvi` 1.0.1.42).
  `NvBroadcastContainer` não existe no pacote (resto de arquitetura
  antiga).
- **Runs 6 e 7 do Ghidra no Core — CONCLUÍDAS (reforço do Tonny 06:01:
  o desconhecido tem que ser descoberto, análise linha por linha até
  100% do executável).** Run 6 (`FindGazeWarp`, EXIT=0, 290 s): 3 strings
  com xrefs em 8 funções; RTTI `.?AVNvMaxineGazeWarp@@` é a única outra
  ocorrência do nome da classe no Core. Run 7 (`-noanalysis`, EXIT=0,
  23 s, 0 ERROR): 7 funções, 3.267 linhas, análise linha por linha no
  §3.11 do relatório: `getOTAPaths` (mapa de 5 pacotes OTA — `vfx_rl`
  pedido por nome, fora do manifesto de 9 pacotes), fábrica de efeitos
  (12 nomes, mutex próprio +0x26), criação preguiçosa, **Run por quadro
  do GazeWarp (handle +0x150, origem +0x50, destino +0x58, mutex global
  5.000 ms, EyeSizeSensitivity +0x1a8 só com reload do efeito)**,
  roteador de parâmetro (vtable +0x10, desconhecido → -12), executor do
  pipeline (resize → face track → green screen/denoise → gaze → relight
  → blur); `FUN_180143190` (códigos de tipo 0/1/2/0xc/0xd) sem papel
  confirmado — **resolvido na rodada 5 (montador da cadeia)**.
  **Imports do Core: 0 NvAR — SDK dinâmico via `nvARPose.dll`, não
  estático (correção da rodada 5)**; CUDA/TensorRT/NvAPI por
  `LoadLibrary`/`GetProcAddress`. **capa no `NvBroadcastMCP.exe`
  FUNCIONOU (EXIT=0, 213 s, 97 linhas)**: WinHTTP + named pipe,
  RC4/XOR/Base64, hash FNV (10×), anti-análise, 46× link dinâmico,
  inspeção de PE.

### 7.7 Quinta rodada (2026-12-04, 06:07–) — `CheckConstraint` fechado, thunks NvAR, cadeia do quadro, atalhos CPU

Detalhe completo em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA5.md`,
`BROADCAST_ANALISE.md` §3.8, `MAPEAMENTO_COMPLETO.md` §4.7.

- **As 6 funções do `CheckConstraint` descompiladas** (Ghidra run 5b,
  ThinR4, EXIT=0, 1.418 linhas): `IsRTXVoiceAppInstalled`,
  `NVSupportRTXBroadcast`, `SupportNBXInstallPackage`,
  `IsOfflineGpuArchitectureMatch` (turing 0x160, ampere 0x170, ada
  0x190, blackwell 0x1b0), `IsInstallerArchitectureMatch` ("x64" ↔ x86,
  "arm64" ↔ ARM64, via `IsWow64Process2`), busca de pacote no manifesto.
  **Código 7 = "arquitetura de GPU incompatível" (fechado).**
- **CORREÇÃO — SDK dinâmico, não estático:** os 5 thunks resolvem
  `NvAR_SetObject` / `NvAR_SetS32` / `NvAR_SetU32` / `NvAR_Load` /
  `NvAR_Run` por `GetProcAddress` (cache thread-safe; falta → -11); o
  carregador (`FUN_180154740`) lê o diretório dos modelos (OTA), ou
  `NV_AR_SDK_PATH`, ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`,
  e carrega **`nvARPose.dll`**.
- **`FUN_180143190` RESOLVIDO — montador da cadeia de efeitos**
  (Denoising → GazeRedirection → Face Track → GreenScreen → Transfer →
  Transfer → Blur → Vignette → Relighting; o gaze é montado logo depois
  do denoise, antes do fundo e da luz). `FUN_180126460` = (re)construtor
  da cadeia; `FUN_18013ce60` = preparação por quadro (sync de eventos
  CUDA). Inventário NvAR completo: 15 parâmetros; o cliente não ajusta
  `DetectClosure`, limiares, `MultiPerson`, `GazeRedirect` nem
  `ModelCacheDir`.
- **ATALHO — DirectML na RX 580 (reforço do Tonny 06:07, todas as
  vertentes):** docs do ONNX Runtime exigem só DirectX 12 ("AMD GCN 1st
  Gen and above") — a RX 580 (Polaris, GCN 4ª geração) se qualifica;
  `warp.onnx` é opset 17 e não usa `GridSample` nem `DeformConv`;
  `onnxruntime-directml` 1.24.4 tem wheel `cp312-win_amd64` (PyPI).
  **A testar no PC do Tonny — item novo da v0.4.** ECC-Net prova que
  fluxo+brilho roda em tempo real na CPU, mas os pesos não são públicos
  (patente US 11,699,217) — não existe modelo público pronto com a
  qualidade do Broadcast para baixar. Regra (MEMORY.md 06:13): **não
  recriar os arquivos do Broadcast sem a trava nem burlar a checagem
  deles** — o atalho é no NOSSO sistema (CPU, sem RTX/NPU), com a
  estrutura/metodologia extraída.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Ghidra 12.2: sintaxe `-script` não existe mais —
  usar `-process <prog> -postScript <script>` (3 tentativas registradas
  com o erro exato). capa: subconjunto de regras falha por dependências
  entre regras; **com as 1.057 regras o capa NÃO terminou no
  ThinClientExt (timeout 600 s, EXIT=124, 0 linhas)** — mesmo da rodada
  4; próxima tentativa: backend `pefile`.

### 7.8 Sexta rodada (2026-12-04, 06:27–) — os 3 modos de reconcile, capa encerrado, caminho da instalação e o pensamento do programador

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA6.md`,
`BROADCAST_ANALISE.md` §3.9 e §10.22, `MAPEAMENTO_COMPLETO.md` §4.8.

- **As 3 variantes de "processar um quadro" — RESOLVIDO (correção da
  hipótese da rodada 5):** são os **3 modos de reconcile do grafo de
  nós** (`fresh` / `incremental` / `resolution-retarget`,
  `FUN_180146450` / `FUN_180149230` / `FUN_18014b770`), todos chamados
  SÓ por `FUN_180126460` (r2 `axt`). Despacho: mudança de resolução →
  retarget; sem grafo anterior → fresh; senão → incremental.
- **`FUN_180144300` (destruir nós obsoletos) e `FUN_180144cd0` (busca
  no mapa) — RESOLVIDOS**; run 11 do Ghidra (EXIT=0, 0 ERROR, 624
  linhas): `FUN_180144000`, `FUN_180120490` (insert no mapa, não
  criação do nó) e `FUN_18014c1b0` (aplicar presets — o Face Track
  recebe o fps; nó nulo → -12) **[correção da rodada 12: antes
  registrado como proporção largura/altura do quadro]**.
- **capa com backend `pefile` no ThinClientExt — ENCERRADO:** o backend
  só cobre escopo de arquivo (1.397 regras, 7.946 features, 3 casaram:
  PDB path, COM DLL, anti-debug leve); `vivisect` não termina.
- **Manifesto do `setup.exe` — RESOLVIDO** (5 GUIDs `supportedOS`;
  requisito Win 10 vive no `setup.cfg`); **`NvBroadcastContainer` —
  RESOLVIDO** (entrada legada de desinstalação, sem binário).
- **Caminho completo da instalação — MAPEADO passo a passo** (reforço
  do Tonny, 06:32): SFX → NVI2 → portões → fases → OTA → lançamento;
  `MinDrvCheck` + `SupportedGPUCheck` vivem no pacote `NvModels`
  v0.9.0.5, não no do cliente; extensão COM com 37 métodos; OTA baixa
  os 9 pacotes v0.8.0 (incl. `nvbcast_ar_gw_v0_8`, o do olhar);
  `skipotadownload` = true. **Pensamento do programador — REGISTRADO**
  (reforço do Tonny, 06:34; `BROADCAST_ANALISE.md` §10.22): tudo é um
  portão sim/não com mensagem própria; a trava da placa é um portão no
  meio do caminho; cada etapa gera o artefato que a próxima precisa; o
  mesmo padrão se repete em runtime.
- **OTA utility offline — NÃO executado; só o que seria preciso**
  (flags por strings); **pende da decisão do Tonny.**
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Novos parciais: `skipotadownload`, ordem
  NVI2↔`CustomInstallPhase`, `FUN_180143cc0` / `FUN_1801453e0` /
  `FUN_18014d110` sem análise linha por linha.
- **Novo item p/ v0.4:** logs por falha no estilo do reconcile
  ("Failed to initialize / reconfigure / retarget Node Manager...",
  "Could not initialize newly created node graphs", "Could not
  retarget node graph buffers", "Post-process parameter preset count
  mismatch") no nosso log em arquivo.

### 7.9 Sétima rodada (2026-12-04, 06:38–) — ordem NVI2↔CustomInstallPhase, skipotadownload, ciclo de vida do nó, executor, inventário de mensagens

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA7.md`,
`BROADCAST_ANALISE.md` §10.23–§10.26, `MAPEAMENTO_COMPLETO.md` §4.9.

- **Ordem NVI2↔CustomInstallPhase — RESOLVIDA no essencial:**
  `FUN_1000c160` é um despachante por nome de ação; quem chama é
  `CInstallationCheckingBase::PerformExtensionsCallbackAction`
  (`FUN_100f1840`), no pre-install check, no install check e no corredor
  genérico de fases. Caminho de 14 passos fechado — o portão da placa
  fica no passo 11, depois de copiar tudo.
- **skipotadownload — padrão `true`, efeito em runtime DESCONHECIDO
  (correção da run 14b):** padrão `true` (`NvMaxineModels.nvi`
  linha 17); ordem no código: construir-propriedade →
  `isTensorCoreGPU()` → portão (aborta antes de baixar) → epílogo →
  download. **O epílogo chama `InstallOTADependencies`
  INCONDICIONALMENTE — não há `if (skipotadownload)` no código lido;
  a afirmação anterior ("com `true`, o instalador pula o OTA") foi
  retirada.** Onde o valor do bool é lido foi RESOLVIDO na rodada 8
  (§7.10): é buscado do mapa para um objeto na pilha que ninguém lê
  — propriedade morta. `InstallOTADependencies`, `ProcessOTAFeatureDownload` e
  `ProcessOTAFeatureVerification` descompilados; **run 14b fechou os
  helpers: 21 eventos de progresso por feature (0–100% em passos de
  5%), `--getfeaturecount` com timeout de 10 s**.
- **Ciclo de vida do nó — RESOLVIDO linha por linha (init + retarget):**
  `FUN_1801453e0` e `FUN_180149c80`; destroy/recreate só dos nós
  sensíveis à resolução. **Executor `FUN_18014d110` — RESOLVIDO linha
  por linha:** monta e valida a corrente; ordem fixa dos 7 tipos com o
  olhar em 3º; `"AIGS mask is invalid"` nas junções GreenScreen/Blur.
- **Inventário das mensagens de erro do instalador — FEITO** (.nvi,
  NVI2, extensão, OTA, Core). **OTA offline — NÃO executado; só
  registrado; pende da decisão do Tonny.**
- **Incidente:** a run 13 do Ghidra (Core) foi morta por restart do
  serviço (SIGTERM) e o JDK 25 sumiu (diretório de sistema efêmero);
  o replay de apt do sistema estava reinstalando os pacotes. **Resolvido
  nesta rodada:** JDK 25 Temurin em `~/.cache/jdk/` (sobrevive a
  restarts); run 13 refeita como 13c (EXIT=0, 8/8 funções) — o "buffer
  temporário do grafo" é um `NvCVImage`; fase A do executor reseta os
  nós (correção). Run 14 **concluída como 14b** (EXIT=0, 0 ERROR, 1.211
  linhas, 7/7 funções) — ver a correção do `skipotadownload` acima.
  Faltam para a rodada 8: onde o valor de `skipotadownload` é lido;
  GUID de `IID_INVExtensionSite`; `FUN_100f1840` linha por linha.
  **(Resolvidos na rodada 8 — ver §7.10.)**
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Novo item p/ v0.4:** ordem denoise → olhar → fundo → luz como
  padrão documentado; "máscara inválida → log e não executa" como
  equivalente do nosso guarda de oclusão; retarget só do que depende
  da resolução (MAPEAMENTO_COMPLETO.md item 20).

### 7.10 Oitava rodada (2026-12-04) — skipotadownload, GUIDs, PerformExtensionsCallbackAction, roteador, carregadores

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA8.md`,
`BROADCAST_ANALISE.md` §10.27, `MAPEAMENTO_COMPLETO.md` §4.10.

- **skipotadownload — RESOLVIDO (é escrito, nunca lido):** 1 xref no
  pacote; 0 condições no `.nvi`; 0 no utilitário OTA. **Correção:**
  o construtor BUSCA o valor no mapa de propriedades (não registra).
  O objeto na pilha nunca é lido — propriedade morta.
- **GUIDs — RESOLVIDOS:** `IID_INVExtensionSite =
  {7DE104B3-F612-43D5-99F6-89E4888AC024}` (4 provas);
  `CLSID_UseNVExtensionSite =
  {F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}` (call site + 2 cópias do
  ThinClientExt). Guarda CFG é stub vazio. 3ª interface do site
  `{3D3F02A4-...}` sem nome (rodada 9). IIDs das 3 fases:
  Analyze, Initialization, after constraints check.
- **`PerformExtensionsCallbackAction` + corredor — RESOLVIDOS linha
  por linha:** loop pelos sites; `__RTDynamicCast` CNVExtension →
  INVExtension; `CustomInstallPhase` slot 20 da interface (slot 12
  na classe); fases initialization → Analyze → constraints → after
  constraints check; 3 callbacks com IIDs próprios; ordem do
  `InternalLoad` fechada.
- **Roteador `FUN_180144d80` — RESOLVIDO:** 3º argumento = contexto
  opaco repassado ao vtable+0x10 do nó; presets em offsets fixos do
  grafo; Relighting com 2 roteações (máscara GreenScreen + próprio).
- **Carregadores do Core — RESOLVIDOS:** `FUN_18019f290`
  (`cuStreamSynchronize_ptsz`); loader do `NVCVImage.dll` (app →
  `NV_VIDEO_EFFECTS_PATH`/`USE_APP_PATH` → `%ProgramFiles%\NVIDIA
  Corporation\NVIDIA Video Effects\`); `FUN_180154f60`
  (`NvAR_CudaStreamDestroy`, -11 se ausente); `FUN_18011a650`
  (carregador seguro de DLL com verificação de assinatura).
- **Incidentes:** run 17 falhou por disco cheio (`/tmp` tmpfs 512 MB)
  e por caminho com `.` (`.cache`) recusado pelo Ghidra. **Lição
  registrada: projetos Ghidra em `~/workspace/ghidra_proj_r<N>/`**
  (nem `/tmp`, nem `.cache`). Correção de leitura: o alvo do
  carregador é `FUN_18011a650`, não `0x1801a650`.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Novo item p/ v0.4:** validar antes de carregar + erro com o
  caminho; variável de ambiente → diretório padrão; contexto opaco
  repassado (MAPEAMENTO_COMPLETO.md item 21).
- **Faltam para a rodada 9:** vtable+0x10 de um nó concreto (o que
  faz com o 2º argumento); identidade da 3ª interface `{3D3F02A4-...}`;
  `FUN_100ce720`; verificação de assinatura (`FUN_18011a920`,
  `FUN_180118110`); `FUN_1801a1b40`/`FUN_1801b11a0`; OTA offline só
  com decisão do Tonny. **(Todos resolvidos na rodada 9 — ver §7.11;
  OTA offline continua pendente da decisão do Tonny.)**

### 7.11 Nona rodada (2026-12-04) — a vtable do `NvMaxineGazeWarp`, a fábrica do nó, a verificação de assinatura e a 3ª interface

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA9.md`,
`BROADCAST_ANALISE.md` §10.28, `MAPEAMENTO_COMPLETO.md` §4.11.

- **A vtable do `NvMaxineGazeWarp` inteira — RESOLVIDA (0x1802478c0,
  15 slots):** slot 0 destrutor; slot 1 criar efeito; **slot 2
  configurar** (`FUN_1801672a0`); slots 3/4 aplicar/ler configurações
  (clamp 2–6, padrão 3, no código); slot 5 liberar efeito; slot 6
  Run por quadro; slot 9 liberar a imagem do nó
  (`NvCVImage_Dealloc` em +0x70); slot 10 retorna 1; slot 14 grava
  um dword em +0x14; slots 7/8/11/12 e 13 stubs.
- **O 2º argumento do slot 2 (3º do roteador) — RESOLVIDO: é o CUDA
  stream (CUstream).** Guardado em nó+0x18 e passado como
  `NvAR_Parameter_Config_CUDAStream`. Correção do resumo da rodada 8:
  não é o ponteiro do grafo — é o stream no início do contexto de
  reconciliação; o `144d80` sempre recebe esse stream como 3º arg (`*grafo` — C80, rodada 55).
- **Ordem exata do configurar:** preset → criar efeito se nulo →
  ModelDir (só se o flag +0x140 != 0 — **o ModelDir É a string do
  preset**, correção da rodada 3) → CUDAStream → `UseCudaGraph`=0 →
  `Landmarks_Size`=68 → `EyeSizeSensitivity`=3 → `EnableLookAway` →
  `NvAR_Load` → saídas (`OutputGazeVector`, `OutputHeadTranslation`,
  `GazeDirection`). Cada falha tem sua mensagem própria.
- **A fábrica do nó — RESOLVIDA:** `FUN_180142050` (wrapper) →
  `FUN_180141e80` ("constrói tudo ou desfaz tudo": em erro destrói
  os nós já criados via destrutor com delete e loga via
  `FUN_18013c630`); `FUN_18013bbc0` despacha por `strcmp` — 12 tipos
  em ordem fixa; GazeRedirection = 0x1b0 bytes, padrões 68 e 3 no
  construtor.
- **Verificação de assinatura — RESOLVIDA:** `FUN_18011a920`
  (`crypt32.dll` preguiçoso, 9 funções, OIDs, tolerância +2 s,
  CryptSvc, `WinVerifyTrust` com `WINTRUST_ACTION_GENERIC_VERIFY_V2`,
  fallback em 0x800b010a); `FUN_180118110` — **override por registro**
  com o GUID `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}` (valor DWORD != 0
  → carrega mesmo sem assinatura válida).
- **`FUN_100ce720` — RESOLVIDO linha por linha (run 22b, NVI2):**
  `DllManager::GetClassObject`; correção de atribuição (é do NVI2,
  não do Thin); `IID_IClassFactory` provado byte a byte.
- **3ª interface — papel RESOLVIDO, nome sem nome:** o motor pede
  por `QueryInterface` em `CNVCustomPhase::InvokePhase`
  (`FUN_1011ea80`); caminho de build registrado (Jenkins, VS2022,
  `installer_core_vs2017`).
- **`FUN_1801a1b40` / `FUN_1801b11a0` — RESOLVIDOS:** singleton do
  contexto CUDA; o slot vtable+0x10 é um padrão de interface
  repetido (configurar/obter).
- **Incidente:** a run 22 do Ghidra foi lançada por engano sobre o
  ThinClientExt (o alvo era do NVI2) — descartada e relançada como
  22b. Ghidra runs 21, 22b, CoreR9b (EXIT=0).
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Novo item p/ v0.4:** separar criar → configurar → rodar → liberar
  e guardar o contexto no nó; "constrói tudo ou desfaz tudo";
  clamp 2–6 com padrão 3 no setter (MAPEAMENTO_COMPLETO.md item 22).
- **Faltam para a rodada 10:** quem liga o flag nó+0x140 (candidato
  `FUN_180169400`); `FUN_180117dd0` + `FUN_180116900`/`FUN_1801169c0`;
  os outros 10 GUIDs da tabela do NVI2; quem lê o dword em +0x14 e
  o sentido do slot 10; OTA offline só com decisão do Tonny.

### 7.12 Décima rodada (2026-12-04) — preset é string, fps [registrado como aspect ratio — corrigido na rodada 12], slot 10, testador de build, pinning e os 10 GUIDs

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA10.md`,
`BROADCAST_ANALISE.md` §10.29, `MAPEAMENTO_COMPLETO.md` §4.12.

- **Os 4 ângulos da rodada 9 foram TODOS resolvidos.**
- **(1) +0x140 — RESOLVIDO, com correção: não é um flag, é o size
  da `std::string` do preset** (+0x130 buffer, +0x140 size, +0x148
  capacity). O teste do slot 2 lê o size: preset vazio pula o
  ModelDir. Correção da rodada 2: 0x180169400 é um trecho do Run
  (slot 6), não uma função de recarga — é onde o byte sujo +0x1ac
  dispara reaplicação de `EyeSizeSensitivity` + `NvAR_Load`.
- **(2) Testador de build, signingTime e pinning — RESOLVIDOS
  (Ghidra runs 24–25).** `FUN_180117dd0(build)`:
  `VerifyVersionInfoW` primeiro, `CurrentBuildNumber` do registro
  como fallback, com cache. Limiares e o que destravam: 6000 =
  caminho SetupAPI p/ localizar o driver; 9200 = sem checagem do
  CryptSvc e 6ª chave só abaixo; 14212 = carga verificada de DLLs
  `nv*`; 17130 = chave do override no driver, driver via
  `nvldumdx.dll`, caminho rápido. `FUN_180116900` = signingTime
  (OID 1.2.840.113549.1.9.5 + `CryptDecodeObjectEx`).
  `FUN_1801169c0` = pinning: 6 chaves públicas RSA 2048 bits em
  DER, comparadas por `memcmp`. `FUN_180118110` (override)
  COMPLETO: GUID `{41FCC608-...}` via `StringFromGUID2`, chave
  escolhida pelo build, `RegEnumValueW` comparando nomes de
  valores; achou valor com esse nome e dado != 0 → retorna 1.
- **(3) Os 10 GUIDs do NVI2 — RESOLVIDOS (papel + classe).** Um
  IID por classe de ação/fase (`CNVMsiPhase`,
  `CNVFirewallPhase`, `CNVAssemblyActionPair`,
  `CNVGlobalAssemblyCachePhase`, `CNVFileActionSizeInfo`,
  `CNVExtension` = `IID_INVExtensionSite`, `CNVServiceAction`,
  `CNVShortcutAction`, `CNVFileAction`, `CNVRegistryAction`,
  `CNVStandardPropertyAction`), todos com a mesma base
  `{5484B80A-...}`. Nomes das interfaces: sem prova (internet
  não conhece os GUIDs).
- **(4) +0x14 e slot 10 — RESOLVIDOS.** +0x14 é um float: a taxa
  de quadros (fps), aplicada SÓ aos nós FaceTrack **[correção da
  rodada 12: antes registrado como proporção largura/altura do
  quadro]**. Slot 10 é o predicado "nó sensível à resolução"
  (nome exato sem prova), chamado só nos reconciles incremental
  e retarget.
- **Ferramentas:** radare2 5.5.0 instalado (`/usr/bin/r2`, não
  usado nesta rodada); Ghidra runs 24–25, projeto
  `ghidra_proj_r10/ghidra_proj24` (lição: reutilizar com
  `-process NvBroadcastCore.dll`).
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Novos itens p/ v0.4:** fallback em camadas (DirectML → CPU);
  caminho do modelo como string com flag "sujo"; fps só
  no FaceTrack **[correção da rodada 12: antes registrado como
  aspect ratio]**; recalcular o recorte quando a resolução mudar
  (MAPEAMENTO_COMPLETO.md item 23).
- **Faltam para a rodada 11:** `FUN_1801164f0` /
  `FUN_18011a540` / `FUN_1801161a0` / `FUN_180118800`; resto do
  verificador `FUN_18011a920`; quem preenche ctx+0x18/ctx+0x20;
  nomes das 10 interfaces do NVI2; OTA offline só com decisão do
  Tonny.

### 7.13 Décima primeira rodada (2026-12-04) — verificador fechado, localizadores, escritor do fps [registrado como aspect ratio — corrigido na rodada 12], nomes das interfaces

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Verificador `FUN_18011a920` agora 100% interpretado:**
  `FUN_180117ab0` (Win7+/diretórios de sistema — CryptSvc só no
  pré-Win8 e só p/ DLL em diretório de sistema) e `FUN_1801185b0`
  (parser DER do OID Microsoft 1.3.6.1.4.1.311.3.3.1, UTCTime
  `yyyymmddhhmmss`).
- **Localizadores:** `FUN_1801164f0` (diretório do driver via D3DKMT,
  vendor 0x10de; campo +0x21c com condição == 0, papel exato aberto)
  e `FUN_18011a540` (GetSystemDirectoryW); `FUN_1801161a0` (SetupAPI,
  hardware IDs `PCI\VEN_10DE&CC_0300/0302`) e `FUN_180118800`
  (wrapper RegQueryValueExW, `CurrentBuildNumber`).
- **Escritor de grafo+0x1a0/+0x1a8 achado:** `FUN_180122460`
  (retarget de resolução) — par guardado em 32 e 64 bits; a versão
  64 bits vai para o ctx e vira o fps do FaceTrack **[correção da
  rodada 12: antes registrado como aspect ratio — os uints do pedido
  (grafo+0x114/+0x118) são fps num/den, resolvido na rodada 12]**.
- **Nomes das interfaces:** 8 confirmados por offset exato no
  `.tlb`, 3 parciais (diferença sistemática 0x64, base vs. numerada
  em aberto); GUID base comum
  `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` ainda sem nome. Scanner
  RTTI corrigido (atributos do ClassHierarchyDescriptor não têm
  que ser 0).
- **Novo item p/ v0.4 (item 24):** no retarget de resolução,
  fotografar a resolução nova antes de usar (MAPEAMENTO_COMPLETO.md
  item 24).
- **Faltam para a rodada 12:** significado dos uints do pedido de
  retarget (o que `FUN_180076bc0` devolve); nome do GUID base comum
  e base vs. numerada nos 3 parciais; campo +0x21c do D3DKMT;
  `FUN_180121d30` e `FUN_180122200` (cópia do pedido e o double em
  grafo+0x230). OTA offline só com decisão do Tonny.
  **[Fechado na rodada 12 — ver §7.14: uints do pedido = fps num/den;
  GUID base = `LIBID_NVI2Lib`; +0x21c continua sem papel confirmado,
  mas os tipos D3DKMT foram corrigidos (31=`PHYSICALADAPTERDEVICEIDS`,
  48=`QUERYREGISTRY`).]**

### 7.14 Décima segunda rodada (2026-12-04) — pedido de retarget fechado (fps), GUID base = LIBID_NVI2Lib, D3DKMT corrigido

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA12.md`,
`BROADCAST_ANALISE.md` §10.31, `MAPEAMENTO_COMPLETO.md` §4.14.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Pedido de retarget — RESOLVIDO (Ghidra run 27, projeto
  `CoreR10`, EXIT=0, 1.250 linhas, 6 funções).** `FUN_180076bc0` =
  construtor de cópia do struct de 0x80 bytes (aloca a lista
  interna, devolve o destino); `FUN_180121d30` = cópia-atribuição
  (reusa a lista; +0x24 não é copiado por nenhuma das duas);
  `FUN_180122200` = fps como double em grafo+0x230 (0.0 se zero).
  **Correção da rodada 11: pedido+0x0c/+0x10 = fps num/den, não
  largura/altura; slot 14 do FaceTrack = fps, não aspect ratio.**
  3 call sites por função: `FUN_18012b5b0` (BackgroundSourceSwap —
  copia o pedido guardado, sobrescreve largura/altura/fps; o 2º
  argumento em `0x18012bb23` confirmado no desassembly:
  `rdx = rsp+0xf0`), `FUN_18012cd70` (entrada do retarget — 4
  mutexes, log com `elapsedMs`), `FUN_18012ec50` (rebind da troca
  de fundo — replay da imagem parada em cache). Erro de retarget:
  `0xffffe2b1` (-7503).
- **GUIDs — base RESOLVIDA como `LIBID_NVI2Lib`** (GUID da própria
  biblioteca de tipos — 3 provas convergentes); `IID_INVExtension`,
  `IID_INVExtensionSite`, `IID_INVMsiPhase` e
  `IID_INVStandardPropertyAction` **RESOLVIDOS**; GUIDs da tabela
  `{6E9CBF32}` (provável `IID_INVMsiPhase2`, não provado) e
  `{CFDE84A5}` (**NÃO é o StdProp**) continuam parciais; enigma
  `0x64` **RESOLVIDO** (interfaces adjacentes, não erro do
  scanner). Bônus: `IID_INVExtension2`, `IID_INVActionPhase`,
  `IID_INVStandardAction`.
- **D3DKMT — tipos CORRIGIDOS** (31=`PHYSICALADAPTERDEVICEIDS`,
  buffer 28 bytes = `sizeof(D3DKMT_QUERY_DEVICE_IDS)` exato;
  48=`QUERYREGISTRY`; "índice != 0" era hAdapter != 0). Campo
  +0x21c e seletor = 2 continuam sem papel confirmado (layout de
  `D3DKMT_ADAPTERREGISTRYINFO` sem fonte pública).
- **Novo item p/ v0.4:** o FaceTrack recebe o fps (não a proporção)
  — e o pedido de retarget (resolução + fps juntos) é o modelo a
  copiar: guardar a última resolução válida e só sobrescrever
  largura/altura/fps a cada retarget.
- **Faltam para a rodada 13:** GUIDs restantes da DLL (DLL[0,1,2],
  DLL[40..63]); campos desconhecidos do pedido; layout de
  `D3DKMT_ADAPTERREGISTRYINFO` (+0x21c e seletor = 2); quem lê
  grafo+0x230 e o que o slot 14 do FaceTrack faz com o fps. OTA
  offline só com decisão do Tonny.

### 7.15 Décima terceira rodada (2026-12-04) — .tlb re-parseado, executor de quadros, reconcile com 3 modos, slot 14, D3DKMT empírico

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA13.md`,
`BROADCAST_ANALISE.md` §10.32, `MAPEAMENTO_COMPLETO.md` §4.15.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **CORREÇÃO DE BASE — parse do `.tlb` refeito do zero (Ghidra não;
  scripts `parse_tlb.py`/`analyze2.py`/`analyze3.py`).** O parse da
  rodada 12 estava desalinhado +8 bytes (só 150 GUIDs lidos). Correto:
  300 typeinfos, 275 GUIDs, 1186 nomes. **7 tis sem nome resolvidas;
  {6E9CBF32}=INVMsiPhase2 confirmado; ti 0x3fac=
  INVStandardPropertyAction; correção: INVExtension3 NÃO é DLL[11]
  (DLL[11]=INVPropertyValue); DLL[0..63] mapeado (só DLL[0,1,2] sem
  nome no `.tlb`); mapa `.data` com 64 slots (não 63); 59 coclasses →
  interfaces (toda fase implementa os 4 ajudantes + a sua).**
- **Executor de quadros — RESOLVIDO (Ghidra run CoreR13, projeto
  `ghidra_proj28`, EXIT=0, 7 funções).** `FUN_1801286a0` = "Process Next
  frame": fila (timeout 300) → roda o grafo → média móvel (ring +0x218,
  contagem +0x230, soma +0x238) → evento 25 se média > 110% do orçamento.
  **CORREÇÃO: cooldown do evento 25 é 60 s, não ">120 s" (rodada 3).**
  `FUN_180122200` tem exatamente 2 callers e **retorna** o fps double
  (não escreve grafo+0x230 — correção da rodada 12). `FUN_180122370` =
  portão de enfileirar o primeiro quadro (4 call sites).
  `FUN_1801286a0` tem 7 call sites (6× grafo+0x618, 1× grafo+0x3b8).
- **Reconcile com 3 modos — RESOLVIDO.** `FUN_18014c1b0` = reconcile por
  hash FNV-1a, 4 call sites (atualizar parâmetros, init total,
  reconfigurar, retarget), sempre (node_manager, &bloco48, grafo+0x60).
  **Slot 14 do FaceTrack recebe o fps float e o guarda em +0x14.**
  Orquestrador `FUN_180126460`: flag → retarget (`FUN_18014b770`);
  lista nova → reconfigurar (`FUN_180149230`); senão init total
  (`FUN_180146450`). Todo reconcile começa reaplicando os parâmetros.
- **D3DKMT — layout empírico (parcial).** Imports confirmados por strings
  em VA (`gdi32.dll`, `D3DKMTEnumAdapters2`, `D3DKMTQueryAdapterInfo`,
  L"\SystemRoot\system32\"). Type 31 = PHYSICALADAPTERDEVICEIDS (28
  bytes), Type 48 = QUERYREGISTRY (0x432 bytes; [0]=2, **+0x21c tem que
  ser 0 — provado**, +0x220 caminho do driver com prefixo trocado pelo
  System32 real). **Divergência +1 vs a ordem atual do Learn** (30/47)
  — identidades provadas pela forma dos buffers; struct de 4 strings
  (0x820) não bate com o layout (0x432); nomes dos campos no
  `d3dkmthk.h` real continuam sem confirmação.
- **Campos do pedido:** bloco ativo (grafo+0x188) mapeado; pedido guardado
  (grafo+0x108): +0x14/+0x18 comparados (hipótese: segundo par
  largura/altura, não confirmado), +0x24 não copiado, demais sem nome.
  **Quem lê grafo+0x230 continua sem resposta** (o retarget escreve; os
  7 call sites passam sub-objetos).
- **Novo item p/ v0.4 (correção):** o aviso de latência alta usa cooldown
  de **60 s** entre avisos (não 120 s) — o item 5 de §7.3 já foi corrigido
  nesta rodada. E o
  padrão "reconcile sempre reaplica os parâmetros antes de decidir o
  modo" é o modelo a copiar para recarregar o nosso grafo.
- **Faltam para a rodada 14:** descompilar `FUN_180132ec0`,
  `FUN_180126460` inteiro, `FUN_18012d180`, `FUN_18012d360`,
  `FUN_18012df60`, `FUN_18012e750`, `FUN_1801453e0`, `FUN_180149c80`,
  `FUN_18014d110`; quem lê grafo+0x230 e quem escreve grafo+0x848;
  fechar o ângulo 3 com o `d3dkmthk.h` real (UAPI do Linux ou crate
  `winapi`); DLL[0,1,2] em outros binários/RTTI; de onde vêm +0x14/+0x18
  do pedido. OTA offline só com decisão do Tonny.

### 7.16 Décima quarta rodada (2026-12-04) — fila, orquestrador, loops FG/BG, D3DKMT fechado, parciais 2/3/4 na ordem do Tonny

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA14.md`,
`BROADCAST_ANALISE.md` §10.33, `MAPEAMENTO_COMPLETO.md` §4.16.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).**
- **Ghidra run CoreR14 (EXIT=0, 2.146 linhas, projeto `ghidra_proj29`):
  `FUN_180132ec0` = `QueueManager::Push`** (ring buffer; cheia +
  esperar=0 descarta o mais antigo e loga `"Dropping frame: "`; cheia
  + esperar=1 espera até 300 ms e retorna 5; cada push faz BGRA→BGR,
  falha → 0x14; o primeiro quadro espera, não descarta);
  **`FUN_180126460` = orquestrador `NodeGraphRetention` inteiro**
  (portão: manager nulo → fresh `FUN_180146450`; manager existe →
  incremental `FUN_180149230`; retarget → `FUN_18014b770`; log com
  `mode=… requestedPresets=… missingPresets=… elapsedMs=…`);
  **4 funções do meio resolvidas** (`FUN_18012d180` BG Start
  Streaming, `FUN_18012d360` FG Start Streaming com **catch-up do
  BG**, `FUN_18012df60` BG Stop Streaming com código −7505,
  `FUN_18012e750` BackgroundSourceSwap prepare com erros −41/−40/
  −7509/−7510); executor `FUN_18014d110` (7 estágios por hash FNV-1a,
  máscara AIGS), init `FUN_1801453e0` e retarget `FUN_180149c80` de
  um grafo. **O grafo tem DOIS processadores:** FG em +0x3b8 e BG em
  +0x618.
- **Ângulo 2 parcial, com correção de método:** varredura por offset
  sozinho mistura objetos (+0x848 é nível 0–3 em `FUN_180161990` e
  índice de ring em `FUN_1800cc710`). Provado: +0x848 do grafo = janela
  da média móvel do BG (escritores: retarget fps×5, construtores 15/0,
  cópia de 16 bytes); leitor com base provada: `FUN_180160ed0`. Sem
  prova de base: funções de thread `FUN_1800cc710`/`FUN_1800cac10`,
  `FUN_180139a30`/`FUN_18013d790`, `FUN_1800774e0`.
- **Ângulo 3 FECHADO no essencial — CORREÇÃO da rodada 13: NÃO há
  divergência "+1".** Enum confirmado por 2 headers reais (UAPI Linux
  + winapi-rs 0.3.7): 30=`PHYSICALADAPTERCOUNT`,
  31=`PHYSICALADAPTERDEVICEIDS`, 32=`DRIVERCAPS_EXT`,
  47=`GET_DEVICE_VIDPN_OWNERSHIP_INFO`, 48=`QUERYREGISTRY`,
  49=`KMD_DRIVER_VERSION`. A leitura do Learn na rodada 12 omitia
  `PHYSICALADAPTERCOUNT`=30. Struct `D3DKMT_QUERYREGISTRY` não existe
  em header público alcançável; layout empírico (+0x00=2, +0x21c=0,
  +0x220 caminho WCHAR) continua valendo, com os nomes dos campos do
  meio como inferência.
- **Parciais 2, 3 e 4 — ordem de prioridade do Tonny (2026-12-04
  11:04 -03): PRIMEIRO 2, 3 e 4; o 1 só depois da estrutura completa,
  com o tempo; o 5 só testando, com toda a informação primeiro.**
  Inventário NvAR completo (15 strings); **`Temporal`=1 é da detecção
  de rosto** (`FUN_18015f260`, FaceBoxDetection), NÃO do olhar;
  **formato do modelo `.trtpkg` confirmado** (pacote OTA
  `nvbcast_ar_gw_v0_8`); `NvMaxineModels.nvi` lido por completo (197
  linhas); prova negativa reforçada (0 `closure`/`occlu`/`blink`/
  `confiden` e 0 `normali`/`frontal`/`quaternion` no Core — o cliente
  não tem limiar de oclusão nem normalização pela pose). Tabela
  completa AR SDK 1.1.0 (Tabela 3-7) + NIM 1.1.0 lida:
  `DetectClosure` padrão On (AR SDK) vs 0 (NIM);
  `EyeSizeSensitivity` faixa **2–5 (AR SDK) vs 2–6 (NIM)**; limiares
  Low/High com semântica exata (olhar 20/30, cabeça pitch 15/25, yaw
  25/30; Low = começa a transição, High = redireção desligada);
  `detect_closure` desligado = estimativa continua durante a oclusão
  (modo só-estimativa); arquitetura conceitual completa
  (encoder-decoder desembaraçado, fatores latentes + estados Ri, ~4M
  imagens, 25% sintéticas, Key68/Key126); pose usada DUAS vezes
  (normaliza o recorte 256×64 E alimenta a rede). O cliente do
  Broadcast põe só ModelDir, CUDAStream, `UseCudaGraph`=0,
  `Landmarks_Size`=68, `EyeSizeSensitivity`=3, `EnableLookAway` —
  todo o resto vale o padrão do AR SDK.
- **Novos itens p/ v0.4 (MAPEAMENTO_COMPLETO.md itens 25, 26, 27):**
  fila com descartar-ou-esperar-300-ms (o primeiro quadro espera);
  dois processadores com catch-up e log de reconcile com modo e
  contadores; tabela completa de parâmetros como referência do perfil
  "nvidia-20-30" e do guarda de oclusão. Detalhe em §7.3 (itens 8–10).
- **Faltam para a rodada 15 (na ordem do Tonny, 2/3/4 primeiro):**
  descompilar o Run do GazeWarp (`FUN_180168a60`, slot 6) e checar o
  sample público `GazeRedirect` do AR SDK (parcial 2); buscar limiar
  de fechamento no `nvARPose.dll` por strings/xrefs (parcial 3);
  registrar o gap exato da pose vs o público (parcial 4);
  descompilar `FUN_180160ed0` por inteiro + provar o argumento da
  thread em `FUN_1800d5120`; descompilar `FUN_18012b5b0` e
  `FUN_18012ec50`; quem lê o +0x230 do grafo em si; nomes dos campos
  do meio do QUERYREGISTRY; DLL[0,1,2]; mapa[33] d0=3, d1=15; campos
  do pedido. OTA offline só com decisão do Tonny.

### 7.17 Décima quinta rodada (2026-12-04) — Run do GazeWarp, sample público, loader do `nvARPose.dll`, FaceTrack, threads e troca de fundo

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA15.md`,
`BROADCAST_ANALISE.md` §10.34, `MAPEAMENTO_COMPLETO.md` §4.17.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Parciais 2 e 4 no teto do executável
  (parcial-final); o 3 esgotou o instalador.
- **Ghidra run CoreR15 (EXIT=0, 2.162 linhas, projeto `ghidra_proj30`):
  `FUN_180160ed0`, `FUN_1800d5120`, `FUN_18012b5b0`,
  `FUN_18012ec50`.** Run do GazeWarp `FUN_180168a60` lido por inteiro
  da descompilação da rodada 4.
- **Run do GazeWarp — o cliente é um invólucro fino:** por quadro só
  imagem inteira + largura + altura; nenhum landmark, nenhuma pose,
  nenhum vetor de olhar; nenhuma suavização temporal no cliente;
  flag suja +0x1ac reaplica SÓ a `EyeSizeSensitivity` e zera. Tudo o
  mais vive dentro de `nvARPose.dll`/`.trtpkg`.
- **Sample público `GazeRedirectionApp` (MIT, clonado):** interface
  completa (19 parâmetros, 10 saídas); limiar de confiança média dos
  landmarks **0,15**; fórmulas públicas quaternion→matriz e média de
  quaternions (reutilizáveis com atribuição); 0 `DetectClosure`;
  `bUseCudaGraph=true` no sample (o Broadcast põe 0). Modelos e
  header `nvARGazeRedirection.h` NÃO estão no repositório.
- **Loader `FUN_180154740`:** ModelDir → `NV_AR_SDK_PATH` →
  `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`. 3ª prova
  negativa do limiar de fechamento (0 ocorrências nos 9 binários).
- **Gap exato da pose em 5 itens** (ponto de referência, escala,
  matriz, ordem, índices de landmark). Cliente só lê
  `HeadPose`/`OutputHeadTranslation`.
- **`FUN_180160ed0` (FaceTrack):** recorte +0x838..+0x850 (0,5,
  contador +0x828++); escala +0x848 (3/4, 2/3, 1/2, 1/3, 1/1) com
  cache FNV-1a; redimensiona → processa → copia de volta.
  **Correção da rodada 14:** +0x848 aqui é enum de escala, não a
  janela de 15 quadros.
- **Argumento da thread PROVADO** em `FUN_1800d5120` (pipeline
  offline `[MDFLIO]`, arquivo → arquivo, guarda −3): struct
  `{grafo, função}` + `_beginthreadex` via trampolim
  `FUN_1800bdd20`; primeiro erro vence em `grafo+0xb1c` (CAS
  atômico). 9 workers por flags +0x148/+0x14c/+0x154.
- **`FUN_18012b5b0` (BackgroundSourceSwap):** init Basic/Full, bloco
  de ~600 bytes, thread produtora via `FUN_180016610` com
  `&LAB_18012b050`, validação do primeiro quadro (erro −40), commit
  com +0x3b0/+0x900/+0x8fc/+0x8f8. **`FUN_18012ec50` (rebind):**
  replay da imagem parada após retarget — sem ela o fundo fica
  preto. Códigos: −3, −15, −40, −7503, −7505.
- **Novos itens p/ v0.4 (§7.3 itens 11–16):** flag suja no Run;
  guarda de confiança 0,15; experimento de normalização pela pose
  com a matriz 4×4 do MediaPipe; fórmula quaternion→matriz e média
  de quaternions (MIT); re-enfileirar o último quadro após remontar
  o grafo; códigos de erro distintos com log `"... | status="`.
- **Faltam para a rodada 16:** identidade dos 9 workers do pipeline
  offline; produtora de fundo `0x18012b050` + trampolim
  `FUN_180016610` + `FUN_18012ade0`; divisor +0x850; `FUN_1800d6080`
  (destino do primeiro erro em +0xb1c); quem escreve as flags de
  modo +0x148/+0x14c/+0x154. OTA offline só com decisão do Tonny.

### 7.3 Prioridades para a v0.4 (em ordem)

**Equivalência de numeração (regra permanente, rodada 53):** esta lista
conta só as prioridades; a §5 do `MAPEAMENTO_COMPLETO.md` conta cada
achado — e a diferença é de **14** desde a rodada 51 (MAP = esta lista
+ 14: 181 = 167 + 14; 191 = 177 + 14; 201 = 187 + 14; 211 = 197 + 14; 222 = 208 + 14; 233 = 219 + 14; 247 = 233 + 14; 259 = 245 + 14; 270 = 256 + 14). A equivalência por
rodada está registrada na seção da rodada correspondente em cada arquivo
(§7.53/§4.53, §7.54/§4.54, ...). Os itens 168–177 da 52 nunca tinham
virado entradas numeradas (só resumo nas §§7.53/4.53) — foram escritos
nesta rodada como reparo, junto com os itens 178–187 da 53.

1. Deixar o warp mais rápido — gargalo: correção warp p90 72–76 ms vs Geometric
   3–10 ms nos testes com vídeos; sem isso não chega a 30 fps no Xeon.
   Como: recorte menor quando o olho é pequeno, `threads=4` no ONNX Runtime,
   reutilizar o mapa de fluxo em quadros alternados.
2. Perfil "nvidia-20-30" — olhar 20°/30° e cabeça pitch 15°/25°, yaw 25°/30°,
   iguais aos padrões do NIM, testado em vídeo antes de adotar.
3. Normalizar o recorte pela pose (experimento) — compensar parte do yaw/pitch
   da cabeça em `recortar()`, com botão de voltar, porque o `warp.onnx` não
   foi treinado com essa normalização.
4. Oclusão com dois sinais; parâmetro `olho_min_px`.
5. **Novo (3ª rodada, corrigido na 13ª):** aviso de latência alta no
   limiar do Broadcast (110% do orçamento de quadro — 36,67 ms a 30 fps,
   evento 25, cooldown **60 s — corrigido na rodada 13; antes constava
   "> 120 s" por erro de leitura**) na tela/log, em vez de só trocar para Geometric em silêncio;
   expor/logar a translação da cabeça (3 floats, como o
   `OutputHeadTranslation` do Broadcast) para debug, junto com o vetor de
   olhar.
6. **Novo (5ª rodada — ATALHO, testar primeiro no PC do Tonny):**
   rodar o `warp.onnx` pelo **DirectML** (`DmlExecutionProvider`, com
   fallback para CPU) — a RX 580 (Polaris, DirectX 12) se qualifica
   segundo os docs do ONNX Runtime, o modelo é opset 17 e não usa as
   ops que o DirectML não suporta; medir ms/quadro no PC dele contra os
   72–76 ms (p90) da CPU neste computador. Se o DirectML rodar o warp
   na RX 580, o gargalo da v0.3.1 some sem trocar hardware.
7. **Novo (6ª rodada):** logs por falha no estilo do reconcile do
   Broadcast ("Failed to initialize / reconfigure / retarget Node
   Manager...", "Could not initialize newly created node graphs",
   "Could not retarget node graph buffers", "Post-process parameter
   preset count mismatch") no nosso log em arquivo — hoje o nosso log
   não distingue esses casos; e documentar o desenho "destruir o
   obsoleto + adicionar só o que falta" (já existe no nosso projeto:
   só recarregar quando a sensibilidade muda) como equivalente ao da
   NVIDIA.
8. **Novo (14ª rodada):** fila com duas regras — cheia + sem espera =
   descartar o quadro mais antigo e logar "dropping frame"; cheia +
   com espera = esperar até 300 ms e só então desistir; o primeiro
   quadro da sessão sempre espera (não descarta).
9. **Novo (14ª rodada):** log de recarregamento com modo e contadores
   no estilo do `NodeGraphRetention` (`mode=fresh|incremental|
   resolution-retarget requestedPresets=… missingPresets=…
   elapsedMs=…`), não só "ok"; e, quando houver fundo virtual no
   nosso projeto, manter correção dos olhos e fundo em ritmos
   separados com catch-up do mais lento (sem travar o mais rápido).
10. **Novo (14ª rodada):** o perfil "nvidia-20-30" (item 2) usa os
    números com a semântica oficial confirmada (Low = começa a
    transição, High = redireção desligada, transição linear;
    olhar 20/30, cabeça pitch 15/25, yaw 25/30); o guarda de oclusão
    (tecla O) segue a semântica do `detect_closure` (ligado =
    piscada/oclusão travam a correção e o quadro original é mantido).
    Não confundir o `temporal` do NIM (padrão `0xffffffff`) com o
    `Temporal=1` da detecção de rosto do cliente.
11. **Novo (15ª rodada):** no Run por quadro, reaplicar um parâmetro
    só quando a flag suja estiver ligada e zerar a flag depois —
    nunca reaplicar tudo a cada quadro (como o Broadcast faz com a
    `EyeSizeSensitivity`).
12. **Novo (15ª rodada):** usar **0,15** como referência do guarda
    de confiança média dos landmarks (sample público do AR SDK:
    abaixo de 0,15 de confiança média → sem rosto); medir o nosso
    guarda de oclusão contra os vídeos com esse número como ponto
    de partida.
13. **Novo (15ª rodada, extensão do item 3):** experimento de
    normalização pela pose usando a matriz 4×4 do MediaPipe Face
    Landmarker (que já entrega a transformação facial) —
    frontalizar o rosto, recortar os dois olhos num patch só e
    comparar com os dois recortes 96×64 atuais; com chave de
    desligar, medido nos vídeos antes de adotar. O gap exato do
    Broadcast (ponto de referência, escala, matriz, ordem, índices
    de landmark) está em `BROADCAST_ANALISE.md` §10.34.
14. **Novo (15ª rodada):** usar a fórmula pública quaternion→matriz
    e a média de quaternions do sample do AR SDK (MIT, com
    atribuição) para suavizar a pose no nosso projeto — o Broadcast
    NÃO suaviza no cliente, então é melhoria nossa, não cópia.
15. **Novo (15ª rodada):** se o nosso grafo for remontado (troca de
    resolução/modo), re-enfileirar o último quadro processado antes
    de continuar — o quadro não pode ficar preto (como o Broadcast
    faz com o replay da imagem parada).
16. **Novo (15ª rodada):** códigos de erro distintos por falha, com
    log no estilo `"... | status="` — nunca um código genérico só
    (o Broadcast usa −3, −15, −40, −7503, −7505, cada um com seu
    significado).
17. **Novo (16ª rodada):** um só sinal de parada global — flag
    atômica + broadcast em todas as filas — em vez de cada thread
    verificar o seu próprio erro: quando um estágio falha, todos
    os outros acordam e saem juntos (como o `FUN_1800d6080` do
    Broadcast: `+0xb18 = 1` + broadcast em 14 condvars).
18. **Novo (16ª rodada):** divisor do recorte como fator 1.0–2.0
    com limiares 1.42/1.76 para trocar a escala de processamento
    (3/4 → 2/3 → 1/2) em vez de processar sempre em tamanho cheio
    — e a força com padrão 0.5 quando não informada (−1).
19. **Novo (16ª rodada):** decidir passthrough vs re-encode pelo
    codec da fonte vs do container — se são iguais, copiar sem
    decodificar (mais rápido, sem perda); só decodificar quando
    precisa processar ou o codec muda (como o `Initialize` do
    File Processor: `+0x148 = 1` passthrough, `= 2` decode).
20. **Novo (17ª rodada):** preset de encode "médio/equilibrado" como
    padrão + contra-rotação antes de codificar — o Broadcast usa o
    preset NVENC P4 (Medium/Balanced) e, quando o vídeo de origem
    está girado, contra-roda (360° − ângulo) para deixar em pé antes
    de codificar, com o quadro em BGRA (4 bytes por pixel).
21. **Novo (17ª rodada):** validar a fonte com portões em ordem e
    contar todos os motivos de rejeição — extensão → streams →
    codec → bit depth → resolução (360p–4096, par) — e dizer ao
    usuário tudo o que está errado de uma vez, em vez de parar no
    primeiro erro (como a sonda do File Processor: motivos contados,
    lista sem duplicar, máx. 6).
22. **Novo (17ª rodada):** probe da fonte antes de qualquer
    processamento — existir, ser arquivo, não estar vazio, abrir
    no leitor, extrair metadados (largura/altura, fps, bitrate, bit
    depth, rotação, codec) — com a distinção MP4 fragmentado vs
    normal (o fragmentado vem de gravação/captura progressiva).
23. **Novo (18ª rodada):** demux guarda clones dos tipos nativos
    e reusa no `mux`; força PCM16 quando o áudio vai ser
    re-encodado (o demux clona o tipo de áudio e o de vídeo e o
    `mux` reusa esses clones).
24. **Novo (18ª rodada):** bitrate alvo = bitrate da fonte
    escalado pela razão de áreas no upscale, senão 0,1 bit por
    pixel por quadro, com piso 1 Mbps e teto 60 Mbps; fps de saída
    = fps da fonte × multiplicador (1–4, padrão 1).
25. **Novo (18ª rodada):** distinguir MP4 fragmentado andando as
    boxes (máx. 1024); ler `MF_MT_MINIMUM_DISPLAY_APERTURE`
    (`MFVideoArea`) antes de `MF_MT_FRAME_SIZE` — a área exibida
    pode ser menor que o quadro codificado.
26. **Novo (18ª rodada):** guardar os parâmetros dos nós do grafo
    num vetor retido e só reconstruir o grafo (reconciliação
    completa) quando o processador está parado ou a atualização
    incremental falha; backpressure de 16 pacotes na fila de vídeo
    entre demux/processamento e encode; erro próprio (−9112) para
    pacote nulo/vazio.
27. **Novo (19ª rodada):** o encoder do File Processor sempre recebe
    ARGB 8 bits, com delay 3 — o formato de entrada do encode deve
    ser um só e fixo, sem variar por quadro.
28. **Novo (19ª rodada):** o push de quadros tem duas camadas de
    entrada (0 = vídeo principal, 1 = fundo) e, se o grafo ainda
    não existe, o primeiro push reconstrói o grafo a partir dos
    parâmetros retidos e reempurra o fundo guardado; quadros
    descartados por falta de fila são logados no máximo 1 vez a
    cada 1000.
29. **Novo (19ª rodada):** a reconciliação incremental é o caminho
    normal (aplica só os parâmetros mudados no nó, com hash FNV-1a
    para achar os slots); a completa só roda quando o grafo está
    parado ou a incremental falha (retorno 2); o vetor de
    parâmetros é sempre consumido — quem chama não pode
    reutilizá-lo.
30. **Novo (19ª rodada):** o decoder do File Processor é o
    `NvDecoder` do SDK com duas mudanças que valem copiar — o
    display imediato após decodificar (sem esperar o callback do
    parser) e a espera de reconfiguração com teto de 1000 ms antes
    de descartar o quadro; e os 5 helpers de plano do encoder
    (offsets, alturas e larguras de croma por formato) são tabelas
    prontas para o nosso `CopyToDeviceFrame`.
31. **Novo (19ª rodada):** o reset do processador de arquivo deve
    seguir o padrão do cleanup do Broadcast — soltar filas,
    contadores e tipos clonados e repor os padrões (fps 30/1),
    mas preservar configuração, metadados e duração; e devolver o
    total estimado de quadros como valor de retorno do reset.
32. **Novo (20ª rodada):** o push de quadro não copia o buffer —
    o descritor só aponta para ele e carrega um contador
    sequencial global e um timestamp de alta precisão (QPC em ns)
    junto; e a reconciliação completa reconstrói a tabela de
    parâmetros do zero (a incremental atualiza no lugar), com
    carregamento antecipado opcional que só pula quando falha.
33. **Novo (20ª rodada):** quando não há efeitos, desviar o fluxo
    (não processar); quando o processamento de vídeo falha, parar
    com erro — quando o de áudio falha, só deixar o áudio passar
    sem processar e seguir; e medir o tempo de cada fase de
    inicialização separadamente com o relógio de alta precisão
    (telemetria no estilo `"Offline mode init time: Xms
    (videoInit=Ams audioInit=Bms startPipeline=Cms"`).

34. **Novo (21ª rodada):** a fila de quadros é um ring buffer com
    duas regras — cheia + sem espera = descartar o quadro mais
    antigo e logar; cheia + com espera = esperar até 300 ms e só
    então desistir; e o push converte o quadro de BGRA para BGR
    na entrada da fila — como o `QueueManager::Push` do
    Broadcast (flag 0 = descarta-mais-antigo, flag 1 = espera
    bloqueante com timeout de 300 ms, `BGRA to BGR transfer`
    com fator 1.0).
35. **Novo (21ª rodada):** cada quadro de vídeo reinicia o
    temporizador de ociosidade (30 s); e desligar os efeitos por
    ociosidade não é desligar direto — é reconciliar o grafo com
    a lista vazia de efeitos em modo override — como o Broadcast
    (`FUN_180114280` a cada quadro, `FUN_18012e600` com
    `FUN_18012f220(grafo, &vetorVazio, 1)`).
36. **Novo (21ª rodada):** carregamento preguiçoso (lazy) do
    frame-gen — se a superfície de entrada ainda não existe, o
    primeiro quadro carrega (não é erro); efeito desconhecido é
    erro fatal (código 2), sem fallback; e log de "fila não
    criada" no máximo 1 vez a cada 1000 tentativas, não a cada
    quadro — como o Broadcast (`"first frame will load"`,
    `"Effect not yet implemented"` + retorno 2, contador de log
    que volta a 1 a cada 1000).
37. **Novo (22ª rodada):** o temporizador de ociosidade (30 s)
    é reiniciado por cada quadro de vídeo, cada quadro de áudio
    e cada reconciliação — no nosso projeto, reiniciar o timer
    também a cada quadro processado (não só a cada quadro de
    vídeo), como o Broadcast (4 call sites do `114280`).
38. **Novo (22ª rodada):** medidor de latência com o código
    exato — média móvel sobre uma janela, limiar = 110% do
    orçamento do quadro (36,67 ms a 30 fps), aviso no máximo 1
    vez por minuto, e log detalhado (latência média, limiar,
    orçamento, fps, janela, nº do quadro) — como o Broadcast
    (`FUN_1801286a0`, evento 25, cooldown de 60 s).
39. **Novo (22ª rodada):** no pop da fila, esperar até 95% do
    intervalo do quadro antes de desistir (pacing), com o tempo
    de espera limitado a 50 ms; e detectar quadros fora de ordem
    pelo nº de sequência, logando quando aparecer — como o
    Broadcast (`FUN_1801322e0`, constante 0.05, clamp de 50 ms).
40. **Novo (23ª rodada):** processador de nó com cópia do vetor
    de sub-nós antes de iterar (o grafo pode mudar durante o
    processamento), validação das contagens (bindings vs
    sub-nós) antes de rodar, e chamada do efeito pela vtable
    (slot 6) — como o Broadcast (`FUN_1801478c0`).
41. **Novo (23ª rodada):** cadeia de pós-processo com superfície
    encadeada — a saída de um nó alimenta a entrada do próximo
    (`+0x58` → `+0x50`); quando o formato difere, converter com
    escala 1.0f em vez de realocar — como o Broadcast
    (`FUN_180147700`, `FUN_18011d9d0`).
42. **Novo (23ª rodada):** ring buffer circular com CÓPIA do
    pacote no push (não guardar por referência), grow dobrando
    a capacidade (mínimo 8) com rotação preservando a ordem
    lógica, e pop que libera o buffer — como o Broadcast
    (`FUN_1800bdec0`, `c62f0`/`c6110`, `d2a40`, `c4f60`).
43. **Novo (23ª rodada):** dois caminhos de atualização de
    efeitos — o rápido (reter o grafo e atualizar os parâmetros
    no lugar, sem reconstruir) e o lento (reconcile completo,
    reconstruindo a tabela do zero); o rápido desiste com o
    motivo no log ("requires full reconcile: basic-not-initialized
    / null-node-manager / missing-preset / parameter-update-failed")
    — como o Broadcast (`FUN_180129510` vs `FUN_180128fb0`,
    despachante `FUN_180130100`).
44. **Novo (23ª rodada):** retarget de resolução com portão —
    só re-dispatchar o grafo se a resolução de entrada/saída
    mudou ou o VSR ainda não confere; senão, só atualizar os
    metadados e logar; e no retarget, destruir e reconstruir o
    pipeline de frame-gen do zero — como o Broadcast
    (`FUN_180122460`, `FUN_180121fd0`).
45. **Novo (23ª rodada):** commit do pós-processo com portão
    (flag no handle + superfícies com buffer próprio) e
    ramificação por vetor de bindings vazio vs não-vazio —
    como o Broadcast (`FUN_180134830`, `FUN_180144a90`,
    `FUN_180125670`).
46. **Novo (23ª rodada):** descritor de imagem com defaults
    lazy (BGRA/U8) e portão "resolvível" (só usar se tem buffer
    próprio e largura não-zero; senão, usar os defaults e deixar
    o primeiro quadro carregar) — como o Broadcast
    (`NvCVImage`, `FUN_180125970`, "first frame will load").
47. **Novo (24ª rodada):** commit do pós-processo com dois
    destinos — bindings vazio = cópia direta; bindings
    não-vazio = 1º binding válido (portões de formato, erro
    −9) — como o Broadcast (`FUN_1801562f0`,
    `FUN_180155db0`).
48. **Novo (24ª rodada):** check "nó de pós-processo existe e
    tem sub-nós" para escolher o descritor + despachante-mestre
    do commit (1º binding com modo 2 ou 7 e flag ligada) —
    como o Broadcast (`FUN_180146e10`, `FUN_180134470`).
49. **Novo (24ª rodada):** verificador de igualdade do grafo
    (reusar se idêntico ao estado salvo, senão reconstruir) —
    como o Broadcast (`FUN_180146e30`).
50. **Novo (24ª rodada):** construtor do grafo em 4 passos
    (set params → init nós → init PP → finalizador) +
    inicializador de nó que encadeia os sub-nós com buffer
    temporário — como o Broadcast (`FUN_180146450`,
    `FUN_1801453e0`).
51. **Novo (24ª rodada):** fiação da ordem por tabela id→nome
    (Denoising → Transfer → GazeRedirection → FACE_TRACK →
    Relighting → GreenScreen → Blur) + casos especiais
    (gaze↔facetrack, máscara AIGS) — como o Broadcast
    (`FUN_18014d110`).
52. **Novo (24ª rodada):** inicializador por sub-nó que entrega
    o caminho do modelo ao efeito pela virtual slot 2 (no nosso:
    o caminho do `warp.onnx` ao efeito dos olhos) — como o
    Broadcast (`FUN_180144d80`, gaze → `manager+0x949`).
53. **Novo (24ª rodada):** reset de nó/sub-nó com array de flags
    por sub-nó — como o Broadcast (`FUN_1801444e0`,
    `FUN_18013c9c0`, `nó+0xd8`).
54. **Novo (25ª rodada):** factory por seletor de nome — criar o
    efeito por `strcmp` com o nome (`"GazeRedirection"` →
    olhos), com pós-criação (slot 1) logo depois e erro
    `"Failed to create node " + nome` se falhar — como o
    Broadcast (`FUN_18013bbc0`, `FUN_180140410`). No nosso:
    criar o efeito dos olhos por nome, com o caminho do
    `warp.onnx` entregue no initialize (slot 2).
55. **Novo (25ª rodada):** inicializador de camadas de saída —
    alocar as imagens de saída por tipo de camada
    (`NvMaxineLayerType` < 4), com o formato por tipo — como
    o Broadcast (`FUN_180135e30`). No nosso: alocar os buffers
    de saída (quadro corrigido, máscara) por tipo, com o
    formato certo por camada.
56. **Novo (25ª rodada):** retarget sem reconstruir — ao trocar
    a resolução, comparar o descritor salvo com o atual e só
    reinicializar os nós "resolution-sensitive", liberando e
    refazendo só os buffers temporários — como o Broadcast
    (`FUN_18014b770`, `FUN_180149c80`, log `"Retargeted"`).
    No nosso: ao trocar a resolução da webcam, só recriar o
    que depende dela (o warp), não o grafo todo.
57. **Novo (25ª rodada, extensão do item 8):** fila ring com
    descarte do mais antigo quando cheia, com log "worker
    behind" — como o Broadcast (`FUN_180153020`,
    `"Frame-gen pipeline: queue full (worker behind),
    dropping oldest queued frame"`). No nosso: quando
    descartar por fila cheia, logar que o consumidor está
    atrás, não só "dropping frame".
58. **Novo (25ª rodada, CONFIRMA o item 7):** ao mudar a
    sensibilidade do olho, recarregar o modelo — não é um
    parâmetro de runtime: o Broadcast re-ajusta
    `EyeSizeSensitivity` e dá reload (`FUN_180168a60`,
    `"Error re-loading Gaze Redirection effect"`). O nosso
    projeto já faz isso ("só recarregar quando a
    sensibilidade muda", item 7) — a 25ª rodada confirma
    que o desenho está certo; manter.
59. **Novo (25ª rodada):** snapshot/clone do detector — ao
    reconstruir o grafo, clonar o FaceTrack (slot 7 = clone)
    em vez de recriar do zero — como o Broadcast
    (`FUN_18013fc00`, `FUN_18013d790`, `FUN_180160b40`).
    No nosso: clonar o estado do detector/landmarker ao
    reconstruir, em vez de recriar.
60. **Novo (25ª rodada):** setter de parâmetro por nome — tabela
    nome→valor no efeito, com atribuição só se o valor mudou
    — como o Broadcast (`FUN_18013c720`, tabela em
    `subNó+0xf0`). No nosso: tabela de parâmetros do efeito
    (nome → valor) para entregar caminhos (`warp.onnx`) e
    configs sem acoplar o código.
61. **Novo (26ª rodada):** inicializador de buffers de trabalho
    + flag "inicializado" — o efeito só marca "pronto" depois
    de alocar os buffers de trabalho (com as dimensões do
    quadro), setar os parâmetros do modelo e carregá-lo;
    qualquer uso antes disso retorna erro — como o Broadcast
    (`FUN_18014e590`, flag `+0x1c0`). No nosso: o `iniciar()`
    do efeito (MediaPipe + warp) só marca "pronto" depois de
    alocar os recortes e carregar o `warp.onnx`; o loop
    principal recusa processar antes disso.
62. **Novo (26ª rodada):** histórico de quadros — guardar o
    quadro anterior (copiar o atual para o anterior a cada
    quadro novo, com flag "tem histórico") para suavizar o
    olhar entre quadros — como o Broadcast (`FUN_18014df70`,
    `+0x218 ← +0x1d8`, `+0x1b4 = 1`). No nosso: manter o
    último resultado do Face Landmarker (landmarks + olhar)
    e interpolar com o atual, em vez de usar só o quadro
    corrente.
63. **Novo (26ª rodada, extensão do item 7):** setter com clamp
    e flag "mudou" para todo parâmetro ajustável — faixa
    definida (ex.: sensibilidade 2–6, default 3, −1 =
    default), valor clampado na entrada, flag "mudou" que
    dispara o recarregamento do que depende dele — como o
    Broadcast (slot 3 do GazeWarp, `FUN_18013cd00`,
    `+0x1ac = 1`). No nosso: o `set_sensibilidade()` da
    v0.3 já segue esse molde; aplicar o mesmo a qualquer
    parâmetro novo (força do warp, tamanho do recorte).
64. **Novo (27ª rodada):** reset/invalidação por estágio —
    todo estágio tem um "desfazer" (desalocar os buffers,
    destruir o handle, marcar sujo) chamado no retarget —
    como o Broadcast (slot 9: Blur `15bb40` = 7 Deallocs +
    destrói o handle `+0x138`; Upscaler `15dc60` = 4 Deallocs;
    ambos `+0x10 = 0`). No nosso: um `reset()` por estágio
    que libera os recortes e marca o estágio para
    reinicializar.
65. **Novo (27ª rodada):** flag "sensível à resolução" por
    estágio — só os estágios cuja geometria depende do
    tamanho do quadro são destruídos e recriados no retarget;
    os outros ficam — como o Broadcast (slot 10: só o
    GazeWarp retorna 1; o `149c80` recria com reload). No
    nosso: marcar o estágio dos olhos como
    resolution-sensitive e recriá-lo quando a resolução
    mudar, sem tocar no detector.
66. **Novo (27ª rodada):** modos de blend com nome — a
    composição final usa operações nomeadas (Multiply,
    DarkenAlpha; sobre zero = transparente, sobre constante
    = cor constante), não números mágicos — como o Broadcast
    (modo 2 = Multiply, modo 7 = DarkenAlpha; kernels
    `compositeOverZeroGPU`/`compositeOverConstantGPU`). No
    nosso: nomear os modos de mistura do compositor final.
67. **Novo (27ª rodada):** eager load com adiamento — se as
    dimensões ainda não são conhecidas na criação, adiar o
    carregamento do modelo para o primeiro quadro (retorno
    "ainda não", não erro) — como o Broadcast (`1517c0`: sem
    dimensões → log "eager load skipped", −7; com dimensões
    → carrega e loga "model loaded at effect-enable"). No
    nosso: só carregar o `warp.onnx` quando o primeiro
    quadro chegar com tamanho conhecido.
68. **Novo (28ª rodada):** conversão de cor em volta de qualquer
    operação em espaço pré-multiplicado — como o Broadcast
    (`156540` premultiplied→straight e `156660`
    straight→premultiplied, com portões de formato e grade
    16×16 ao redor do blur). No nosso: o mesmo par de
    conversões ao redor de qualquer passo que trabalhe em
    espaço pré-multiplicado.
69. **Novo (28ª rodada):** registro central de recursos na
    inicialização do módulo, não no primeiro quadro — como o
    Broadcast (o `155730` é um inicializador estático C++ que
    o CRT roda no carregamento do DLL e registra os 15
    kernels). No nosso: registrar kernels/recursos no init,
    não no primeiro quadro. E rebind por comparação de
    descritor inteiro (formato, tamanho, planar, gpu_mem)
    antes de realocar — como o `147f70`: só realoca a saída
    se algo mudou.
70. **Novo (29ª rodada):** blur separável em 2 direções com
    intermediário transposto — como o Broadcast (`171f60`: o
    mesmo kernel `172370` nas duas direções, com a grade
    transposta na segunda; a saída final volta para a imagem
    intermediária `+0x288`). No nosso: se o blur for
    separável, transpor o intermediário em vez de ter dois
    kernels diferentes; e os portões de formato (formato,
    nº de componentes, GPU, planar) são os mesmos em toda
    operação de imagem, com o mesmo código de erro −9.
71. **Novo (29ª rodada):** ordem fixa de fiação com portão de
    presença em dois mapas — como o Broadcast (`143190`:
    Denoising → olhos → FaceTrack → Relighting → GreenScreen
    +Resize → Transfer ×2 → Blur → Vignette-blend; cada camada
    só é criada se o id estiver no mapa de entrada E no mapa
    de camadas; o Denoising exige o FaceTrack). No nosso: a
    ordem das camadas é fixa e declarada, não descoberta em
    runtime; e a contagem final de camadas é guardada no
    manager (`+0x108`).
72. **Novo (29ª rodada):** destruir por reset + cleanup + dtor
    sob mutex, iterando uma cópia do vetor — como o Broadcast
    (`143cc0`: sincroniza o stream, trava o mutex, copia o
    vetor de sub-nós, reseta cada um (`13c9c0`) e roda o
    cleanup (slot 5), aborta no primeiro erro, destrói o
    stream e desaloca os temporários; `143f00`: destruir UM
    sub-nó = reset + cleanup + deleting dtor). No nosso: o
    teardown copia a lista antes de iterar e nunca destrói
    sem sincronizar o stream antes.

73. **Novo (30ª rodada):** flags em par setar/limpar, sem limpeza
    por quadro — como o Broadcast (slot 12 seta o flag, slot 13
    limpa via reset `13c9c0`; o fundo verde, depois do primeiro bind,
    reutiliza a imagem em cache até o reset). No nosso: o estado
    "efeito ligado" só muda em setar/reset, nunca no laço por quadro.
74. **Novo (30ª rodada):** teardown em ordem fixa — como o Broadcast
    (destrutor do manager: set → holders → mapa → `shared_ptr` →
    set/mapa → mutexes; Stop mestre: thread FG → grafo FG → thread BG
    → grafo BG → mapas; retarget destrói e recria o frame-gen). No
    nosso: parar e destruir sempre na mesma ordem, sem atalho.
75. **Novo (30ª rodada):** guarda de mutex com timeout de 5 s e
    exceção em caso de falha, e registro de kernel em dois modos
    (eager no carregamento vs. lazy na primeira chamada). No nosso:
    a trava do teardown tem timeout explícito, e cada kernel/módulo é
    registrado uma vez, antes do primeiro uso.
76. **Novo (31ª rodada):** registro de parâmetros por tipo — cada
    efeito tem o seu par getter/setter (slots 3/4): o setter copia
    registro → nó e marca o flag "sujo", o getter copia nó →
    registro. No nosso: cada efeito guarda os seus parâmetros no
    mesmo registro, mas com o seu próprio par de funções, e todo
    float de parâmetro passa por um validador (não-finito → log +
    valor padrão, como a força do VSR com padrão 0,5).
77. **Novo (31ª rodada):** cada entrada de efeito carrega a sua
    taxa de quadros (numerador/denominador) na cauda do registro, e
    o Stop restaura a taxa do pipeline a partir da entrada do Blur
    — só se os dois forem != 0 — e zera os contadores de quadros.
    No nosso: a taxa viaja junto com o quadro e o Stop restaura a
    taxa a partir da entrada, com o mesmo portão.
78. **Novo (31ª rodada):** compositor global no molde
    construir-no-primeiro-uso / destruir-na-saída (via `atexit`),
    nunca destruído à mão no caminho ao vivo; e conversão YUV→RGB
    como tabela (matriz 3×3 + offsets), não como um conversor
    único — uma variação por formato/profundidade. No nosso: o
    compositor segue o mesmo molde de ciclo de vida, e a conversão
    de cor usa a mesma tabela de matriz + offsets.
79. **Novo (32ª rodada):** força de efeito como float 0–1 com
    sentinela −1,0 → padrão 0,5, clamp, valor derivado guardado à
    parte (raio = força×14+1) e getter que só devolve o parâmetro
    — como o Blur (`13cc50`/`13ca80`). No nosso: a força de cada
    efeito segue o mesmo molde.
80. **Novo (32ª rodada):** par (qualidade int + força float) com
    caminho sujo — só reaplicar no Run quando o flag sujo estiver
    ligado, com log "Setting ... to: " antes de cada setter por
    nome, e limpar o flag depois — como o SuperResolution (`16f5e0`,
    `+0x1b0`). No nosso: o par de parâmetros de um efeito segue o
    mesmo caminho sujo.
81. **Novo (32ª rodada):** trocar a combinação de efeitos =
    criar sessão nova e destruir a velha, nunca trocar dentro da
    sessão viva — como o Broadcast (`7e120`); e configurar cada
    efeito na ordem criar → ModelDir → parâmetro próprio →
    CudaGraph desligado → stream → Load, com o estado de saída
    liberado e realocado a cada reconfiguração — como o AIGS
    (`158620`). No nosso: a troca de efeitos e o configurar seguem
    a mesma ordem e o mesmo ciclo de vida.
82. **Novo (33ª rodada):** a fiação Src/Dst de cada nó vive numa
    tabela de bindings (entrada: Src, Dst, flag) que o retarget
    reescreve — nunca no executor por quadro nem no configurar
    do efeito; e no caminho sem bindings o programa zera o Src
    e aponta o Dst para as imagens do próprio grafo, forçando a
    recriação dos nós sensíveis à resolução — como o Broadcast
    (`149c80`). No nosso: o encadeamento dos efeitos segue a
    mesma tabela de bindings.
83. **Novo (33ª rodada):** destruir = primeiro cancelar, depois
    esperar (join nas threads), depois liberar — como o
    destruidor do singleton (`24290`, que põe `+0xf589 = 1`
    antes do join); e rollback e stop repetem a mesma sequência
    canônica de teardown (parar o holder → fechar a sessão →
    deletar o pipeline → zerar o estado → limpar os flags).
    No nosso: o desligamento segue a mesma ordem.
84. **Novo (34ª rodada):** o holder do nó nasce com Src/Dst zerados
    (`13ed00` zera tudo) e só ganha a fiação real no retarget /
    reconcile, a partir de uma tabela de bindings (entrada de 0x18
    bytes: Src, Dst, flag, id) — como o Broadcast (`149c80` a
    partir do vetor do singleton TLS). No nosso: zerar a fiação na
    criação do nó; ligar só no retarget/reconcile. E o aplicador de
    presets (nosso `14c1b0`) deve sincronizar nó↔registro por
    slots separados de setter/getter (como `13cc40`/`13ca70`), não
    dentro do configurar do efeito.
    **[Correção C6, rodada 35: a entrada de binding não é
    `[Src][Dst][flag][id]` — o correto é `[kind @+0][não escrito
    @+4][imagem @+8][flag byte @+0x10][padding @+0x11][id @+0x14]`
    (ver §7.37).]**
85. **Novo (35ª rodada):** a fiação Src/Dst de cada nó vive numa
    tabela de bindings que o retarget reescreve — nunca no executor
    por quadro nem no configure do efeito; e a binding do GreenScreen
    carrega uma máscara alfa (A/U8) alocada na hora, não uma imagem
    reaproveitada. No nosso: a tabela de bindings é reescrita no
    retarget; máscaras (ex.: oclusão/fundo) são buffers alocados por
    uso, com limpeza explícita (como o `1376b0`: Dealloc + free +
    zerar flag) antes de repreencher.

86. **Novo (36ª rodada):** a fiação Src/Dst de cada nó vive numa
    tabela de bindings que o retarget reescreve (item 85), e agora se
    sabe o detalhe: um nó com flag 0 e Src 0 **herda o Src do nó
    anterior (carry)** — no nosso, isso permite "pular" um nó (ex.:
    correção desligada) sem reescrever a tabela; e o holder de fonte
    de vídeo segue o par ligar/parar com flag de ativo (slot 6 na
    criação, slot 7 na destruição, como o `1e0990`/`1e0bd0`/`1df580`
    do Broadcast) — no nosso, o holder da câmera virtual já faz
    isso; registrar o par como regra explícita.

87. **Novo (37ª rodada):** o tamanho de saída do upscaler vive em
    dois campos (largura/altura) e, quando não informado, o
    Broadcast usa o padrão **3840×2160** (regra do `1285a0`) — no
    nosso, adotar o mesmo padrão: tamanho de saída do warp com
    fallback 3840×2160 quando não informado.
88. **Novo (37ª rodada):** o fundo de vídeo do Broadcast é lido com
    Media Foundation (`MFCreateSourceReaderFromURL`) com
    `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` (=1) e
    `MF_SOURCE_READER_ASYNC_CALLBACK` apontando para o próprio
    objeto — no nosso, o mesmo padrão vale para a leitura de vídeo
    de fundo/entrada no Windows (conversão YUV→RGB, resize e
    conversão de fps dentro do MF, quadros por callback
    assíncrono).
89. **Novo (37ª rodada):** o par ligar/parar da fonte de vídeo tem
    forma exata — o "start" é o primeiro `ReadSample` assíncrono no
    primeiro stream de vídeo (slot 6 = StartCapture, log
    `"Starting capture"`), e o "stop" desmonta tudo: libera o
    reader, o objeto auxiliar e o dispositivo D3D (slot 7 =
    StopCapture, log `"Ending capture"`, com aviso se o refcount
    do D3D não for zero) — no nosso, o stop tem que ser idempotente
    (2ª chamada encontra os campos já zerados).
90. **Novo (37ª rodada):** o FPS alvo do fundo de vídeo é 30/1,
    mas só é fixado se o FPS da fonte já é conhecido (trava do slot
    20 = SetFPS: recusa numerador 0 e denominador 0, e recusa
    fixar se o FPS da fonte é 0) — no nosso, não fixar FPS antes de
    ler o da fonte.
91. **Novo (38ª rodada):** ao abrir a câmera/fonte, usar a escada
    do programador — tentar o modo nativo pedido, cair para modos
    decodificáveis e só então para os padrões, nunca falhar de
    primeira; cada degrau com seu próprio log. No nosso:
    `contato_visual.py` tenta a resolução/FPS pedidos, depois os
    modos suportados da câmera, depois o padrão 640×480 — e
    registra em qual degrau conseguiu.
92. **Novo (38ª rodada):** rejeitar (ou avisar) conteúdo protegido
    em vez de travar — o portão `MFRequireProtectedEnvironment` do
    Broadcast. No nosso: se a fonte/vídeo for protegido ou não
    abrir, avisar e voltar ao degrau anterior, nunca travar o
    programa.
93. **Novo (38ª rodada):** só reconciliar a troca de resolução se
    houver preset — o portão do `126390` (`+0x140 != 0`). No nosso:
    sem preset ativo, não há o que reconciliar; com preset, aplicar
    e, em erro, registrar o código (como o 293 do Broadcast).
94. **Novo (38ª rodada):** telemetria/log com um builder por
    evento no mesmo molde — cabeçalho + nome + parâmetros +
    serializar + enviar (os 5 builders do Broadcast: Click,
    EffectChanged, CameraSelectionChanged, GetMediaFileInfo,
    ProcessMediaFileSessionInfo). No nosso: cada evento de log
    (troca de modo, erro, latência alta) usa a mesma função com o
    mesmo formato, para o log ser legível sempre do mesmo jeito.
95. **Novo (38ª rodada):** o guarda de anonimato — nunca enviar
    dado identificável por canal anônimo. Se o canal é anônimo, o
    evento não pode carregar userId (o Broadcast joga exceção
    nesse caso, de propósito). No nosso: o log local nunca inclui
    dados pessoais; se um dia houver envio, o evento anônimo não
    leva identificação nenhuma.
96. **Novo (39ª rodada):** telemetria/log com dois modos — simples
    (só enviar o evento) e completo (enviar + ouvir a resposta +
    liberar a string de resposta). No nosso: o log local é o modo
    simples; se um dia houver um canal de resposta, o modo
    completo libera a resposta depois de ler.
97. **Novo (39ª rodada):** o liberador da resposta só é exigido se
    alguma função que devolve string existir — o portão
    condicional do `FreeTelemetryString` do Broadcast. No nosso:
    só liberar o que foi alocado; não chamar liberador para
    função que não devolve nada.
98. **Novo (39ª rodada):** um carregador único que resolve todos
    os ponteiros de função por nome, com checagem e mensagem de
    erro por membro — os críticos travam a inicialização com
    nome/arquivo/linha, os opcionais podem ficar NULL. No nosso:
    ao carregar um módulo opcional (ex.: DirectML), cada função
    resolvida por nome, com erro claro dizendo qual faltou.
99. **Novo (39ª rodada):** portão de preset antes de montar
    qualquer grafo — sem preset, não reconciliar (o `126390`
    retorna 0). No nosso: sem preset ativo, o pipeline não é
    remontado; com preset, aplicar e registrar o código de erro
    se falhar.
100. **Novo (39ª rodada):** entrada de carregamento com falha
    rápida — caminho NULL ou campo zerado retorna erro (-200) sem
    tentar carregar (o `1e0fb0`). No nosso: validar o caminho do
    vídeo/modelo antes de abrir; erro claro e imediato, sem
    alocar nada antes.
101. **Novo (40ª rodada):** holder de fonte de vídeo com flag
    "dimensões informadas" + largura + altura, no padrão
    `SetDimensions`/`GetInfo` do Broadcast — quem escreve as dimensões
    grava no próprio objeto da fonte (flag + largura + altura) e quem
    lê usa um getter que devolve esses campos. No nosso: não guardar
    dimensão em variável solta; a fonte guarda as próprias dimensões.
102. **Novo (40ª rodada):** `SetFPS` só aceita fps se o fps da fonte
    for conhecido — fonte 0 → erro, não 0 silencioso (o `2072c0`,
    com as 3 mensagens de erro). No nosso: ao fixar o fps, recusar
    com mensagem clara se o fps da fonte ainda não foi lido.
103. **Novo (40ª rodada):** callback de leitura de amostra com thunk
    adaptador de argumentos (12 bytes: rearranja os args e pula para
    o handler — o `1df4c0`). No nosso: ao plugar um callback C numa
    interface COM, usar um adaptador fino em vez de reescrever o
    handler.
104. **Novo (40ª rodada):** ao trocar o BG, o carregador reusa o
    holder se ele não estiver carregado (sem zerar) e destrói +
    realoca se estiver carregado — a lógica do `1e0990`. No nosso:
    trocar o fundo sem realocar à toa; se o anterior falhou, reusar
    o holder; se carregou, destruir e criar novo.
105. **Novo (40ª rodada):** loader de imagem estática via WIC
    (`CoCreateInstance` da `IWICImagingFactory` — o `df770`) para BG
    estático. No nosso: imagem de fundo (jpg/png) carregada por WIC,
    alternativa ao Media Foundation, só para imagem.
106. **Novo (41ª rodada):** três inicializadores separados por tipo de
    fonte — dispositivo, arquivo e DirectShow — cada um com o mesmo
    padrão de erro "não implementado" (o 120 do Broadcast: um único
    stub de erro para os 3 Inits; cada classe sobrescreve só o que
    suporta). No nosso: separar a abertura da câmera em "dispositivo"
    vs "arquivo de teste" no mesmo molde, em vez de um caminho único
    que mistura os dois.
107. **Novo (41ª rodada):** checar antes de abrir — o Broadcast
    chama `MFRequireProtectedEnvironment` e recusa conteúdo protegido
    com log do motivo exato. No nosso: se a câmera não abrir, logar
    o motivo exato em vez de falhar em silêncio.
108. **Novo (41ª rodada):** modo arquivo como caminho oficial de
    teste — o Init de arquivo do Broadcast (`MFCreateSourceReaderFromURL`)
    é o caminho oficial para reproduzir um vídeo como se fosse a
    câmera. No nosso: manter o modo arquivo (já usado no teste com
    vídeos, v0.3.1) como caminho de teste na v0.4.
109. **Novo (42ª rodada):** `ADVANCED_VIDEO_PROCESSING=1` no Source
    Reader (`MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`) —
    o Broadcast liga este flag ao abrir a fonte; no nosso, ligar o
    equivalente ao abrir a câmera/fonte, para o pipeline de vídeo
    processar o quadro antes de entregar.
110. **Novo (42ª rodada):** loop de vídeo com seek I8 + re-armar
    ReadSample — fim de stream volta ao início (`SetCurrentPosition`,
    GUID_NULL, VT_I8) e re-arma a leitura; no nosso modo arquivo,
    o vídeo de teste deve dar a volta sozinho, sem parar.
111. **Novo (42ª rodada):** inversão de stride negativo com buffer
    temporário em cache — o Broadcast normaliza o quadro para
    top-down invertendo as linhas no lugar; no nosso, ao receber um
    quadro bottom-up, inverter com buffer reutilizável, sem alocar
    por quadro.
112. **Novo (42ª rodada):** guarda de DRM com log claro — o Broadcast
    recusa conteúdo protegido (`MFRequireProtectedEnvironment`) com
    mensagem exata; no nosso: se a fonte/vídeo for protegido ou não
    abrir, avisar e voltar ao degrau anterior, nunca travar.
113. **Novo (42ª rodada):** log `"In FPS: X"` a cada 150 quadros —
    o Broadcast mede o fps real de ingestão; no nosso, logar o fps
    medido a cada 150 quadros, para o teste no PC do Tonny mostrar
    o número real.
114. **Novo (43ª rodada):** equivalente do `ConfigureSourceReaderDefaults`
    — ler largura/altura/fps do tipo de mídia da fonte
    (`MF_MT_FRAME_SIZE` / `MF_MT_FRAME_RATE`), denominador do fps
    com padrão 1 se 0, e logar `"Width / Height / FPS / Stride"` no
    estilo `[VIDSRC]` do Broadcast.
115. **Novo (43ª rodada):** enumeração de dispositivos de áudio com
    tentativa de novo uma vez em caso de erro (padrão do `6cc30`:
    erro -407 → `"trying one more time"`). No nosso: ao listar
    microfones/alto-falantes, uma falha transitória não pode matar
    a inicialização — tentar de novo antes de desistir.
116. **Novo (43ª rodada):** config padrão de captura **1280×720 @ 30 fps**
    como fallback quando a fonte não informa nada (padrão do `1f0a0`:
    {1, 1280, 720, 32, 30, 1}).
117. **Novo (43ª rodada):** nome de arquivo de debug com timestamp
    `AAAA-MM-DD_HH-MM-SS` + sufixo (padrão do dump de áudio do
    Broadcast, 48000 Hz, 2 canais). No nosso: os arquivos de debug
    (comparação, log) ganham timestamp no nome, para não sobrescrever
    o teste anterior.
118. **Novo (43ª rodada):** ranking de candidatos — ordenar por
    (capacidade major, minor, nº de SMs) decrescente e pegar o melhor
    (padrão do enumerador `106a80`). No nosso: ordenar os backends
    (DirectML vs CPU) pelo ms/quadro medido e escolher o melhor.
119. **Novo (43ª rodada):** lista de features por nome (padrão do
    `130ad0`: pedir `ar_gw` = nosso modelo de olhar, com flag 0x71)
    e log de versões `"VFX Ver / AR Ver / Nvcv"` depois do init.
    No nosso: o init loga as versões dos componentes (MediaPipe,
    ONNX Runtime, modelo) no mesmo formato.
120. **Novo (43ª rodada):** padrão de relator de crash — ao reiniciar
    depois de um crash, logar `"Previous session crashed | time /
    exception / module / offset / app version"` (padrão do `41d10`).
    No nosso: no início, se o log anterior terminou sem fechar,
    registrar o crash anterior com hora e módulo, para depurar no
    PC do Tonny.
121. **Novo (44ª rodada):** troca de fundo com prepare/commit/rollback
    — o `BackgroundSourceSwap` do Broadcast: portão 1 (efeito de BG
    habilitado existe, senão erro -40), portão 2 (carregador existe,
    senão -7503), preparar o novo BG, commitar, e se falhar antes do
    primeiro quadro, voltar o estado antigo (rollback) com log de
    generation, estado, status e tempo gasto. No nosso: ao trocar o
    fundo (imagem/vídeo), preparar antes de commitar e, se falhar,
    voltar o fundo anterior com log claro.
122. **Novo (44ª rodada):** update de efeitos adiado com vetor pendente
    — se os recursos offline estiverem ativos, o Broadcast guarda o
    vetor de efeitos em `obj+0x190` e loga `"Live video effect update
    deferred while offline resources are active | effects=N
    parameterUpdate=X backgroundSourceUpdate=Y"`. No nosso: se o
    modelo ainda não carregou, enfileirar a troca de efeito e aplicar
    quando estiver pronto, com o mesmo log.
123. **Novo (44ª rodada):** fundir as 3 listas de efeitos antes de
    aplicar — o `8f270` junta as três listas (ativa, pendente e a
    terceira) num só vetor e só então aplica. No nosso: antes de
    aplicar uma troca, juntar a lista atual com a pendente, para
    nenhuma troca se perder.
124. **Novo (44ª rodada):** presets performance/quality por qualityLevel
    — o VSR do Broadcast escolhe a string `"performance"` (níveis 2
    e 21) ou `"quality"` (níveis 4, 0x13 e 0x17). No nosso: o warp
    tem dois presets (rápido/qualidade) escolhidos por um nível
    numérico, no mesmo molde.
125. **Novo (44ª rodada):** endpoints de configuração por JSON remoto,
    não fixos — o `49570` busca o JSON de configuração e extrai as
    URLs de eventos/feedback. No nosso: os caminhos de log e de
    modelo vêm de um arquivo de config, não fixos no código.
126. **Novo (44ª rodada):** carregamento preguiçoso de módulo por nome
    — o `11b760` resolve `NVSDK_NGX_OTA_UPDATES_GetPath` por
    `GetProcAddress` só na primeira vez (guarda de inicialização) e
    usa um evento nomeado (`Global\OTA_Utility_Verify_%u`). No nosso:
    ao carregar um módulo opcional (ex.: DirectML), resolver as
    funções por nome na primeira vez e guardar, com erro claro se
    faltar.
127. **Novo (45ª rodada):** mensagem tipo 12 para trocar o BG — o `5fdf0`
    serializa o descritor (`[0]=(12<<32)|enable`, `[1]=3`) e envia
    para a sessão (`577a0`+`88c80`); se falhar numa transição, retenta
    com enable=0. No nosso: a troca de efeito vai como mensagem para
    a thread da sessão, não aplicada direto na thread da UI, com
    retry de desligar se falhar.
128. **Novo (45ª rodada):** struct de combinação de 176 B com nome +
    modo + timestamp + flag + vetor — o `5a640` carrega nome (+0x00),
    modo 0/1/2 (+0x20), timestamp (+0x28), vetor de itens (+0x30),
    descrição (+0x48), flag (+0x68) e strings (+0x70/+0x90). No
    nosso: a troca de efeito carrega nome, modo, timestamp e flag
    num só struct, no mesmo molde.
129. **Novo (45ª rodada):** telemetria da troca de efeito com tag
    `"undefined"` — o `5a390` finaliza o struct de combinação e o
    envia pelo slot 0x80 do cliente de telemetria. No nosso: logar
    cada troca de efeito com nome, modo e timestamp, separada da
    aplicação (que vai pela mensagem para a sessão).
130. **Novo (45ª rodada):** tradutor entrada→interno por switch — o
    `123c50` traduz o id que a UI manda (0=VSR, 2=BG, 8=olhos,
    15=vinheta, 20=frame generation) num id interno por tabela fixa,
    e rejeita o resto com `"Invalid Effect in JSON"`. No nosso: o id
    que a UI manda vira um id interno por tabela fixa, com "efeito
    inválido" no default.
131. **Novo (45ª rodada):** par (qualityLevel int + strength float) com
    presets performance/quality — o VSR do Broadcast guarda o nível
    em `+0x2f50` e a força em `+0x2f54` (padrão 0.5f), e escolhe a
    string `"performance"` ou `"quality"` pelo nível. No nosso: o
    warp tem nível (int) + força (float 0–1) com dois presets, no
    mesmo molde.
132. **Novo (45ª rodada):** data_callback com portão + forward em cadeia
    — o `2bf70` só encaminha se a flag em singleton+0xf572 for 0, e
    o `79e80` só chama o `115300` se o contador for > 0 (senão
    -7510). No nosso: o callback de dados da fonte tem portão (flag
    + contador > 0) antes de empurrar o quadro, com erro claro se o
    portão falha.
133. **Novo (46ª rodada — backfill da 47ª; os itens da 46ª não tinham
    sido lançados na §7.3):** despachante update-params vs.
    reconciliação completa com fallback por log — o `130100` tenta o
    caminho barato (`129510`) e, se falhar ou o processador estiver
    ocioso, cai na reconciliação completa (`12f330`) com o motivo no
    log. No nosso: o update de parâmetros tenta o caminho barato
    primeiro e só remonta tudo se falhar, logando o motivo.
134. **Novo (46ª rodada — backfill da 47ª):** live swap com
    prepare/commit/rollback + espera de primeiro quadro com timeout
    por mídia — o `7ba20` prepara (`12e750`), espera o 1º quadro
    (`1155f0`, 5.000 ms se vídeo, 0 se imagem) e desfaz (rollback)
    se falhar. No nosso: trocar a fonte com prepare → esperar 1º
    quadro com timeout → rollback se falhar, nunca travar a câmera.
135. **Novo (46ª rodada — backfill da 47ª):** push do quadro com portão
    por camada + cache de fundo com realocação por tamanho — camada 0
    = vídeo, 1 = fundo (com cache realocado se mudar largura/altura/
    tamanho), outro = erro -40; antes do FG subir, o push vira
    "aplicar a combinação retida + empurrar o fundo em cache". No
    nosso: o push separa vídeo de fundo e guarda o fundo em cache
    para aparecer antes do 1º quadro de vídeo.
136. **Novo (46ª rodada — backfill da 47ª):** log limitado a 1 em cada
    1.000 quadros para não inundar — o `115300` só loga "Queue is not
    created" 1 vez a cada 1.000 quadros. No nosso: logs por quadro
    com throttle (ex.: 1/1000) para não encher o arquivo.
137. **Novo (46ª rodada — backfill da 47ª):** stop total com broadcast
    de estado 4/status -7505 — o `115580` para tudo (threads FG/BG,
    processadores) e avisa quem espera com estado 4 e status -7505.
    No nosso: ao parar, avisar quem espera com estado + código, não
    só matar as threads em silêncio.
138. **Novo (47ª rodada):** aplica-ou-adia a troca de efeitos — o
    `7b770` aplica na hora (`7ba20`) ou guarda o vetor + os 2
    booleanos no pendente e retorna 0; o `79f80` (ResumeLiveProcessors)
    aplica o adiado depois pelo caminho local. No nosso: se os
    recursos offline estiverem ativos, adiar a troca de efeito (guardar
    vetor + flags) e aplicar na retomada, em vez de falhar.
139. **Novo (47ª rodada):** wrapper público = lock + move + call + free
    — o `12f220` trava o mutex, rouba o vetor, chama o `12f330` e
    libera. No nosso: o ponto público de aplicar a combinação segue
    esse molde (travar, mover, chamar, liberar), sem lógica própria.
140. **Novo (47ª rodada):** espera do primeiro quadro com condition
    variable + deadline absoluto — o `130600` espera na condition
    variable `+0x2c8` até a geração mudar ou o timeout (5.000 ms se
    vídeo, 0 se imagem), com deadline em ns e clamp em INT64_MAX.
    No nosso: esperar o 1º quadro com deadline absoluto e checar a
    geração depois da espera (se mudou, a troca foi substituída).
141. **Novo (47ª rodada):** estado da troca em struct de 0x18 B
    {state, status, generation, +0x2bc, is-video} — o `130600` devolve
    esse struct; estado 3 = terminal, status -40 = geração inválida.
    No nosso: o estado da troca de fundo é um struct pequeno com
    estado + código + geração, lido depois de cada espera.
142. **Novo (47ª rodada):** monitor de performance em thread separada
    com portão one-shot — o `2ba40` decide uma só vez e o `45cb0`
    lança a thread (worker `2a620`) com flag de parada em `+0xf9d0`,
    handle em `+0xf9d8` e id em `+0xf9e0`; lançar duas vezes é fatal.
    No nosso: o monitor de ms/quadro roda numa thread própria, ligada
    uma só vez, com flag de parada e guarda contra duplo lançamento.
143. **Novo (47ª rodada):** o tradutor lê campos diferentes conforme
    quem chama — o `123c50` testa `+0x108`, que é o handle da thread
    FG (grafo) no init completo e o contador de camadas (FG) no update
    incremental; os dois são 0 no início. No nosso: o teste "já existe
    alguma coisa?" usa o campo certo para cada caminho (thread vs.
    contador), sem assumir que é o mesmo campo.
144. **Novo (48ª rodada):** monitor em thread separada: sono absoluto
    de 50 ms + trabalho a cada 500 ms + flag de parada — o `2a620`
    dorme com `_Thrd_sleep` até o alvo absoluto (agora + 50 ms, com
    clamp em INT64_MAX) e só a cada 10 voltas chama o par de medição
    (`173f40`/`1764b0`); a flag `+0xf9d0` para o loop. No nosso: o
    monitor de ms/quadro acorda a cada 50 ms, mede a cada 500 ms e
    para por flag — o loop em si não calcula nada, só marca o tempo.
145. **Novo (48ª rodada):** retarget em camadas — grafo, nó por nó,
    pós-processo — cada camada com a sua mensagem de erro — o
    `14b770` trava o mutex, chama `14c1b0` (grafo), depois `149c80`
    por nó (buffers) e por fim `14d110` (pós-processo), com um log
    próprio por falha (`"Failed to retarget Node Manager..."`,
    `"Could not retarget node graph buffers"`,
    `"Could not retarget post-processing node graph buffers"`).
    No nosso: a troca de resolução é em camadas nessa ordem, e cada
    camada que falha loga o seu erro e aborta o resto.
146. **Novo (48ª rodada):** desativar o pós-processo: testar objeto E
    flag ativo, parar, limpar nó por nó, zerar os campos — o
    `13ff80` só age se `*(manager+0xb0)` existe E `*obj != 0`; chama
    `19e4f0()` (parada), limpa cada nó com `143f00(nó, "Clearing")`
    (first-error-wins), esvazia a lista e zera os campos de estado.
    No nosso: desativar um efeito testa os dois portões (existe E
    está ativo), para primeiro, limpa nó por nó e só então zera o
    estado.
147. **Novo (48ª rodada):** reconstruir o pós-processo por comparação:
    bitset reutiliza o que não mudou, recria o que mudou, instala de
    uma vez — o `134a90` compara a lista pedida com a guardada campo
    a campo, reutiliza os nós iguais (bitset 1) e cria os novos com
    `11d600`; garante os buffers GPU e CPU com `11d440(..., 7)` e só
    no fim instala o vetor novo. No nosso: ao trocar a cadeia de
    efeitos, comparar com a cadeia atual, reaproveitar o que é igual
    e trocar o vetor inteiro de uma vez, sem meio-termo.
148. **Novo (48ª rodada):** preset do VSR sem resolução sobe para
    3840×2160 — o `1285a0` copia os 696 B do preset e, se o tipo é 5
    (Superres) e a resolução está zerada, escreve o default 4K
    (0xf00 × 0x870) em `+0x55`/`+0x2ac`. No nosso: um preset sem
    resolução não fica zerado — recebe o teto 4K como default, e a
    cópia do preset é sempre de 696 B, nunca parcial.
149. **Novo (48ª rodada):** ligar o FaceTrack de um grafo ao do outro
    pela virtual nº 8, em vez de rastrear duas vezes — o `13f850`
    procura a chave 1 nos dois mapas, acha o nó
    `"NvMaxine_FACE_TRACK"` em cada um (via `13cad0`) e chama a
    virtual nº 8 do segundo passando o primeiro. No nosso: quando
    dois grafos precisam do mesmo rosto, um grafo empresta o
    FaceTrack do outro (ligação direta), em vez de rodar o rastreio
    duas vezes.
150. **Novo (49ª rodada — backfill na 50ª: estava só no resumo da
    §7.50, nunca escrito na lista):** retarget em camadas com
    destroy+recreate só quando a dimensão realmente mudou; o
    caminho só-flag só re-roteia. No nosso: só realocar o que
    mudou de tamanho.
151. **Novo (49ª rodada — backfill):** parar a stream antes de
    realocar qualquer buffer — sync antes de tocar em buffer de
    GPU. No nosso: sincronizar antes de realocar.
152. **Novo (49ª rodada — backfill):** buffers intermediários BGRA
    U8 chunky em GPU, alignment 1 — o formato de trabalho do
    grafo. No nosso: o intermediário é BGRA.
153. **Novo (49ª rodada — backfill):** monitor de performance com
    média acumulada min/max/média/count por métrica, com mutex
    próprio. No nosso: as métricas usam a mesma média acumulada.
154. **Novo (49ª rodada — backfill):** log com linha do fonte
    embutida — o formato `"[ERR] [<nome>] <msg>"` e `"[OFEFCT]
    <msg>"`. No nosso: cada log leva arquivo:linha.
155. **Novo (49ª rodada — backfill):** hash FNV-1a sobre o int da
    chave. No nosso: o mapa de efeitos usa o mesmo hash.
156. **Novo (50ª rodada):** o retângulo de recorte do rosto é
    `{centro_x, centro_y, largura, altura}` em pixels do quadro de
    entrada, suavizado a cada quadro — EMA com alfa = 1/N (N=20 →
    0,05), detecção de salto (distância ≥ 0,2 a cada 25 quadros, ou
    desvio-padrão ≥ 0,08 numa janela de 30 amostras) e ring buffer
    de distâncias. No nosso: o centro do recorte não é o centro cru
    do MediaPipe — é um centro suavizado com EMA + salto; sem isso
    o recorte treme.
157. **Novo (50ª rodada):** zoom vira escala pela fórmula `escala =
    (clamp(zoom, 0, 100) + 100) × 0,01` — zoom 0 → 1,0 (quadro
    inteiro), zoom 100 → 2,0 (metade do quadro); o bucket de
    aspecto vem da escala (1,42 / 1,76 / 2,5 → 4:3 / 3:2 / 2:1 /
    3:1) e as dims de saída são `ceil(in × den/num)` arredondadas
    para par. No nosso: o zoom usa a mesma fórmula e a saída tem
    largura/altura pares.
158. **Novo (50ª rodada):** a fila é um ring buffer que guarda BGR
    — o push converte BGRA→BGR e, cheia + sem espera, descarta o
    quadro mais antigo e loga "Dropping frame"; cheia + com espera,
    espera até 300 ms. No nosso: a fila descarta o mais antigo
    quando cheia, em vez de travar.
159. **Novo (50ª rodada):** monitor de performance com 5 métricas
    nomeadas por start/stop — `"Frame-Ingest"`, `"Frame-Output"`,
    `"Audio-Buffer-Mic-Local"`, `"Audio-Buffer-Speaker-Local"`,
    `"Video-Frame-Local"` — mais o WorkingSetSize do processo em
    bytes; registro `[PRFMON]` com ETW ou em memória. No nosso:
    medir os mesmos 5 tempos + a RAM do processo, com os mesmos
    nomes.
160. **Novo (50ª rodada):** três logadores de erro irmãos, nas
    linhas 103/107/110 — erro direto, erro propagado e erro da
    camada de câmera — sobre o prefixo glog. No nosso: o log de
    erro distingue os três casos, com o mesmo prefixo.
161. **Novo (50ª rodada):** camadas retidas com rebind — o grafo
    guarda a "output-layer" e a "blend-layer" e só re-amarra o
    descritor-alvo quando a camada muda; um comparador decide se o
    grafo pedido já é o atual. No nosso: ao trocar efeitos,
    comparar com o atual e só re-amarrar o que mudou.
162. **Novo (51ª rodada):** o reconciliador converte o mapa de
    efeitos, despacha cada preset por id e decide o modo —
    fresh, incremental ou resolution-retarget — e só cria o grafo
    depois de comparar com o atual; o VSR é pós-processo
    separado, não efeito do grafo. No nosso: converter, comparar
    e aplicar só a diferença, com o upscaler fora do grafo.
163. **Novo (51ª rodada):** o conversor entrada→preset tem uma
    tabela fixa e o bloco de parâmetros tem 704 B com a chave
    dentro; o frame-gen não vira preset — ele arma flags e tem um
    portão que rejeita a combinação antes de mudar o modo de
    saída. No nosso: a tabela de efeitos é fixa e o modo "gerar
    quadros" é um flag com rejeição, não um efeito.
164. **Novo (51ª rodada):** o roteador por nome de efeito decide
    o caminho do modelo pelo nome — o Relighting registra os dois nomes
    (`GreenScreen` e `NvMaxine_EFFECT_STUDIO_RELIGHTING` — **C82, rodada 55**), e os olhos e o VSR compartilham o
    mesmo caminho de config. No nosso: o fundo e a luz
    compartilham o mesmo nó de máscara, e os olhos e o upscaler
    compartilham o caminho de config.
165. **Novo (51ª rodada):** o compositor tem 4 imagens BGRA de
    trabalho e a primeira é preenchida de preto opaco até o
    primeiro quadro real chegar. No nosso: o quadro inicial é
    preto opaco, não lixo de memória.
166. **Novo (51ª rodada):** o FaceTrack é herança múltipla de 3
    bases e as constantes do suavizador do recorte dobram a 60
    fps (alfa 1/40 a 60 fps, mesma constante de tempo em
    segundos). No nosso: as constantes de tempo do suavizador são
    escolhidas pelo fps (30 ou 60), não fixas.
167. **Novo (51ª rodada):** as métricas têm getters de campo
    exatos e dois repórteres PRFMON — um imprime com unidade MB
    e o outro loga "Image is invalid" e retorna -41; o nome de
    cada métrica ainda não foi ligado ao slot que ela escreve.
    No nosso: medir com os mesmos getters e repórteres, e o mapa
    nome→slot fica para a próxima rodada.
168. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    HUD de performance sobre o quadro (`175ed0`, `cv::putText`,
    2 colunas, largura mínima 250 px, 20 px por linha). No nosso:
    desenhar o ms/quadro e o estado (warp/geometric) sobre o
    quadro da câmera virtual, com cor por limiar.
169. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    limiares de cor configuráveis (`perf_monitor_stats_threshold_*`,
    estados 1/5/4/0). No nosso: os limiares (ms/quadro, % de
    detecção) vêm de config, não fixos no código.
170. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    mín/máx/média acumulada/contagem por métrica, com reset por
    snapshot (`1764b0`/`173b10`). No nosso: guardar mín/máx/média
    de ms/quadro por sessão e mostrar no `verificar.py`.
171. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    latência por evento com nome (estilo ETW: `Frame-Ingest`,
    `Frame-Output`, etc., HUD `"Latency-<nome>:"`). No nosso:
    nomear as fases (captura, landmarks, warp, saída) e medir cada
    uma separadamente.
172. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    suavizador com detecção de salto (receita do `161b00`):
    anel, média + desvio, salto se (a cada P quadros E dist ≥ 0.2)
    OU (desvio ≥ 0.08); 30 fps → P=25, D=20, janela=30; 60 fps →
    P=50, D=40, janela=60. No nosso: aplicar a mesma receita ao
    centro do recorte dos olhos.
173. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    escala do recorte com arredondamento para par (`160a30`:
    3/4, 2/3 arredondam para par). No nosso: arredondar
    largura/altura do recorte dos olhos para par.
174. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    imagem temporária realocada só quando o tamanho muda
    (FaceTrack `+0x750`, `Realloc` só na mudança). No nosso: não
    realocar o buffer do warp a cada quadro.
175. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    portão de reuso antes de realocar (receita do `134a90`:
    testa a resolução, depois cada entrada com bitset). No nosso:
    o mesmo portão no redimensionamento da câmera virtual.
176. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    memória fixada (pinned) para a staging CPU↔GPU (3 imagens
    em GPU + 1 em CPU_PINNED). No nosso (DirectML): a staging
    deve ser pinned, não memória comum.
177. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    erro por fase, com verbo distinto (fresh/reconfigure/retarget).
    No nosso: os logs de falha do `verificar.py` dizem a fase.
178. **Novo (53ª rodada):** reconciliar por LCS, não remontar
    (`1484b0`: casa por nome, reusa o máximo, destrói só o que
    saiu, cria só o que falta). No nosso: a troca de efeitos não
    recria o pipeline inteiro — só troca o delta.
179. **Novo (53ª rodada):** o "extra" do snapshot era o 5º grupo
    (grupo E copiado como pares low/high). No nosso: serializar o
    snapshot com os 5 grupos no mesmo formato, documentando
    qualquer diferença no código.
180. **Novo (53ª rodada):** cor do HUD verde puro opaco RGBA
    (0, 255, 0, 255), fonte Hershey Duplex (2), espessura 1. No
    nosso: o HUD de latência usa verde (0,255,0) opaco com a mesma
    fonte — a cor só muda por limiar.
181. **Novo (53ª rodada, corrigido na 54 — C77):** registrar
    medidor é silencioso (`176740` retorna sem log se o tracer
    for nulo — a 53 dizia "remover", errado). No nosso:
    registrar um medidor com o monitor desligado não é erro.
182. **Novo (53ª rodada):** ligar só se ainda não estiver ligado
    (`176f80`: testa com `17a5d0`, inicia o coletor com `17f110`
    se existir). No nosso: o `iniciar.bat` verifica antes de
    ligar de novo (não duplica o worker de 500 ms).
183. **Novo (53ª rodada):** scratch de um quadro 4K pré-alocado
    (33.177.600 bytes, resize OpenCV INTER_LINEAR + memcpy, com
    guarda de corrida no ponteiro). No nosso: o buffer entre a
    captura e o warp é um quadro inteiro pré-alocado, nunca
    alocado por quadro.
184. **Novo (53ª rodada):** formato vem do tipo da camada
    (tipo 0 = A, tipos 1–3 = BGR; U8/chunky/GPU/alinhamento 1).
    No nosso: a camada de máscara (alfa) é separada das camadas
    de cor (BGR).
185. **Novo (53ª rodada):** copiar o estado do suavizador na
    remontagem (slot 8 = thunk → slot 7 = cópia de estado,
    `13f850`). No nosso: ao remontar o pipeline, copiar o estado
    do suavizador do recorte velho para o novo.
186. **Novo (53ª rodada):** igualdade booleana, não strcmp
    (`13cad0`: 1=igual, 0=diferente). No nosso: as comparações de
    nome de efeito usam igualdade booleana, com o sentido
    documentado no código.
187. **Novo (53ª rodada):** flag por nó que sobrevive à
    reconciliação (holder `+0xd8`, 1 byte por nó: copiado no
    reuso, zerado na criação). No nosso: cada nó carrega um flag
    "já inicializado" que sobrevive à reconciliação.
188. **Novo (54ª rodada):** flag "já inicializado" por nó
    (`holder+0xd8`: 1 = roteado pelo `144d80`, 0 = pendente) —
    init e retarget escrevem 1 e pulam o trabalho se já for 1;
    retarget só destrói+recria se for 1. No nosso: a remontagem
    só re-inicializa o que ainda não foi — ou o que mudou.
189. **Novo (54ª rodada):** registrar nome no mapa do tracer é
    insert e silencioso sem tracer (C77 corrige a 53: não é
    remover). No nosso: registrar um medidor com o monitor
    desligado não é erro e não polui o log.
190. **Novo (54ª rodada):** ligar o ETW em duas fases — abrir
    a sessão (`17a5d0`) e depois a thread consumidora (`17a130`).
    No nosso: ligar o monitor é abrir a sessão e depois o
    consumidor, cada fase com o próprio erro.
191. **Novo (54ª rodada):** coletor de stats em duas threads —
    CPU via PDH (500 ms) + bateria, GPU via NVML dinâmico (1–2 s).
    No nosso: amostrador de CPU e de GPU separados, cada um com
    o próprio flag de parada.
192. **Novo (54ª rodada):** publicar quadro é validar-ou-recriar
    + copiar, com double-buffer PIP (índice 0/1) e imagem
    temporária de saída. No nosso: o quadro publicado nunca é
    confiado como está — valida, recria se mudou o tamanho, copia.
193. **Novo (54ª rodada):** struct de quadro de 0x20 B com
    "owns" — adotar com `owns = 0` não libera o buffer. No nosso:
    o struct de quadro carrega quem é dono do buffer.
194. **Novo (54ª rodada):** fábrica cria por nome e destrói no
    erro (`"Failed to create node <nome>"`). No nosso: criar um
    efeito por nome nunca deixa objeto semi-criado.
195. **Novo (54ª rodada):** destruidor loga com verbo
    (`"[OFEFCT] <verbo> post-process node: <nome>"`). No nosso:
    toda destruição de nó passa por um só destruidor que loga o
    verbo.
196. **Novo (54ª rodada):** o mesmo vetor de flags em qualquer
    grupo (`1444e0`). No nosso: o vetor de flags por nó é um
    utilitário só, reusado no pipeline principal e no
    pós-processo.
197. **Novo (54ª rodada):** ler-e-resetar as estatísticas de um
    evento (`173a40`: lê mín/máx/média e reseta; `-3` sem
    estatísticas). No nosso: a leitura de métricas por janela lê
    e reseta — cada janela começa zerada.
198. **Novo (55ª rodada):** reset de PIP com e sem trava (`2a220` com mutex, `2a3c0` sem). No nosso: uma só função de reset, com variante que recebe o mutex já travado.
199. **Novo (55ª rodada):** três toggles com comando numerado (9, 10, 11) e erro -901 ao ligar o que já está ligado. No nosso: cada toggle é um comando numerado com a sua flag.
200. **Novo (55ª rodada):** destruir só o PIP 1 ao trocar o modo de preview. No nosso: trocar o modo destrói só o buffer que o modo usa.
201. **Novo (55ª rodada):** aplicar estado do frame-gen com trava de valores (multiplicador [2,4], `modelType` [0,1]) e log numa linha só. No nosso: parâmetro de fora é travado antes de aplicar.
202. **Novo (55ª rodada):** roteador por nome (8 nomes, cada um com a sua string-fonte; olhos usam `manager+0x949`; `144d80` sempre com 3 args — **C80**). No nosso: o roteador é uma tabela nome→fonte, com o stream sempre passado junto.
203. **Novo (55ª rodada):** reset curto do nó (`13ca00` esvazia o vetor de sub-objetos; faz parte do teardown). No nosso: todo nó tem um "limpar sub-objetos" que o teardown chama.
204. **Novo (55ª rodada):** log de retarget com descritor completo (válido, W×H, formato, tipo, planar, memória GPU) e preset em código de 3 letras (`EC` = olhos). No nosso: o log de retarget é uma linha só, com antes e depois lado a lado.
205. **Novo (55ª rodada):** tabela de preset por código de 3 letras (23 códigos + `UNK`). No nosso: cada preset tem um código curto; o desconhecido é `UNK`.
206. **Novo (55ª rodada):** sincronizar o stream resolvido na hora (25 call sites, não 3 — **C81**). No nosso: a sincronização do acelerador é um só ponto, com código claro quando o acelerador não existe.
207. **Novo (55ª rodada):** liberar imagem via biblioteca carregada na hora (`11d6f0`, 148 call sites, silencioso se a DLL não carregar). No nosso: um só liberador, carregado na hora, que não explode sem a biblioteca.
208. **Novo (55ª rodada):** consumidor de eventos casa start/stop por (nome, quadro). No nosso: o medidor de tempo casa início e fim por (nome, quadro) e descarta o órfão com aviso.
209. **Novo (56ª rodada):** toggle com tipo numerado e porta dupla. No nosso: cada efeito é um comando numerado com a sua flag, e um mesmo efeito pode ter duas portas de entrada.
210. **Novo (56ª rodada):** portão tipo→bit com "Effect not mapped" e -45. No nosso: todo comando de efeito passa por uma tabela tipo→bit, e tipo sem mapeamento é erro claro.
211. **Novo (56ª rodada):** EC é toggle como os outros (tipo 8). No nosso: o contato visual é um efeito numerado comum, com a mesma máquina de estados dos outros.
212. **Novo (56ª rodada):** -901 com dois sentidos. No nosso: o erro de "já ligado" distingue os dois casos no log.
213. **Novo (56ª rodada):** config copiada antes de aplicar. No nosso: nunca aplicar a config direto no buffer do chamador — copiar primeiro, aplicar depois.
214. **Novo (56ª rodada):** checagem de GPU por efeito (`90f60`, ação 3 → -0x1d5a). No nosso: a checagem de capacidade é por efeito, com tabela de requisitos, e o requisito duro é erro.
215. **Novo (56ª rodada):** nomes longos de efeito. No nosso: cada efeito tem um nome longo legível além do código curto, e o nome aparece no log.
216. **Novo (56ª rodada):** log de retarget imprime endereço, não conteúdo. No nosso: no log, ponteiro é endereço — o conteúdo campo a campo vai em campos próprios.
217. **Novo (56ª rodada):** mapa nome→fonte no nó. No nosso: o roteador de efeitos é um mapa nome→fonte dentro do nó, com insert-ou-atualiza silencioso.
218. **Novo (56ª rodada):** carregador de biblioteca com diretório próprio. No nosso: carregar biblioteca auxiliar sempre do diretório do programa, nunca do PATH.
219. **Novo (56ª rodada):** chave `{nome, quadro}` e seed 0 no ring. No nosso: o medidor casa início e fim por (nome, quadro), e o ring de durações começa com um 0 de referência — documentado, não escondido.

220. **Novo (57ª rodada):** a prévia é um objeto de interface com Create/Control/Destroy. No nosso: a prévia é um objeto com os três métodos e um mapa id→prévia.

221. **Novo (57ª rodada):** fábrica de nós por nome. No nosso: cada nó nasce de uma fábrica por nome — o nome é a identidade do nó.

222. **Novo (57ª rodada):** a vtable do nó dos olhos tem 15 slots com papéis fixos (2 configurar/carregar, 3/4 set/get, 5 descarregar, 6 rodar, 9 liberar). No nosso: o nó dos olhos tem a mesma vtable, cada slot com um papel só.

223. **Novo (57ª rodada):** a configuração do GazeWarp tem ordem fixa (ModelDir, CUDAStream, UseCudaGraph = 0, Landmarks = 68, sensibilidade 2–6, LookAway 0, Load, saídas). No nosso: a configuração do nó dos olhos segue essa ordem — e o grafo de CUDA fica desligado.

224. **Novo (57ª rodada):** o run por quadro tem portões antes do Run (handle, imagens, reaplicar params sujos com reload). No nosso: o run verifica tudo e reaplica params sujos antes de rodar o modelo.

225. **Novo (57ª rodada):** o portão tipo→bit tem um gêmeo leitor (`88290` vs `8d060`, divergem em 8 tipos). No nosso: há duas tabelas tipo→bit (pedido e estado atual), e a divergência é documentada.

226. **Novo (57ª rodada):** o aplicador do bit é um contador com monitor de GPU. No nosso: ligar soma no contador e pode avisar de carga alta — desligar o último para o monitor.

227. **Novo (57ª rodada):** a restauração em lote tem o mapa bit→flag completo (e não restaura ASL, 3DVC nem o `+0x2f6b`). No nosso: cada bit tem o seu flag — e os bits sem caso ficam registrados como não-restauráveis.

228. **Novo (57ª rodada):** o grafo nasce com flag de padrões e um blob de 0xf3c bytes que cobre as 5 strings-fonte. No nosso: o grafo carrega os padrões como um blob versionado com um flag.

229. **Novo (57ª rodada):** o objeto CUDA é preguiçoso e verificado em 3 passos (estado `+0x70` 0/1/2, código em `+0x74`). No nosso: o objeto do acelerador é preguiçoso, com estado explícito — nunca um global assumido como pronto.

230. **Novo (57ª rodada):** `NvAR_Load`/`NvAR_Run` são wrappers preguiçosos por nome (`GetProcAddress`, falta → -11). No nosso: a API do modelo é resolvida por nome em tempo de execução.

231. **Novo (57ª rodada):** ASL é `CamAsl` e 3DVC é o nome do bit `0x800`. No nosso: cada efeito tem o seu nome `Cam*` e o seu nome de bit — mesmo sem a expansão da sigla.

232. **Novo (57ª rodada):** os códigos de preset só existem nas 3 tabelas; o `128460` difere do `1475c0` por reutilizar strings dos outros pools. No nosso: os códigos curtos vivem só nas tabelas — e a divergência entre cópias é registrada caso a caso.

233. **Novo (57ª rodada):** o vetor do nó guarda eventos CUDA (o `19cf90` destrói cada um via `"cudaEventDestroy"`). No nosso: cada nó guarda os seus eventos de sincronização num vetor próprio.

234. **Novo (58ª rodada):** o `+0xf2e0` é um descritor de GPU (0x120 B), não um índice de prévia — o primeiro int é o índice da GPU (-1 = nenhuma), com cópia gêmea em `+0xf400`. No nosso: a GPU escolhida vive num descritor próprio (índice, nome, serial) com uma cópia de segurança — nunca um inteiro solto no singleton.

235. **Novo (58ª rodada):** a escolha da GPU é preguiçosa, com fallback — o `2d9a0` ("Finding best GPU device") escreve -1 na falha; o `333f0` preenche os dois descritores quando o índice é < 0; o `36d70` tenta a pré-seleção e cai para "OTA validation fallback across tensor-core GPUs". No nosso: a escolha do acelerador é preguiçosa (tenta, falha com código, tenta o fallback) — e o estado inicial é o device 0, não "nenhum".

236. **Novo (58ª rodada):** o flag `+0x2f6b` só é escrito na construção (zero) — nunca é ligado no Core. No nosso: um flag de trava que só o construtor inicializa tem que ter o seu escritor documentado — ou é um portão morto, e isso fica registrado.

237. **Novo (58ª rodada):** o BatchEffectUpdate tem ordem fixa — validar o array (-41), montar 26 slots de 0x268 B com o estado atual da ponte, switch por efeito (2, 0x200, default → "unsupported-effect" -47), checagem de GPU recomendada (0x14/0x15/7) com callback ou log, mic/speaker no fim e camera-update (`86ea0` + `8f610`). No nosso: a aplicação em lote valida primeiro, copia o estado atual, despacha por efeito, checa a GPU recomendada e só então aplica mic/speaker/câmera.

238. **Novo (58ª rodada):** o aplicador por grupo consome o vetor — o `746b0` testa se algum bit do grupo está presente (5 grupos por faixa), o `747d0` testa um bit exato; os dois destroem a cópia de trabalho e devolvem 1/0; o `74030` recopia a máscara a cada teste. No nosso: cada teste de bit/grupo consome a sua cópia — a máscara original nunca é tocada, e a re-cópia é parte do algoritmo.

239. **Novo (58ª rodada):** a impressão da máquina é uma tabela de exportação CUDA por UUID, não uma função nomeada — o `cuGetExportTable` resolve a tabela pelo UUID de 16 bytes; só o 3º identificador (`0x2f32`) é verificado contra o HMAC; os 2 primeiros só precisam retornar 0. No nosso: a identidade da máquina é verificada por uma consulta de tabela com UUID — e só o identificador que vale é comparado.

240. **Novo (58ª rodada):** o resolvedor CUDA resolve tudo por nome, com versão e stub — `cuGetProcAddress_v2` (com fallback para `GetProcAddress`) resolve cada símbolo com a versão de introdução (3020…12080); quando falta, o slot fica com o stub `19ff30`; a tabela de 358 funções `cuda*` é a lista fechada do que o Core pode chamar. No nosso: a API do acelerador é resolvida por nome com versão, com stub quando falta — nunca linkada direto.

241. **Novo (58ª rodada):** o grafo nasce vazio de padrões — o blob estático é zeros (só um -1 de cabeçalho fora da cópia); as fontes chegam vazias e o `ModelDir` é pulado — padrões são um blob versionado, não nomes fixos. No nosso: os padrões do grafo chegam como um blob versionado com um flag — e fonte vazia significa "usar o diretório padrão", não erro.

242. **Novo (58ª rodada):** o manager é embutido, não alocado à parte — `+0x3b8` na sessão (SetEffectCombinations/retarget) e `+0x618` no objeto de fundo; a sessão é criada acima (thin-client), o grafo é `malloc(0x1068)` + construtor dentro do `126460`. No nosso: o gerenciador do grafo vive embutido no objeto de sessão — nunca alocado sozinho.

243. **Novo (58ª rodada):** os dois impressores de preset recebem o mesmo enum (0..22) — mapa completo: MSK, AF, BLR, RSZ, VSR, AR/ARF, VDN/DNO, EC, FAV, VFX, ARX, EXT, PFG, PBG, RLG, TRN, OVL, VIG, LP, VKL, BP, PVSR, NONE (default UNK); a divergência 5/6 é deriva de cópia-e-cola. No nosso: os códigos curtos vivem numa só tabela de tradução — e duas cópias da tabela com divergência são registradas caso a caso.

244. **Novo (58ª rodada):** o destruidor-base do nó libera dois vetores — o `+0x20` (valores simples, sem destruidor por elemento) e o `+0x38`/`+0x40` (eventos CUDA); o reset (`13c9c0`) esvazia os eventos, zera `+0x60`/`+0x68` e os bytes `+0x12`/`+0x13` do int de estado, e chama o slot 13. No nosso: cada nó tem os seus vetores próprios (eventos e dados), e o reset esvazia os eventos e zera o estado antes de chamar o slot de reset.

245. **Novo (58ª rodada):** eventos CUDA têm dois caminhos de destruição — direto (`cuEventDestroy`) quando o despachante está desligado, ou tarefa `"cudaEventDestroy"` (id `0x88`) via `1b0960` quando está ligado. **(C100, rodada 59 — CORREÇÃO: a criação NÃO passa pela tabela de runtime: a tabela `cuda*` em `0x18025ab60` é dado morto — nenhuma referência a ela no arquivo — e a criação passa pelo símbolo de driver `cuEventCreate` v2000, slot `DAT_1802d9648`, via o wrapper `19e7e0`.)** No nosso: destruir um evento tem dois caminhos (direto ou por tarefa), e a criação passa pelo símbolo de driver resolvido por nome, com versão.

246. **Novo (59ª rodada):** hot-plug por janela oculta do Windows (`DisplayAdaptorNotiWindow`, WndProc `4aad0`, `GUID_DEVINTERFACE_DISPLAY_ADAPTER`): `DBT_DEVICEARRIVAL` → `30e50`, `DBT_DEVICEREMOVECOMPLETE` → `31180` (que escreve -1 em `+0xf2e0` e 0 no serial `+0xf3e8` e pede restart à UI, código `0x10`); suspender/retomar mexe nos handles de áudio. No nosso: a perda de GPU é um evento do SO, não uma sondagem.

247. **Novo (59ª rodada):** a remoção invalida o descritor atual e guarda a cópia — o gêmeo (`+0xf400`, serial em `+0xf508`) mantém a última GPU conhecida para reconhecer a reconexão; o `30e50` só loga, a re-seleção é no próximo `333f0`/`2d9a0`. No nosso: descritor com cópia de segurança.

248. **Novo (59ª rodada):** notificação genérica (`3fc60`, códigos 1–0x12 e 0x16–0x1a; sem callback → -65313; inválido → -65314) com telemetria separada (`408d0` só 0x11/0x12/0x19 — carga alta de GPU). No nosso: notificação e telemetria são camadas separadas.

249. **Novo (59ª rodada):** 1 evento CUDA por stream, garantido pelo `13ce60` (cria com flags=2, empilha inline, cresce via `eeba0`; depois grava o evento na stream e faz a stream do nó esperar); o `+0x20` é o vetor de `CUstream`. No nosso: sincronização por par (evento, stream).

250. **Novo (59ª rodada):** cada operação CUDA tem dois caminhos (direto ou tarefa `0x86`/`0x87`/`0x88`/`0x93`), com flag do despachante por operação; a chamada direta ao driver acontece nos dois caminhos. No nosso: o despachante é anúncio/rastreio, nunca substituto.

251. **Novo (59ª rodada):** o resolvedor de CUDA resolve tudo por nome, com versão e fallback — 444 por `cuGetProcAddress_v2` (361 nomes, stub na falha) + 445 por `GetProcAddress` puro; atualiza o próprio ponteiro (v12000); `cuGetExportTable` é v3000 (C99). No nosso: resolução em duas fases com stub.

252. **Novo (59ª rodada):** o HMAC tem layout fixo — mensagem 0x30 (versão do driver, `0x2f32`, PID, TID, ponteiro de função, ponteiro da tabela, função de consulta, tempo) + 28 B por dispositivo (16 B em `+0x150`, depois `+0x2a0`, `+0x298`, `+0x29c`); update é o `19ffe0` (`1a0130` é thunk). No nosso: impressão da máquina com campos nesta ordem.

253. **Novo (59ª rodada):** um efeito pode existir só como flag + predicado — o ASL aplica o tipo 10 (config `{enable, 10, 3}`) e só liga o flag se o apply retornar 0, mas não tem nó nem entra na lista de ativos; só o predicado "algum vídeo ligado" (`52430`) o lê, alimentando os contadores de performance e o cache `+0x308a`. No nosso: flag e pipeline são coisas separadas.

254. **Novo (59ª rodada):** o processador de vídeo vive embutido no singleton (`+0x2668`), a sessão é `*(+0x26a8)`; o setup `33830` lê o índice da GPU para o config e chama o retarget `7d800`; `115310`/`115590`/`1154a0` são só encaminhadores. No nosso: processador embutido, sessão plugada por ponteiro.

255. **Novo (59ª rodada):** predicados por grupo alimentam os contadores de performance — `52380`/`523d0`/`52410`/`52430` decidem quais contadores existem (`Frame-Ingest`, `Frame-Output`, `Video-Frame-Local`, `Audio-Buffer-Mic-Local`, `Audio-Buffer-Speaker-Local`), recriados pelo `470c0`. No nosso: contadores criados conforme os grupos ligados.

256. **Novo (59ª rodada):** o CUuuid é dado do runtime, não do programa — os mesmos 16 bytes no `NvBroadcastInstallerOTAUtility.exe`, sem nome em nenhum binário; os códigos de consulta são 12080/12081/12082. No nosso: registrar a origem e o limite do que se sabe.

257. **Novo (60ª rodada):** o flag `nó+0x10` é "inicializado" — lido pelos runs do BGBlur, FaceTrack e AutoFrame; o BGBlur faz a init de uma vez e só então põe 1; GazeWarp e GreenScreen não leem. No nosso: cada nó tem um flag de init de uma vez, lido no run.

258. **Novo (60ª rodada):** o ligador do grafo monta a cadeia e empilha as streams — tabela de ordem de 7 entradas (Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur), hash FNV-1a, src = dst do anterior, stream do anterior empilhada no `+0x20` do atual, `+0x13 = 1`. No nosso: a ordem do pipeline vive numa tabela; ligar é encadear buffers e herdar a stream do nó anterior.

259. **Novo (60ª rodada):** o crescimento de vetor é 1,5× (`eeba0`, insert genérico de 8 bytes). No nosso: crescimento de vetor é 1,5× com realocação e cópia.

260. **Novo (60ª rodada):** o run do GazeWarp trava um mutex global com timeout de 5 s e só recarrega quando a sensibilidade muda. No nosso: o run do efeito trava um mutex global com timeout de 5 s e só recarrega o modelo quando o parâmetro mudou.

261. **Novo (60ª rodada):** o kernel do blur é ímpar por fórmula — `(ceilf(força) + 0.5f) * 2 + 1`; sem máscara → blur direto; com máscara → máscara + blur + compósito. No nosso: o raio do blur vira kernel ímpar por fórmula.

262. **Novo (60ª rodada):** a sessão nasce junto com o processador, com tamanho fixo — `1150f0`: `malloc(0x928)` + `114da0`, no holder em `processador+0x40`, chamado pelo construtor do processador. No nosso: a sessão nasce junto com o processador, com tamanho fixo conhecido (0x928 B).

263. **Novo (60ª rodada):** o processador é um objeto grande com mutexes próprios e dumps de áudio — construtor `76840`: 4 mutexes, `20f90` duas vezes, dois `shared_ptr` de pedido de dump de áudio, `*(+0x7f8) = -1`. No nosso: o processador é um objeto grande (~0x890 B) com mutexes próprios e dois slots de dump de áudio.

264. **Novo (60ª rodada):** o push de quadro tem duas camadas e falha cedo sem fila — `115300`: camada 0 = vídeo, camada 1 = BG em cache; sem fila → "Queue is not created." No nosso: empurrar quadro tem duas camadas e falha cedo se a fila não existe.

265. **Novo (60ª rodada):** três callbacks com seleção por dois testes — `33830` escolhe `31770` (stub, devolve 1), `32a20`, `3d0d0`, `3ce40` por `90dd0` (há efeitos?) e `90f10` (há estado?). No nosso: três callbacks com seleção por dois testes.

266. **Novo (60ª rodada):** formatar byte em hex não é um predicado — o `52310` monta string de 2 chars com `"0123456789ABCDEF"`. No nosso: formatar byte em hex é um helper de string, não um teste de estado.

267. **Novo (60ª rodada):** o probe do resolvedor distingue driver real de stub — `cuGetProcAddress_v2("", ...)`; retorno `0x22` (34) → fallback; o guarda `1a1c50` é init-once + teste de estado. No nosso: sondar com nome vazio distingue driver real de stub.

268. **Novo (60ª rodada):** latência de vídeo vs áudio se decide pelo nome exato do gatilho — código `0x19`, string "video-effects-quality-drop-lowend-GPU" → vídeo, senão áudio. No nosso: um só código de latência, dois eventos.

269. **Novo (60ª rodada):** códigos de notificação sem chamador são buracos no enum — `0x13`–`0x15` sem chamador de constante; `0x11`/`0x12`/`0x19` só via `3fdf0`. No nosso: registra-se o buraco, não se inventa uso.

270. **Novo (60ª rodada):** o rastreador devolve a posição do rosto com um flag "tem rosto" — `15f230`: `+0x1d8` = tem rosto, `+0x1d0` = posição em cache; o run do FaceTrack suaviza os offsets. No nosso: o rastreador devolve a posição com um flag "tem rosto".

271. **Novo (60ª rodada):** o autoframe é um deslocamento guiado pelo rosto — run `16a1f0` (por comportamento): offsets `+0x320`/`+0x324`, desloca via `1725a0`. No nosso: o autoframe é um deslocamento do quadro guiado pela posição suavizada do rosto.
272. **Novo (61ª rodada):** o primeiro nó inicializa o próprio buffer temporário — `14cad0` (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo): libera o anterior (`11d6f0` = `NvCVImage_Dealloc`), aloca (`11d440`), aponta o dst (`+0x58`) para o buffer em `+0x60`; erro → "Error initializing node graph temporary destination buffer". No nosso: o primeiro nó aloca o próprio buffer temporário antes de rodar.
273. **Novo (61ª rodada):** o insert de vetor tem um gêmeo com outro alocador — `146f0` é o mesmo `std::vector::insert` de 8 bytes do `eeba0` (cresce 1,5×), mas com `operator new`/`delete`; é o insert da lista ordenada de nós. No nosso: o crescimento de vetor é 1,5× em todo lugar.
274. **Novo (61ª rodada):** o resize lê os offsets do FaceTrack por ponteiro — `160d20` devolve `nó+0x838`; o ligador guarda em `resize+0x60` com `resize+0x12 = 1` quando anterior == Relighting e atual == GreenScreen (C108). No nosso: o resize guarda um ponteiro para os offsets suavizados do rastreador.
275. **Novo (61ª rodada):** só Relighting e FaceTrack consomem a saída do Gaze — depois do Gaze, qualquer outro nó vira nova cabeça de cadeia. O FaceTrack rastreia o rosto no quadro JÁ corrigido. No nosso: a saída dos olhos só alimenta o rastreador e o relighting.
276. **Novo (61ª rodada):** sem Relighting, o GreenScreen fica fora da cadeia — resize presente + GreenScreen + FaceTrack presente + sem Relighting → o ligador não faz nada; o Blur encadeia depois do FaceTrack. No nosso: um efeito que depende da máscara de outro só entra quando o produtor da máscara está presente.
277. **Novo (61ª rodada):** os slots 11/12 ligam a máscara do AIGS — slot 11 = máscara, slot 12 = flag 1 (rodada 31); no ligador, 3 call sites (GreenScreen após Relighting, Blur após GreenScreen, Blur após Relighting); máscara nula → "AIGS mask is invalid" e só o flag vai a 1. No nosso: máscara e flag são dois setters separados; máscara nula só loga.
278. **Novo (61ª rodada):** a sessão nasce zerada, com 4 mutexes e 3 configs idênticas — construtor `114da0` (0x928 B): 4 mutexes, 2 filas (`+0x3b8`/`+0x618`), 3 trios `{0, 0x15, 0.5f, lista, -1}`, flags zerados, `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`. No nosso: a sessão é um objeto de tamanho fixo com tudo zerado na construção.
279. **Novo (61ª rodada):** empurrar o quadro de vídeo é buffer de CPU + pacote tipo 3 + fila — `12caa0`: buffer em `+0x878` (cria/realoca se as dims mudarem; erro → -7511), pacote `{tipo 3, w, h, buffer, callback, seq++, timestamp ns}`, `122370(sessão+0x3b8, ...)`. No nosso: o push aloca o buffer de CPU uma vez e empurra um pacote numerado com timestamp.
280. **Novo (61ª rodada):** trocar a combinação de efeitos é swap sob mutex + liberar a antiga — `12f220`: trava `+0x8a8`, troca o vetor, chama `12f330`, libera o vetor antigo. No nosso: a troca de combinação é atômica sob mutex.
281. **Novo (61ª rodada):** o rastreador suaviza com média móvel, salto e interpolação — `161b00`: deque de deltas (média + desvio-padrão); salto com `alfa = 1/N` quando o rosto se move muito; senão interpola em N quadros; saída centrada. No nosso: o rastreador usa média móvel com detecção de salto e interpolação progressiva, não um lerp fixo.
282. **Novo (61ª rodada):** o autoframe desloca com um kernel elíptico — `1725a0`: grade 16×16, raios elípticos, kernel `172810` (centro + raios²); erro -1/-1209. No nosso: o autoframe é um kernel com centro e raios elípticos.
283. **Novo (61ª rodada):** o blur é separável com transposição no meio — `171f60`: validação (dims transpostas, senão -9), `172370` + kernel por formato (`171cd0` 3 canais, `171dd0` 4 canais), dois passos. No nosso: blur horizontal + transposição + vertical, kernel por nº de canais.
284. **Novo (61ª rodada):** máscara e compósito são validação de formato + 1 kernel — `156660` (kernel `1580c0`, pares 4→6 ou 5→7) e `156540` (kernel `157d60`, pares 6→4 ou 7→5). No nosso: cada passo valida o par de formatos antes de lançar o kernel.
285. **Novo (61ª rodada):** sincronizar a stream tem um caminho com profiling — `19e4f0`: o comum chama o `19f290` (ponteiro resolvido `DAT_1802d9b58`); com o flag de profiling, envolve num range id `0x83` ("cudaStreamSynchronize"). `19f460` é o prólogo de contexto de todo kernel; `11d6f0` é o `NvCVImage_Dealloc`. No nosso: o synchronize é um wrapper fino — e o profiling envolve a chamada num range nomeado.
286. **Novo (61ª rodada):** os códigos de notificação variáveis são todos fechados, e o buraco continua buraco — os 5 códigos do `3fc60` resolvidos (1/2, 7/8, 6, 6, encaminhado); nenhum é `0x13`–`0x15`. `2fd10` é o `AudioIOEventCallback` (eventos 0/3/5/8/9; `+0xf850` = cliente do mic virtual conectado). `1a0230` é a maquinaria onexit do objeto CUDA. `1a1c90` continua sem descompilar (3ª confirmação). No nosso: códigos sem produtor são buracos no enum — registra-se o buraco.

287. **Novo (62ª rodada):** os kernels são stubs de lançamento host, não o SASS — `172810`/`172370`/`1580c0`/`157d60` montam args e lançam via `19da70` → `19ecd0` → `19ed30` → `cuLaunchKernel` (range de profiling id `0xd3`). No nosso: separar o lançador (host) do kernel (device).

288. **Novo (62ª rodada):** o blur é separável com transposição NPP no meio — `171f60`: blur (`172370`) → transpose NPP (`171dd0` C4 / `171cd0` C3) → blur → transpose NPP (C109 — a 61 inverteu). No nosso: blur separável com transposta entre os passos.

289. **Novo (62ª rodada):** a NPP chega por DLL lazy (`nppidei64_12.dll`, fallback `11.dll`) do caminho do SDK; CUDA major 12 implícito. No nosso: carregar a lib de imagem por caminho resolvido, com fallback de versão.

290. **Novo (62ª rodada):** o push/pop da config de lançamento é uma pilha por contexto (`19f390`/`19f460`, entradas de 7 qwords, lista + array inline). No nosso: a config de lançamento é uma pilha, não um global.

291. **Novo (62ª rodada):** o hash do mapa de efeitos é FNV-1a 64-bit sobre o int do kind (4 bytes LE), não sobre o nome — kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42` (verificado em Python). No nosso: a chave do mapa de efeitos é o int do kind, com hash FNV-1a.

292. **Novo (62ª rodada):** o `14cad0` roda sempre após a busca no mapa — o `dc74` não pula (C111); na prática a busca sempre acha. No nosso: a init do buffer temporário do primeiro nó é incondicional quando o kind casa.

293. **Novo (62ª rodada):** o rebind do buffer temporário compara a config nova com a guardada e só realoca se mudou (função `147f70`, "Rebound"; C112 — o `0x18014800` não é um insert, é meio dessa função). No nosso: rebind compara antes de realocar.

294. **Novo (62ª rodada):** o FGX (kind 20) é sondado uma vez, com flag lazy + mutex (`14dd90`); falha → o `12f330` rejeita o `setEffectCombinations` (-7518). No nosso: sondar a capacidade uma vez e guardar o resultado.

295. **Novo (62ª rodada):** o portão de GPU vive dentro da init básica da fila (`125f20`: device id em `q+0x1bc` < 0 → "No Nvidia RTX GPU found in active mode" + 46). No nosso: o portão de hardware é um teste de id de dispositivo na init.

296. **Novo (62ª rodada):** o HPCtx é setado antes de cada operação de fila/stream (`215ae0`); falha → -7600, mas os chamadores continuam (não-fatal). No nosso: o contexto de alta prioridade é um "set active" por operação, com falha tolerada.

297. **Novo (62ª rodada):** o `EffectCombinationUpdate` reconstrói tudo (`128fb0`: limpa o config, destrói o estado anterior, re-insere cada entrada no mapa via `76000`, re-inicializa o grafo). No nosso: trocar efeitos é reconstruir, não remendar.

298. **Novo (62ª rodada):** o Process Next Frame mede a latência média numa janela e notifica (`1286a0`: média no ring buffer, limiar = orçamento / fps × 1.1, cooldown de 60 s, evento `0x19` = 25 com o gatilho `"video-effects-quality-drop-lowend-GPU"`). No nosso: latência média em janela deslizante com notificação por limiar e cooldown.

299. **Novo (62ª rodada):** o retarget de resolução decide entre rebind total e só metadados (`122460`: cheque VSR kind 5 + match do pós-processo). No nosso: mudar a resolução só re-liga o grafo quando a saída muda ou o pós-processo não casa.

300. **Novo (62ª rodada):** a thread de vídeo (FG) mantém o vídeo de fundo sincronizado por índice (`12d360`: alvo pela razão de framerates, >99 falhas → "BG pull stalled"). No nosso: o fundo em vídeo é puxado por índice alvo, com abandono após N falhas.

301. **Novo (62ª rodada):** o push de quadro é um thunk de checagem de nulo (`115300`, 14 bytes) + corpo (`12b070`) — e o watchdog (0xd0 em sessão+0x8a0, 30 s, callback `12e570`) desliga os efeitos quando ocioso. No nosso: o push valida a sessão antes de tudo, e um watchdog desliga os efeitos após o tempo ocioso.

302. **Novo (63ª rodada):** o watchdog é um timer one-shot com callback em thread nova — o `558f0`: espera na condvar até o deadline (agora + timeout), re-checa a última atividade ao acordar, e dispara o callback numa thread nova via `_beginthreadex` e sai. No nosso: o timer de ociosidade dispara uma vez numa thread separada e morre.

303. **Novo (63ª rodada):** o idle-down desliga os efeitos via reconcile com o combo vazio (`12f220(sessão, &vetorVazio, 1, 1)`) **sem destruir o watchdog** (flagB = 1 — C117). No nosso: desligar os efeitos por ociosidade nunca destrói o próprio watchdog.

304. **Novo (63ª rodada):** o timer genérico tem mutex + condvar + flag de parada — o destrutor `29050`: trava o mutex, seta a flag, sinaliza a condvar, dá join na thread (abortando se for a thread atual), destrói mutex/condvar e libera o objeto. No nosso: parar um timer é setar a flag, acordar a espera e dar join antes de liberar.

305. **Novo (63ª rodada):** a troca de fundo tem prepare e commit separados — o prepare `12e750` registra o pedido (geração++, snapshot, combo copiado para sessão+0x290, broadcast na condvar) e o commit `12b5b0` aplica. No nosso: trocar o fundo é registrar o pedido com geração e aplicar depois, nunca direto no prepare.

306. **Novo (63ª rodada):** a entrada de fundo carrega o quarteto (largura, altura, fps_num, fps_den) e o fps do BG é uma fração (numerador +0x908, denominador +0x910). No nosso: o fps do vídeo de fundo é numerador/denominador, não um float.

307. **Novo (63ª rodada):** o catch-up do BG é por razão de framerates — alvo = (fgFrames × bgNum × fgDenom) / (bgDen × fgNum). No nosso: o fundo em vídeo é puxado por índice alvo calculado pela razão de framerates.

308. **Novo (63ª rodada):** o retarget do pós-processo compara a spec de saída nova com a salva, loga `"Retargeted"`, copia a lista de nós e checa bindings×nós (desigual → erro -1). No nosso: mudar a resolução do pós-processo compara a spec, re-roteia os nós e valida que o nº de bindings bate com o nº de nós.

309. **Novo (63ª rodada):** o fallback VSR entrega o compósito nativo com log e contadores 1..300 (`12ae30`/`134940`: loga `"VSR post-process fallback: delivering native composite frame | reason=…"` só no 1º de cada 300). No nosso: se o pós-processo falhar, entregar o quadro composto sem efeitos, com log limitado (1 a cada N).

310. **Novo (63ª rodada):** o resolvedor de funções por versão tem sonda de stub-library e stub de fallback — o `1a1c90`: sonda com nome vazio (retorno 34 = `CUDA_ERROR_STUB_LIBRARY` → fallback `GetProcAddress`); cada símbolo é resolvido por versão (`cuGetProcAddress_v2`); falha ou ponteiro nulo → slot = stub `19ff30`. No nosso: resolver funções por versão, com sonda de biblioteca falsa e stub de fallback.

311. **Novo (63ª rodada):** o mesmo símbolo é resolvido em 2+ versões (75 símbolos; ex.: `cuGetProcAddress` em 11030 e 12000) — e o resolvedor ativo muda no meio: o `cuGetProcAddress` 12000 sobrescreve o ponteiro do v2, e o 4º bloco já chama via o ponteiro resolvido. No nosso: a versão mais nova disponível vence, e o resolvedor passa a usar o próprio ponteiro resolvido.

312. **Novo (63ª rodada):** o vetor de efeitos tem copy-assign (`77b30`), move-assign (`12ade0`) e insert com realocação (o insert copia os elementos antes e depois do ponto, deixando o buraco para o novo; helper de cópia `17090`, padrão 5×0x80 + cauda de 0x40 por entrada de 0x2c0). No nosso: o vetor de efeitos é copiado/movido/inserido com esses três padrões, nunca com realocação escondida.

313. **Novo (63ª rodada):** a cópia de imagem do pipeline é o wrapper lazy do `NvCVImage_Transfer` (`11d9d0`: dst, src, escala, stream, tmp; NULL → -11). No nosso: copiar quadros entre descritores passa por uma função de transferência com destino e fonte explícitos.

314. **Novo (63ª rodada):** o seletor de descritor do frame-gen (`125b10`: +0xb8 quando o pós-processo tem nós, +0x38 sem nós) e os dois caminhos do frame-gen (`125690`: `153020` legado quando `+0x175` == 0, `151410` com o objeto `NvMaxineFrameGeneration` de 0x2d8 B quando != 0). No nosso: o quadro que alimenta o gerador de quadros depende de haver nós de pós-processo, e o gerador tem caminho legado e caminho novo.

315. **Novo (63ª rodada):** o executor do pós-processo (`144a90`): sem holder, sem nós ou sem arg → -2; senão `1478c0`; modo 1 → commit `134830`. No nosso: executar o pós-processo é validar holder/nós/arg, processar e, no modo 1, commitar.

316. **Novo (63ª rodada):** a sincronização da stream do pós-processo é `129cf0(fila)` → `14cf40` → `cuStreamSynchronize(*holder)`, e a stream do pós-processo é `*holder` (`125bf0`). No nosso: sincronizar o pós-processo é sincronizar a stream guardada no 1º qword do holder.

317. **Novo (64ª rodada):** o processador de nó (`1478c0`: manager, nó, quadro) copia o vetor de sub-nós para a pilha, valida bindings == sub-nós no pós-processo, liga cada sub-nó via `147700` (com a encadeada do anterior), pula o inativo (`+0x11` == 0) e roda o efeito na virtual do slot 6, com log de falha com o selector. No nosso: processar um nó é copiar a lista, validar, ligar, pular inativo e chamar o efeito por slot virtual.

318. **Novo (64ª rodada):** o commit do pós-processo (`134830`: timer, stream, 3 superfícies, vetor de bindings) tem portões (timer+0x1d0, superfícies com pixels, bindings ≤ 255) e dois destinos: bindings vazio → `1562f0`, não-vazio → `155db0`. No nosso: commitar o pós-processo é validar tudo e despachar por ter ou não ter bindings.

319. **Novo (64ª rodada):** o descritor do quadro (+0x38) nasce vazio no construtor do timer (`133b20`, `NvCVImage_Alloc` com zeros) e é preenchido a cada quadro pelo `134470` (compositores ou cópia direta). No nosso: o descritor do quadro nasce vazio e é preenchido por quadro por uma função de commit, nunca no construtor.

320. **Novo (64ª rodada):** o commit por quadro (`134470`) trava o mutex +0x230, lê a lista de compositores, despacha por kind 2/7 (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) e, na fila vazia, copia o quadro para o slot de entrega. No nosso: a cada quadro, uma função trava, escolhe o compositor pelo kind e, sem quadro novo, re-entrega o último.

321. **Novo (64ª rodada):** sincronizar o timer é `1389b0`: trava +0x230 e sincroniza a stream em +0x1c8. No nosso: o sync do timer é travar e sincronizar a stream guardada nele.

322. **Novo (64ª rodada):** o despachante do frame-gen tem exatamente 6 args (fila, descritor, timestamp, fpsNum, fpsDen, callback) e o memSpace dos descritores criados é a constante 0 (CPU). No nosso: o despachante recebe poucos args explícitos e os descritores nascem em CPU salvo indicação contrária — e desconfiar de "arg de pilha" que só o descompilador vê.

323. **Novo (64ª rodada):** o objeto de frame-gen de 0x2d8 B tem mapa de campos cravado: mutex +0x130, flag +0x180, multiplier +0x1a8 = 2, modelType +0x1ac = 1, índice corrente +0x1b0 = 1, byte interpola +0x1b4, timestamp-base +0x1b8, byte pronto +0x1c0, cópia salva do descritor +0x1c4..+0x1d4, 4 descritores +0x1d8/+0x218/+0x258/+0x298. No nosso: o objeto do gerador de quadros guarda fator, tipo, índice, timestamp-base e a cópia do descritor para detectar mudança.

324. **Novo (64ª rodada):** o interpolador (`151410`) limita o fator a [2,4], detecta mudança de descritor por 5 campos (w, h, [3], [4], byte+0x17), recarrega o modelo com log 1 a cada 300 e interpola com timestamps espaçados de `nsPorQuadro/fator`. No nosso: interpolar é detectar mudança de descritor, recarregar o modelo e espaçar os timestamps.

325. **Novo (64ª rodada):** o passthrough (`150740`) copia o quadro real de entrada para o 4º descritor e entrega o buffer dele via callback. No nosso: o passthrough do gerador de quadros é copiar o quadro real para um descritor de staging e entregar esse buffer.

326. **Novo (64ª rodada):** o insert do vetor de efeitos é uma função própria (`147f0`: valor por ponteiro, crescimento 1,5×, cópia exata de um elemento de 0x2c0, `17090` ×2 para antes/depois) — com um único call site, no `39f20`. No nosso: o insert do vetor é uma função separada com crescimento explícito, não código inlined.

327. **Novo (64ª rodada):** a cópia de imagem é **(src, dst, escala, stream, tmp)** — corrige o item 313, que registrava (dst, src) a partir da C120 refutada. No nosso: copiar quadros é sempre origem → destino, com a origem no 1º arg.

328. **Novo (64ª rodada):** o transfer do pós-processo (`134a10`) copia +0xb8 → +0xf8 (o quadro pós-processado para o slot de entrega) e o fallback (`134940`) copia +0x38 → +0x78 (o quadro para a entrega). No nosso: o pós-processado vai para o slot de entrega, e o fallback entrega o quadro corrente, nunca um slot velho.

329. **Novo (64ª rodada):** o binding com flag copia a saída encadeada para a fonte do binding (`147700`: encadeada → fonte), que vira a entrada do sub-nó atual. No nosso: na cadeia de efeitos, a saída do anterior é copiada para a entrada do próximo quando o binding tem flag.

330. **Novo (64ª rodada):** o dequeue rotula a cópia no log (`" srcImage="`/`" dstImage="`, linha 382, 1 a cada 300) e, no sucesso, o pacote de saída aponta para a imagem-destino. No nosso: o log de falha de cópia registra origem e destino com rótulos, e o pacote entregue aponta para o destino.

331. **Novo (64ª rodada):** o timer global tem 4 descritores (+0x38/+0x78/+0xb8/+0xf8), um tmp (+0x168), lista de compositores (+0x00 e +0x1b0..0x1b8), flags (+0x18), stream (+0x1c8), bytes de estado (+0x1d0/+0x1d8), contador (+0x1d4) e 3 mutexes (+0x1e0/+0x230/+0x280). No nosso: o objeto global do pipeline junta descritores, lista de compositores, stream e mutexes por operação.

332. **Novo (65ª rodada):** o par upload/advance do frame-gen (`152800`/`14df70`): copia a entrada para "current" (+0x218), avança "current"→"history" (+0x1d8) e liga o flag de interpolação (+0x1b4) — e é o avanço bem-sucedido que autoriza interpolar. No nosso: o gerador de quadros guarda "anterior" e "corrente" e só interpola depois de avançar o histórico.

333. **Novo (65ª rodada):** o carregador do modelo (`14e590`) aloca 4 descritores (formato 6; trabalho em GPU, staging em CPU_PINNED), verifica o pitch do staging ("tightly packed": pitch == pixelBytes × w) e carrega o modelo com `InputWidth`/`InputHeight`/`Mode`/`FrameMultiplier`/`DstImage0`. No nosso: carregar o modelo é alocar trabalho + staging, checar o pitch e setar largura/altura/modo/fator/saída.

334. **Novo (65ª rodada):** as virtuais do objeto de frame-gen estão mapeadas por slot (1=create, 2=stream+path, 3/4=multiplier set/get, 5=cleanup, 6=processNode), com o handle em +0x180 (C125) e a stream em +0x18. No nosso: o objeto do gerador expõe criar, ligar stream+caminho, get/set do fator, limpar e processar por quadro — e guarda o handle, não um flag.

335. **Novo (65ª rodada):** o eager load no enable do efeito (`1517c0`) limita o fator a [2,4], o tipo a ≤ 2, adia se as dims são desconhecidas e loga com o tempo decorrido; só existe um call site, na trabalhadora legada. No nosso: carregar o modelo no enable é validar dims, limitar fator/tipo e adiar se não há dims.

336. **Novo (65ª rodada):** os wrappers NvVFX são lazy via `GetProcAddress` (CreateEffect, DestroyEffect, Load, Run, SetImage, SetU32, SetCudaStream, CudaStreamCreate, CudaStreamDestroy), com NULL → -11; a stream é criada pelo próprio NvVFX, não pelo driver. No nosso: as funções do SDK são resolvidas sob demanda e a stream pertence ao efeito.

337. **Novo (65ª rodada):** a tupla de 8 args do alocador de imagem (C127) é (desc, w, h, format, compType, byte+0x17, memSpace, X8), com memSpace 0=CPU, 1=GPU, 2=CPU_PINNED; a (re)alocação compara 5 campos e nunca o pixelBytes. No nosso: alocar imagem leva formato, tipo de componente, espaço de memória e um 8º arg; reutilizar só se os 5 campos casarem.

338. **Novo (65ª rodada):** os compositores têm variantes de 2/3/4 superfícies, com e sem bindings; o kind 2/7 do cabeçalho escolhe entre dois kernels com a mesma grade de tiles ((w+15)>>4, (h+15)>>4) e bloco 16×16; o commit aceita exatamente um binding. No nosso: compor é despachar por nº de superfícies e por kind, com um único binding por commit.

339. **Novo (65ª rodada):** os alocadores do timer (`136910` primeira vez, `137c10` retarget, `134a90` pós-processo) escrevem w/h pelo `NvCVImage_Alloc` — nunca por write direto — com as dims vindas do struct de formato de vídeo da sessão; o +0x38 nasce com fill preto opaco. No nosso: as dims do quadro vêm do formato de vídeo e a (re)alocação é quem as escreve.

340. **Novo (65ª rodada):** o reconcile (`126460`) aloca primeiro, converte os parâmetros de efeito (`123c50`), retargeta (`122460` → `137c10`) e aloca as superfícies do pós-processo (`134a90`); o modo é fresh/incremental/resolution-retarget. No nosso: reconciliar é alocar, converter parâmetros, retargetar e alocar o pós-processo, nessa ordem.

341. **Novo (65ª rodada):** o enfileirador legado (`153020`) tem capacidade 2, descarta o mais antigo com log ("queue full (worker behind)") e clona o descritor antes de enfileirar. No nosso: a fila do gerador segura 2 quadros e descarta o mais antigo avisando no log.

342. **Novo (65ª rodada):** os descritores de quadro são reciclados num pool de 2 (2 por nó de 0x10); o clone (`153ca0`) reaproveita o último do pool e só realoca se os 5 campos mudarem; liberar é `NvCVImage_Free` (só os pixels) + free do struct (C126). No nosso: reciclar descritores num pool pequeno e liberar pixels e struct separadamente.

343. **Novo (65ª rodada):** a trabalhadora (`153760`/`1537f0`/`153310`) nasce via `_beginthreadex`, espera na condvar, processa via `151410`, recicla o descritor e, ao parar, dá broadcast, join (mesma thread → terminate(5)) e drena o ring. No nosso: a thread do gerador espera por quadro, processa, recicla e drena tudo ao parar.

344. **Novo (65ª rodada):** o objeto da fila legada (0x170 B) tem ring + pool, defaults (formato 7, mult 2, modelType 1, eager desligado) e um destrutor que para a thread, drena ring e pool e destrói o objeto FG. No nosso: o objeto da fila junta ring, pool, defaults e destrutor completo.

345. **Novo (65ª rodada):** o processador de arquivo de mídia (`39f20`) tem portão de voo único, switch de efeitos offline (BG, zoom, VSR, relight, 0xf, frame-gen — **sem o id 8 dos olhos**), portões de GPU via `90f60` e o insert `147f0` com único call site em `0x18003b951`, com o trabalho pesado numa thread de fundo (`33a40`). No nosso: processar arquivo é um voo por vez, com switch de efeitos e thread de fundo — e o contato visual não é oferecido offline.

346. **Novo (65ª rodada):** o cheque de restrição de GPU (`90f60`) compara arch (+0xbdb8) e tensorCores (+0xbddc) contra uma tabela (global em heap + mapa local com chaves 7/13/14) e loga `"GPU constraint check | effect=... arch=... tensorCores=... recommended=..."`. No nosso: checar a GPU é comparar arquitetura e núcleos tensoriais contra uma tabela e registrar o resultado.

347. **Novo (66ª rodada):** os kernels do compositor são stubs de lançamento CUDA (`__cudaPushCallConfiguration` → stub → `__cudaPopCallConfiguration` → `cudaLaunchKernel` → `cudaPeekAtLastError`); o erro de lançamento vira a sentinela própria -1209 (`0xfffffb47`). No nosso: lançar um kernel é empilhar a config, lançar e checar o erro — e o erro tem um código próprio.

348. **Novo (66ª rodada):** o kind do commit escolhe o modo de mistura — kind 2 = Multiply, kind 7 = DarkenAlpha. No nosso: o cabeçalho do commit carrega o modo de mistura, e o dispatcher escolhe o kernel por ele.

349. **Novo (66ª rodada):** o mapeamento stub→kernel é exato por aridade + tipos: 2 superfícies → `blendSingleLayerGPU_*` (Multiply 10 params / DarkenAlpha 9), 3 superfícies → `compositeBlendSingleLayerOverZeroGPU_*` (12/11), 4 superfícies → `compositeBlendSingleLayerGPU_*` (14/13), 4 superfícies sem binding → `compositeGPU_kernel` (11). No nosso: cada combinação de nº de superfícies e modo tem o seu kernel.

350. **Novo (66ª rodada):** o DLL embute 5 fatbins CUDA (PTX 8.7, sm_52): rotação de quadro, conversão YUV→RGB, compositor (15 kernels), blur rápido e vinheta. No nosso: os kernels de GPU vivem num pacote separado do código host — o PTX é legível, o SASS só com desmontador próprio.

351. **Novo (66ª rodada):** a mistura é `fma` em float com clamp a 255; a vinheta é um parabolóide elíptico segmentado (`DarkenAlpha` + divisão); o blur é média ponderada de vizinhos em laço desenrolado. No nosso: compor é `dst = src·a + dst·(1−a)` com clamp; a vinheta escurece por uma elipse com queda parabólica.

352. **Novo (66ª rodada):** o tradutor `123c50` foi confirmado por inteiro (tabela entrada→interno, caso 5 vazio, 0xf→17, frame-gen só flags, `bVar6`/`bVar9` por FNV-1a das chaves 5/3/15). No nosso: converter efeitos é traduzir id por id com portões de combinação — e o VSR não vira preset, vai para o pós-processo.

353. **Novo (66ª rodada):** o cheque de GPU (`90f60`) usa triplas (out, minTensorCores, arch) para as chaves 7/13/14 — (0, 184, Ada)/(0, 272, Ampere)/(0, 0, Blackwell) — e só nega quando a arch casa e os tensor cores ficam abaixo do mínimo. No nosso: checar a GPU é casar a arquitetura e comparar os núcleos tensoriais com o mínimo daquela arquitetura.

354. **Novo (66ª rodada):** a arch é o id NvAPI << 4 (Turing 0x160, Ampere 0x170, Ada 0x190, Blackwell 0x1B0); a info da GPU é lida via NvAPI casando PCI bus ID + device ID, com structs versionadas (0x20010 arquitetura, 0x20050 info). No nosso: identificar a GPU é casar o PCI e ler arquitetura + núcleos tensoriais do driver.

355. **Novo (66ª rodada):** a tabela global de restrições tem só 2 entradas (VSR: Ampere+, frame-gen: Ada+, out 3, minTC 0), construída de literais no inicializador estático — e o portão de tensor cores está desligado para os dois (só a arch barra). No nosso: a tabela de restrições pode ser pequena e estática — e um portão desligado (mínimo 0) é um portão que só existe no papel.

356. **Novo (66ª rodada):** o `90f60` tem um helper de notificação (`87b20`: out[1] = 1 VSR / 2 frame-gen, callback em +0x7d50, out == 3 → -7902) e um bulk check de inicialização (`92bc0`: "Initial GPU support check", lista de não-suportados em +0x7d20). No nosso: checar a GPU no início é varrer a tabela e guardar a lista de efeitos não-suportados com a ação recomendada.

357. **Novo (66ª rodada):** a vinheta (caso 0xf) tem strength em [0,1] quantizado em 3 casas decimais (`round(x·1000)/1000`) + `faceTracking`, e vira o nó interno 17. No nosso: a força da vinheta é quantizada em 3 casas e a vinheta pode seguir o rosto.

358. **Novo (66ª rodada):** a thread de fundo do arquivo de mídia (`33a40` = `InitLocalProcessorOffline`) faz vídeo, depois áudio, depois `StartPipeline`, com rollback no cancelamento e os tempos de cada fase no log. No nosso: processar arquivo é inicializar vídeo e áudio em ordem, ligar o pipeline e medir cada fase.

359. **Novo (66ª rodada):** o fill é `cuMemsetD32Async` lazy (NULL → 500) com count (pitch × h) >> 2 de `0xff000000` — a superfície inteira de preto opaco (C128). No nosso: limpar uma superfície é preencher (pitch × altura)/4 dwords com o valor do pixel.

360. **Novo (66ª rodada):** a limpeza do compositor é em camadas — `134220` limpa o vetor de imagens (timer+0x138) via `NvCVImage_Destroy` (`11d780`); `137880` limpa tudo (vetor timer+0x00, byte +0x1d8, bitset, `1376b0` no vetor +0x1b0); `1377c0` só zera o byte + o bitset; o `134290` amarra (stream, 4 descritores, os dois vetores). No nosso: limpar o compositor é destruir stream, liberar descritores, limpar vetores e zerar o bitset — nessa ordem.

361. **Novo (66ª rodada):** o mapa de efeitos é `unordered_map` com find-or-insert (`1209d0`, nó de 0x2d0 B, struct de 704 B) e find por valor (`128380`); o clear é o `7d0c0`. No nosso: o mapa de efeitos é um hash por id com inserção sob demanda.
362. **Novo (67ª rodada):** a matemática por pixel é FMA em float com a constante K = 1/255 menos 1 ULP (`0x3B808080`); a divisão por 255 é uma multiplicação, exata exceto nos múltiplos não-nulos de 255 (1 a menos). No nosso: dividir por 255 em float é multiplicar por K — e o caso-limite (múltiplos de 255) tem que ser testado explicitamente.
363. **Novo (67ª rodada):** as máscaras de mistura são 1 byte/px; Multiply lê a máscara por canal, DarkenAlpha lê um só byte para os 3 canais. No nosso: o layout da máscara (por canal vs único) é uma decisão por modo, não global.
364. **Novo (67ª rodada):** os kernels `composite*` arredondam (+0,5 antes do trunc) e os `blendSingleLayer*` truncam; as variantes plain escrevem alfa 0xFF e as setAlphaMask escrevem alfa = o byte multiplicador. No nosso: arredondar vs truncar é por kernel, e a regra do alfa depende da variante.
365. **Novo (67ª rodada):** a máscara do `straightToPremultiplied` é uma transparência (0 = opaco): `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)` — provado pelo −K no banco de constantes. No nosso: uma máscara que significa transparência tem que ser invertida antes de premultiplicar; o sinal da constante é a prova.
366. **Novo (67ª rodada):** a vinheta é duas elipses (interna A/B, externa C/D) com limiar E e força S: 255 dentro, (1−S)·255 fora, linear em t=(u−E)/(1−E) no meio. No nosso: a vinheta é uma imagem de máscara (1 byte/px) calculada de duas elipses, não um escurecimento do pixel de cor.
367. **Novo (67ª rodada):** o fastBlur é uma soma ponderada 1-D separável com pesos float (`out = trunc(Σ w[i]·in[i])`), desenrolada por 4, com clamp nas bordas. No nosso: o blur são dois passes 1-D com uma tabela de pesos float, não um kernel 3×3 fixo.
368. **Novo (67ª rodada):** os slots 7/8 da vtable do FG retornam 0 (`xor eax,eax; ret`) e o slot 9 libera a imagem em nó+0x70 (`NvCVImage_Free`) e retorna 0. No nosso: os slots no-op da vtable retornam 0, e o slot de limpeza libera exatamente uma imagem.
369. **Novo (67ª rodada):** o setter de bitset (`137990`) é estilo `std::vector<bool>` — faixa por máscaras de dword, cresce via `4d2f0`, encolhe via `135c40`. No nosso: um bitset de N flags é setado por faixa com máscaras de dword.
370. **Novo (67ª rodada):** as entradas de binding (+0x1b0) são {kind int, descritor, flag byte, extra int}; só os kinds 2 e 7 com flag != 0 são processados por quadro (`134470`). No nosso: um binding é kind + descritor + flag + extra, e o laço do quadro filtra por kind e flag.
371. **Novo (67ª rodada):** o vetor timer+0x00 tem exatamente 4 entradas de {qword, descritor}; o construtor preenche com {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas. No nosso: um vetor de superfícies pode carregar um campo reservado que fica em zero — e o leitor tem que tolerar descritores nulos (fallback para timer+0x1a8).
372. **Novo (67ª rodada):** o `88c80` aplica efeitos em dois estágios: uma busca por tipo numa árvore (`88370`, find-or-insert) escolhe o caminho — 0 = aplica agora (primeiro switch), 1 = consolida (in-flight + `87ec0` + segundo switch), outro = −1. No nosso: o aplicador de efeitos é um despachante em dois estágios com uma tabela por tipo, não um switch só.
373. **Novo (67ª rodada):** a trava "already in flight" é um byte por tipo em `sessão+tipo*0x268`; uma segunda mudança com uma em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591). No nosso: uma segunda mudança no mesmo efeito com uma em voo é logada com a requisição anterior, não descartada em silêncio.
374. **Novo (67ª rodada):** o portão de GPU do `88c80` (`90f60`) é chamado com o próprio código do efeito, restrito a {13,14,20,21} quando habilitando; a falha loga `"Action required: "`, roda o callback, e out==3 retorna −7514 (`0xffffe2a6`). No nosso: o cheque de GPU é por tipo de efeito, e o código de "ação requerida" viaja com o callback.
375. **Novo (67ª rodada):** o probe de frame-gen (`14dd90`) é double-checked locking (flag + mutex) com relógio QPC; o sucesso é cacheado para sempre, a falha NÃO é cacheada (tenta de novo na próxima chamada); ele cria e destrói imediatamente o handle do VideoFrameGeneration. No nosso: um probe de disponibilidade é criar + destruir, cacheado só no sucesso.
376. **Novo (67ª rodada):** o Create/Destroy do NvVFX são wrappers lazy (`11dce0`/`11df80`): resolvidos uma vez via init-once (`1b39a4`/`1b3944`), ponteiros cacheados (`DAT_1802c4508`/`518`), nulo → −11 (create) / retorno silencioso (destroy); usados com `"VideoFrameGeneration"` e `"GreenScreen"`. No nosso: a fábrica de efeitos é resolvida lazy uma vez, e uma fábrica ausente falha com −11 em vez de quebrar.
377. **Novo (68ª rodada):** o `global_config.json` é lido na construção da sessão (`91840`, chamado pelo construtor `7fce0`): caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json`, chave `"effect_processor_type"`, 3 árvores em `DAT_1802c2ce0`. No nosso: a config de tipos de processador é lida uma vez na criação da sessão, de um JSON em ProgramData.
378. **Novo (68ª rodada):** ninguém escreve valor não-nulo nos nós da árvore de tipos: todos os inserts escrevem 0; o único valor não-zero possível é lixo de heap não-inicializado. No nosso: um mapa tipo→int populado só com zeros é um mapa morto — não copiar esse padrão; se um lookup precisa distinguir "ausente" de "zero", usar outro mecanismo.
379. **Novo (68ª rodada):** o mapa stub→kernel é provado pelo nome passado ao `__cudaRegisterFunction` (não por aridade). No nosso: registrar kernels pelo nome, não pela assinatura.
380. **Novo (68ª rodada):** o stub da vinheta passa o pitch como slot de 4 bytes mesmo com o mangling dizendo `uchar` — o ABI manda, não o tipo do fonte. No nosso: o stride viaja como dword no slot do kernel, independente do tipo declarado.
381. **Novo (68ª rodada):** a vinheta é centrada na face: os offsets vêm da posição do FaceTrack (`15f230`), com f7/f8 derivados do strength (`1.0 − (s/10)·4.5`, `((1.0 − s)/5 + 0.2)·3.0`). No nosso: o centro da vinheta segue a face, e o strength vira dois parâmetros de elipse.
382. **Novo (68ª rodada):** o fastBlur recebe (0, 0, canais) como 3 últimos uints e os pesos do nó (`+0x138`), com kernelSize `2·round(|sigma|)+1`. No nosso: o blur separável recebe os pesos prontos do nó e o tamanho do kernel derivado do sigma.
383. **Novo (68ª rodada):** o erro de transposição do blur é −1999 (`0xfffff831`). No nosso: códigos de erro negativos distintos por estágio (lançamento −1209, transposição −1999, guarda −9).
384. **Novo (68ª rodada):** o timer é um singleton global (`DAT_1802c4620`, static com init thread-safe + `atexit`), com getter `125b70()`. No nosso: um único timer global por processo, construído sob demanda e destruído na saída.
385. **Novo (68ª rodada):** o `134470` retorna 0 em sucesso e 0x22 (34) em erro; o `134830` despacha para composite conforme os bindings (vazio → `1562f0`, não-vazio → `155db0`). No nosso: o preenchimento do quadro retorna 34 em erro, e o dispatch do compositor depende dos bindings.
386. **Novo (68ª rodada):** o `12d360` é o laço de quadro do FG: catch-up do BG com cap de 100 iterações e log de stall com os 3 contadores. No nosso: o catch-up de fundo tem teto e desiste com log, nunca trava o quadro.
387. **Novo (68ª rodada):** os 4 helpers do segundo switch são só inc/dec thread-safe de 2 contadores de grupo. No nosso: contadores de grupo com mutex próprio, sem lógica escondida.
388. **Novo (68ª rodada):** o mapa tipo→bit do `88290` (jump-table `0x180088308`) concorda com o `8d060` em EC/BGBlur/ASL e zera os tipos 2, 5, 11, 17–21. No nosso: um tipo sem bit na máscara de canais simplesmente não participa da reconciliação.
389. **Novo (68ª rodada):** o `74030` é um resolvedor de ordem de dependência por faixas de bits, com portões `747d0` por bit e retorno 3 = passo completo. No nosso: a ordem de aplicação dos efeitos é resolvida por faixas de bits, não por ordem de chegada.
390. **Novo (68ª rodada):** há dois mecanismos lazy no Core: CS+geração+TLS (NvVFX) e `_Init_thread_header` (NvCVImage); a falha de carga do DLL é cacheada e os wrappers retornam −11 para sempre. No nosso: resolver a fábrica uma vez; se a DLL falta, falhar com −11 e não tentar de novo.
391. **Novo (68ª rodada):** o carregador do NvVFX lê `NV_VIDEO_EFFECTS_PATH` (`"USE_APP_PATH"` = diretório do app) ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`, chama `SetDllDirectoryW` e carrega `NvVideoEffects.dll` (e `NVCVImage.dll` pelo mesmo mecanismo). No nosso: o diretório do SDK vem de env var com fallback para ProgramFiles, e o carregamento usa SetDllDirectoryW.
392. **Novo (69ª rodada):** o escritor do vetor de camadas de saída é uma função própria (`135e30`), chamada pelo reconciliador (`126460`): por camada (kind 0–3) aloca o desc se vazio/sem pixels, escreve o kind e o desc na entrada, seta o bit no bitset e devolve o desc ao nó da lista. No nosso: o preenchimento das camadas é uma função separada, chamada pelo reconcile, com a lista de camadas como entrada.
393. **Novo (69ª rodada):** retornos do preenchimento das camadas: 0 ok; 1 se kind > 3 (tipo inválido); 2 se não pronto ou se o Alloc falhar. No nosso: códigos distintos por falha (tipo inválido vs não-pronto vs alloc).
394. **Novo (69ª rodada):** formatos das camadas de saída: kind 0 → só-alfa (NVCV_A); kinds 1–3 → BGR; todas U8, chunky, GPU, alinhamento 1; dims herdadas do primeiro desc próprio. No nosso: a camada 0 é só-alfa, as demais BGR.
395. **Novo (69ª rodada):** o ciclo de vida das camadas: o retarget libera o vetor e o próximo reconcile o recria. No nosso: resize libera as camadas e o reconcile seguinte as recria.
396. **Novo (69ª rodada):** os 4 buffers próprios do compositor são BGRA, com fill preto no primeiro, e a stream é criada junto. No nosso: os buffers próprios do compositor são BGRA com fill preto no primeiro.
397. **Novo (69ª rodada):** o retarget do compositor rejeita dims inválidas com log e retorno 20; se não pronto/sem stream, delega ao init; senão realoca os descs próprios e libera os vetores. No nosso: mudança de resolução tem portão de dims válidas e caminho de init separado do de rebuild.
398. **Novo (69ª rodada):** o reconcile tem ordem fixa: timer, init dos descs próprios + reset leve, conversão dos params, monta a lista de camadas, preenche as camadas, preenche/limpa o vetor de composição, rebuild do pós-processo. No nosso: o reconcile segue essa ordem fixa.
399. **Novo (69ª rodada):** os testes de faixa/bit do resolvedor de ordem consomem a lista de trabalho (liberam sempre) e o contexto é um singleton global. No nosso: os testes de faixa/bit consomem a lista; o contexto de ordem é um singleton.
400. **Novo (69ª rodada):** o nó de blur nasce com sigma 10, força 0.5, pesos nulos e 6 descs zerados + um resize embutido. No nosso: o nó de blur nasce com sigma 10, pesos nulos e 6 descs zerados + um resize embutido.
401. **Novo (69ª rodada):** a força do blur vira sigma por clamp×14+1, com sentinela −1 que mantém o default 10.0; o set-params invalida o nó para rebuild dos pesos. No nosso: a força vira sigma por *14+1, com sentinela −1 que mantém o default, e o set-params invalida.
402. **Novo (69ª rodada):** os pesos gaussianos são calculados uma vez no primeiro quadro, normalizados para soma 1 e copiados para a GPU (o array de host é liberado). No nosso: os pesos gaussianos são calculados uma vez, normalizados e copiados para a GPU.
403. **Novo (69ª rodada):** o blur roda numa cópia downscaled (altura 180, largura preserva aspecto) com buffers transpostos para o segundo passe, e tem dois caminhos conforme o resize embutido. No nosso: o blur roda numa cópia downscaled (altura 180) com dois caminhos conforme o resize.
404. **Novo (69ª rodada):** os 3 floats da vinheta têm defaults fixos (0.6625, 1.0, 0.75) e sentinela −1; o faceTracking é um byte; o set-params invalida. No nosso: os 3 floats da vinheta têm defaults fixos e sentinela −1.
405. **Novo (69ª rodada):** a vtable dos nós tem ordem fixa de slots (0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = limpeza, 6 = execute, 9 = reset, 10 = retorno 0) e o init com stream copia o struct de 48 B e mapeia erro CUDA 2→−1002, 0x65→−1003, resto→−1999. No nosso: a vtable tem essa ordem de slots e o init com stream copia o struct de 48 B.
406. **Novo (69ª rodada):** o Relighting guarda seu desc sob mutex (slot 11) e structs de trabalho são zeradas com descs vazios e um int final. No nosso: o nó de relight guarda seu desc sob mutex; structs de trabalho nascem zeradas.

407. **Novo (70ª rodada):** o +0x314 da vinheta é um parâmetro morto no caminho de renderização: é armazenado pelo set-params e devolvido pelo get-params, mas o execute nunca o lê — só o +0x318 (strength) alimenta o kernel. No nosso: campos de params que nenhum kernel lê são legados; só a strength alimenta o kernel.
408. **Novo (70ª rodada):** a vinheta tem dois getters de params (o slot 4 copia os 3 floats + faceTracking; os vizinhos copiam outros campos) e o JSON de config só carrega strength + faceTracking — os outros dois floats vivem sempre nos defaults. No nosso: o JSON só carrega strength + faceTracking; os outros campos ficam nos defaults.
409. **Novo (70ª rodada):** o update-params ao vivo copia a entrada inteira para um mapa retido, converte os params com um tradutor, e só depois aplica nos nós — com checagem de presets e guarda de "not initialized". No nosso: o update de params ao vivo copia a entrada, converte e aplica, com checagem de presets.
410. **Novo (70ª rodada):** o conversor RGB→RGBA com máscara valida os 3 descs (formato, canais, pixelBytes, gpuMem, planar) e retorna −9 em falha; o conversor inverso valida do mesmo jeito. No nosso: os conversores de formato validam os descs e retornam −9 em falha.
411. **Novo (70ª rodada):** o up-converter ignora a stream que recebe e lança no stream default — o 4º arg é morto; o down-converter passa a stream de verdade. No nosso: o up-converter usa o stream default; o down-converter usa a stream do nó.
412. **Novo (70ª rodada):** o lançamento de kernel CUDA é `cudaConfigureCall` (empilha grid/block/stream) + stub de args + `cudaLaunchKernel`, e o erro é lido por `cudaPeekAtLastError`. No nosso: o lançamento segue o padrão nvcc `<<<>>>` e o erro é lido por `cudaPeekAtLastError`.
413. **Novo (70ª rodada):** o desc da máscara do blur é escrito por um setter polimórfico (slot 11 da vtable) com um clear no slot 13; o construtor só zera. No nosso: o desc da máscara é escrito por um setter polimórfico (slot 11) e limpo pelo slot 13.
414. **Novo (70ª rodada):** os wrappers NvVFX são init-once com ponteiro cacheado e retornam −11 se o DLL não carregou; o wrapper de Load chama `SetDllDirectoryW` com o diretório salvo pelo loader. No nosso: os wrappers de efeito são init-once com retorno −11 se o DLL não carregou.
415. **Novo (70ª rodada):** o loader da NVCVImage.dll usa `NV_VIDEO_EFFECTS_PATH` ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`, e `"USE_APP_PATH"` pula o `SetDllDirectoryW` e deixa o diretório vazio. No nosso: o loader de DLL usa `NV_VIDEO_EFFECTS_PATH` ou a pasta do Program Files, e `USE_APP_PATH` pula o `SetDllDirectoryW`.
416. **Novo (70ª rodada):** o `+0x38` do descritor é `bufferBytes` (o máximo de memória disponível através de pixels) e o mapa de campos +0x14..+0x18 é pixelBytes / componentBytes / numComponents / planar / gpuMem. No nosso: o descritor tem `bufferBytes` em +0x38 e os campos +0x14..+0x18 são pixelBytes / componentBytes / numComponents / planar / gpuMem.
417. **Novo (70ª rodada):** o grafo de pós-processo é um struct de 0x148 B com vetor de nós, desc temp, desc de saída em +0xa0, spec copiada em +0x128..+0x140, byte dirty em +0x140 e código de id em +0x144 (22 = NONE). No nosso: o grafo de pós-processo é um struct de 0x148 B com vetor de nós, desc temp, desc de saída, spec, dirty e id.
418. **Novo (70ª rodada):** o rebind compara a spec salva com o desc de saída, realoca o desc temp se mudou e encadeia os nós (src = dst do anterior; o último escreve no desc de saída). No nosso: o rebind compara a spec, realoca o desc temp e encadeia os nós.
419. **Novo (70ª rodada):** o executor do grafo copia o vetor de nós, checa o count de bindings quando é o grafo de pós-processo e alimenta o quadro ao primeiro nó quando o src está vazio. No nosso: o executor copia o vetor de nós, checa o count de bindings e alimenta o quadro ao primeiro nó.
420. **Novo (70ª rodada):** o binding por nó é um struct de 0x18 B {descA, descB, flag} e decide o src do nó: descB, o quadro (índice 0), o param_4, ou uma cópia com escala 1.0. No nosso: o binding por nó é {descA, descB, flag} e decide o src do nó.
421. **Novo (70ª rodada):** a inicialização lazy do CRT usa condition variable com fallback a evento (SleepConditionVariableCS / WakeAllConditionVariable, senão CreateEventW). No nosso: a inicialização lazy usa condition variable com fallback a evento.
422. **Novo (71ª rodada):** a máscara alfa (AIGS) é roteada pelo rewire do grafo (14d110), não pelo execute: Relighting → GreenScreen → Blur, via slot 11 + slot 12 = 1. No nosso: o roteamento da máscara vive no rewire do grafo, não no execute dos nós.
423. **Novo (71ª rodada):** a ordem canônica dos nós é fixa: Denoising, Transfer, GazeRedirection, FaceTrack, Relighting, GreenScreen, Blur. No nosso: a ordem dos nós no grafo é fixa nessa sequência.
424. **Novo (71ª rodada):** o blur tem dois modos: direto (sem máscara) e mask-aware (+0x440 = 1, com a máscara via 156660). No nosso: o blur tem os dois modos, e o flag liga o caminho com máscara.
425. **Novo (71ª rodada):** o GreenScreen, quando vem depois do Relighting, vira passthrough: copia a máscara para o dst (11d9d0) em vez de rodar o modelo. No nosso: o nó de fundo vira passthrough quando recebe a máscara pronta.
426. **Novo (71ª rodada):** o conversor JSON→kind é uma tabela fixa (id 8 dos olhos → kind 7; id 15 da vinheta → kind 17), com dedup da vinheta. No nosso: a conversão JSON→kind usa tabela fixa, com dedup.
427. **Novo (71ª rodada):** o set de params é slot 3 seguido de slot 4 (get) com o mesmo blob; o FaceTrack recebe o aspect ratio via slot 14 antes. No nosso: o set-params é seguido de get-params, e o FaceTrack recebe o aspect antes.
428. **Novo (71ª rodada):** o init do efeito GreenScreen põe Mode, CudaGraph = 0, CudaStream e ModelDir, e aloca o estado (AllocateState). No nosso: o init do efeito segue essa ordem (modo, grafo desligado, stream, modelo, estado).
429. **Novo (71ª rodada):** o execute do GreenScreen sincroniza as streams auxiliares com a principal via eventos CUDA antes do Run. No nosso: o execute sincroniza as streams via eventos antes de rodar.
430. **Novo (71ª rodada):** o grafo tem um nó de Resize que é ligado/desligado pela presença do FaceTrack, com a ROI vindo do FaceTrack. No nosso: o resize da máscara é ligado pela presença do FaceTrack.
431. **Novo (71ª rodada):** o probe de disponibilidade do frame-gen cria e destrói o efeito "VideoFrameGeneration" e cacheia o resultado. No nosso: a disponibilidade de um efeito é probada criando e destruindo o efeito, com cache.
432. **Novo (71ª rodada):** o rewire reseta todos os nós antes de religar (13c9c0: limpa streams, zera flags, chama o slot 13). No nosso: o rewire reseta os nós antes de religar.
433. **Novo (71ª rodada):** o reconcile termina em 3 vias (retarget / com-extra / simples), cada uma: set params → init/retarget → rewire. No nosso: o reconcile tem as 3 vias com a mesma sequência.
434. **Novo (71ª rodada):** o callback de plugin-event tem dois sinks (enfileirado e direto) e nunca é registrado pelo Core — os eventos de áudio são pushes com códigos. No nosso: os eventos de plugin têm dois sinks.
435. **Novo (71ª rodada):** o loader usa um acessor de 3 bytes para o path do app e um formatador swprintf para montar o caminho do DLL. No nosso: o loader usa acessor + formatador para o caminho.
436. **Novo (71ª rodada):** o mapa de efeitos convertidos usa nós de 0x2d0 B com a entrada de 0x2c0 B embutida e rehash por load factor. No nosso: o mapa de efeitos usa nós com a entrada embutida.
437. **Novo (72ª rodada):** o Transfer é um nó de cópia-ou-resize: dims iguais → cópia direta; dims diferentes → delega ao Resize embutido. No nosso: o nó de transferência copia ou redimensiona conforme as dims.
438. **Novo (72ª rodada):** o grafo de pós-processo tem dois Transfers (kinds 12 e 13) entre o GreenScreen e o Blur, criados pelo construtor do grafo — não pelo JSON. No nosso: os nós de transferência são criados pelo construtor do grafo, não pela config.
439. **Novo (72ª rodada):** o nó Transfer não tem slot 11/12 (não recebe máscara) nem mutex em +0x130; o init dele só inicializa o Resize embutido. No nosso: o nó de transferência não tem máscara nem mutex próprio.
440. **Novo (72ª rodada):** o slot 14 genérico só guarda o float em +0x14; o FaceTrack sobrescreve com o set de frame rate + a re-sintonia do suavizador por fps. No nosso: o slot 14 genérico guarda o fps; o FaceTrack re-sintoniza o suavizador pelo fps.
441. **Novo (72ª rodada):** o manager guarda em +0x108 o nº de grafos criados + 1 (contador que começa em 0). No nosso: o manager guarda o nº de grafos criados + 1.
442. **Novo (72ª rodada):** o init GPU das output layers do timer só roda quando o retention ainda não foi construído (+0x108 == 0). No nosso: o init pesado só roda no primeiro build.
443. **Novo (72ª rodada):** o construtor base do nó zera os vetores de streams (+0x20) e eventos (+0x38); o rewire preenche o de streams e o sync cresce o de eventos lazy. No nosso: os vetores nascem zerados e são preenchidos pelo rewire e pelo sync.
444. **Novo (72ª rodada):** o timer tem 4 slots de output layer, com init GPU separado do fill por quadro. No nosso: o timer separa o init GPU do fill por quadro.
445. **Novo (72ª rodada):** o suavizador do FaceTrack tem dois presets (30 e 60 fps) e escolhe o mais próximo do fps atual. No nosso: o suavizador tem presets por fps e escolhe o mais próximo.
446. **Novo (72ª rodada):** o ARF preenche as dims (largura/altura) do fallback quando zeradas, com default 3840×2160. No nosso: o ARF preenche as dims de fallback com default 4K.
447. **Novo (72ª rodada):** o mapa de efeitos do retention usa insert-or-find FNV-1a com nós de 0x2d0 B. No nosso: o mapa de efeitos usa insert-or-find com nós de 0x2d0 B.
448. **Novo (72ª rodada):** o update-params ao vivo tem a cadeia: entrada 0x2c0 → mapa retido → conversor → set node parameters. No nosso: o update ao vivo segue essa cadeia.
449. **Novo (72ª rodada):** o rewire alimenta o temp desc dos olhos (kind 7) pelo mesmo mecanismo do denoise (kind 6), só quando há FaceTrack. No nosso: o rewire alimenta o temp dos olhos quando há FaceTrack.
450. **Novo (72ª rodada):** a fábrica de nós cria por nome (strcmp) com o tamanho certo por classe, e o criador por nome faz o slot 1 em seguida. No nosso: a fábrica cria por nome e inicializa em seguida.
451. **Novo (72ª rodada):** as vtables do Transfer, do Resize e do AIGS compartilham os slots 9, 10 e 14 (o 14 genérico é um só store). No nosso: os slots comuns são compartilhados entre as classes de nó.
452. **Novo (73ª rodada):** a sessão tem 0x928 B e contém dois LocalProcessors de 0x260 B: o #1 é a retenção, o #2 é o do BG. No nosso: a sessão tem dois processadores locais, um de retenção e um de fundo.
453. **Novo (73ª rodada):** o request struct de 0x80 B tem +0x00 = 0 sempre (first-build) e +0x1c = 21, +0x20 = 0.5f; as dims de saída ficam em +0x14/+0x18. No nosso: o request nasce zerado com 21 e 0.5f fixos e dims de saída separadas.
454. **Novo (73ª rodada):** o ResolutionRetarget valida as dims, copia o request, monta o formato #2 e, se +0x108 == 0, chama o compositor retarget antes do rebind. No nosso: o retarget de resolução segue essa ordem.
455. **Novo (73ª rodada):** o retarget da sessão trava o mutex +0x8a8 e passa pelo LocalProcessor #1; o do BG replacement passa pelo #2 e replaya a still image em cache. No nosso: o retarget tem duas entradas, uma geral e uma de fundo com replay.
456. **Novo (73ª rodada):** o formato #2 tem {0, 3, w, h, fpsNum, fpsDen, u64, u64} e os campos +0x18/+0x20 são u64 com extensão zero dos ints. No nosso: o formato de retarget guarda fps como u64 com extensão zero.
457. **Novo (73ª rodada):** o TransferRect é um wrapper lazy de NvCVImage.dll (-11 se o DLL não carregou) e o copyFrom é o único caminho que o usa. No nosso: as transferências de retângulo passam por um wrapper lazy com erro -11.
458. **Novo (73ª rodada):** o resize do Transfer é letterbox (preserva aspecto), não estica; ROIs customizadas são rejeitadas com -2. No nosso: o resize de transferência preserva o aspecto e rejeita ROIs customizadas.
459. **Novo (73ª rodada):** o execute que usa o copyFrom é o do FaceTrack (recorte por aspect ratio 4/3, 3/2, 2/1, 3/1, 1/1). No nosso: o recorte do FaceTrack usa os modos de aspecto.
460. **Novo (73ª rodada):** o mapa A é ID → kind e o mapa B é kind → efeito (0x2c0); o nó da lista guarda ID em +0x10 e kind em +0x14. No nosso: os mapas são ID→kind e kind→efeito, com os dois ints no nó.
461. **Novo (73ª rodada):** o timer tem 4 slots de output layer, mas o reconcile pede só os tipos 0, 1 e 2; o tipo 3 fica reservado. No nosso: o timer tem 4 slots, 3 usados e 1 reservado.
462. **Novo (73ª rodada):** o tipo 0 é a camada alfa (formato A) e é pedido pelo GreenScreen; os tipos 1 e 2 são BGR. No nosso: a camada 0 é alfa (do fundo verde) e as outras são BGR.
463. **Novo (73ª rodada):** os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6); os kinds {1,4,6,7,12,19} pedem tipo 1 e {2,13} pedem tipo 2. No nosso: os olhos pedem a camada BGR tipo 1, como o denoise.
464. **Novo (73ª rodada):** a vinheta (kind 17) não pede layer — só um preset {7,1,2,1,17}; o kind 22 é no-effect e desliga o fill do timer. No nosso: a vinheta só põe preset e o sem-efeito desliga o fill.
465. **Novo (73ª rodada):** o init GPU das layers usa U8/interleaved/GPU/align 1, devolve o desc* no nó +0x20 e marca o bit 1<<tipo; erros 1 (tipo>3) e 2 (falha de alloc). No nosso: o init das layers usa esses parâmetros e marca o bit do tipo.
466. **Novo (73ª rodada):** o fill por quadro escolhe a aridade pelo bitset (1/2/3 camadas), compõe só a primeira layer kind 2/7 ativa e conta o quadro em +0x1d4. No nosso: o fill escolhe a aridade pelo bitset e conta os quadros.
467. **Novo (74ª rodada):** o mutex do LocalProcessor é recursivo de 0x50 B (tipo 2): a faixa +0x28..+0x4f é a segunda metade dele (owner −1 em +0x48, count 0 em +0x4c). No nosso: um mutex recursivo por processador, com owner/count explícitos para debug.
468. **Novo (74ª rodada):** o mapa kind → grafo tem header de 0x40 B (float load, sentinela, size, buckets, begin, end, máscara, bucket count) e nós de 0x20 B {next, prev, key int, value ptr}; o insert-or-find usa FNV-1a sobre os 4 bytes da chave e rehash quando load > 1.0. No nosso: o mesmo mapa para kind → grafo, com a mesma semântica de insert-or-find.
469. **Novo (74ª rodada):** o grafo FaceTrack é inserido no mapa sob a chave 1 (kind 1) pelo builder offline, com o grafo de 0x148 B e o nó FaceTrack no vetor de nós. No nosso: o builder do grafo FaceTrack registra o grafo sob a chave do kind.
470. **Novo (74ª rodada):** o linker do FaceTrack procura o kind 1 nos dois mapas (o do manager e o do LP) e, achando nos dois, chama o slot 8 (cópia de estado) do nó do manager com o nó do grafo novo. No nosso: o carry-over de estado do FaceTrack entre builds usa a mesma busca dupla + cópia de estado.
471. **Novo (74ª rodada):** o destrutor do LocalProcessor tem ordem fixa (thread → vetor → mapa #4 → mapa retido → objeto +0xf8 → objeto +0xf0 → mapa A → mapa B → manager → fila → mutex) e revela dois objetos novos (+0xf0 polimórfico, +0xf8 de 0x170 B). No nosso: a ordem de teardown do processador segue a mesma sequência, e os dois objetos ganham identidade na v0.4.
472. **Novo (74ª rodada):** o "Queue retarget" opera sobre a FILA (0x1e0 B: mutex, 2 condvars, vetor de elementos 0x50 B), rejeita dims inválidas com erro 20 e faz broadcast nas duas condvars. No nosso: o retarget da fila é uma operação sobre a fila, não sobre o processador.
473. **Novo (74ª rodada):** o tradutor de efeitos pula o id 5 (VSR) com `break` vazio: o VSR nunca passa pelo tradutor — entra no grafo pelo registro direto, com o kind fixo 21. No nosso: efeitos que não vêm do JSON entram pelo registro direto, com o kind fixo no código.
474. **Novo (74ª rodada):** o helper de dims do efeito recebe o EFFECT ID (não o kind): o teste "== 5" é "id 5 = VSR", e o fill escreve as dims de saída em +0x2a8/+0x2ac (default 3840×2160). No nosso: o helper de dims do VSR recebe o ID e escreve as dims de saída no struct do efeito.
475. **Novo (74ª rodada):** o registro de efeito empilha a entrada no vetor e insere nos dois mapas (A por ID, B por kind), com o struct de efeito de 0x2c0 B copiado para o valor do mapa B. No nosso: o registro segue o mesmo duplo insert (ID → kind, kind → efeito).
476. **Novo (74ª rodada):** o tipo 3 de output layer é capacidade morta (ninguém pede, ninguém lê); o flag "no-effect" é escrito pelo reconcile e resetado pelo tradutor, sem leitor no Core. No nosso: não implementar o tipo 3; o flag no-effect é write-only (não condicionar nada a ele até achar um leitor).
477. **Novo (74ª rodada):** o init GPU do timer é idempotente (guarda: enabled E stream != 0 → sem-op) e tem dois portões opostos em +0x108 no reconcile: first-build (== 0) e rebuild (!= 0). No nosso: o init GPU do timer é idempotente e o reconcile chama o init nos dois portões.
478. **Novo (74ª rodada):** o "BackgroundSourceSwap" tem dois caminhos (re-init e o principal, que enfileira o quadro e comita o primeiro com request +0x00 = 1) e um struct de status (estado, código, geração, mídia) com broadcast na condvar. No nosso: a troca de fundo segue o mesmo par de caminhos, com o status publicado por condvar.
479. **Novo (74ª rodada):** a reconfiguração ao vivo decide ResolutionRetarget numa cadeia de um caller cada (`33830` → `7d800` → `115310` → `12cd70`); o request ao vivo é montado pela camada do app (w/h, fps, out w/h, índice CUDA) e o `7d800` copia out w/h para o efeito VSR. No nosso: a reconfiguração ao vivo é uma cadeia linear, com o request montado na camada de app e o VSR recebendo as dims de saída.
480. **Novo (74ª rodada):** o +0x00 do request é 1 no caminho BG (re-init e commit do primeiro quadro) e 0 no caminho principal: é o marcador de "caminho BG", não de "first-build". No nosso: o flag +0x00 do request marca o caminho BG.
481. **Novo (74ª rodada):** o preset de layer é {kind da layer, flag, formato, compType, kind do efeito} e a entrada do vetor de layers é {kind +0x00, desc* +0x08, flag byte +0x10, extra +0x14}; a constante 2 serve dois enums (tipo 2 da layer e formato NVCV_A). No nosso: o preset segue o mesmo layout de 5 ints e a entry de layer o mesmo layout de 0x18 B.
482. **Novo (75ª rodada):** o request #3 (+0x310) é o stash de rollback do BackgroundSourceSwap: o prepare salva o request BG nele e os bytes-sombra (+0x390..+0x3a0); o cancel restaura os dois. No nosso: o swap de fundo guarda o request anterior num stash e restaura no cancel.
483. **Novo (75ª rodada):** a sessão tem 3 requests (+0x00 ao vivo, +0x80 BG, +0x310 stash), cada um de 0x80 B (+0x1c = 21, +0x20 = 0.5f, mapa +0x28, +0x68 = −1); a cópia é o `121d30` (10 dwords + deep-copy do mapa + cauda). No nosso: três slots de request na sessão, com a mesma cópia.
484. **Novo (75ª rodada):** o prepare do swap procura o efeito id 2, salva o stash, marca o swap como pendente (+0x27a = 1), incrementa a geração e publica status 1; rejeita pull-mode offline (−40), processador sem init (0xffffe2ab) e swap pendente (0xffffe2aa). No nosso: o prepare segue as mesmas rejeições e o mesmo status.
485. **Novo (75ª rodada):** o cancel do swap restaura o stash, re-aplica o BG (`12ec50`), reinicia a thread worker se era vídeo e publica status 4 com broadcast na condvar. No nosso: o cancel restaura e republica o status.
486. **Novo (75ª rodada):** o param_3 do registro de efeito é {ptr A, ptr B, flag byte} (0x18 B), copiado verbatim para a entrada do spec e para o vetor do grafo. No nosso: o registro de efeito carrega dois ponteiros e um flag por nó.
487. **Novo (75ª rodada):** o spec de pós-processo é {kind +0x00, ptr do desc GPU de pós +0x08, vetor de entradas 0x28 B +0x10}; o comparador decide reuse por igualdade (A por identidade, B por campos, flag por byte) e o builder constrói o grafo (vetor +0xa8, kinds +0xc0). No nosso: o spec segue o mesmo layout e o rebuild só acontece quando o spec muda.
488. **Novo (75ª rodada):** o timer/compositor é um singleton thread-safe (getter com init-once). No nosso: um único timer/compositor global, com acesso por getter.
489. **Novo (75ª rodada):** o Compositor retarget faz lazy-init via init GPU quando o timer não está inicializado e realoca os 4 descs quando já está; só roda no caminho principal (request+0x00 == 0). No nosso: o retarget do compositor tem os dois ramos e o mesmo portão.
490. **Novo (75ª rodada):** o ResolutionRetarget tem ordem fixa (validar dims → travar → copiar request → lookup VSR kind 5 → Queue retarget → Compositor retarget → rebind do grafo → log "done" ou "metadata-only"). No nosso: o retarget ao vivo segue a mesma ordem e os mesmos logs.
491. **Novo (75ª rodada):** o getter de settings da câmera faz refresh dos dispositivos e lê sob critical section; o struct de saída tem w/h/fps em +0x00..+0x0c. No nosso: a leitura das settings da câmera passa por refresh + lock, com os mesmos fallbacks.
492. **Novo (75ª rodada):** os campos do objeto do app que montam o request ao vivo (w/h, fps, out w/h, índice CUDA, byte de deferred, holder da fonte de vídeo) têm offsets fixos. No nosso: a camada de app monta o request a partir dos mesmos campos.
493. **Novo (75ª rodada):** não há outro inserter do mapa kind→grafo além do builder do FaceTrack (contagem exaustiva dos 3 call sites do helper). No nosso: só o builder do FaceTrack registra grafo nesse mapa, sob a chave 1.
494. **Novo (75ª rodada):** o segundo mapa do manager é um `std::map<int,int>` ordinal→kind (RB tree, nó 0x28 B, key +0x1c, value +0x20), inserido junto com o unordered_map no create e no rebind. No nosso: o índice ordinal→kind é uma árvore ordenada, mantida junto com o mapa id→grafo.
495. **Novo (75ª rodada):** o dispatcher cria as output layers em ordem fixa (6 → 7 olhos → 1 → 0 → 12 → 13 → 2 → 17 → 19); a vinheta usa a variante que recebe a entrada da lista de layers; a contagem final fica em manager+0x108. No nosso: a criação das layers segue a mesma ordem, com os olhos em segundo lugar.
496. **Novo (75ª rodada):** o clear da RB tree apaga nó por nó e reseta o head; o clear do vetor do timer chama o destrutor por elemento. No nosso: o teardown desses dois containers segue o mesmo padrão.
497. **Novo (76ª rodada):** o vetor timer+0x138 é um `vector<NvCVImage*>` de imagens intermediárias do pós-processo (uma por entrada do spec); as imagens são criadas pelo `11d600` e destruídas pelo `11d780` (trampolim do `NvCVImage_Destroy`). No nosso: um vetor de imagens intermediárias por nó, com create/destroy pareados.
498. **Novo (76ª rodada):** o `134a90` gerencia esse vetor: fast-path se o cache de spec (timer+0x150) bate com as entradas desejadas; senão recria só as imagens cujas entradas mudaram, destrói as velhas e aloca os descs GPU/CPU de pós (+0xb8/+0xf8) quando é a primeira vez ou as dims mudaram. No nosso: o gerente de imagens intermediárias segue o mesmo fast-path + rebuild parcial.
499. **Novo (76ª rodada):** o dword alto (+0x24) da entrada do spec é lixo de pilha não inicializado e nunca lido (o kind é um `uint32` no dword baixo). No nosso: o kind é `uint32`, sem dword alto.
500. **Novo (76ª rodada):** o struct de settings da câmera tem 0xc0 B: 3 dwords +0x00..+0x08, vetor de formatos 0x68 B +0x10, byte +0x28, nome do dispositivo (`wstring`) +0x30, sub-objeto de formato +0x50 (w/h/fpsNum/fpsDen +0x00..+0x0c dele, vetor +0x18), dword +0x80, qword +0x88, vetor +0x90, lista +0xa8, dword +0xb8. No nosso: as settings da câmera seguem o mesmo layout, com o formato aninhado em +0x50.
501. **Novo (76ª rodada):** o objeto da fonte de vídeo (VIDSRC) é um `CameraSourceReader` (RTTI); a classe exata do objeto do app continua sem identificação. No nosso: a fonte de vídeo é um leitor de dispositivos com refresh + lock, como o `CameraSourceReader`.
502. **Novo (76ª rodada):** o reconcile do grafo de pós-processo (`1484b0`) é por nome: cria os nós que faltam ("Added post-process node: "), mantém os que batem, destrói os removidos ("Removed") e reescreve os vetores de nós e de flags. No nosso: o reconcile do grafo é por nome, com os mesmos três verbos (add/keep/remove).
503. **Novo (76ª rodada):** o rebind do nó retido (`147f70`) compara o desc guardado com a entrada do spec, realoca as imagens se as dims mudaram, religa a cadeia (anterior em +0x50, próximo em +0x58, o último aponta para a entrada do spec) e loga "Rebound". No nosso: o rebind segue a mesma comparação, realocação e religação.
504. **Novo (76ª rodada):** o init do caminho ao vivo (`12e2c0`) valida w/h, desmonta o LP anterior, copia o request para a sessão+0x00 e inicializa o LP em +0x3b8. No nosso: o init ao vivo segue a mesma ordem e os mesmos códigos de erro.
505. **Novo (76ª rodada):** o init do LP (`125c70`) copia o request para +0x108, zera +0x188, +0x18c = 3, calcula o timestamp por fps em +0x230, redimensiona o vetor +0x218 e checa o device id (+0x170 < 0 → 0x2e). No nosso: o init do processador local segue os mesmos passos e o mesmo cheque de device.
506. **Novo (76ª rodada):** os kinds 12/13 são "Transfer" (`NvMaxineTransfer`) e o kind 19 é "NvMaxine_EFFECT_STUDIO_RELIGHTING" (`NvMaxineStudioRelighting`); o RTTI confirma as classes dos nós (incluindo `NvMaxineGazeWarp` para os olhos). No nosso: os nós 12/13 são Transfer e o 19 é StudioRelighting, com os mesmos nomes.
507. **Novo (76ª rodada):** o timer/compositor tem ctor próprio (`133b20`): 4 slots de imagem em +0x00, bitset de 4 bits em +0x18, 4 descs (+0x38/+0x78/+0xb8/+0xf8), vetor +0x138, cache de spec +0x150, vetor de entradas 0x18 B +0x1b0, stream +0x1c8, enabled +0x1d0, contador +0x1d4, mutexes +0x1e0/+0x230; a limpeza do stream é o `134290` ("Deleting CUDA stream inside compositor" / "CUDA stream clear done"). No nosso: o compositor tem o mesmo layout e o mesmo ctor.
508. **Novo (76ª rodada):** o submit por quadro do compositor é o `134470` (escolhe a transferência pelos bits do bitset e pelos kinds 2/7 da lista em +0x1b0; incrementa o contador +0x1d4; sincroniza o stream) e o transfer GPU→CPU do pós-processo é o `134a10` ("post-process-transfer"); o loop ao vivo é o `12d360` ("FG Start Streaming") e o init básico do LP é o `125f20` ("Basic initialization completed successfully"). No nosso: o quadro ao vivo segue o mesmo submit + transfer + loop.
509. **Novo (77ª rodada):** as funções `NvCVImage_*` são trampolins lazy: init-once thread-safe, `GetProcAddress` a partir do módulo de `11c650()`, NULL → −11 (exceto `Dealloc`/`Destroy`/`InitView`, que retornam silenciosos). O módulo é a `NVCVImage.dll`, carregada em tempo de execução pelo `11c6c0()` a partir de `NV_VIDEO_EFFECTS_PATH` ou de `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. No nosso: as funções de imagem vivem numa DLL carregada por nome, com o mesmo molde lazy e o mesmo −11.
510. **Novo (77ª rodada):** o desc `NvCVImage` tem 0x40 B: +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr; alocado com `new(0x40)` e liberado com sized delete 0x40 (ou `free`). No nosso: o desc de imagem segue o mesmo layout.
511. **Novo (77ª rodada):** o bitset do compositor é um `vector<bool>` em timer+0x18 (buffer +0x18, tamanho em bits +0x30); o ctor o dimensiona para 4 bits zerados (`137990`), e o reset (`137880`) zera os bits [0..size). No nosso: o bitset de slots segue o mesmo resize + clear.
512. **Novo (77ª rodada):** a transfer-list (vetor timer+0x1b0, entradas 0x18 B {kind, byte, desc*, int}) é construída pelo `137460` (valida kind 1..7, só 2 e 7 passam; kind 7 exige +0x08 == 2 e +0x0c == 1; aloca o desc 0x40 B e chama `Alloc` duas vezes) e limpa pelo `1376b0` (Dealloc + sized delete, zera +0x08/+0x10, end = begin). No nosso: a lista de transferências segue a mesma validação e o mesmo clear.
513. **Novo (77ª rodada):** o init GPU do compositor (`136910`) aloca os 4 descs fmt 7 (GPU out, CPU out, GPU post, CPU post), preenche o GPU out de preto opaco (`0xff000000`) e marca +0x1d0 = 1; o retarget (`137c10`) rejeita dims inválidas com 0x14, delega ao `136910` se não inicializado, senão realoca os 4 descs, limpa os intermediários, esvazia o cache de spec, limpa slots/bitset/lista e zera +0x1a8/+0x1d4 ("Compositor retargeted to WxH"). No nosso: o init e o retarget do compositor seguem a mesma ordem e os mesmos códigos.
514. **Novo (77ª rodada):** o loop ao vivo (`12d360`, "FG Start Streaming") é: checa HPCtx, monta o request do quadro com timestamp, trava +0x138, BG pull (`1286a0`) com catch-up por taxa de quadros (100 falhas → "BG pull stalled..."), `128420`, submit `134470`, sync `1389b0`, execute (`125670`) ou direto (`134a10`), callback +0x128 (ponteiro, `w*h*4`, timestamp) ou +0x130, erro → callback(0, 0, status). No nosso: o loop ao vivo segue a mesma ordem e as mesmas mensagens.
515. **Novo (77ª rodada):** o "Process Next frame" (`1286a0`) tira o quadro da fila (timeout 300), roda o grafo (`144520`) e mede a latência por quadro numa janela rolante (LP+0x218, tamanho LP+0x230); se a média passar do orçamento +10% por mais de 60 s, notifica o evento 25 via LP+0x240 ("Sending high effect latency notification (VIDEO, event 25)..."). No nosso: o pull por quadro segue o mesmo pop + run + janela de latência + notificação.
516. **Novo (77ª rodada):** o "Basic initialization" (`125f20`) é: já-inicializado → skip; device id < 0 → 0x2e; contexto CUDA de alta prioridade; stream CUDA em +0x1c0; fila 0x1e0 B em +0x50; init da fila (`131e40`); +0x100 = 1; "Basic initialization completed successfully". No nosso: o init básico do processador local segue os mesmos passos.
517. **Novo (77ª rodada):** os helpers do loop: `125b70()` (singleton do timer), `125bf0` (o stream do node manager), `125b10` (picker GPU post +0xb8 vs GPU out +0x38), `128420` (pós-processo ativo?), `1389b0` (sync do compositor), `129cf0` (sync do stream CUDA), `125670` (execute do pós-processo via `1478c0` + `134830`); o submit `134470` usa os bits 0/1/2 do bitset e os kinds 2/7 da transfer-list, com os helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` e o fallback `Transfer` +0x38→+0x78, e incrementa o contador +0x1d4 por quadro. No nosso: os mesmos helpers com os mesmos papéis. **[Correção C178-1, rodada 78: o `125670` não chama o `134830` — faz tail-jump para o `144a90`, que chama o `1478c0` e depois o `134830`.]**
518. **Novo (77ª rodada):** o objeto do app é o contexto global único `DAT_1802b2f70` (~0xfc00 B), construído uma vez pelo ctor `1f0a0` no load (thunks `2e520`/`30e50`/`31180`); a API dele são os exports `NVMXNCLT_*` (`InitializeMaxineThinClientCore`, `SetObject` → dispatcher `5b170`, `SetUint32` → dispatcher `5d000`, `GetObject`, `SetUint64`/`SetString`, `Uninitialize`) e `NvAFXPLUGIN_*`; o `33830` é o rebuild da config ao vivo (status em +0xf560 pelo thunk `36d50`). No nosso: o contexto do app é um struct global único com dispatchers Set por id, sem classe polimórfica.
519. **Novo (77ª rodada):** o struct de settings (0xc0 B) refinado pelo assign `1e3a10`: +0x00/+0x04/+0x08 (dwords; **+0x08 = o índice do dispositivo casado**), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC ptr/size+0x10/cap+0x18), sub-objeto +0x50, dword +0x80, **qword +0x88 = array CoTaskMem de `IMFActivate*`** (Release via vtable+0x10), vetor +0x90, lista +0xa8 (head +0xa8, size +0xb0), dword +0xb8. O reader (`CameraSourceReader`): settings +0x88, nome +0xb8, formato atual +0xd8, lista +0x10, índice +0x14c, CRITICAL_SECTION +0x2b0, flags +0x2d9/+0x2da, callback +0x360. No nosso: as settings da câmera seguem o mesmo layout, com o array COM e a lista.
520. **Novo (77ª rodada):** a entrada de dispositivo 0x68 B refinada: byte +0x00 (portão — tem que ser != 0 com formatos não-vazios), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (a chave do match)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto w/h/fpsNum/fpsDen + byte + vetor); o refresh `1ee480` enumera via Media Foundation (`1eb750`/`1e9b40`), casa por symbolic link e por formato, reconstrói a lista +0x10 e aplica (`1eed00` + `1e3a10`); o finalize `1f0530` loga "Found matching device at index \<i\> with symbolic link: ..." e chama o update de status (`205560`). No nosso: a enumeração de câmeras segue o mesmo match por symbolic link + formato.
521. **Novo (77ª rodada):** o rebind do LP (`126460`) é o reconcile do grafo: init GPU quando LP+0x108 == 0, transfer-list (`137460`), criação do grafo (`143190`), lookups no mapa +0x130 (chaves 5, 3, 0xf), `146450`/`149230` (fresh/incremental) ou `14b770` (retarget), log "NodeGraphRetention | reconcile done | mode=\<fresh|incremental|resolution-retarget\> ..."; o node manager guarda um blob de 0xf3c B em +0x129 (flag +0x128), copiado de `4cbc0(130a30())`. No nosso: o rebind segue os mesmos 3 modos e o mesmo log.
522. **Novo (77ª rodada):** o submit do pós-processo é o `134830` (chamado só pelo `125670`, com os campos do holder +0xf8/+0x100/+0x108/+0x110 e o stream `**holder`); o execute por nó é o `1478c0` (R23). No nosso: o execute do pós-processo é um submit separado do submit simples (`134470`). **[Correção C178-1, rodada 78: o `134830` é chamado só pelo `144a90` (0x180144b5a), não pelo `125670` — o `125670` faz tail-jump para o `144a90`.]**
523. **Novo (78ª rodada):** os slots do compositor são os 4 layers: o slot i é `{dword layerType +0x00, NvCVImage* +0x08}`; o `135e30` é quem escreve o +0x00 (o `NvMaxineLayerType`, 0..3; > 3 → "NvMaxineLayerType must be less than 4" e retorno 1), garante o desc do slot (`Alloc` com w/h do GPU out, formato 2 para a layer 0 e 5 para as layers 1..3), devolve o desc* no nó da lista (+0x20) e liga o bit i no bitset. No nosso: cada slot de layer carrega o seu tipo e o seu desc, com o mesmo bind e os mesmos formatos.
524. **Novo (78ª rodada):** as 5 transferências do submit (`155770` 2 descs, `155db0` 3 descs, `155a00` 4 descs + lista, `1560e0` 4 descs, `1562f0` 2 descs + 3 bytes de flag) validam os descs (mesmo w/h, +0x10 == 1, byte +0x16 == 3 ou 1, byte +0x17 == 0, byte +0x18 == 1), chamam o setup `19f460` e um worker `156xxx`/`157xxx`, e retornam `0xfffffff7` (validação), `0xfffffff9` (sem lista) ou `0xfffffb47` (falha no sync). No nosso: as transferências seguem a mesma validação e os mesmos códigos.
525. **Novo (78ª rodada):** o submit por quadro (`134470`) decide pela árvore completa: bits 0/1/2 do bitset + descs dos slots 0/1/2 + 1ª entrada da transfer-list com kind 2/7 e flag +0x10 → `1560e0`/`155a00`/`155db0`/`155770`/`1562f0`; sem entrada → fallback `Transfer` (slot1 → GPU out); sucesso → `+0x1d4++` e, se o flag, `Transfer` GPU out → CPU out + sync; falha → " | NvCV_Status=" + retorno `0x22`. No nosso: o submit segue a mesma árvore de decisão.
526. **Novo (78ª rodada):** o execute do pós-processo é o wrapper `144a90` (alcançado por tail-jump do `125670`, não por call): holder NULL/vazio → `0xfffffffe`; `1478c0` por nó; `holder+0xf0` 0 → 0, != 1 → `0xffffffff`, == 1 → init lazy do timer + `134830`; o `134830` tem os portões (timer ligado, 3 descs com pixels, lista < 0x100 entradas) e despacha lista vazia → `1562f0`, senão → `155db0` (tail-jump), senão `0xffffffff`. No nosso: o execute do pós-processo é um wrapper separado com os mesmos portões e o mesmo dispatch.
527. **Novo (78ª rodada):** o run do grafo (`144520`) é: loop pelo nº de nós (manager+0x108), lower_bound na RB tree (+0xf8, chave +0x1c), hash FNV-1a 64 dos bytes do nó (+0x04/+0x21/+0x22/+0x23, seed `0xcbf29ce484222325`), lookup na hash table (+0xd0, buckets 0x10 B) e `1478c0` por nó; falha → "Could not process node graphs..." + " ]" + `13f3f0`. No nosso: o run do grafo segue a mesma ordem + hash + erro.
528. **Novo (78ª rodada):** o builder de dispositivo (`1e9b40`) é: `CoCreateInstance(CLSID_SystemDeviceEnum)` → enumerador de captura de vídeo → por moniker `BindToStorage` + "FriendlyName" (minúsculas, contra o mapa de não-suportados) + `GetDisplayName` (symbolic link) + `BindToObject` (só no passe DShow) + modos via o enumerador `1ff200` (`SourceReaderCallbackForDShowDevices`); os 3 dwords da entrada: byte +0x00 = 1 se modos OK, byte +0x01 = 1 se o nome está no mapa, dword +0x04 = 2 se o filtro ligou no DShow, dword +0x08 = 0 sempre; nome ganha " (Unsupported)" quando bloqueado ou sem modos. No nosso: o builder de dispositivo segue os mesmos passos e os mesmos bytes.
529. **Novo (78ª rodada):** os contadores das settings fecham a conta do array COM: +0x00 = contagem MF (`MFEnumDeviceSources`) + contador do passe 2; +0xb8 = contador do passe 2; `+0x00 − +0xb8` = tamanho do array em +0x88 (o `Release` em loop do `1eed00`); +0x04++ por dispositivo com modos OK; +0x90 é um `vector<IMFActivate*>` esvaziado (com `Release`) antes de cada `MFEnumDeviceSources`. No nosso: os contadores seguem a mesma aritmética.
530. **Novo (78ª rodada):** o getter de settings da câmera é a cadeia `72470(app)` → `1e0c70(*(app+0x58))` → `1ee000(*p)` (refresh `1ee480` + cópia `1e2850`), devolvendo o 2º argumento intacto; `app+0x58` é o ponteiro do holder das settings. No nosso: o getter de settings passa pelo mesmo wrapper + refresh.
531. **Novo (78ª rodada):** o estado global dos SDKs é o struct `DAT_1802ac400` (getter init-once `130a30`, acessor `4cbc0(x) = x+8`): +0x00 = flag "OTA inicializado" (o `130aa0` o põe em 1 após o `130ad0` dar 0), +0x08 = buffer char com o caminho-base dos SDKs; o blob do node manager (+0x129, 0xf3c B, flag +0x128 = 1) é o snapshot desse struct a partir de +0x08. No nosso: o estado global tem o mesmo layout e o mesmo blob.
532. **Novo (78ª rodada):** os 5 carregadores de DLL seguem o mesmo molde (caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; dir guardado num global; `PathAppendW`; `LoadLibrary` via `11a650`; falha → "An error occured while loading \<dll\> . Error = ... Path = ..."): `NVCVImage.dll` (`11c6c0`), `NVVideoEffects.dll` (`11cb30`), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`), `nppidei64_12.dll` (fallback `_11`, `170fc0`), `nppig64_12.dll` (fallback `_11`, `171470`). No nosso: os carregadores de DLL seguem o mesmo molde e as mesmas mensagens.
533. **Novo (78ª rodada):** a init OTA é o `122230` ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") com o `130aa0` como init-once por dispositivo (flag em TLS+0x00; 1ª vez roda o `130ad0`). No nosso: a init OTA tem o mesmo flag e os mesmos logs (só leitura estática; nada executado sem decisão).
534. **Novo (78ª rodada):** o pop da fila (`1322e0`) é: lock +0x08, deadline por ticks→ns, espera na cond var (+0x16, timeout em ms); pacing por fps com espera limitada a 50 ms (log "Queue pop pacing wait clamped" 1 em 300); checa a geração ("Queue pop interrupted by queue reset during pacing"); pop circular (entradas 0x50 B, seq +0x40, log de fora de ordem); `Transfer` da imagem + sync; falha de cópia → "Copy camera image failed | NvCV_Status=..." (1 em 300) e `0x14`; vazia → 3 (sem espera) / 5 (timeout); sucesso → 0. No nosso: o pop da fila segue os mesmos passos e códigos.
535. **Novo (78ª rodada):** o dreno da fila (`132280`) é: lock +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, unlock. No nosso: o dreno tem o mesmo flag + sinal.
536. **Novo (78ª rodada):** o clear do bitset é o `1377c0` (zera os bits [0..size) e +0x1d8 = 0) e o clear do vetor de imagens intermediárias é o `134220` (destrói cada elemento não-nulo via `11d780`, end = begin). No nosso: os clears seguem o mesmo padrão.
537. **Novo (78ª rodada):** o `11d6f0` (Dealloc) é chamado duas vezes no mesmo desc pelo `137880` (uma sem checar, outra antes do `free`) e tolera a chamada dupla; o `134470` lê só os descs dos slots (+0x08/+0x18/+0x28) e nunca o +0x00 — só o `135e30` o escreve. No nosso: o Dealloc duplo é tolerado e o submit só lê os descs.
538. **Novo (79ª rodada):** o ctor do `CameraSourceReader` (0x378 B) zera o dword +0x80 das settings e o vetor +0x90, e nenhuma função escreve um valor funcional no +0x80 — o `1e3cb0` e o `1e4050` só o salvam e restauram através do assign. No nosso: o dword reservado nasce zerado e só é preservado nas re-enumerações, sem valor funcional.
539. **Novo (79ª rodada):** o vetor +0x90 é um `vector<IMFActivate*>` vestigial que fica vazio para sempre — nasce vazio no ctor, o `1eb750` dá `Release` em nada, o `205560` dá `free` num buffer nulo e o copy-ctor e o assign só o copiam vazio por `memmove` sem `AddRef`. No nosso: o vetor fica vazio e o cleanup tolera o buffer nulo.
540. **Novo (79ª rodada):** o `1e8050` é o helper de crescimento do vetor (capacidade ×1,5, mínimo o pedido) e o `205560` é o cleanup de status do reader: status 0 copia o índice +0x08 e chama o callback de notificação; senão log "[VIDSRC] Status: " e `0xffffffd8`; depois destrói lista +0xa8, vetor +0x90, vetor +0x68, `wstring` +0x30 e vetor +0x10. No nosso: o status e o cleanup seguem o mesmo padrão.
541. **Novo (79ª rodada):** o copy-ctor `1e2850` copia as settings campo a campo, com o array COM +0x88 em cópia rasa sem `AddRef`, e o assign `1e3a10` faz o mesmo com o truque de copiar para um local, destruir o destino e dar `memmove` de volta. No nosso: a cópia das settings é campo a campo, com o array COM em cópia rasa.
542. **Novo (79ª rodada):** a vtable de `SourceReaderCallbackForDShowDevices` tem dois lados (`0x1802630e8` o `ISampleGrabberCB`, `0x180263118` o `SourceReaderBase` usado via obj+1) e o 4º método virtual (vtable+0x18) é o `203380`: monta o grafo DShow (filtro de captura + SampleGrabber + `SetOneShot(0)` + `SetBufferSamples(1)` + `SetCallback(this−1, 0)`) e despacha para configurar (`2000c0`, método 9) ou enumerar os modos (`201030`, método 10). No nosso: a enumeração de modos segue o mesmo grafo e o mesmo despacho.
543. **Novo (79ª rodada):** o `201030` enumera os modos por `IAMStreamConfig::GetStreamCaps` e gera os formatos a partir de 12 resoluções padrão (3840x2160 … 640x360) × 2 faixas de fps (perto de 30, entre 14 e 31; perto de 60, entre 49 e 61), com fps = `round(10^7 / AvgTimePerFrame)`. No nosso: a lista de modos vem das mesmas 12 resoluções e das mesmas 2 faixas de fps.
544. **Novo (79ª rodada):** o vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`, e só 5 subtipos são aceitos: RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16) — nomes do `1fbc40` (tabela 0..0x37, de "Base" a "Other", com H264, MJPG, HEVC) e GUIDs do `1fb300`. No nosso: cada formato guarda a sua origem como `(capability << 32) | subtype` e só os 5 subtipos são aceitos.
545. **Novo (79ª rodada):** os 9 workers `156xxx`/`157xxx` são wrappers finos de lançamento de kernel: registram o próprio ponteiro num slot da tabela global em `0x1802c4d00`, chamam o `19f390` (preparar) e, se der 0, o `19da70` (lançar, com o próprio worker como o kernel). No nosso: os workers registram-se na tabela e despacham para o preparo e o lançador.
546. **Novo (79ª rodada):** os 3 bytes de flag do `1562f0` chegam ao kernel como 3 args extras da variante `1578d0`, mas os 2 call sites passam zeros — a variante com flags ≠ 0 nunca foi observada. No nosso: as flags são passadas como args extras e o padrão é zeros.
547. **Novo (79ª rodada):** o `130ad0` (validação OTA) zera os 0xf3c B do struct global, monta os vetores de nomes dos modelos ("NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"), escreve os campos em +0x10c, +0x418, +0x724, +0x828 e +0xe40 e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. No nosso: a validação zera o struct, lista os nomes dos modelos e resolve os caminhos com as versões no log.
548. **Novo (79ª rodada):** o mapa de não-suportados tem exatamente 4 nomes, todos minúsculos, valor 1 — "xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)" — inseridos pelo ctor do reader via o insert `1e1d30` (árvore rubro-negra, nó 0x48 B `{esq, pai, dir, cor/isnil, chave wstring +0x20, valor byte +0x40}`), e o mapa vive em reader+0x00. No nosso: a lista de dispositivos não-suportados tem os mesmos 4 nomes e vive no reader.
549. **Novo (79ª rodada):** a fábrica `1df640` aloca 0x378 B e constrói com o ctor, recusando sem callback de dados (`0xffffffd8`); o init `1ee0f0` guarda os callbacks, roda o `1eb750` e cria o streamer (0xe8 B) com o `2042b0`; a thread da janela `1e8850` usa o `1f0ce0` (handle reader+0x2e0, tid reader+0x2e8) e a WndProc `1e7420` re-enumera em WM_DEVICECHANGE (0x219) e trata resume/suspend em WM_POWERBROADCAST (0x218). No nosso: a fábrica, o init, a thread e a WndProc seguem o mesmo padrão.
550. **Novo (79ª rodada):** o `1e3cb0` (conexão) e o `1e4050` (desconexão) salvam e restauram o +0x80, fazem o assign, rodam o finalize e notificam o cliente (callback(0, índice) na adição com "Notifying client about new device addition at index: ", callback(1, índice) na perda com "Notifying client about device loss"); o `1ef000` compara os vetores antigo e novo de entradas 0x68 B. No nosso: a adição e a perda de dispositivo seguem o mesmo fluxo de salvar/restaurar, assign, finalize e notificação.
551. **Novo (79ª rodada):** o `132ec0` (push/enqueue) fecha o par de contadores: +0x150 = quadros à espera de pop (o pop decrementa) e +0x154 = slots ocupados (o dreno decrementa); o push incrementa os dois e o drop do mais antigo decrementa os dois; cheio → descarta o mais antigo (flag 0, "Dropping frame: ...") ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); cada push faz `Transfer` BGRA→BGR (stream 0), e falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. No nosso: o push mantém os dois contadores, descarta o mais antigo ou espera 300 ms, e converte BGRA→BGR.
552. **Novo (79ª rodada):** o `131e40` (init da fila) guarda a capacidade, o vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"); os 2 call sites do `144520` no `1286a0` são com-mutex (site 1, 0x18012888b, LP+0x108 == 1, pós-processo ativo) e sem-mutex (site 2, 0x1801288ac, LP+0x108 != 1, quadro antes guardado em timer+0x1a8, o desc retido do fallback do `134470`). No nosso: a fila nasce com o relógio de alta precisão e o run do grafo distingue o caminho com-mutex do sem-mutex.
553. **Novo (80ª rodada):** o `19f390` tira (pop) da fila TLS o registro de lançamento que o `19f460` empurra (push): 7 qwords (grid 3, block 3, sharedMem, stream + 2 qwords não lidos pelo `19f390`); a fila vive em TLS+0x9000 (`1b2660`, init preguiçoso `1b2440`); o pop é o `1b24a0` (modo array ou lista encadeada; vazia → `0x34`). No nosso: a fila de configs de lançamento segue o mesmo push/pop com o mesmo registro.
554. **Novo (80ª rodada):** o `19da70` é o lançador: `19ecd0` → `19ed30` → `cuLaunchKernel` (ponteiro em `DAT_1802d94b0`, resolvido por nome pelo `1a1c90` a partir da string `"cuLaunchKernel"`; variante `"cuLaunchKernel_ptsz"` em `DAT_1802d94f8`, usada quando o flag != 0) com os 11 args exatos (CUfunction, gridX/Y/Z, blockX/Y/Z, sharedMemBytes, CUstream, kernelParams, extra=0); o `1b00b0` resolve a função host em CUfunction e valida as dims (fora do limite → 9); o `19e3c0` é o `cudaPeekAtLastError`. No nosso: o lançamento segue a mesma cadeia preparar → resolver → lançar com a mesma ordem de args.
555. **Novo (80ª rodada):** o `1562f0` é: portões (mesmas dims nos 3 descs, +0x10 == 1, byte +0x16 == 3, bytes +0x17 == 0), grid = ceil(w/16)×ceil(h/16), bloco 16×16, push `19f460` e flags==0 → `157bf0` (9 params) senão `1578d0` (12 params, com os 3 bytes); depois `19e3c0` (falha → `0xfffffb47`); portão falhou → `0xfffffff7`. Os únicos 2 callers (`134470`, `134830`) passam os 3 bytes zerados, então o caminho com flags ≠ 0 nunca foi observado. No nosso: a transferência segue os mesmos portões, o mesmo grid em blocos de 16 e a mesma seleção por flags.
556. **Novo (80ª rodada):** o `11c000` (getOTAPaths) escreve no struct OTA (~0x78 B): +0x18 = deviceId, +0x20 = nome, +0x28 = cópia do vetor de entradas de modelo (0x28 B, dword 0x71), +0x40 = array (param_5), +0x50 = byte (param_6, 0 nos dois callers); guarda: deviceId >= 0, nome != NULL, vetor não vazio, param_5 != NULL, param_7 != NULL — senão `0xfffffffd`; delega ao `11b760`. No nosso: o struct de estado OTA tem o mesmo layout e as mesmas escritas.
557. **Novo (80ª rodada):** o `11b760` é o resolvedor real: evento nomeado `"Global\\OTA_Utility_Verify_%u"` (o %u é o dword em +0x70), handle empurrado no vetor +0x00, e por modelo loga `"Validating ..."`, `"Start - OTAGetPath"`, chama o `NVSDK_NGX_OTA_UPDATES_GetPath` (resolvido uma vez por `GetProcAddress`, em cache em `DAT_1802c4018`; ausente → −8), loga `"End - OTAGetPath"` e `"Good"` no sucesso ou `"Error <código>"` + `SetEvent` na falha; no fim `SetEvent(*struct)` e 0. No nosso: a resolução de caminhos segue o mesmo loop por modelo com o mesmo evento e os mesmos logs.
558. **Novo (80ª rodada):** o segundo caller do `11c000` é o `1089a0` (o lado áudio): 5 modelos ("NVIDIA_MaxineThinClient", "nvbcast_afx_bnr", "nvbcast_afx_rec", "nvbcast_afx_bnrrec", "nvbcast_afx_stdvoice", todos com dword 0x71) + 5 nomes de exibição ("NVIDIA MaxineThinClient Dependency DLLs", "Audio Background Noise Removal Models", "Audio Room Echo Cancellation Models", "Audio Background noise removal + Room Echo Cancellation Models", "Covert audio quality into studio voice") e um struct de saída com 5×0x104 B de caminhos + bool em +0x514. No nosso: o lado áudio tem os mesmos 5 modelos e o mesmo struct de saída.
559. **Novo (80ª rodada):** os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador: o 25 casa o modo atual (flag 0, this+0x10..0x1c) ou busca (w,h) nas 12 resoluções padrão (índice 0..11 ou −1); o 27 é um stub que sempre retorna 0 (métodos 19 e 27 apontam para ele), então a validação da fase 3 do `201030` sempre passa. No nosso: o teste de resolução suportada segue a mesma tabela e a validação segue como stub.
560. **Novo (80ª rodada):** a thread da janela oculta é: `1f0ce0` (invólucro) → `1f0d60` (loop `GetMessageW` em reader+0x2f0; WM_CLOSE → "Received window close message"; depois `1e9230`); `1e8a90` cria a janela (classe "DeviceManager", WndProc `1e7420`, reader em GWLP_USERDATA, 2× `RegisterDeviceNotificationW` com KSCATEGORY_VIDEO_CAMERA `{E5323777-F976-4F5B-9B55-B94699C46E44}` → reader+0x2f8/+0x300); `1e9230` destrói (unregister ×2, `DestroyWindow`, `UnregisterClassW`, erros `0x80004005`). No nosso: a janela de notificação de dispositivos segue a mesma criação, o mesmo loop e a mesma destruição.
561. **Novo (80ª rodada):** o `1f0530` (finalize) é: varrer o vetor de formatos comparando o symbolic link (entrada+0x30) com o link atual (reader+0xb8); achou → "Found matching device at index \<i\> with symbolic link: \<link\>" e `*(reader+0x90) = i`; depois copy-ctor `1e2850` + `205560` (falha → "Failed to update camera status: \<código\>"). No nosso: o finalize segue o mesmo casamento por link e o mesmo índice casado.
562. **Novo (80ª rodada):** o dword +0x80 das settings não tem escritor funcional em lugar nenhum: a cadeia do lado do app (`36d70` → `71350` → `1df640`, com o config só alimentando callbacks e +0x18/+0x1c; `1e11c0` → `1eee40` → `204c40` → `204130`/`2042f0`) nunca o escreve — o `204130` acha o índice pelo symbolic link ("The given UUID is not found! Selecting the first device " e −1 se não achar) e o `2042f0` aplica no streamer (índice em +0x3c, casa de formato com caso especial 1920x1080, byte +0x99 = 1). No nosso: o dword reservado nasce 0 e só é preservado, sem escritor funcional — como o flag +0x2f6b e o índice +0xf2e0.
563. **Novo (81ª rodada):** o registro de lançamento tem 7 qwords: grid (3 dwords), block (3 dwords), sharedMem, stream, prev, next; os bytes 40..55 são os ponteiros prev/next da lista duplamente encadeada (0 no modo array); o `1b0450` escreve o registro; o `1b2540` empurra (array inline de 2 no TLS+0x08, depois nós de 0x38 B no heap próprio); o `1b24a0` tira (LIFO); o `1b2440` inicializa (+0x84 = −1, +0x80 = 0, +0x88 = 0x40, 64 qwords zerados, byte +0x290 = 1). No nosso: a pilha de configs de lançamento segue o mesmo push/pop LIFO com o mesmo registro.
564. **Novo (81ª rodada):** o `1b00b0` resolve kernel → CUfunction: hash FNV-1a (`19f6f0`, seed `0x811c9dc5`, primo `0x01000193`) no mapa; achou → CUfunction; senão `cuKernelGetFunction` (slot `DAT_1802d9f38`); o `1af770` é o init preguiçoso dos dados da função (`cuModuleGetFunction`, slot `DAT_1802d9dd8`, erro 500 tolerado só quando param_3 == 0, registro no mapa e +0x10 = 1); valida as dims (fora do limite → 9). No nosso: a resolução do kernel segue o mesmo lookup + init preguiçoso + validação.
565. **Novo (81ª rodada):** a cadeia de carga do módulo é: `1af6a0` (resolve + `cuFuncGetName`, slot `2dac58`) → `1af860` (garante carregado: flag +0x50, handle +0x08, erro +0x18; `cuCtxPushCurrent`/`cuLibraryGetModule`/`cuCtxPopCurrent`) → `1b0490` (escolhe o primeiro dado-de-função usável da lista) → `1b0dc0`/`1b1840` (insere no mapa, nó de 0x20 B) → `1ae190` (call-once) → `1ae1f0` (`cuLibraryLoadData` com JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` e os dois arrays de símbolos globais). No nosso: a carga do módulo segue a mesma cadeia com as mesmas opções JIT.
566. **Novo (81ª rodada):** o lado vídeo do `getOTAPaths` tem 6 modelos (`NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, `nvbcast_ar_gw` — o gaze warp, os olhos —, `nvbcast_vfx_rl`, todos com dword 0x71) + 6 display-names + 6 out-paths (`param_1+0x08/+0x10c/+0x418/+0x724/+0x828/+0xe40`); em ambos os callers, param_5 = display-names e param_7 = out-paths. No nosso: o lado vídeo tem os mesmos 6 modelos e os mesmos arrays.
567. **Novo (81ª rodada):** o `"Validating"` do `11b760` imprime o display-name (array +0x40 = param_5); o struct do `OTAGetPath` (0x30 B) é: +0x00 versão 2, +0x04 0x71, +0x08 deviceId, +0x10 ponteiro do nome, +0x18 param_3×2 (= 2), +0x20 out-path, +0x28 nome do modelo (gaps +0x0c/+0x1c). No nosso: a resolução de caminhos segue o mesmo log e o mesmo struct.
568. **Novo (81ª rodada):** o byte +0x50 do struct OTA é adesivo: escrito (0) nos dois callers e nunca lido em `11b760`/`11c000`/`130ad0`/`1089a0` — o mesmo padrão do dword +0x80 das settings, do flag +0x2f6b e do índice +0xf2e0. No nosso: o byte reservado nasce 0 e só é preservado, sem leitor funcional.
569. **Novo (81ª rodada):** o `1e11c0` é o set-camera por nome do app (copia a wstring via `00bd90`, chama o `1eee40`, devolve o status; único caller: o `71e70`); o `71e70` é o orquestrador de streaming (`"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Failed to stop video streaming -- skip setCameraIndex"`); o `36d70` é o init do CRMAIN (`"Entering Maxine Core initialization"`, valida o driver, chama o `71350` e depois `72600`/`731f0`/`73930`). No nosso: o set-camera e o init seguem a mesma ordem (driver, vídeo, demais subsistemas).
570. **Novo (81ª rodada):** o `1e0c90` é o holder lazy do objeto da fonte (8 B, `DAT_1802dc248`, nasce 0); o `1e0c70` é o snapshot das settings via `1ee000` (refresh `1ee480` + cópia `1e2850` sob o CS em +0x2b0) e devolve o status; o `2074a0` é a fábrica da source (0x1a0 B, ctor `2074f0` = `CameraSourceReader`, +0x30 = −100, +0x68 = 7, listas + mutexes), com 2 callers (`2042f0` e `204cc0`). No nosso: o holder, o snapshot e a fábrica seguem o mesmo desenho.
571. **Novo (81ª rodada):** o último erro CUDA vive no slot TLS+0x80: o `1b2650` escreve (16 callers na camada CUDA) e o `19f260` lê via `1b2490` (2 call sites, os dois no `19e3c0` — o `cudaPeekAtLastError`); o `19f380` é identidade; o `1b2380` é o getter do contexto via `1b11a0` (vtable +0x10 com retry). No nosso: o canal de erro segue o mesmo slot TLS e o mesmo getter com retry.
572. **Novo (81ª rodada):** a cadeia completa do lançamento de kernel, de ponta a ponta: worker → `19f460` (push do registro) → `19f390` (pop) → `19da70` (`cuLaunchKernel`, 11 args) → `19ecd0` → `19ed30` → `1b00b0` (resolve + valida) → `cuLaunchKernel`; erro via TLS+0x80. No nosso: o lançamento segue a mesma cadeia, com o mesmo registro de 7 qwords e a mesma ordem de args.
573. **Novo (82ª rodada):** o grow/rehash do mapa hash (`1b2130`) usa a tabela de 24 primos em `DAT_180256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161), escolhe o menor primo >= desejado, aloca os baldes zerados via `1b0ac0(8, n)` no heap próprio, rehasheia nó a nó (`hash % novoN`) e libera o array antigo; o gêmeo `1b2070` é idêntico exceto o hash em nó+0x10 (nós 0x18 B) contra +0x18 (nós 0x20 B); 5 callers do `1b2130` e 4 calls do `1b2070` em 3 funções. No nosso: o mapa hash cresce pela mesma tabela de primos com o mesmo rehash.
574. **Novo (82ª rodada):** o getter de contexto `1b11a0` com retry: vtable+0x10; param_3 == 0 devolve o local mesmo com erro; senão `1b1270` (revalida: `cuCtxGetCurrent` + `1a1a60`; preferido −1 → tenta cada dispositivo via `1b22b0`+`1b21f0` até um aceitar, != 46; ctx sem registro → `cuCtxGetApiVersion`, 709 → 49, versão < 3020 → 49) → `1b1510` (recria o contexto e o reinsere no mapa com FNV-1a inline + grow `1b2070`) → `1aec40` (valida e descarrega os dois mapas: `1b1dc0` poda o A, `1b1900` reconstrói o B, `1b05e0` valida e destrói, `1ae0b0` valida o módulo). No nosso: o getter segue o mesmo retry + validação com descarga dos mapas.
575. **Novo (82ª rodada):** o TLS de dispositivos: os 64 qwords em TLS+0x90..+0x290 são um registro por ordinal (espelho do array global em `1a1b40()+0x80`, lido via `1a19f0`, fora do intervalo → 101); +0x88 = contagem (0x40 = ainda não enumerado); +0x84 = índice preferido, sempre −1 (só o `1b2440` escreve — o `1b1270` sempre cai no loop de tentativa); +0x80 = último erro CUDA. O registro por dispositivo é {+0x00 ordinal, +0x08 CUcontext (`cuDevicePrimaryCtxRetain`), +0x10 ctx salvo, +0x18 inicializado, +0x20 CS} e o `1b1400` o inicializa/valida (201 → `cuDevicePrimaryCtxRelease` + recria; 46 → próximo). No nosso: o TLS segue o mesmo layout com a mesma enumeração preguiçosa.
576. **Novo (82ª rodada):** segunda leva de slots do driver (tabela de nomes do `1a1c90`): `d9ba0` = `cuCtxSetCurrent`, `d9bc8` = `cuCtxGetCurrent`, `d9be0` = `cuCtxDetach`, `d9bf0` = `cuCtxGetApiVersion`, `d9c08` = `cuCtxGetDevice` (1 arg), `d9ab8` = `cuDevicePrimaryCtxRetain`, `d9ac8` = `cuDevicePrimaryCtxRelease`; cada um com versão mínima do driver (4000, 4000, 2000, 3020, 2000, 7000, 7000) e fallback no stub `0x18019ff30`. No nosso: a resolução dos símbolos do driver segue a mesma tabela com versão mínima por símbolo.
577. **Novo (82ª rodada):** o enum `CUlibraryOption` (docs oficiais CUDA 13.5): 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED` (o `code` fica acessível até o `cuLibraryUnload`, sem cópia), 2 = `CU_LIBRARY_NUM_OPTIONS`; no `1ae1f0`: libOptions = {1, 0}, libValues = {1, &tabela de 4 qwords em funcData+0x18..+0x30}, numLibOptions = 1 ou 2 conforme o byte funcData+0x38. No nosso: a carga da biblioteca passa as mesmas 2 opções com os mesmos valores.
578. **Novo (82ª rodada):** o `204cc0` é o select da fonte por índice ou UUID (`1eeee0` por cima; único caller `1e1220`): índice fora do intervalo → `"The given UUID or index is not found!"` e −201; UUID não achado → índice 0; flag VSR com lista vazia → `"VSR resolution selected but resolution list is empty; cannot substitute native mode"`; cria via `2074a0` (nulo → −200), abre via vtable+8 e +0x10, troca o holder, copia o info e loga `"======THE SELECTED VIDEO SOURCE====="` + `"NAME : <nome>"`; já com source → −40. No nosso: a seleção da fonte segue a mesma ordem (índice/UUID, VSR, fábrica, abertura, troca, log).
579. **Novo (82ª rodada):** o `71e70` completo (`SetVideoSourceStreamingState`): duas travas (`1bad18`/`1bad78`, app+8 e app+0x150), snapshot (`1e0c70`) + move-assign (`06ff50`, app+0x90) + destrutor (`023b40`); start via `1e13a0` → `1f0380` (vtable+0x40, com refresh e −100 → −201) e stop via `1e0bc0` → `1edf40` (vtable+0x50, sem refresh); flag +0x88; logs `"Set Video Source Streaming State: "`, `"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Stopped video streaming"` / `"Could not stop video streaming. Err: "`; os dois erros logam `"Failing to start streaming."`; 5 call sites em 3 funções. No nosso: o orquestrador de streaming segue a mesma ordem com os mesmos logs e a mesma flag.
580. **Novo (82ª rodada):** o `36d70` completo e o `09820`: o `09820` loga `"[DLLENT] Entered Initialize MTC Core"`, valida obj != null (−41) e versão == 0x28 (−42) e chama o `36d70`; o `36d70` valida o driver (`04a840`), `0524b0` == 0 → −7512, `SetPriorityClass(ABOVE_NORMAL)` (falha só logada), trava global+0xf108, já inicializado → `"Maxine Core already initialized. Returning success."`, pré-seleção (`02d9a0`, falha → fallback OTA), copia 0x120 B de +0xf2e0 para +0xf400, 3 threads (+1 condicional), OTA via `03e480` (falha acumula sem abortar), subsistemas em sequência acumulando o último erro (`71350`, `72600`, `731f0`, `73930`, `333f0`), join das threads, erros em +0xf560/+0xf564, `"MTC Core initialized. Overall Status: "` + duração, 32 MiB via `1b3814` (global+0x2f10). No nosso: o init segue a mesma ordem (driver, prioridade, pré-seleção, threads, OTA, subsistemas, join, duração).
581. **Novo (82ª rodada):** os três subsistemas do init: `72600` = Output Bridge (`20b430` com 3840×2160, `"Succesfully created VCam Output Bridge"` [sic], aloca `([rbx+0x14]>>3)*8294400` B via `1b3814` e zera); `731f0` = State Manager (`0b9e30` + 3 listeners ids 1/2/3 via `0b8270`/`0b87b0`/`0b8510`); `73930` = Media File IO (wrapper do `0ba830`). No nosso: os subsistemas seguem a mesma ordem e os mesmos logs.
582. **Novo (82ª rodada):** o call-once `1b2cf0` (spin-lock com `SwitchToThread`; estado 0/1/2; falha volta para 0) usado pelo `1ae190` para o `1ae1f0`; o refresh `1ee480` (CS reader+0x2b0; +0x2da == 0 → 0, +0x2d9 != 0 → −204; re-enumera via `1eb750`, casa a UUID salva, reconstrói a lista, substitui as settings, índice em +0x14c, reabre via `1f0530`, notifica (2, índice) ou (3, −1); sem dispositivo → −201); o `1b0ac0` é o calloc com checagem de overflow no heap próprio; o `1af940` resolve chave→valor no mapa; o `1a1b40` é o getter do global CUDA; o `0bda60` é só `return *param_1`. No nosso: o call-once e o refresh seguem o mesmo desenho.
583. **Novo (83ª rodada):** os helpers do rebuild do contexto: o `1a1a10` acha o registro por ordinal no array (varredura linear, fora → 101; callers `19e9e0` e `1b1510`); o `1aeb60` zera o struct de 0xb0 B `{+0x00 CUcontext, +0x08 registro, +0x10/+0x28/+0x40/+0x58/+0x70 mapas, +0x88 CS}` e inicializa a CS; o `1afe30` insere uma chave no mapa do ctx em +0x40 (nó 0x18 B, grow `1ae7d0`; callers `1b1510` e `1b1f50`); o `1aebd0` destrói o struct (`1a0760` ×6 + `DeleteCriticalSection`; callers `1b0fe0`, `1b1120` e os dois trechos do `1b1510`). No nosso: o struct de contexto segue o mesmo layout com os mesmos helpers.
584. **Novo (83ª rodada):** os validadores por entrada: o `1af060` cria o dado-da-função de 0x58 B e o insere via `1afbf0` no mapa em +0x70; o `1aee40` valida a lista em +0x50 (resolve via `1b0490`/`1af860`, cria o dado de 0x50 B, insere via `1afbf0`/`1afcb0`, carrega via `1af770`); o `1af120` valida a lista em +0x40 (resolve via o slot do driver `DAT_1802d9dd8`, cria o dado de 0x40 B, FNV-1a inline, grow `1b02d0`); o `1af440`/`1af500` removem uma entrada do mapa e liberam a lista encadeada + o nó (decrementam a contagem, grow `1b0390`). No nosso: a validação por entrada segue os mesmos 3 sabores (criar, resolver-e-carregar, remover).
585. **Novo (83ª rodada):** os ajudantes por baixo: o `1a0760` destrói um mapa inteiro (libera nós e array, zera 5 campos; 11 calls em 4 funções); o `1afbf0`/`1afcb0` são os inserts de nós 0x20 B/0x18 B (grow `1b0390`/`1b02d0`); o `1b07b0` destrói os mapas de um contexto (`1b1c30` + `1b1dc0` + `1b05e0` + `1a0760`); o `1af770` carrega a função (`1b0490` + slot `d9dd8` + `1b0dc0`; 500 = "não achado, tudo bem"); o `1af5c0` copia um nome para um holder com refcount; o `1b0dc0` registra a função no mapa global via `1b1840`. No nosso: os mesmos ajudantes com as mesmas ordens.
586. **Novo (83ª rodada):** as 3 cópias idênticas da tabela de 24 primos (`DAT_180256640`, `DAT_180256510`, `DAT_180253110` — 0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161) e os 5 grows: `1b2130`/`1b2070` (tabela 6640), `1b0390`/`1b02d0` (tabela 6510), `1ae7d0` (tabela 3110); o `1b1900` tem uma cópia inline do grow e o `1af120` tem o FNV-1a inline (o 4º lugar). No nosso: uma só tabela de primos serve todos os grows.
587. **Novo (83ª rodada):** os callers do `1b2130`: o `1b1840` é o insert no mapa de 0x20 B (grow `1b2130`); o `1b1900`/`1b197d` reconstrói o mapa B (`1af940` + FNV-1a inline + cópia inline do grow); o `1b1c30`/`1b1c8d` poda o mapa B e o `1b1dc0`/`1b1e1d` poda o mapa A — gêmeos que só mudam o campo do nó ([2] contra [1]); os 5 call sites vivem em 5 funções no `.pdata` e o Ghidra funde os pares adjacentes (C192). No nosso: um insert, uma reconstrução e duas podas gêmeas com o mesmo desenho.
588. **Novo (83ª rodada):** os callers do `1b2070`: o `1b0fe0` destrói todos os contextos de um mapa (vtable+8, `1b07b0`, `1aebd0`, free, remove + grow; único caller `19fa43`) e o `1b1120` destrói um por chave (único caller `1b0e40` — o callback de registro do `1b1510`). No nosso: a destruição dos contextos segue a mesma ordem (virtual, mapas, struct, free, remove).
589. **Novo (83ª rodada):** o `04a840` exige o driver >= 0xdfad (57261 = 572.61; abaixo → −54; falha ao ler → −54, ou −11984 se o erro for −6) e o `0524b0` é o "há GPU com tensor core?" (enumera via `19a380`, lê os atributos `0x20010`/`0x20050` via `19a450`/`19a790`; 1 se algum tiver o campo != 0 e o outro > 0x15f (351); 0 → −7512 no `36d70`). No nosso: a validação do driver e a checagem de tensor core seguem os mesmos números.
590. **Novo (83ª rodada):** o `03e480` é a validação OTA por GPU (enumera candidatos via `106a80`, dedup, pré-selecionado primeiro; por GPU log `"Validating the Video OTA for GPU index = <N>"`, checa via `07e110`, atualiza via `02db00`, sucesso copia o bloco 0x120 B para +0xf2e0/+0xf400 e loga `"Selected GPU index = <N> after successful Video OTA validation."`; sem candidato → −7512; todos falham → −7513). No nosso: a seleção da GPU segue a mesma ordem (tentar uma por uma até passar).
591. **Novo (83ª rodada):** o `0344c0` é o init da telemetria (`04a840` + `0524b0`; falha → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + descarta os eventos + −7512; já inicializada → 0; senão lança a thread via `_beginthreadex(016610, {global, 0347e0})`, handle +0xf708, id +0xf710) e o `333f0` é o init do effect handler (`088820`, re-seleciona a GPU via `02d9a0` se o índice < 0, `092bc0`, config com callbacks `029610`/`03fdf0` e `07d180(+0x2668, config)`; falha → `"Failed to find any valid GPU for effect handler initialization."` e −7512). No nosso: a telemetria e o effect handler seguem a mesma ordem.
592. **Novo (83ª rodada):** o `1b3814` é um thunk `jmp 1b2e48` e o `1b2e48` é o `operator new` (malloc em loop com `_callnewh`; 1.176 calls em 618 funções); o `1df1f8` é o thunk para o `_beginthreadex` e o `1df1f2` é o thunk para o `terminate` (imports `0x180229970`/`0x180229978` de `api-ms-win-crt-runtime-l1-1-0.dll`); os 5 `terminate()` no `36d70` são os ramos "impossível" do epílogo do join; o join normal é `1ba970` + `1ba978` com `1bb3ac(2)/(5)/(6)`. No nosso: um só alocador geral e as threads criadas pelo mesmo `_beginthreadex`.
593. **Novo (83ª rodada):** as 4 threads do init: `02b450` (janela de notificação de mudança de adaptador — `RegisterClassA` + `CreateWindowExA` + `RegisterDeviceNotificationA` + loop `GetMessage` com WndProc `04aad0`); `036cd0` (copia as strings de +0xfc10/+0xfc18/+0xfc38 para +0xa30/+0xa38/+0xa58 e chama o `06cc30(+0x8b0)` — o erro vai para +0xf564); `0377d0` (perf monitor: `173f40` + `175b90` com device id/subsystem id; depois `03de50` + `176f80`); `036d50` (chama o `033830(global, 0)` — o erro vai para +0xf560). No nosso: as mesmas 4 threads com os mesmos papéis (janela de dispositivo, config, perf monitor, erro assíncrono).
594. **Novo (83ª rodada):** o `0ba830` é o init do Media File IO (nulo → −41; aloca 0x130 B via `1b2e48`, init via `0bb5b0`, log `"NvMxnCltMediaFileIO_Initialize successful"`); o `20b430` é o Create OB Inst (flag +4 de `20acd0` == 0 → −3; senão `20a860`); o `20b6d0` é o Initialize OB Mgr (nulo → −41; flag +4 = 1, log `"Maxine Client Output Bridge Manager initialized"`). No nosso: os mesmos 3 inits com os mesmos códigos.
595. **Novo (83ª rodada):** o refresh do OB e os getters: o `72830` (buffer null → −41 `"Blank frame pool not initialized"`; senão `72930` com `(bpp>>3)*w*h`; erro → `"Failed to push dummy blank frame"`); o `72930` (contador atômico com teto 300, log `"Entered Push Video Frame To Output"` uma só vez, tamanho != pedido → `72830` + `"Data size is not valid, pushing blank frame"`, senão `20b800`); o `72b40` (thunk: holder null → −4; senão `jmp 20b960` — invalida o SHM, modo 2); o `725f0` (2 instruções: devolve `app+0x88`); o `90dc0` (thunk: `7e880(obj+0xbc48)`). No nosso: o refresh do OB e os getters seguem o mesmo desenho.
596. **Novo (83ª rodada):** o `27410` é o stop por cima (trava global+0x2ba8, `1e0bd0(global+0x2b48)` — o stop do local processor — depois `71e70(app+0xa78, 0, 0)`; erro do `1e0bd0` → `"Failed to stop local processor background stream | status="`); o `1e0bd0` (trava holder+1, vtable+0x38, `1df580(holder,1)`, 0 ou −204; 6 callers) e o `1df580` (destrói o holder: vtable+0x38, vtable+0x10, free do vetor +0x48, `04d920` do mutex, free se flag). No nosso: parar é parar duas coisas, nesta ordem — primeiro o local processor, depois o streaming.
597. **Novo (83ª rodada):** o `31780` é o handler da notificação do OB Sink (tipo 1: estado 1/2 → stop `27410` + `72830`, estado 3 → start `71e70(...,1)` se `725f0` == 0 + `37a90` se `90dc0`; tipo 2: 1 DLL carregada, 2 DLL descarregada, 3 streaming iniciado, 4 streaming parado, 5 ativado do inativo, 6 totalmente inativo → stop; 0 callers diretos — é um callback registrado) e o `37a90` é o `LoadFileForLocalProcessorBGstream` (para o local processor; `.mov` → vídeo, resto → imagem; `"Unsupported file type"` → −10006; arquivo não existe → −10005; vídeo → `1e0990`; imagem → `1df770`; sem caminho → −10001; dados inválidos → −40; sem sessão → −41). No nosso: o streaming liga/desliga por notificação do sink, com o fundo carregado pelo mesmo `37a90`.
598. **Novo (83ª rodada):** o `32750` é o callback de estado do dispositivo de vídeo (status 0..3 → log + evento genérico 3 via `03fc60`; status 4 = em uso → `72b40(+0xc18, 2)` invalida o SHM, log `"kDevStatusDevinUse: ..."`, `71e70` stop e evento 9 via `03fc60`; 0 callers diretos) e o `03fc60` envia o evento genérico (aceita 1–18 e 22–26, não 19–21; sem callback em +0xf6f8 → −26529; desconhecido → −26530; via `0408d0` + o callback em +0xf6f8; 14 calls em 9 funções). No nosso: o dispositivo em uso para o streaming e avisa por evento genérico.
599. **Novo (83ª rodada):** o `71580` (Set Camera Device por UUID) e o `71c00` (Set Camera Index) têm o mesmo esqueleto (travas app+8/+0x150, stop via `1e0bc0` se ligado, `1e13b0(holder, app+0x7c)`), mas divergem na falha do stop: o `71580` loga `"Failed to stop video streaming -- skip setCameraIndex"` **e continua** (só bloqueia o `1e1220`); o `71c00` loga a mesma frase **e retorna o erro**; `*settings == -100` → `"Early return as UI requested to turn off camera streaming"`; o `1e1220` copia as settings e chama o `1eeee0` (único caller: o `71580`); o `1e13b0` é thunk para o `1f04d0` (sob o CS, `reader+0x36c = *app+0x7c` e `*(holder+0x8c) = *app+0x7c`); o `1e11b0` é thunk para o `1eedd0` (refresh + `2042f0`, índice em +0x14c; 0 callers por `call`). No nosso: trocar a câmera para o stop primeiro, com a mesma divergência documentada.
600. **Novo (84ª rodada):** o `1b1f50` insere uma chave no mapa em +0x40 de todos os contextos (varre os baldes, por nó `1afe30(nó[1], chave)`; único caller: o `1ae570`); o `1afd80` é o loader de símbolos GLOBAIS (`1b0490` + `cuModuleGetGlobal` via o slot `DAT_1802d9df8`, 500 → 13, flag em +0x38; callers `1af9c0` e `1afac0`); o `1af9c0` devolve o handle da função (`*(dado+8)`, load preguiçoso se o byte +0xc9 != 0) e o `1afac0` devolve o tamanho do global (`bytes` do `cuModuleGetGlobal`, conferindo o device pointer — divergiu → 13); os dois têm 0 callers por `call`. No nosso: o loader de globais é o irmão do loader de funções, com os mesmos getters por cima.
601. **Novo (84ª rodada):** os wrappers NvAPI `19a380`/`19a450`/`19a790` (refcount `DAT_1802d5454`, guarda `19a220(0,0)`, resolução preguiçosa via `nvapi_QueryInterface`, hooks antes/depois, sem ponteiro → −3); o loader `19a0c0` (`GetProcAddress(nvapi_QueryInterface)`, `QueryInterface(0xad298d3f)` = init privado, `QueryInterface(0x150e828)` = `NvAPI_Initialize`, hooks `0x33c7358c`/`0x593e8644`, `nvapi_pepQueryInterface` se modo 1, `memset` de 0x3cc0); o guarda `19a220` (flag por índice, `199fd0` no init, `Sleep(100)` ×10 → −1). No nosso: o NvAPI resolvido por `QueryInterface` com os mesmos ids e hooks.
602. **Novo (84ª rodada):** o `0524b0` é o `isTensorCoreGPU()` do Core: `tensorCores` (offset 20 do `NV_GPU_INFO_V2`, 0x20050) != 0 **E** `architecture_id` (offset 4 do `NV_GPU_ARCH_INFO_V2`, 0x20010) >= 0x160 (352, Turing ou mais novo; Volta fica fora); e o `1063d0` casa CUDA→NvAPI pelo par (PCI bus id attr 0x21, PCI device id attr 0x22) e preenche os dois structs nos out-params (sem casar → −11984; falhas → −11985/−12001). No nosso: a checagem de tensor core e o casador por PCI seguem os mesmos números.
603. **Novo (84ª rodada):** o `0bb5b0` é o ctor do Media File IO (mutex +0, `0bb530(+0x50)`, +0x90 = 1, mutex +0x98, `0bb530(+0xe8)`, +0x128 = 1; único caller: a cauda do `0ba830`). No nosso: o init do Media File IO segue a mesma ordem.
604. **Novo (84ª rodada):** o `20a860` é o Create OB Inst (nulo → −41; vídeo já existe → `"Maximum one instance of video output bridge allowed"` e −601; áudio com mais de 2 → `"Maximum <N> instance(s) of audio virtual device output bridge allowed"` e −601; senão `20bcf0` cria, vtable+8 inicializa, `20a510` insere, `20bf20` e `*param_3 = handle`). No nosso: os mesmos limites (1 vídeo, 2 áudios) e o mesmo código −601.
605. **Novo (84ª rodada):** o `033830` é o que a thread 4 do init roda (`72470`, `20f90`, `90f10`/`90dd0` escolhem os 3 callbacks em +0xfc00/+0xfbf0/+0xfbf8, `local_198 = 37a90`, `local_190 = global+0x2a38`, `*(global+0x2ba0) = 2bf70`, config com o gpuIndex de +0xf2e0 e o flag `uVar8`, `7d800(+0x2668, config, 03fdf0, uVar8)`; 5 callers). No nosso: o init assíncrono monta os mesmos callbacks e o mesmo config.
606. **Novo (84ª rodada):** o perf monitor: o `03de50` registra 5 contadores (`"Video Frame Local"`, `"Audio Buffer Mic Local"`, `"Audio Buffer Speaker Local"`, `"Frame Ingest"`, `"Frame Output"`) via `176740` e o `173f40` é o singleton thread-safe (magic statics, `DAT_1802c4e40`, `atexit`; 44 calls em 23 funções). No nosso: os mesmos 5 contadores e o mesmo singleton.
607. **Novo (84ª rodada):** o `175b90` é o Init do perf monitor (flag em +0xa0, ETW tracer 0x198 B com a sessão `"maxine_profiling_session"` e o GUID `{0x881737d3, 0x4a9fe6da, 0xb3269aa6, 0x5a85f454}` em +0x90, System Stats 0x2a8 B via `17b570` em +0x98, `17cac0`; falha → −4) e o `176f80` é o shutdown (`17a5d0`/`17a130` no ETW, `17f110` no stats). No nosso: o perf monitor liga/desliga com os mesmos dois componentes.
608. **Novo (84ª rodada):** o `06cc30` é o init do Core Audio IO (`StopPipeline(0)`, `MapDispatchTable`, `EnumAudioEndpoints` para Spk/Mic com retry em −407, `GetDefaultAudioEndpoint`, `RegisterEventCallback`/`RegisterTelemetryCallback` no tipo 0, `StartPipeline` ×2 a 48000 Hz / 1920 amostras, +0x129 = 1, buffer de 0x1e00 B zerado em +0xf8; único caller: a thread 2 do init). No nosso: o áudio inicia com a mesma ordem e os mesmos números.
609. **Novo (84ª rodada):** o `72d70` é o "Update Single Shm Output Bridge Mode" (loga a config, valida modo 1 / w/h / FPS(N) > 0 / FPS(D), falhou → −40; mudou → escreve a nova + copia a lista de resoluções e chama o `72830`; não mudou → `"Frame geometry unchanged -- skipping blank frame..."` e 0; único caller: o `46db0`). No nosso: a troca de modo do OB segue o mesmo desenho (só republica quando muda).
610. **Novo (84ª rodada):** o `20b960` é o "Set Video Output SHM Data Validity" (flag +4 == 0 → −3; senão `20af90`; só via `jmp` do `72b40`) e o `20b800` é o "OB Push Frame API" (contador com teto 300, log uma só vez, flag +4 == 0 → −3; senão `20add0`; único caller: o `72930`); o `7e880` é só o byte em `obj+0x310` (o "effect handler pronto?", via `jmp` do `90dc0`; vizinhos `7e890`/`7e8d0` getters com mutex e `7e9b0` setter). No nosso: a validade do SHM, o push e o flag de pronto seguem o mesmo desenho.
611. **Novo (84ª rodada):** o fundo do `37a90`: o `1e0990` abre o vídeo (sem callback → −200; aloca o objeto de 0x80 B, `1e0fb0` inicializa, vtable+0x30 dá o start; falhou → −204); o `1df770` carrega a imagem via WIC (`CoCreateInstance` da factory, `CreateDecoderFromFilename` ou `LoadFromMemory`, `GetFrame`, `WICConvertBitmapSource`, EXIF `"/app1/ifd/{ushort=274}"` com flip rotator, `GetSize`, `CopyPixels` w*4 e o callback com os pixels); o `1e0ce0` lê o info (`out[3] = 1`, vtable+0xb0 preenche). No nosso: o fundo de vídeo e de imagem seguem a mesma ordem.
612. **Novo (84ª rodada):** o `1b2e84` é o `free` do CRT (C193: 4.312 calls em 1.286 funções; os 9 do `37a90` são frees de temporárias). No nosso: um só `free` geral, o par do `operator new`.
613. **Novo (84ª rodada):** o mapa de apps do OB Sink é um `unordered_map<std::string, int>` com FNV-1a de 64 bits: o `16c20` insere (nó de 0x38 B `{next, hash, string +0x10, pid +0x30}`, rehash via `4c770`, `out+8` = 1 se inseriu; cheio → `"unordered_map/set too long"`; 21 calls em 3 funções) e o `50790` apaga (achou → 1, não achou → 0; só o `31780`). No nosso: o mapa de apps usa o mesmo hash e o mesmo nó.
614. **Novo (84ª rodada):** o `29d00` reconstrói o vetor de apps em streaming em +0xf900 a partir da lista em +0xf8c8 (sob a trava +0xf968; só o `31780`, antes do `3d9e0(3)`) e o `3d9e0` enfileira um código de estado na fila em +0xfb28 (cap 1000, cheia → descarta sem log; depois `1baeb8(+0xfba8)` notifica; 41 calls em 20 funções + 1 `jmp`). No nosso: o snapshot da lista e a fila de estados seguem a mesma ordem.
615. **Novo (84ª rodada):** o `0408d0` despacha a telemetria de carga alta (só os eventos 0x11/0x12/0x19: `"HighLoadNotifGpuComputeSustained/Immediate"`, `"HighLoadNotifGpuMemorySustained/Immediate"`, `"HighLoadNotifVideoEffectLatency"` se a string é `"video-effects-quality-drop-lowend-GPU"`, senão `"HighLoadNotifAudioEffectLatency"`; percentual de `args[4]` + `DAT_180232040`, `"percent"`/`"none"`; via `041b30`; único caller: o `03fc60`). No nosso: a telemetria de carga alta usa os mesmos nomes e eventos.
616. **Novo (84ª rodada):** o `2042f0` escolhe a fonte de vídeo por índice (sem reader → `2074a0` cria; fora da lista → −40; casa (w, h) com o holder, senão cai para o default 1920×1080; vtable+8 set, vtable+0x10/+0x18 get, copia os campos para o holder, +0x99 = 1; callers: o `1eede8` e o `204c40`). No nosso: a seleção por índice tem o mesmo fallback Full HD.
617. **Novo (85ª rodada):** o `199fd0` é o init de cada índice NvAPI (`LoadLibraryExW("nvapi64.dll" | "nvpowerapi.dll", 0x800)` + `19a0c0`; guarda o handle em `DAT_1802d5498[índice]`; `param_2` só 0/1, senão −3; LoadLibrary falhou → −2; único caller: o `19a220`). No nosso: o init por índice carrega a DLL certa uma só vez.
618. **Novo (85ª rodada):** os `19a520`/`19a5f0` são os thunks `NvAPI_GPU_GetBusId` (0x1be0b8e5) e `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015, tabela pública `docs.rs/nvapi-sys/0.1.3`; C198: a R84 §2.4 errou ao chamar o `19a5f0` de "device id"); os dois só têm 1 caller cada (o `1063d0`). No nosso: os mesmos dois thunks com os mesmos ids.
619. **Novo (85ª rodada):** os `104ce0`/`1049e0`/`104910` são thunks CUDA de resolução preguiçosa via `19d630` (`cuInit`/`cuDeviceGetCount`/`cuDeviceGetAttribute`, magic statics, sem ponteiro → 500); callers: 8 / 3 / 5-em-2. No nosso: o driver CUDA resolvido com preguiça, com o mesmo 500.
620. **Novo (85ª rodada):** os callers do `1063d0` são o `87d60` (leitura de GPU com cache: `tensorCores != 0 E arch >= 0x160`, log `"Detected GPU arch : ... | Number of tensor cores : ..."`) e o `106a80` (candidatos CUDA com tensor core para o OTA, ordena via `105bb0`, log `"Skipping OTA GPU candidate ..."`). No nosso: a leitura com cache e a seleção de candidatos seguem o mesmo teste.
621. **Novo (85ª rodada):** o consumidor da fila é o `32380` (a thread de eventos de sessão: espera em `1bafb8`, tira o código, switch 0–5) e o enum é: 0 → `39240` (se +0xf9ba == 0), 1 → `39100` (se +0xf9b9 == 1), 2 → `29f80` (se +0xf870 == 0), 3 → `29dc0` (se +0xf870 == 1), 4 → start da sessão de speaker (log `"Spkr Session Start called"`, registra `"Audio Buffer Speaker Local"`, +0xf9b8 = 1), 5 → `45a50` (se +0xf9b8 == 1); produtores: 1 em 3 sites, 2 em 13, 3 em 14, 4 em 3, 5 em 3, 0 sem produtor direto. No nosso: a fila de estados com o mesmo enum e os mesmos gates.
622. **Novo (85ª rodada):** a família da condvar é virtual: `1bae6c` (ctor), `1bafb8` (wait, slot +0x00), `1baeb8` (notify, slot +0x10, 57 calls em 42 funções), `1bae5c` (destroy, slot +0x20); o `46760` para a sessão (flag +0xfba0 = 1, `_Cnd_broadcast(+0xfba8)`, join do consumidor, log `"Session handler thread terminated"`, depois `39100`/`29dc0`/`45a50`). No nosso: a condvar com os mesmos 4 métodos e o mesmo stop.
623. **Novo (85ª rodada):** o `1f0a0` é o ctor do objeto global (inicializa a fila +0xfb28, o mutex +0xfb50 tipo 3, a condvar +0xfba8, o flag +0xfba0 = 0, as sentinelas DBL_MAX/−DBL_MAX em +0xfa68..) e o `24290` é o dtor (destrói tudo na ordem inversa, joins das threads +0xf540/+0xf580). No nosso: a fila, o mutex e a condvar nascem e morrem com o global.
624. **Novo (85ª rodada):** o `20bcf0` é a fábrica de bridges (5 tipos: áudio arquivo/virtual, vídeo arquivo/preview/virtual; vídeo virtual 0x1888 B, os outros 0x1868 B; desconhecido → nulo); o `20a510` é o insert do mapa handle→instância (FNV-1a 64, chave de 8 B, nó de 0x28 B; 3 callers); o `20bf20` guarda o handle em +0x1848. No nosso: a fábrica com os mesmos 5 tipos e o mesmo mapa.
625. **Novo (85ª rodada):** o `20af90` é a validade do SHM por dentro (singleton +4 == 0 → −3; `20b1c0`; `__RTDynamicCast` para VideoVirtualDevice — não é → −40 com o log `"handle is not a video virtual device output bridge"`; é → `20c7c0`) e o `20add0` é o push por dentro (contador teto 300, log `"Entered OB Mgr Push Frame"`, `param_3` nulo → −41, copia 0x1840 B do config, casa os 2 primeiros ints ou **−602**, senão vtable+0x10). No nosso: a validade com o mesmo cast e o push com o mesmo portão −602.
626. **Novo (85ª rodada):** o `0bb530` é o init do sub-objeto do Media File IO (lista 0x28 B auto-ligada, `*+0 = 1.0f`); o `7d800` é o reconfigurador da sessão ao vivo (compara resolução/aspecto, reescreve os nós tipo 5, reaplica via `76000`, adia com `"[OFEFCT] Live video processor reconfiguration deferred..."` ou faz o retarget com `"ResolutionRetarget | attempt | status="`; 0x7d800..0x7e100); o `72470` é o thunk do snapshot (`1e0c70(obj+0x58)`); o `20f90` é o ctor do config (+0x1c = 21, +0x20 = 0.5f); o `20e70` é a cópia do config; o `2bf70` é o callback do local processor (se +0xf572 == 0 → `79e80`). No nosso: o reconfigurador com a mesma ordem e os mesmos logs.
627. **Novo (85ª rodada):** o `1e0fb0` é o init do vídeo do fundo (exige os dois ponteiros do struct; copia 4 ints para +0x60..+0x6c; `1e0de0` abre; ok → +0x78 = 1 e 0, senão −200). No nosso: o fundo de vídeo abre com a mesma ordem.
628. **Novo (85ª rodada):** o `1785b0` é o ctor do ETW tracer (GUID + nome da sessão, mutex, 3 listas com 1.0f, `EVENT_TRACE_PROPERTIES` de 0x878 B, `EventRegister`); o `17a5d0` é o start (`ControlTraceA` STOP, `StartTraceA`, `EnableTrace` nível 5; já ativo → −10009, falhou → −10008) e o `17a130` é o stop (handle 0 → −41; senão `_beginthreadex(177900)`, `"Tracing events processed"`). No nosso: o ETW liga/desliga com os mesmos números.
629. **Novo (85ª rodada):** o `17b570` é o ctor do System Stats (nome `"unknown_process"`, 2 vetores de 5 ints); o `17cac0` é o init NVML (`nvmlInit`, casa pciDeviceId/subsystemId, `PdhOpenQueryA`, `GetSystemInfo` → +0x58 = nº de processadores; falha → −10013) e o `17f110` é o start (2 threads `17d5b0`/`17d900`, `"System monitoring started"`). No nosso: o System Stats usa o mesmo NVML + PDH.
630. **Novo (85ª rodada):** o `176740` registra um contador (`1780e0` na lista +0x138 do tracer; só o `03de50`, ×5); o `06ad90`/`06f860` são o grow/resize do vetor de endpoints (0x404 B, capacidade ×1,5) e o `06b460` converte o device ID de wstring para UTF-8. No nosso: o registro de contador e o vetor de endpoints seguem o mesmo desenho.
631. **Novo (85ª rodada):** o `041b30` despacha a telemetria (com sessão → `ITelemetry` vtable+0x10 e 1; sem sessão → lambda + `03db10` e 0; 17 calls em 16 funções). No nosso: a telemetria sai por um só ponto, com os mesmos dois caminhos.
632. **Novo (85ª rodada):** o `470c0` é a tabela de limiares do perf monitor (18× `16c20`, chaves `"perf_monitor_stats_threshold_cpu_mem"` / `"threshold_avg"`); o `1ae570` registra a chave nos dois mapas e propaga para todos os contextos (`EnterCriticalSection` + `SRWLock`, erro → estado 2; só via `jmp` do `19f550`); o `1a1b40()` é o getter do objeto CUDA singleton (47 calls em 42 funções); o `1a1be0` busca o registro por ponteiro (só `1af9c0`/`1afac0`). No nosso: os limiares, o registro de chave e o singleton seguem o mesmo desenho.
633. **Novo (85ª rodada):** os ponteiros para `1af9c0`/`1afac0` não existem em lugar nenhum do DLL (qword no arquivo inteiro = 0, grep no disassembly = só os rótulos, exports = 38 nomes sem os getters) — quem os chama monta o ponteiro em tempo de execução ou chama de outro módulo. No nosso: os getters são chamados por ponteiro, não por `call` direto (registrar o ponto de montagem quando achado).
634. **Novo (86ª rodada):** o `1063d0` casa (bus, slot) dos dois lados: CUDA attr 0x21 (PCI bus ID, 33) e 0x22 (PCI device ID, 34 — "also known as slot") vs NvAPI `GetBusId`/`GetBusSlotId`; sem match → `"No Nvidia GPU found."` e −12000; erros −7600/−12001. No nosso: o mesmo teste (bus, slot) para identificar a GPU.
635. **Novo (86ª rodada):** o `106df0` lê multiprocessadores (attr 0x10) + CC major (0x4b) + minor (0x4c) e devolve bool; único caller: o `106080`. No nosso: o mesmo leitor de capacidades.
636. **Novo (86ª rodada):** o `29f80` é o start da sessão de câmera (`+0xf870 = 1`, carimbo QPC em +0xf878, `2ba40`, registra `"Video Frame Local"`, `"Frame Output"`, `"Frame Ingest"`). No nosso: o start de câmera com os mesmos 3 contadores.
637. **Novo (86ª rodada):** o `29dc0` é o end da sessão de câmera (telemetria `3eac0` em segundos, trava +0xf968, só zera +0xf870 se +0xf8d0 == 0, `2b2e0`, `2ba40` se algum flag). No nosso: o end de câmera com a mesma ordem.
638. **Novo (86ª rodada):** o `39240` é o start da sessão de mic (timer via `1ab70`, callback `LAB_1800395f0`, 200; carimbo +0xf858; log `"MicSessionStart, timer created"`; registra `"Audio Buffer Mic Local"`, +0xf9b9 = 1). No nosso: o start de mic com o mesmo timer.
639. **Novo (86ª rodada):** o `39100` é o end da sessão de mic (telemetria `41480`, `2b2e0(1)`, `2ba40` se algum flag, +0xf9b9 = 0). No nosso: o end de mic com a mesma ordem.
640. **Novo (86ª rodada):** o `45a50` é o end da sessão de speaker (telemetria `43920`, `2b2e0`, `2ba40` se algum flag, +0xf9b8 = 0). No nosso: o end de speaker com a mesma ordem.
641. **Novo (86ª rodada):** o produtor do código 0 são os 3 setters do State Manager (`61ef7`/`62557`/`62d4b`: limpam `+0xf9ba = 0` ANTES de enfileirar 0); o site do código 1 (`61b13`/`62173`/`62954`) põe `+0xf9ba = 1` DEPOIS de enfileirar 1; o `+0xf9ba` é o supressor de start obsoleto (o consumidor só chama o `39240` se for 0); o `31ea3` enfileira 2, não 0; o `30550` repassa 0 por tail-jmp do `29460`. No nosso: o mesmo supressor de start obsoleto.
642. **Novo (86ª rodada):** os 5 ctors de bridge são só setters de vtable (AudioFile `0x180265060`, AudioVirtual `0x180265160`, VideoFile `0x1802652e0`, VideoPreview `0x1802653e0`, VideoVirtual `0x180264ea8` + zera os 0x20 B do SHM); cada vtable tem 3 entradas (dtor, Initialize, PushFrame); o `20c8c0` (Initialize do AudioFile) copia 0x1840 B do config e põe `+0x1850 = 1` (o flag "inicializado"). No nosso: os mesmos 5 ctors e o mesmo flag.
643. **Novo (86ª rodada):** o `20b1c0` valida o handle por FNV-1a 64 (0 se está no mapa, −4 se não; 3 callers); o `20c7c0` exige `+0x1850` e o SHM e dá tail-jump para o `212c30`, que escreve o modo sob mutex em `shmObj+0x3184` (e `ptr+0x18c4`); o `20b619` é o "Destroy OB Inst" (valida, apaga via `20b2b0`, 0) e o `20b430` é o provável wrapper CreateOutputBridge. No nosso: a validação, a validade do SHM e o destroy com o mesmo desenho.
644. **Novo (86ª rodada):** o `76bc0` é o copy-ctor do config e o `77c80` o copy-assign; o `76000` é um insert de `unordered_map` (chave = tipo do nó, nó de 0x2d0 B, FNV-1a 64 — C200); o `115310` é o wrapper do retarget (`76bc0` → `12cd70` → `22260`); o `79e80` é o portão do apply assíncrono (se +0x28b == 0 e +0x48 > 0 → `115300`, senão −7509). No nosso: o reconfigurador insere os nós no mapa e o apply passa pelo mesmo portão.
645. **Novo (86ª rodada):** o `1e0de0` abre o vídeo de fundo via Media Foundation (QueryInterface com o GUID `IID_IMFMediaSource` `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`; falha → E_FAIL; ok → 0, senão −200). No nosso: o fundo de vídeo abre como fonte Media Foundation.
646. **Novo (86ª rodada):** o `1780e0` é o insert do mapa de contadores do ETW (FNV-1a 64, nó de 0x30 B, rehash via `17b2f0`); o `17a290` é o wrapper com lock; o `176740` é só um thunk para o `17a290` (C201). No nosso: o registro de contador com o mesmo wrapper.
647. **Novo (86ª rodada):** o `17c8a0` lê o nome do processo (`GetCurrentProcess` + `1b4286`, apara `\/`, falhou → `"unknown_process"`) e o `17d080` carrega o `nvml.dll` em duas tentativas (System32, depois `%ProgramW6432%\NVIDIA Corporation\NVSMI\`; ok → 0, falhou → −10, ExpandEnvironmentStrings falhou → −52). No nosso: o mesmo nome de processo e o mesmo loader em duas tentativas.
648. **Novo (86ª rodada):** o `17d5b0` é a thread de CPU+bateria (0,5 s): `PdhAddCounter("\Processor(_Total)\% Processor Time")`, `GetSystemPowerStatus` → +0xf9..+0xfd, contador atômico de falhas com teto 10 (log `"Battery monitoring failed"` uma só vez), CPU % double em +0x18. No nosso: a mesma amostragem de CPU+bateria.
649. **Novo (86ª rodada):** o `17d900` é a thread de GPU: casa o nome via NvAPI, lê o estado de energia (byte +0x24 do struct ver 0x20034): 1 = acordada (NVML: util, clocks, power; log `"Cached max SM clock for GPU compute usage scaling: ..."`), 0 = GOLD sleep (log uma vez, zera os campos, dorme 2 s), 2 = GC6 deep sleep (idem), outro = `"GPU is in unknown state..."`; cada falha tem seu par de contadores atômicos com teto 10. No nosso: a mesma máquina de estados GOLD/GC6/acordada.
650. **Novo (86ª rodada):** o `177900` é a thread de eventos ETW (`EVENT_TRACE_LOGFILE` de 0x1c0 B, `+0x4c = 0x10000100`, callback `177560`, `OpenTraceW`/`ProcessTrace`/`CloseTrace`, logs `"OpenTrace failed with error: "` e `"ProcessTrace failed with error: "`); o ponteiro das props do ETW fica em +0x90 nos dois lugares (O85-9 resolvido). No nosso: o mesmo processamento de eventos ETW.
651. **Novo (86ª rodada):** o callback do once-init `1a08c0` É uma função de verdade (C199: `sub rsp,0x28; call 1b0cc0; new(0xd0); call 19f890; [DAT_1802d9208]=rax; jmp 1b31f4`); o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2); há uma função irmã em `1a1c50` (callback `19fec0`, flag `2dadc0`). No nosso: o singleton CUDA com o mesmo once-init.
652. **Novo (86ª rodada):** o `03db10` é o guarda/enfileira do ring de telemetria (`+0xf798` != 0 → enfileira o `std::function` no ring +0xf720, slots de 0x40 B; senão invoca na hora; 2 callers: `041b30` e `5a640`). No nosso: a telemetria sem sessão vai para o mesmo ring.
653. **Novo (86ª rodada):** as 18 chaves do `470c0` (6 métricas × 3 estatísticas): cpu_usage 10/30/60, cpu_mem 800/1000/1200, gpu_usage 20/40/60, gpu_mem 600/800/1000, power_usage 30/60/100, power_state 2/4/6; chave = base + sufixo sem separador (`"...usagethreshold_min"`); valor em `nó+0x30` após cada `16c20`. No nosso: a mesma tabela de limiares.
654. **Novo (86ª rodada):** os ponteiros para `1af9c0`/`1afac0` continuam sem referência estática (qword no DLL inteiro = 0 para `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0`); o `1a08c0` só é alcançado pelo `lea` no `1a1b40` e o `19f890` só pelo `1a08c0`. No nosso: os getters são chamados por ponteiro montado em tempo de execução.
655. **Novo (87ª rodada):** os helpers `2ba40`/`2b2e0` ligam/desligam o monitor de perf sob o mutex `+0xf9f0`, com a máquina de estados `+0xf9e9` (sessão offline ativa — enable/disable são no-op enquanto 1), `+0xf9e8` (monitor rodando) e `+0xf9d0` (parada). No nosso: o mesmo trio de flags, com o enable sendo no-op durante a janela offline.
656. **Novo (87ª rodada):** o `45cb0`/`45e80` são o start/stop da thread de telemetria (`_beginthreadex` com o proc `16610` e o arg `{2e520(), 2a620}`; handle em `+0xf9d8`, tid em `+0xf9e0`); start duplo → `terminate()`, stop de dentro da própria thread → `abort(5)`. No nosso: o mesmo desenho, com o start duplo tratado como erro em vez de fatal.
657. **Novo (87ª rodada):** o `403a0` manda o evento de telemetria (snapshot via `173f40`/`173b10`, 5 structs de métrica, lambda `std::function` → `41b30`); os nomes das métricas NÃO foram resolvidos (os estáticos são tabelas numéricas — precisam do `2c720`/`173b10`, R88). No nosso: o evento carrega as 5 métricas com nome explícito desde o início.
658. **Novo (87ª rodada):** o `29620`/`2bbb0` são o Begin/End da janela offline de perf (`+0xf9e9 = 1` no Begin; no End, se `sentTelemetry` o snapshot vai para `+0xfa70..+0xfaf0` e `+0xfb10 = 1`; se algum flag de sessão ao vivo, o monitor volta). No nosso: a janela offline é um modo do mesmo monitor, não um segundo monitor.
659. **Novo (87ª rodada):** o `20b619` (Destroy OB Inst) NÃO tem portão `singleton+4 == 0` (CORREÇÃO C202 — a R86 errou): handle nulo → −41, senão `20b1c0` valida, `20b2b0` apaga; 0 callers por `call`/`jmp`. No nosso: o destroy valida só o handle, sem portão de inicializado.
660. **Novo (87ª rodada):** o `20b430` é o Create OB Inst API (portão `singleton+4 == 0` → −3, senão `20a860`; único caller: o `72600`); o `20a860` por dentro conta os bridges existentes e impõe **máximo 1 bridge de vídeo e máximo 2 de áudio virtual** ("Maximum one instance of video output bridge allowed" / "Maximum <n> instance(s) of audio virtual device output bridge allowed"), depois `20bcf0` (fábrica), Initialize via vtable `+0x8`, insert via `20a510`. No nosso: o mesmo limite (1 saída de vídeo, 2 de áudio virtual) desde o Create.
661. **Novo (87ª rodada):** o `72600` é o Create VCam Output Bridge (chama o `20b6d0`, monta o config 3840x2160 com 2000/5000, chama o `20b430`; sucesso → param+0xc = 0xf00, +0x10 = 0x870; depois aloca `(param+0x14>>3)*0x7e9000` bytes zerados). No nosso: a criação da câmera virtual monta o config 3840x2160 antes de chamar o Create.
662. **Novo (87ª rodada):** o `20b6d0` é o Initialize OB Mgr API (param nulo → −41; senão `20acd0` e `singleton+4 = 1` — o flag que o `20b430` testa). No nosso: o Initialize do gerenciador é o único lugar que liga o flag de inicializado.
663. **Novo (87ª rodada):** os Initialize dos bridges (AudioFile `20c8c0`, VideoFile `20ce90`, VideoPreview `20d0b0`, AudioVirtual `20cae0`) copiam 0x1840 B do config via `20bf30` e põem `+0x1850 = 1` (nulo → −41); o AudioVirtual exige config+0x18 (tipo de pipeline de áudio) 1 ou 2, senão `"Invalid audio pipeline type"` + −603. No nosso: o mesmo flag +0x1850 e a mesma validação do tipo de pipeline de áudio.
664. **Novo (87ª rodada):** o Initialize VideoVirtual `20c050` valida o config ([0] == 2, [1] == 1, largura/altura > 0, formato 1..32) e varre a tabela de **12 resoluções** (3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360); sem match → `"Unsupported resolution for Video Virtual Device Output Bridge Initialize"` + −605; dims inválidas → −40; match → `20bf30` + SHM (malloc 0x3b30, `20f160`, troca em obj+0x1858 via `2102a0`/`211200`). No nosso: a mesma tabela de 12 resoluções, com 640x480 como a menor útil.
665. **Novo (87ª rodada):** os PushFrame AudioFile `20c970` / VideoFile `20cf40` / VideoPreview `20d160` são **stubs** (só logam, 0 se frame != NULL senão −41); o PushFrame AudioVirtual `20cbf0` só valida o tipo (frame+0x30 vs config+0x18 → mismatch −604; fora de 1..2 → −603) e não escreve áudio em SHM. No nosso: os pushes de arquivo/preview também são stubs no início; o de áudio virtual valida o tipo antes de qualquer escrita.
666. **Novo (87ª rodada):** o PushFrame VideoVirtual `20c5a0` conta os frames (globais `2dc368`/`2dc36c`, volta em 300), loga o primeiro frame, chama o medidor de fps `20c2d0`, valida o SHM via `212130` (trava shm+0x31a0; pronto se `shm+0x3198 != NULL` E `*(ptr+0x18c4) == 1`) e, se não pronto, põe validade 1 via `212c30`; copia 0x181c B do frame, compara 6 ints com SHM+0x18e0..+0x18f4 e reconfigura via `2139c0` se mudou, depois escreve via `213b80`. O `20c2d0` mede o fps a cada 150 quadros (`150.0 / ((agora − +0x1870) / 1e6 / 1000.0)`). No nosso: o mesmo ciclo (validar SHM → comparar dims → reconfigurar se mudou → escrever) e o medidor de fps de 150 quadros.
667. **Novo (87ª rodada):** o ctor `19f890` do singleton CUDA (208 B: zera os campos, `+0xb8 = −1`, mutexes em +0x48/+0x68 via `1b0be0`, `1b0bf0` no global `0x1802dad98`); único caller: o callback do once-init `1a08c0`. No nosso: o singleton CUDA é um objeto de 208 B com dois mutexes e o campo de erro em +0x74.
668. **Novo (87ª rodada):** o `1b31f4` é o wrapper do `atexit` (`1b31b8` = `_onexit`: NULL → −1, não-nulo → 0; 32 calls + 95 jmps em 65 funções — registra os destrutores de todos os singletons). No nosso: um único registrador de destrutores para todos os singletons.
669. **Novo (87ª rodada):** o `1ae950` é o destrutor do singleton CUDA (trava o global `2ad6e0`, `19f9f0` limpa 0x40 entradas de contextos CU via `1b0da0`/`1b0c10`/`90230`, operator delete, ptr = 0); 0 callers por `call` — só o registro no `1a08c0`. No nosso: o destrutor limpa os contextos CU em loop antes de liberar o objeto.
670. **Novo (87ª rodada):** a irmã `1a1c50` é o getter com a máquina de estados `+0x70` (0 = não-inicializado, 1 = OK, 2 = falhou) e o último erro em `+0x74`; o callback `19fec0` faz once-init do singleton CUDA, chama o `1adda0` (carrega o driver) e o `1adb60` (vtable +0x10/+0x30 do driver), e trava o estado com `lock cmpxchg`; o `1a0230` é o caminho de sucesso (trava o mutex +0x48, limpa os arrays +0x28/+0x30/+0x38/+0x40). No nosso: o getter do singleton devolve o erro guardado quando o estado é 2.
671. **Novo (87ª rodada):** o `1a1c90` é o loader preguiçoso de função CUDA (`GetProcAddress` com `"cuGetProcAddress_v2"`, resultado no global `0x1802d9840`); o `1adda0` carrega o driver CUDA; o `1adb60` aloca 0x208 B e chama a vtable +0x10 comparando com 0x1e7; o `1adf70` resolve símbolos via `1df1aa`/`1df180` e chama pelo ponteiro na IAT `2da608` com a tabela de dados em `0x180252fb0` (não é string — não interpretada). No nosso: o loader de função CUDA é preguiçoso e guarda o ponteiro num global.
672. **Novo (87ª rodada):** o `177560` é um thunk de 13 bytes para o callback de verdade `179170` (record+0x68 = UserData = tracer); o `179170` faz hash FNV-1a 64 do nome do provider, lookup no mapa tracer+0x150, e despacha por record+0x100: 0 = stop (duração por QPC com a mágica `0x346dc5d63886594b>>11`), 1 = start (registro de 0xa0 B, mapa tracer+0xb8, ring buffer +0x38/+0x50/+0x58). No nosso: o callback ETW é um thunk fino para um despachante com hash do provider e start/stop por id.
673. **Novo (87ª rodada):** a cauda do `470c0` lê o `global_config.json` via `19aec0` e sobrescreve os 18 limiares padrão com `"perf_monitor_stats_threshold"` (`threshold_min/avg/max` por base via `27060`), lê `"perf_monitor_enable_process_stats"` → `"value"`, registra o mapa de limiares via `176f30` e os 5 contadores (Frame-Ingest, Frame-Output, Video-Frame-Local, Audio-Buffer-Mic-Local, Audio-Buffer-Speaker-Local) com valor 0 no mapa +0xf250. No nosso: os limiares padrão são sobrescritos pelo config, nunca o contrário.
674. **Novo (87ª rodada):** o caminho "acordada" do `17d900` mapeado campo a campo no NVML: util.gpu → +0x230; max SM clock → +0x240 (cache, log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`); cur SM clock → +0x244; gpu_compute = (cur/max)*util.gpu clamp [0,100] → +0x238 (fora do intervalo → log uma vez, teto 60; falha de clock → fallback cru util.gpu); power mW/1000 → +0x248 (NOT_SUPPORTED → `+0x2a2 = 0` e log `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`); P-state → +0x250; mem.used → +0x258, mem.total>>20 → +0x260; históricos em vetores (+0x68 memória, +0x80 gpu_compute, teto +0xa0 entradas); a cada 5 s chama o `17bb80`; per-processo via `nvmlDeviceGetProcessUtilization` (smUtil → +0x280, mem% → +0x288, +0x290, +0x298; não achou → −1.0). No nosso: a mesma fórmula (cur/max)*util com clamp [0,100] e o mesmo fallback cru.
675. **Novo (87ª rodada):** o `1df4c0` é o callback de notificação do leitor de vídeo (thunk para `1df4f0`, log `"[VIDSRC] device notification from video file reader: <int>"`; 0 callers — só o ponteiro na struct do `1e0de0`); o `12cd70` é o retarget de resolução de verdade (QPC→ns, dims zero → `"Resolution retarget rejected invalid dimensions"` + −7509; trava obj+0x8a8, flag obj+0x101 = 1, prepara +0x138/+0x188/+0x1d8/+0x228, `12a540`/`76bc0`/`122460`/`12ec50`, `"Resolution retarget completed, but BG replacement rebind failed | status="`, `78d00`/`264d0`/`121d30`/`25bb0` (separador `"x"`), log `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`, segunda fase com loop via `1286a0` em obj+0x618; único caller: o `115310`). No nosso: o retarget valida as dims antes de travar e mede o tempo das duas fases.
676. **Novo (87ª rodada):** o `79ea0` é o PushVideoFrameOffline (obj+0x338 == 0 → `"offline video processor not initialized; dropping frame"` + −4, senão tail-call `115300`; callers `2bff0`, `38ff0`); o `79f80` é o ResumeLiveProcessors (trava obj+0x238, copia os nós via `75f40`, chama o `7ba20`; único caller: `3e180`); o `7ba20` é o BackgroundSourceSwap (procura nó tipo == 2 senão −40; loader ao vivo nulo → −7503; snapshot de 2 blocos, chama a vtable do loader, `115500`/`1155f0` com rollback no prepare falho, logs de commit com generation/media/effectCount); **o ring de telemetria +0xf720 NÃO tem dreno dentro da DLL** — o `22600` é o destrutor do ring (destrói cada `std::function` via vtable+0x20 SEM invocar; 11 calls em 4 funções), a thread `2a620` nunca toca no ring (loop, `1764b0` a cada 10 iterações, dorme 50 ms), e o `41b30` tem dois caminhos: sessão inativa → enfileira via `03db10`; sessão ativa → invoca o callback em +0xf7a0 na hora e retorna 1. No nosso: o ring de telemetria precisa de um consumidor explícito — não deixar a fila só ser drenada na destruição.
677. **Novo (88ª rodada):** o ring de telemetria tem consumidor — o dreno é uma só vez no init (`347e0`: `2a520` + `"Draining N event(s) queued during telemetry init"` + invoca cada função) e depois o ring é desviado para o caminho síncrono (+0xf7a0) quando +0xf700 != 0. No nosso: o mesmo desenho — a fila só existe na janela de init, depois tudo é direto.
678. **Novo (88ª rodada):** o `2a520` é o "take" do ring (swap dos 5 qwords sob o mutex +0xf748, +0xf798 = 0; o `2a581` é só o meio da função — C205). No nosso: o take sob mutex, sem invocar as funções.
679. **Novo (88ª rodada):** o `344c0` é o InitTelemetry com o portão TensorCore (`4a840`/`524b0` — falhou → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + −7512) e a thread de init (tid já setado → `terminate()`). No nosso: o portão vira checagem de capacidade (CPU/DirectML) sem fatal.
680. **Novo (88ª rodada):** o `32380` é a thread de eventos de sessão com a fila de códigos u32 (4 por qword, capacidade +0xfb38, índice +0xfb40, contagem +0xfb48) e o despacho 0–5 (mic start/end, câmera start/end, speaker start/end, com os gates +0xf9ba/+0xf9b9/+0xf870/+0xf9b8). No nosso: a mesma fila de eventos de sessão.
681. **Novo (88ª rodada):** o `292e0` entrega o consentimento pendente ao SDK (vtable+0x40 com o int em +0xf848, +0xf84c = 0, log `"Telemetry consent has been set to: "`). No nosso: o consentimento é um flag que só é entregue quando o backend existe.
682. **Novo (88ª rodada):** o `41d10` manda o crash da sessão anterior (JSON com timestamp/appVersion/exceptionCode/faultingModule/moduleVersion/faultOffset/source=`"windows-error-reporting"`, anexo `"crash_summary.json"` com content-type `"application/json"`, vtable+0xa8; falha → `"Crash feedback upload failed; record left unreported for the next launch"`). No nosso: o mesmo relatório de crash, sem SDK — log local + arquivo.
683. **Novo (88ª rodada):** o `44260` manda o evento system info (GPUs via `2e070`, driver Major.Minor via `19aa20`, OS via RtlGetVersion, vtable+0x148, log `"System info event sent | activeGPU: ... | gpuCount: ... | driver: ... | os: ..."`). No nosso: o mesmo evento, com a versão do Windows e a lista de GPUs.
684. **Novo (88ª rodada):** o `1ad00` é o loader genérico do SDK (aloca 0x128 B, 3 strings: caminho da DLL, config, app; chama o `0ef0e0`). No nosso: o loader de backend com o mesmo trio.
685. **Novo (88ª rodada):** as métricas do `403a0` são posicionais — 5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6, `"NA"` quando count == 0; o nome vive no lambda interno ou no SDK. No nosso: as métricas são posicionais por índice, sem depender de nome.
686. **Novo (88ª rodada):** o `173b10` é o snapshot-e-reset (5 structs de 0x20 B em stats+0x158/+0x178/+0x198/+0x1b8/+0x1d8, reset para {DBL_MAX, −DBL_MAX, 0, 0}). No nosso: o mesmo snapshot com reset.
687. **Novo (88ª rodada):** o `1eb00` copia 16 × 0x20 B via `5a50` — o snapshot tem 16 slots, dos quais 5 são formatados. No nosso: o snapshot tem slots de sobra para métricas futuras.
688. **Novo (88ª rodada):** o `75960` é o `std::vector<float>::insert` genérico (crescimento 1.5×). No nosso: o histórico usa o mesmo crescimento.
689. **Novo (88ª rodada):** o `1a0230` libera os contextos CUDA em cache (2 arrays, +0x28 e +0x40, com o `1b2cf0` por entrada no #1). No nosso: a limpeza de cache de contexto segue o mesmo desenho.
690. **Novo (88ª rodada):** o `19f950` trava a critical section global `2dad98` (thunk para KERNEL32!EnterCriticalSection). No nosso: o mesmo guarda global.
691. **Novo (88ª rodada):** as IATs do `1adda0` são LoadLibraryExA (`2293e8`) e FreeLibrary (`229240`). No nosso: o carregamento do driver é explícito e pareado.
692. **Novo (88ª rodada):** a tabela `0x180252fb0` é um blob binário em `.rdata`, não uma string (C207). No nosso: tabelas de dados ficam em `.rdata`, separadas das strings.
693. **Novo (88ª rodada):** o loop do meio do `12cd70` itera os 4 sub-objetos via `12a540` até −1; o `1286a0` NÃO é chamado por ele (C204). No nosso: o retarget itera os sub-objetos até o sentinela.
694. **Novo (88ª rodada):** o `20a860` impõe no máximo 1 bridge de vídeo e 2 de áudio virtual (−601), com o quirk de retornar 0 no `"Failed to create output bridge instance"`. No nosso: os mesmos limites, sem o quirk (retornar o erro).
695. **Novo (88ª rodada):** o log `"Failed to read config of global_config.json"` é `[CLDCFG]` linha 7227 (fragmento em `0x180219bd0`); o `500c0` é só um predicado. No nosso: o log de config usa o prefixo do módulo.
696. **Novo (88ª rodada):** a sequência COM do `1e0de0` (MFCreateSourceResolver → CreateObjectFromURL com MF_RESOLUTION_MEDIASOURCE → QI IID_IMFMediaSource → CreatePresentationDescriptor → callback `1df4c0` numa struct de 0x28 B). No nosso: o fundo de vídeo usa Media Foundation com a mesma sequência.
697. **Novo (88ª rodada):** o struct de power ver 0x20034 (byte +0x24: 1 acordada, 0 GOLD, 2 GC6) é lido pela NvAPI de ID `0x019185BE` (nome não confirmado — C208); o `19a6c0` é o `NvAPI_GPU_GetFullName` (`0xCEEE8E9F`). No nosso: o estado de energia da GPU é lido antes de qualquer query NVML.
698. **Novo (88ª rodada):** o quirk ×1000.0 — EWMA com decaimento 0.9 nos históricos de memória e compute, ratio = média/total_MiB, limiar 0.9, throttle de 60 s compartilhado entre os dois alertas; o alerta de memória dispara a cada 60 s. No nosso: a média ponderada usa decaimento 0.9 e o alerta tem throttle — sem o ×1000 (unidades certas desde o início).
699. **Novo (89ª rodada):** `0xD8265D24` = `NvAPI_GPU_GetArchInfo` (confirmado na tabela pública, 3.626.392.868); o struct é o `NV_GPU_ARCH_INFO_V2` (16 B, +0x4 = `architecture_id`); o limiar 0x160 é o TU100 = Turing. No nosso: a checagem de capacidade lê a arquitetura da GPU pelo mesmo campo.
700. **Novo (89ª rodada):** `0xAFD1B02C` = `NvAPI_GPU_GetGPUInfo` (identificado por unicidade estrutural: `NV_GPU_INFO_V2`, 80 B, ver 2, +0x14 = `tensorCores`); o ID pertence ao wrapper `19a790`, não à cauda do `19a6c0` (C209). No nosso: a contagem de unidades de aceleração é lida num struct próprio, separado da arquitetura.
701. **Novo (89ª rodada):** `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs` (confirmado na tabela pública, 3.853.292.063). No nosso: a enumeração de GPUs é o primeiro passo de qualquer checagem de capacidade.
702. **Novo (89ª rodada):** o `0x019185BE` (power, 26.314.174) continua sem nome — não está no enum de 576 variantes e o `NV_GPU_DYNAMIC_PWR_INFO` não existe na referência pública (C208 continua válido). No nosso: o estado de energia é lido por uma função sem nome público — registrar só o ID e o comportamento.
703. **Novo (89ª rodada):** o dispatch do byte +0x24 do struct de power: 1 acordada → +0x210 = 1; 0 GOLD → +0x210 = 2; 2 GC6 → +0x210 = **3**; outro unknown → +0x210 = **0**; GOLD e GC6 zeram 4 campos, põem P-state 0x20 e dormem 2 s; unknown não zera nem dorme. Contadores atômicos com teto 10 por estado. No nosso: o estado de energia da GPU vira um enum de 4 valores (acordada/GOLD/GC6/unknown) com o mesmo mapeamento.
704. **Novo (89ª rodada):** a cadeia NVML após o estado (`nvmlDeviceGetDisplayActive` → `nvmlDeviceGetUtilizationRates` → `nvmlDeviceGetMaxClockInfo`, cache em stats+0x240), com os logs de falha das linhas 534 e 542. No nosso: a mesma ordem — display ativo, utilização, clock máximo — com log em cada falha.
705. **Novo (89ª rodada):** o alerta de compute é o evento tipo **17** (fração = média/100.0 >= 0.9, throttle de 60 s, flag +0xf8), template `"Warning: GPU load very high. Consider disabling some effects or closing some apps."` (82 chars), flag +0x2a1 = 1, log linha 209; a limpeza é o evento tipo **22** (valor 0), +0x2a1 = 0, log linha 214. No nosso: o alerta de carga tem evento de disparo e evento de limpeza, com flag de estado.
706. **Novo (89ª rodada):** o alerta de memória é o evento tipo **18**, template `"Warning: GPU memory usage very high. Consider disabling some effects or closing some apps."` (90 chars), percent = ratio × 100.0, log linha 198 — e **não tem** evento de limpeza nem flag (assimetria com o compute). No nosso: o alerta de memória dispara sem avisar a volta ao normal — registrar a assimetria como decisão, não como esquecimento.
707. **Novo (89ª rodada):** a EWMA com decaimento 0.9 (peso inicial 1.0, ×0.9 por passo, do fim para o começo — a amostra mais nova pesa mais); prefixo de log `"[PRFMON] "`. No nosso: a média ponderada usa decaimento 0.9 com a amostra mais nova primeiro.
708. **Novo (89ª rodada):** NÃO existem nomes de métricas — o evento de telemetria se chama literalmente `"undefined"` e o que o SDK recebe é um array posicional de 16 strings. No nosso: as métricas são posicionais por índice, sem depender de nome — definitivo.
709. **Novo (89ª rodada):** a estrutura exata do `403a0` (5 structs de métrica em rbp+0x170..0x1f0, 5× `2c720` com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6; mapeamento stats → slots: +0x158 → 3,4,5; +0x178 → 0,1,2; +0x198 → 6,7,8; +0x1b8 → 10,11,12; +0x1d8 → 13,14,15; slot 9 = a string do int). No nosso: o mesmo mapeamento posicional, com o slot 9 reservado para o identificador.
710. **Novo (89ª rodada):** os 16 slots são 16 `std::string`, não structs de métrica (C210); `1eb00` copia 16×0x20 B, `1e6e0` move 16×0x20 B esvaziando a origem; `2c720` formata min/max/avg com `"%f"` ou `"NA"` quando count == 0; `173b10` é o snapshot-e-reset. No nosso: o snapshot tem dois arrays separados — 5 structs de doubles e 16 strings formatadas.
711. **Novo (89ª rodada):** a cadeia de invocação dos lambdas (vftables `0x180231a88` e `0x180231c48`, `4c2c0` trava +0xf7a8 e invoca o callable capturado via vtable+0x10, `4c3b0` = `28b40`). No nosso: o enfileirador de telemetria usa o mesmo desenho de vtable (cópia/invoke/destroy).
712. **Novo (89ª rodada):** a `1a0490` é um HMAC-SHA1 truncado para 16 bytes (deriva S-box de 4 tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0`, depois HMAC com ipad 0x36/opad 0x5c, helpers `19ffb0`/`1a0130`/`19ff40`); o único caller (`0x1801ae013`) é uma verificação de hash (XOR-fold dos 16 bytes, erro 103 se não bater). No nosso: a verificação de integridade usa HMAC truncado com o mesmo desenho — sem copiar as tabelas deles.
713. **Novo (89ª rodada):** o `4a840` é o portão de versão do driver (mínimo 57261 = 572.61, falha → −54, erro −6 → −11904) — NÃO é o portão TensorCore (C211). No nosso: a versão mínima do driver é um portão separado do portão de capacidade.
714. **Novo (89ª rodada):** o `524b0` é o portão TensorCore de verdade — checagem dupla: `architecture_id` >= 0x160 (Turing+) **E** `tensorCores` (+0x14 do `NV_GPU_INFO_V2`) != 0; falha do `19a790` passa para a próxima GPU. No nosso: a checagem de capacidade é dupla — família da arquitetura E contagem real de unidades.
715. **Novo (89ª rodada):** `16269` = `MFRequireProtectedEnvironment` (retorno 0 → E_FAIL, o leitor recusa conteúdo DRM), `16275` = `MFCreateSourceResolver`, `1f16e0` = fábrica do `SourceReaderCallback` (0x1a0 B, logs `"[VIDSRC] Invalid capture pointer"` e `"[VIDSRC] Failed to allocate source reader callback"`). No nosso: o leitor de vídeo recusa conteúdo protegido e a fábrica do callback tem os mesmos dois erros.
716. **Novo (89ª rodada):** o `0ef0e0` é o loader de verdade do SDK (`GetProcAddress(hModule, "InitializeTelemetryStandalone_2")`, fonte `nv_maxine_client_telemetry.cpp` linha 2131, `m_subscribe` via param_1[`0x20`]). No nosso: o loader de backend resolve a função de init por nome e registra o subscribe.
717. **Novo (89ª rodada):** o `4bcd0` é a fábrica do `std::function` do lambda `e7c25a2d` (aloca 0x208, vftable `0x180231c48`, `1eb00(+8, param_1+8)`); o `403a0` monta o mesmo lambda inline. No nosso: a fábrica do callable de telemetria é separada do ponto que monta o lambda inline.
718. **Novo (89ª rodada):** quem limpa +0xf700 é o `46760` (`ShutdownTelemetry`): join da thread de init, broadcast na condvar, join da thread de sessão, fim da câmera (`29dc0`) e do speaker (`45a50`), depois LOCK e +0xf700 = 0; o dtor `24290` NÃO toca o flag; o `347e0` põe +0xf700 = 1 via `xchg`. No nosso: o shutdown tem a mesma ordem — threads, dispositivos, flag por último sob lock.
719. **Novo (89ª rodada):** os nomes dos eventos dos 18 callers do `5a640` — amostrados 2 de 18: `"CamAsl"` e `"CamAutoframe"`; faltam 16. No nosso: os nomes de eventos de telemetria são literais curtos com o prefixo `Cam`.
720. **Novo (89ª rodada):** a armadilha de endereços — VA = `0x180000000` + RVA, RVA de 5 dígitos precisa de zero à esquerda (`1e6e0` = `0x18001e6e0`, não `0x1801e6e0`); o helper `/tmp/xdis.py` foi corrigido. No nosso: nada — é regra de trabalho, não de código.
721. **Novo (89ª rodada):** os decimais corretos dos IDs NvAPI (verificados por python): `0xD8265D24` = 3.626.392.868, `0xAFD1B02C` = 2.949.754.924, `0x019185BE` = 26.314.174, `0xE5AC921F` = 3.853.292.063, `0xCEEE8E9F` = 3.471.740.575. No nosso: nada — é registro, não código.
722. **Novo (90ª rodada):** o `0x019185BE` (power) continua sem nome depois de 3 fontes públicas novas — `nvapi_interface.h` (ramo `sdk`, 485 funções) contém `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed`, que descarta essa função; o `FunctionId.cs` do NvAPIWrapper (682 entradas) contém `NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957`, que descarta a identidade Coproc; busca web sem nome. No nosso: nada — é registro, não código.
723. **Novo (90ª rodada):** o wrapper `19a2b0` é uma chamada NvAPI com rastreio — pré-hook `0x33C7358C`, pós-hook `0x593E8644` (dois IDs sem nome); único caller `17da9c` dentro do `17d900`; o init `19a0c0` resolve `NvAPI_Initialize = 0x150E828` mais uma variante de init de 1 argumento `0x0AD298D3F` (sem nome). No nosso: o wrapper de chamada de driver tem ganchos de antes e depois — registrar os três IDs sem nome como pendência.
724. **Novo (90ª rodada):** o `17d900` completo — GPU casada por nome (`19a380` enumera, `19a6c0` GetFullName, compara com `param_1+0x10c`, handle → `+0x218`, logs 494/497), depois DisplayActive (log 534) → UtilizationRates (log 542) → MaxClockInfo SM tipo 1, cache em `+0x240`, log linha 555 "Cached max SM clock for GPU compute usage scaling: … MHz". No nosso: o monitor casa a GPU pelo nome antes de abrir a cadeia NVML, e guarda o clock máximo em cache.
725. **Novo (90ª rodada):** compute = (clock atual / clock máx) × util bruta, clamp [0,100.0], log linha 573 (único log com cap 60, não 10); fallback para util bruta, log 579. No nosso: a carga ponderada pelo clock é o número que alimenta o alerta — não a util bruta.
726. **Novo (90ª rodada):** PowerUsage só se `+0x2a2` (mW/1000.0, erro 3 desliga + log 589, erros 0x15/999 silenciosos 0, outro → log 597); PerformanceState → `+0x250` (log 607); MemoryInfo (usado → `+0x258`, total MB → `+0x260`); utilização por processo do próprio PID → `+0x280` smUtil, `+0x288` memUtil MB, `+0x290` encUtil, `+0x298` decUtil (PID não achado → 0; falha → −1.0); sleep de 1 s por iteração, loop enquanto `+0x20` != 0. No nosso: o monitor lê potência, P-state, memória e o uso do próprio processo a cada segundo.
727. **Novo (90ª rodada):** o global `2da608` é o `cuGetExportTable` (via `cuGetProcAddress_v2`, versão 3000, fallback stub `19ff30`); os valores de 16 bytes em `252f90`/`252fa0`/`252fb0`/`253100` são CUuuids da tabela de exportação CUDA. No nosso: nada — é registro de como o backend resolve a tabela de exportação.
728. **Novo (90ª rodada):** a `1adf70` é a verificação HMAC (cuGetExportTable + 3 chamadas vtable+8 com IDs 0x2f30–0x2f32 e o tempo atual → `1a0490` HMAC → comparação direta de 16 bytes → 0 / 103 / 2); C215 — compara direto, não por XOR-fold. No nosso: a verificação de integridade compara os 16 bytes do hash direto com o esperado.
729. **Novo (90ª rodada):** a `1a0130` é a atualização de estado S-box (tabela `252fc0`), chamada 5× pela `1a0490` via thunk `19ffe0` (`jmp 1a0130`); C214 — NÃO é o update do SHA1. No nosso: nada — é correção de identidade de helper.
730. **Novo (90ª rodada):** o `4bcd0` não tem callers diretos (só vtable[0] de `0x180231c48`); C218. No nosso: nada — é registro, não código.
731. **Novo (90ª rodada):** o store em `1f999` É o flag `+0xf700` — o construtor `1f0a0` o zera (`*(param_1+0x3dc0) = 0`, offset de byte 0xF700); C217. O ciclo de vida do flag fecha: ctor zera → `347e0` põe 1 via xchg → `46760` ShutdownTelemetry limpa sob lock; o dtor `24290` não o toca. No nosso: o flag de sessão nasce zerado no construtor, é ligado no init e desligado por último no shutdown, sob lock.
732. **Novo (90ª rodada):** a `1a1c90` é o resolvedor gigante de CUDA (Ghidra DECOMPILE FAILED duas vezes; mapeado do disassembly: `GetProcAddress("cuGetProcAddress_v2")` → `2d9840`, ~100 funções resolvidas por nome com versões por função 3000/7000/10020/11070, retorno 0x22 → erro, slot nulo → stub `19ff30`); C219 — preenche todos os ponteiros CUDA `2d9xxx`/`2da6xx`, não só o lazy loader. No nosso: o resolvedor de backend resolve ~100 funções por nome com versão por função, e aponta slot nulo para um stub.
733. **Novo (90ª rodada):** a `1adda0` é o init CUDA (LoadLibraryExA `nvcuda.dll`, versão > 11999, `cuInit(0)`, 2× cuGetExportTable, env var `CUDA_ENABLE_MODULE_LAZY_LOADING`); a `1adb60` é o release correspondente (libera a interface + FreeLibrary). No nosso: o init do backend carrega a DLL, checa a versão, inicializa e lê a tabela de exportação duas vezes.
734. **Novo (90ª rodada):** os 18 nomes de eventos do `5a640` — CamAsl, CamAutoframe, CamBkgblur (×2: `5e6c0` põe com strength + perf_mode, `5f120` é o toggle), CamBkgremoval, CamBkgreplace, **CamEyecontact** (função `60650`, call `0x180060d35`, literal RVA `0x22bb68`), CamFrameGen, MicDenoise, MicEchocan, MicStudiovoice, CamRelighting, SpkrDenoise, SpkrEchocan, CamVSR, CamDenoise, CamVignette, CamVirtualdesklight. As 18 funções checam o flag `+0xf700` e chamam `3d9e0(param_1, 3)` antes e `3d9e0(param_1, 2)` depois do `5a640`. No nosso: cada evento de telemetria tem nome literal curto e é cercado por duas chamadas de guarda com o flag de sessão.
735. **Novo (90ª rodada):** o `0f1b00` é um wrapper de LoadLibrary que lança exceção C++ ("Failed to load dll with error code: " + GetLastError). No nosso: a falha de carregar uma DLL do backend vira exceção com o código de erro do sistema.
736. **Novo (90ª rodada):** o `0f0cf0` resolve 20 exports do SDK de telemetria (`nv_maxine_client_telemetry.cpp` linhas 2159–2224; os exports `_2` só quando `+0x30` != 0; FreeTelemetryString só se algum `_2`/`_3`/`_4`/`_5` existir); mais `InitializeTelemetryStandalone_2` do `0ef0e0` = 21 no total. No nosso: o resolvedor do SDK só resolve as variantes `_2` quando o flag correspondente está ligado.
737. **Novo (90ª rodada):** o `0f1cd0` é o despachante do callback de subscribe — 6 tipos de notificação (0–2: string única via vtable+0/+8/+0x10; 3–5: vector<string> via +0x18/+0x20/+0x28). No nosso: o callback de subscribe despacha por tipo — string única ou lista de strings.
738. **Novo (90ª rodada):** o `42c00` é a conclusão de processamento de arquivo de mídia — 4× `2c720` com escalas 1.0 / 2^-20 alternadas em `+0xfa70`/`+0xfa90`/`+0xfab0`/`+0xfad0`, string em `+0xfaf0`, flag `+0xfb10` consumido, funde 2 vetores de pares de strings, enfileira o lambda `0a55d375` via `41b30`. No nosso: a conclusão de processamento de arquivo formata 4 métricas (bytes→MiB com 2^-20) e enfileira o resultado.
739. **Novo (90ª rodada):** C213 — a escala "1e-6" é na verdade 2^-20 = 9,5367e-07 (bytes→MiB); constantes verificadas por python: `0x180232028` = 2^-20, `0x180232048` = 1.0, `0x180232058` = 1000.0, `0x180243150` = 100.0, `0x18024c1cc` = float 0.9f. No nosso: a conversão bytes→MiB usa 2^-20, não 1e-6.
740. **Novo (90ª rodada):** C216 — GOLD/GC6 zeram 9 campos, não 4 (+0x230/+0x238/+0x258/+0x248 e +0x280/+0x288/+0x290/+0x298, mais +0x260 = 0, P-state 0x20). No nosso: quando a GPU dorme, o monitor zera 9 campos de métrica.
741. **Novo (90ª rodada):** C220 — `0x180252fb0` é um CUuuid do `cuGetExportTable`, não só um blob em .rdata. No nosso: nada — é registro, não código.
742. **Novo (90ª rodada):** a armadilha de endereços mordeu de novo — lote b do Ghidra com `0x1801f0a0` retornou NO FUNCTION (o certo é `0x18001f0a0`); e `pkill -f analyzeHeadless` mata o próprio shell. No nosso: nada — é regra de trabalho, não de código.
743. **Novo (90ª rodada):** um restart da VM apagou o `/tmp` no meio da rodada — disassembly, `xdis.py` e `rva.py` regenerados idênticos; helpers reutilizáveis pertencem a `~/.cache/bc90/` ou ao workspace, não ao `/tmp`. No nosso: nada — é regra de trabalho, não de código.
744. **Novo (91ª rodada):** a lista completa do resolvedor `1a1c90` — 446 blocos, 361 nomes distintos, 445 slots públicos + 445 slots de saída (dois conjuntos disjuntos), 33 versões (2000–12080, CUDA 2.0–12.8), 69 blocos com flags=2; função `1a1c90`–`1adb5c` (0xBECC bytes, `.pdata`); C223. No nosso: o resolvedor de backend tem a lista completa de funções com versão por função.
745. **Novo (91ª rodada):** o bloco #1 do resolvedor é uma sonda de string vazia (`cuGetProcAddress_v2("", &2da628, 0, 0, NULL)`, retorno 0x22 → erro em `1a8d18`; único bloco sem stub e sem store público). No nosso: nada — é registro (a sonda de compatibilidade do resolvedor).
746. **Novo (91ª rodada):** os 69 blocos com flags=2 — a variante per-thread default stream (`CU_GET_PROC_ADDRESS_FLAG_PER_THREAD_DEFAULT_STREAM`); 36 pares (nome, versão) têm as duas variantes (flags 0 e 2), 33 só têm a variante flags=2 (família `cuMemcpy*`, versão 7000). No nosso: o backend resolve as duas variantes das funções de stream quando existirem.
747. **Novo (91ª rodada):** o `cuGetExportTable` é o bloco #320 da lista (nome em `0x255180`, out `2da588`, versão 3000, público `2da608`) — confirma a R90 pelo caminho mecânico. No nosso: nada — é confirmação.
748. **Novo (91ª rodada):** o `19a0c0` recebe (HMODULE, índice, modo) — C224; índice 0 = nvapi64.dll (init NvAPI completo), índice 1 = nvpowerapi.dll (só resolve `nvapi_pepQueryInterface`); modo 0 = `NvAPI_Initialize`, modo 1 = init de 1 argumento `0x0AD298D3F`. No nosso: o init do backend escolhe a DLL por índice e o modo de init por flag.
749. **Novo (91ª rodada):** o `199fd0` é o carregador por índice (LoadLibraryExW via `11a7f0`, flags 0x800; falha → −2; falha do init → FreeLibrary + erro; sucesso → guarda o HMODULE em `[0x2d5498 + índice*8]` e marca 3 flags) e o `19a220` é o dispatcher once-only (espera até 10×100 ms no byte por índice, pula se já carregado). No nosso: o carregador de backend é once-only com espera serializada.
750. **Novo (91ª rodada):** a string em `0x180250108` é `'nvapi_pepQueryInterface'` (de `nvpowerapi.dll`, índice 1); o ponteiro `[2d5480]` é escrito uma vez (em `19a1e9`) e NUNCA lido na DLL — write-only; nenhum dos 9 call sites do `19a220` passa índice 1 — o caminho PEP nunca é acionado de dentro da DLL. No nosso: nada — é registro de um caminho morto.
751. **Novo (91ª rodada):** C221 — a lógica dos hooks no `19a0c0`: os dois hooks são zerados quando os DOIS resolvem; só sobrevivem se o pré-hook resolver E o pós-hook NÃO resolver (bytes confirmados). Na prática, com um nvapi.dll que tenha os dois IDs, o trace fica desligado. No nosso: o par pré/pós de trace só fica ativo se o pós-hook não existir — registrar a regra como está, sem "corrigir".
752. **Novo (91ª rodada):** os nomes dos hooks: `0x33C7358C` = `NvAPI_Diag_ReportCallStart` e `0x593E8644` = `NvAPI_Diag_ReportCallReturn` (SveSop/nvapi_standalone nvapi.c + OptiScaler fakenvapi.cpp; renderdoc/dxmt os listam como unknown; nvoc como Unknown_593E8644 "batch pending"). No nosso: as chamadas de capacidade passam por um par pré/pós de diagnóstico (início/fim).
753. **Novo (91ª rodada):** o `0x019185BE` existe na tabela de dispatch do nvoc (nvapi64_impl.dll R610.74, 2.337 entradas, handler `0x1803DA280`, stub_flag 0 — implementação real) mas continua SEM nome em todas as fontes; o `0x0AD298D3F` não está nessa tabela (dxmt: unknown; listing do nvStreaming.exe: mesmo padrão resolve-e-guarda, sem nome). No nosso: a função de estado de energia continua identificada só pelo ID.
754. **Novo (91ª rodada):** a `19ffb0`/`19fff0`/`19ff40` são init/update/final da construção S-box própria, não do SHA1 (C222): `19ffb0` zera o estado (0x00–0x0F, 0x30–0x3F, contador 0x40–0x41); `19fff0` alimenta N bytes com o passo S-box inline (tabela `252fc0`, 18 rodadas ao fechar o bloco); `19ff40` drena o parcial com o passo `1a0130` (C225) e espreme 16 bytes; o stub `19ff30` retorna 0x24 (36); o `1df114` é memset de 0x3cc0 bytes em `0x2d54e0`. No nosso: a derivação de chave tem init/update/final separados, com o passo de um byte reutilizado no final.
755. **Novo (91ª rodada):** o grafo de chamadas do KDF: a `1a0490` chama init `19ffb0` ×2 (1a052d, 1a06fa), passo via thunk `19ffe0` ×5 (1a0540, 1a05cb, 1a06a9, 1a070d, 1a0728) e final `19ff40` ×2 (1a06f1, 1a073d); o final chama o passo direto (19ff77) e o update `19fff0` ×1 (19ff8f); o update só é chamado de dentro do final. No nosso: o KDF alimenta o estado byte a byte e finaliza duas vezes (ipad/opad).
756. **Novo (91ª rodada):** o LibreHardwareMonitor `NvApi.cs` (699 linhas, 27 IDs) não tem nenhum dos 4 IDs; confirma `0x150E828` = `NvAPI_Initialize` e `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs`. No nosso: nada — é registro de fonte esgotada.
757. **Novo (91ª rodada):** os nomes v1 sem `_v2` existem na tabela de strings (`cuDeviceTotalMem` em `0x256060`, `cuDevicePrimaryCtxSetFlags`, `cuCtxCreate` etc.) e são resolvidos com versões antigas (3020 etc.); os slots públicos e os slots de saída são dois conjuntos disjuntos (445 + 445, faixa `0x2d91b0`–`0x2dad88`, sem sobreposição). No nosso: o resolvedor distingue o slot de saída do slot público — dois arrays separados.

758. **Novo (92ª rodada):** o caminho de erro `1a8d18` é um segundo resolvedor completo — 445 `GetProcAddress` (IAT `2291e8`, HMODULE em `singleton+0x78`), mesma ordem e mesmos slots dos blocos #2–#446 do principal (0 divergências); a cauda `1a8e00`–`1adb5c` É o fallback; epílogo compartilhado em `1adb4a`. No nosso: o resolvedor de backend tem dois caminhos completos (por versão e por `GetProcAddress` puro), com os mesmos slots.

759. **Novo (92ª rodada):** os dois portões na entrada do `1a1c90` — `GetProcAddress("cuGetProcAddress_v2")` NULL (driver pré-11.3) OU sonda `cuGetProcAddress_v2("", …)` == 0x22 → fallback; o 0x22 é `CUDA_ERROR_STUB_LIBRARY` = 34 (cuda.bindings, docs.rs, Hackage); no driver real a sonda retorna `CUDA_SUCCESS` com `pfn = NULL`. No nosso: antes de resolver, dois portões em ordem (export existe? driver é stub?) com fallback completo.

760. **Novo (92ª rodada):** o mapa nome-base → export: 135 de 445 diferem — sufixos `_v2` (65), `_ptsz` (47), `_ptds` (3), `_v2_ptds` (8), `_v2_ptsz` (10), `_v3` (1), `_v3_ptsz` (1); a regra é flags=2 → `_ptsz` (com stream) ou `_ptds` (cópia síncrona sem stream) e a versão escolhe `_v2`/`_v3`; os 69 blocos flags=2 fecham exato. No nosso: o resolvedor mapeia (nome, versão, flags) para o nome de export com a mesma regra.

761. **Novo (92ª rodada):** C226 — o caminho principal TEM `cuDeviceGet` (bloco #5); a R60/MAP 281 estava errada. No nosso: nada — é correção de registro.

762. **Novo (92ª rodada):** os 17 wrappers da API de runtime CUDA (`19ce30`–`19e650`) são os callers do `1a1c50` (mais o `1b0960`): cada um tem nome `cuda*` e código de trace (`cudaEventCreateWithFlags` 0x86, `cudaEventDestroy` 0x88, `cudaEventRecord` 0x87, `cudaFree` 0x16, `cudaGetDevice` 0x11, `cudaGetDeviceProperties_v2` 0x1b8, `cudaGetDriverEntryPointByVersion` 0x1d4, `cudaGetErrorString` 0x0c, `cudaGetLastError` 0x0a, `cudaLaunchKernel` 0xd3, `cudaMalloc` 0x14, `cudaMemcpyAsync` 0x29, `cudaMemcpyToSymbol` 0x27, `cudaMemsetAsync` 0x33, `cudaPeekAtLastError` 0x0b, `cudaStreamSynchronize` 0x83, `cudaStreamWaitEvent` 0x93); o portão é `+0x218` do objeto em `singleton+0xa8` (0 = direto, != 0 = instrumentado). No nosso: cada chamada de runtime passa por um guarda de estado e um portão de instrumentação.

763. **Novo (92ª rodada):** o `1a1b40` é o getter do singleton CUDA (once-init `1b0d10` com flag `2d9210` e callback `1a08c0`, devolve `2d9208`; 47 call sites em 42 funções, confirma a R85); o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2, espera com `SwitchToThread`); o `1a1c50` é o guarda (once-init `19fec0`, estado `+0x70` 0/1/2, erro em `+0x74`, chama o dreno `1a0230` quando não é 2). No nosso: o singleton do backend tem getter once-init e guarda de estado com erro guardado.

764. **Novo (92ª rodada):** o `1a1b70` (lista `+0x50`, só o `1b00b0` chama) é o gêmeo do `1a1be0` (lista `+0x40`, só `1af9c0`/`1afac0`); os dois buscam na tabela `+0x00` do singleton; o find do mapa é FNV-1a de 32 bits (base `0x811c9dc5`, primo `0x1000193`, `bucket = hash % count`, cadeias). No nosso: o registro de símbolos usa hash FNV-1a com duas listas intrusivas por valor.

765. **Novo (92ª rodada):** o singleton (0xd0 bytes) tem 4 tabelas hash (A +0x00, B +0x18, C +0x30, D +0x50/+0x60 com lock +0x68); estado +0x70, erro +0x74, HMODULE +0x78, driver +0x80, tabelas de export +0x90/+0x98/+0xa0, versão +0xb8, hash da versão +0xbc (`versão*0x565+0x55d`), lazy +0xc8/+0xc9. No nosso: o objeto do backend carrega as mesmas 4 tabelas e os mesmos campos de estado.

766. **Novo (92ª rodada):** C227 — o `1a0230` é o dreno das tabelas B e C (roda `1ae9b0` por valor da C e o once-init `1b2cf0`/`1ae1f0` por valor da B, com o portão do `+0xc9`); só retorna 0 rápido quando as duas estão vazias. No nosso: o guarda de estado drena as tabelas pendentes antes de devolver OK.

767. **Novo (92ª rodada):** o byte +0xc9 é o flag "lazy module loading" — `cuModuleGetLoadingMode` == 2 (`CU_MODULE_LAZY_LOADING`) ou env var `CUDA_ENABLE_MODULE_LAZY_LOADING` != 0 (via `GetEnvironmentVariableA` + `atoi`); o stub (0x24) zera; o portão é versão > 11999 E slot `2d9e10` (`cuIpcOpenMemHandle`) != 0. No nosso: o modo lazy vem do driver ou de variável de ambiente, e desvia a materialização de símbolos.

768. **Novo (92ª rodada):** o `1adda0` carrega o driver — `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → +0x78; resolvedor `1a1c90`; `cuDriverGetVersion` → +0xb8 (erro 0x22 → 34, outro → 35 = `CUDA_ERROR_INSUFFICIENT_DRIVER`); `cuInit(0)`; `cuGetExportTable` em +0x90 (GUID `6bd5fb6c-…`) e +0x98 (GUID `a094798c-…`); `cuModuleGetLoadingMode`. No nosso: o carregador do backend segue a mesma ordem (DLL, resolvedor, versão, init, export tables, modo lazy).

769. **Novo (92ª rodada):** o `1adb60` monta o objeto driver — alloc 0x208, ctor `19f7f0` → +0x80, `1a0ba0`; checagens na tabela +0x98 (tamanho > 0x30, método 2 → +0xa8/+0xc0, +0xc0 > 0x1e6 = 486, método 6 → +0xb0, valor > 0xd = 13); `cuGetExportTable` em +0xa0 (GUID `42d85a81-…`); `1b0e90` registra +0x88. No nosso: o objeto do driver só sobe se as tabelas de export passarem nos limiares.

770. **Novo (92ª rodada):** o `1adf70` confirma a R89 (C215) — `cuGetExportTable` (GUID `d4082055-…`) + 3 chamadas (ids `0x2f30`–`0x2f32`) + KDF `1a0490` + comparação de 16 bytes → 0x67 (103) na divergência; o init trava o estado em 2. No nosso: o init do backend verifica a integridade com tabela de export + KDF antes de marcar OK.

771. **Novo (92ª rodada):** a cadeia de materialização — `1af9c0`/`1afac0` resolvem por chave com fallback pela tabela A (`1a1be0`); `1afd80` materializa via `1b0490` + `cuModuleGetGlobal` (slot `2d9df8`, 500 → 0xd); `1af770` materializa kernel via `cuModuleGetFunction` (slot `2d9dd8`) + registro em +0x88; `1ae1f0` carrega a biblioteca via `cuLibraryLoadData` (slot `2d9e90`, JIT `0x11`/`0x12`/`0x13`); `1ae9b0` libera a entrada (`1a0920` apaga do mapa D); `1b0960` tem cache de 3 GUIDs (`b646c6a2-…`, `ff5530a2-…`, `10cdde21-…`) antes do `cuGetExportTable`; `19f380` é identidade; `1b0bb0` lê env var. No nosso: a materialização de símbolos é preguiçosa, com fallback e cache.
772. **Novo (93ª rodada):** o objeto em `singleton+0x88` é o registro de kernels (0x80 bytes, `1b0e90`): `cuGetExportTable` duas vezes (GUID `c693336e-1121-df11-a8c3-68f355d89593` obrigatório, `263e8860-7cd2-6143-92f6-bbd5006dfa7e` opcional); tabelas em `+0x00`/`+0x08`, bool `+0x10` (versão > 12039 E método 3 da tabela 2 == 1), dois mapas hash (`+0x18` e `+0x68`), CS `+0x40`, singleton `+0x30`, driver `+0x38`. No nosso: o registro de kernels carrega as tabelas de export do backend, um flag de capacidade versionado e dois mapas sob lock.
773. **Novo (93ª rodada):** o `1b0dc0` insere um kernel no mapa `+0x68` do registro (insert `1b1840`, sob a CS `+0x40`); único caller é o `1af770` (parte fria `1af81b`); o 4º argumento (`singleton+0x70`) é passado mas não usado. No nosso: o registro de um kernel materializado é uma inserção travada por lock, com o estado passado junto.
774. **Novo (93ª rodada):** o `1b0fa0` é o destrutor do registro (DeleteCriticalSection + limpa os dois mapas com `1a0760` + free); callers: o `19fa43` (destrutor do singleton) e a parte fria do `1adb60` (falha — destrói na hora, nada fica pela metade). No nosso: se a montagem do backend falhar depois do registro, ele é destruído imediatamente.
775. **Novo (93ª rodada):** o mapa genérico do Core — `{count +0x00, size +0x08, buckets +0x10}`, nó 0x20 bytes `{next, chave, valor, hash FNV-1a}`; insert-if-absent `1b1840` (só o `1b0dc0` chama); clear `1a0760` (11 sites); grow/rehash `1b2130` com a escada de 24 tamanhos em `0x256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161); allocador `1b0c20` (heap próprio `2dae30`, 31 sites). No nosso: o registro de símbolos usa esse mesmo mapa (hash guardado no nó, crescimento por escada de primos, heap próprio).
776. **Novo (93ª rodada):** C228 — o `+0x218` não é "o" flag de instrumentação: é `trace_enabled[0x86]`; cada um dos 17 wrappers lê o seu slot no objeto em `singleton+0xa8`, e a regra é `offset = código_de_trace × 4` (conferida nos 17 sem exceção; maior slot `+0x750`, código 0x1d4). No nosso: nada — é correção de registro (R92 §3.2).
777. **Novo (93ª rodada):** o objeto em `singleton+0xa8` começa com o array `trace_enabled[]` (pelo menos 0x1d5 entradas, 0x754 bytes); o Core nunca escreve nele — quem o preenche é o driver (o objeto é criado pelo método 2 da tabela `+0x98`); o caminho instrumentado é trace-início (método 2 da tabela `+0xa0) + método 4 da tabela `+0x98` + pré-chamada (método 1 da tabela `+0x98`) + implementação direta + trace-fim. No nosso: o portão de instrumentação é um array de flags por função, preenchido pelo backend, não pelo nosso código.
778. **Novo (93ª rodada):** o `+0xb0` [CORRIGIDO NA R94 — C231: NÃO é write-only — o destrutor do singleton `19f9f0` o lê duas vezes (`19fa0a` e `19fd2c`): testa `*(+0xb0+8)` e `*(+0xb0+0xc)` e chama o método 5 (`+0x28`) da tabela `+0x98` com 2 e 3; a R93 só tinha buscado na região CUDA] — só o `lea` no `1adb60` (método 6 da tabela `+0x98` escreve `&+0xb0` e um local que tem que ser > 0xd = 13). No nosso: o handle que o backend devolve na montagem tem flags de teardown, lidos só na destruição.
779. **Novo (93ª rodada):** o hash da versão em `singleton+0xbc` (`versão*0x565+0x55d`) é write-only no Core — escrito uma vez pelo `1adda0`, nunca lido; os 9 sites da R92 são outros structs (locale/CRT, 0 referências ao singleton). No nosso: nada — é um store morto neste binário.
780. **Novo (93ª rodada):** quem insere nas 4 tabelas do singleton — A (`+0x00`) e B (`+0x18`) pelo `1ae570` (inserção dupla sob CS global `2dad98` + SRW `+0x48`; se o estado `+0x70` == 1, fan-out `1b1f50(registro, chave)` e falha envenena o estado para 2 com o erro em `+0x74`); C (`+0x30`) pelo `1a09d0` (portão registro==0 OU `1b1fe0()`==0; o caminho de apagar tira de B e de A); D (`+0x50`) pelo `1a07e0` (via `1adce0`, nó 0x30 com `+0x28 = 0x62`, lock SRW `+0x68`). No nosso: o registro de símbolos tem um inseridor por tabela, com o mesmo desenho de locks e portões.
781. **Novo (93ª rodada):** os apagadores das tabelas — A e B pelo `1a09d0` (caminho de apagar: unlink de B, free em cascata das listas `+0x50`/`+0x40` e da chave, unlink de A); D pelo `1a0920` (libera `*(valor+0x10)`, unlink, size--, grow `1ae890`); dreno B+C pelo `1a0230` (R92/C227). No nosso: cada tabela tem o seu apagador, e o dreno destrói B e C juntas.
782. **Novo (93ª rodada):** no registro (`+0x88`): inserção em massa pelo `1b1900` (sob a CS `+0x40`, resolve cada nome via `1af940` e insere no mapa `+0x68`; só o `1aec8d` chama); remoção em massa pelo `1b1c30`/`1b1dc0` (gêmeos, listas `[2]`/`[1]`); fan-out pelo `1b1f50` (percorre o mapa `+0x18` e chama `1afe30` por entrada, que insere a chave no mapa `+0x40` de cada módulo); `1aff00` move/apaga nos mapas do módulo (`+0x40` apaga, `+0x70` → `+0x58` move). No nosso: o registro de kernels tem inserção/remoção em massa e fan-out para os módulos.
783. **Novo (93ª rodada):** as portas de entrada do registro de módulo são thunks — `19f520` [CORRIGIDO NA R94 — C230: o `19f520` chama o `1ae4e0`, não o `1ae570`; o `jmp 1ae570` em `19f569` é do `19f550`], `19f6c0` (`jmp 1aea60`, com `singleton = 1a1b40()` e NULL → ret), `19f570` (68 call sites, repassa 9 argumentos ao `1ae3c0`, que chama o `1a07e0`); `19f520`/`19f550` têm 5 callers cada, `19f610` tem 3. No nosso: o registro de um módulo novo entra por thunks finos que resolvem o singleton e saltam para o trabalho.
784. **Novo (93ª rodada):** o `1b00b0` é o getter de kernel com checagem de capacidade — `flag == 0` só procura (falta → 0x62 = 98), `flag != 0` chama `cuKernelGetFunction` (slot `2d9f38`) e procura de novo; materializa via `1af770`; na falha, fallback via `1a1b70` (tabela A) + mapa `+0x80` do módulo; no sucesso, checa 6 requisitos contra `*(módulo+8)+0x194…0x1a8` e o produto `[3]*[4]*[5]` contra `+0x190`; o `1aee40` checa o flag lazy `singleton+0xc8` antes de materializar. No nosso: pegar um kernel passa por procura, materialização, fallback e checagem de capacidade.
785. **Novo (93ª rodada):** o GUID em `0x256700` é o UUID de export table compartilhado por CUFFT e CUBLAS (fórum de desenvolvedores da NVIDIA, 2011: "the export table ID is always the same for CUFFT and CUBLAS ( 0x11df21116e3393c6 0x9395d855f368c3a8 )"; 2º qword idêntico, bytes 6–7 transpostos no post); o GUID em `0x256710` (`263e8860-7cd2-6143-92f6-bbd5006dfa7e`) segue sem nome. No nosso: a tabela de export obrigatória do registro é a tabela clássica do CUDA — o ID é público e antigo, não do Broadcast.
786. **Novo (93ª rodada):** P92d — 8ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (busca pela forma decimal [CORRIGIDO NA R94 — C229: a R93 buscou o decimal errado `26463678`; o decimal correto de `0x019185BE` é `26314174`] sem ocorrência; `docs.rs` `nvapi_sys` 0.1.3 é a mesma fonte já checada). No nosso: nada — os nomes continuam sem fonte.
787. **Novo (94ª rodada):** o bool `+0x10` do registro não tem leitor no Core — prova exaustiva: as 20 referências ao global do singleton (`2d9208`) no DLL inteiro mapeadas uma a uma, as 44 cargas de `singleton+0x88` seguidas, e todas as funções que recebem o registro conferidas (`1b0dc0`, `1b0fa0`, `1b1f50`, `1b1900`, `1b1c30`/`1b1dc0` só tocam `+0x00`/`+0x08`/`+0x18`/`+0x40`/`+0x68`); o método 3 da tabela 2 só é chamado no `1b0e90` (sem args, retorno 1 → bool = 1). No nosso: um flag de capacidade versionado pode ser write-only no nosso binário — só o backend o leria.
788. **Novo (94ª rodada):** o método 2 (`+0x10`) da tabela 2 tem um segundo caller — o `1a1a60` (resolutor de nomes; único caller `1b1270`): resolve o nome pela tabela 2 (`{resolvido?, nome_resolvido}`) antes de procurar no array de entradas (campo `+0x08`); o método 3 é a pergunta de capacidade que alimenta o bool `+0x10`. No nosso: o registro de kernels resolve o nome pelo backend antes de procurar na tabela local.
789. **Novo (94ª rodada):** C231 — o `+0xb0` NÃO é write-only: o destrutor do singleton `19f9f0` o lê duas vezes — na entrada, se `+0xa8` != 0 e `*(+0xb0+8)` != 0, chama o método 5 (`+0x28`) da tabela `+0x98` com o argumento 2; no fim, se `*(+0xb0+0xc)` != 0, chama o mesmo método 5 com o argumento 3. O `+0xb0` é um ponteiro para um struct do driver com dois flags (`+0x8` e `+0xc`) que comandam o desligamento do trace. No nosso: o handle que o backend devolve na montagem tem flags de teardown, lidos só na destruição.
790. **Novo (94ª rodada):** a cadeia de portões do `1adb60` fecha em 6 passos em ordem — alloc do objeto driver (0x208) → `1a0ba0` == 0 → tamanho da tabela `+0x98` > 0x30 (48) → método 2 cria `+0xa8` e `+0xc0` > 0x1e6 (486) → método 6 devolve `+0xb0` e contagem > 0xd (13) → `cuGetExportTable` em `+0xa0` → `1b0e90` cria o registro; qualquer falha depois do `1b0e90` destrói o registro na hora e zera as três tabelas, o driver e o HMODULE. No nosso: a montagem do backend é uma escada de portões com destruição total na falha.
791. **Novo (94ª rodada):** o `1adda0` mapeado inteiro — `LoadLibraryExA("nvcuda.dll", NULL, 0x800)` → `+0x78`; resolvedor `1a1c90`; `cuDriverGetVersion` → `+0xb8` (erro 0x22 → 34, outro → 35); hash `versão*0x565+0x55d` → `+0xbc`; portão versão > 11999; portão `cuIpcOpenMemHandle` (slot `2d9e10`) != 0; `cuInit(0)`; `cuGetExportTable` em `+0x90` (GUID `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`) e `+0x98` (GUID `a094798c-2e74-2e74-93f2-0800200c0a66`); `cuModuleGetLoadingMode` (slot `2d9e60`) → lazy `+0xc8`/`+0xc9` (retorno 0x24 → 0; retorno 0 → lazy = (modo == 2)); env var `CUDA_ENABLE_MODULE_LAZY_LOADING` via `1b0bb0` + `1df3c6` põe `+0xc8` = 1 e `+0xc9` = 1. No nosso: o carregamento do backend tem os mesmos passos (DLL → resolvedor → versão → portões → init → tabelas → lazy).
792. **Novo (94ª rodada):** a validação `1adf70`/`1a0490` com a mensagem composta por inteiro — `cuGetExportTable` (GUID `d4082055-bde6-704b-8d34-ba123c66e1f2`) + método 1 (`+0x08`) 3× com códigos 0x2f30/0x2f31/0x2f32 (12080/12081/12082), o tempo atual e 3 slots de 16 bytes; a `1a0490` (construção S-box própria, C222) alimenta o passo com 0x2f32, a versão do driver (`+0xb8`), PID, TID, o ponteiro da tabela de validação, `*(tabela+8)`, o ponteiro da tabela `+0x90`, 0x30 bytes da stack e 0x1c bytes por entrada do objeto driver (campos `+0x150`/`+0x158`/`+0x298`/`+0x29c`/`+0x2a0`); só o terceiro slot (12082) é comparado com os 16 bytes calculados — divergência → 0x67 (103). Os bytes dos 4 blobs (`0x2530c0`/`0xd0`/`0xe0`/`0xf0`) não foram extraídos (material de chave). No nosso: a validação do backend compara o que o backend calcula com o que o nosso código calcula, sobre versão, processo e entradas de dispositivo.
793. **Novo (94ª rodada):** o objeto driver (0x208 bytes) é `{ void* slots[64]; }` de entradas de 0x458 bytes — o `19f7f0` pré-aloca as 64 (cada uma com `+0x00` = 0, `+0x10` = 0, `+0x18` = 0, `+0x48` = 0, `memset(+0x50, 0, 0x408)`, CS em `+0x20`); o `19f970` libera cada uma (tenta o lock `1b0da0`; se `+0x18` != 0, chama `cuDevicePrimaryCtxRelease` (slot `2d9ac8`) com o primeiro qword da entrada; `LeaveCriticalSection` + `DeleteCriticalSection` + free). No nosso: o backend pré-aloca as entradas de dispositivo na montagem e as libera com callback na destruição.
794. **Novo (94ª rodada):** o guarda `19fec0` é a máquina de estados do singleton — `1b0d10` (once-init) → se `+0x70` == 0: `1adda0` → `1adb60` → `lock cmpxchg +0x70 0→1` → `1adf70`; se falhar, `+0x74` = erro e `+0x70` = 2 (envenenado, nunca mais tenta); o `1b0d10(int *flag, code *fn)` é a primitiva de once-init (0→1→2 com `SwitchToThread` no spin). No nosso: a inicialização do backend é once-init com estado 0/1/2 e erro guardado.
795. **Novo (94ª rodada):** o resolvedor `1a1c90` começa com a sonda de string vazia (`cuGetProcAddress_v2("", &2da628, 0, 0, NULL)`, retorno 0x22 → fallback) e troca a v2 pela v1 no meio (a v2 resolve `"cuGetProcAddress"` @12000 no slot `2d9840`, e a v1 resolve o resto); inventário completo extraído mecanicamente (`~/.cache/bc94/driver_functions.txt`): 445 resoluções além da sonda, 360 nomes distintos, versões mínimas de 2000 (CUDA 2.0) a 12080 (CUDA 12.8); as 7 em 12080: `cuMemcpyBatchAsync`, `cuMemcpy3DBatchAsync`, `cuEventElapsedTime`, `cuStreamGetDevice`; a mais pedida é 3020 (52 blocos). No nosso: o resolvedor do backend sonda o driver e resolve as funções por versão mínima.
796. **Novo (94ª rodada):** as 5 portas de entrada NÃO são exports do DLL — o `NvBroadcastCore.dll` tem 38 exports nomeados e nenhum está na região CUDA (`0x190000`–`0x1b3000`); são os `__cudaRegister*` internos do runtime CUDA: `19f520` = `__cudaRegisterFatBinary` (recebe o fatbin em `.nvFatBi`, `0x32d000`, guarda o handle em `2c30a8`), `19f570` = `__cudaRegisterFunction` (9 args, 68 call sites), `19f610` = `__cudaRegisterVar` (3 bools, append em lista duplamente ligada `+0x40`/`+0x48`), `19f550` ≈ `__cudaRegisterFatBinaryEnd` (insere o handle nas tabelas A+B) e `19f6c0` ≈ `__cudaUnregisterFatBinary` (apaga de A+B via `1a09d0`). No nosso: o registro de um módulo novo entra por thunks internos do runtime, não por exports.
797. **Novo (94ª rodada):** C230 — o `19f520` chama o `1ae4e0` (cria a entrada de módulo de 0x68 bytes, `+0x00` = o fatbin, resto zero; falha → `+0x74` = 3, `+0x70` = 2), não o `1ae570`; o `jmp 1ae570` em `19f569` é do `19f550`. No nosso: nada — é correção de registro (R93 §2.2).
798. **Novo (94ª rodada):** P93d — 9ª fonte pública para os GUIDs sem nome novo (busca por `a094798c` / `263e8860` só devolve os mesmos 2 tópicos do fórum da NVIDIA; "cuGetExportTable is undocumented by NVIDIA"). No nosso: nada — os GUIDs seguem sem nome.
799. **Novo (94ª rodada):** P93e — 9ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (buscas por `"019185BE" OR "0AD298D3F"` e pelo decimal correto `26314174` sem ocorrência; C229: o decimal da R93, `26463678`, estava errado — `0x019185BE` = 26.314.174; `0x0AD298D3F` = 2.905.181.503). No nosso: nada — os nomes continuam sem fonte.
800. **Novo (94ª rodada):** a tabela `+0x90` também tem um método 2 — chamado na `1a0bcb` (`mov 0x90(%rax),%r8; call *0x10(%r8)`) antes de `cuDeviceGetName` (slot `2d9898`, nome em `+0x50`) e `cuDeviceTotalMem` (slot `2d98c0`, total em `+0x170`); a `1a0bcb` (0x1A0BCB–0x1A1B6D) é o caminho que preenche uma entrada de dispositivo e ainda não foi descompilada por inteiro. No nosso: a tabela de export do backend tem um método de preparação chamado antes de ler nome e memória do dispositivo.
801. **Novo (94ª rodada):** os slots do driver identificados por nome nos dois caminhos do resolvedor — `2d9840` = `cuGetProcAddress_v2` (depois v1 @12000), `2d97e0` = `cuInit`, `2d9940` = `cuDriverGetVersion`, `2d9e10` = `cuIpcOpenMemHandle`, `2d9e60` = `cuModuleGetLoadingMode`, `2d9ba0` = `cuCtxSetCurrent`, `2d9bc8` = `cuCtxGetCurrent`, `2d9bf0` = `cuCtxGetApiVersion`, `2d9ac8` = `cuDevicePrimaryCtxRelease`, `2da608` = `cuGetExportTable`; o `1b1270` tem o portão `cuCtxGetApiVersion` >= 3020 (senão 0x31). No nosso: o backend resolve as funções do driver por nome, com a versão mínima de cada uma.
802. **Novo (95ª rodada):** a `1a0bcb` por inteiro — `1a0ba0` + `1a0bcb` são uma só função lógica (duas entradas no `.pdata`): `cuDeviceGetCount` escreve a contagem em `driver+0x00` (falha → 3, direto) e o loop preenche cada entrada de 0x458 bytes — `cuDeviceGet` (slot `2d9860`), método 2 da tabela `+0x90` com `(entrada+0x08, device)`, `memset(+0x50, 0, 0x408)`, `cuDeviceGetName` (slot `2d9898`, 256 bytes em `+0x50`), `cuDeviceTotalMem` (slot `2d98c0`, 8 bytes em `+0x170`), 111 × `cuDeviceGetAttribute` (slot `2d98e8`), `cuDeviceGetUuid` (slot `2d99b0`, 16 bytes em `+0x150`), `cuDeviceGetLuid` (slot `2d9a98`, só se `TCC_DRIVER == 0`); cada chamada é um portão (`test; jne 1a199b`); qualquer falha zera a contagem do driver e devolve 2 (slot NULL) ou 3 (falha do driver); sem dispositivos (`count <= 0`) devolve 0 sem fazer nada; único caller é o `1adb60`. No nosso: a enumeração de dispositivos é um loop com um portão por chamada ao backend, e a falha zera a lista inteira.
803. **Novo (95ª rodada):** a tabela de 111 atributos da entrada de dispositivo, extraída mecanicamente do disassembly por simulação de `rcx`/`edx` (a extração por "procura para trás" erra porque o compilador entrelaça destino e `store`): 111 offsets distintos de `+0x178` a `+0x358`, sem repetição — a tabela completa está no relatório da rodada (§1.3) e em `~/.cache/bc95/attrs_table.md`; os nomes são do enum público `CUdevice_attribute` (1-based, teto 129 = `UNIFIED_FUNCTION_POINTERS`, ou seja, o Core foi compilado contra `cuda.h` de CUDA 12.8). No nosso: a tabela de capacidades do dispositivo é um mapa offset → atributo do backend, preenchido numa só passada.
804. **Novo (95ª rodada):** o LUID só é lido quando `TCC_DRIVER` (attr 35, em `+0x2a4`) == 0 — LUID é conceito WDDM, placa em modo TCC não tem; e os três ints que a validação `1a0490` lê são `PCI_BUS_ID` (33, `+0x298`), `PCI_DEVICE_ID` (34, `+0x29c`) e `PCI_DOMAIN_ID` (50, `+0x2a0`) — junto com o UUID (`+0x150`/`+0x158`), a validação amarra o driver ao GPU físico pelo PCI. No nosso: a validação do backend usa o PCI + o UUID do dispositivo.
805. **Novo (95ª rodada):** o método 2 (`+0x10`) da tabela `+0x90` recebe `(entrada+0x08, device)` e é chamado antes de `cuDeviceGetName`/`cuDeviceTotalMem`; o `+0x08` é um dos campos que o ctor `19f7f0` não inicializa, e o allocador `1b0c20` usa `HeapAlloc(heap, 1, size)` sem `HEAP_ZERO_MEMORY` — o que o método 2 escreve em `+0x08` vive no driver e não dá para ver daqui. No nosso: o backend prepara a entrada do dispositivo antes de ler nome e memória, e os campos que o nosso código não inicializa ficam com lixo até o backend escrever.
806. **Novo (95ª rodada):** P94b — o destrutor `19f9f0` NÃO chama o `19f970`: ele inlinha o mesmo loop de 64 slots (começa no slot 0, `lea 0x8(%r15)`; `1b0da0` tenta o lock da CS em `+0x20`; se `+0x18` != 0 → `cuDevicePrimaryCtxRelease` com o CUdevice int em `+0x00` — C232; `LeaveCriticalSection` + `DeleteCriticalSection`; free da entrada com `1b0b60` mesmo se o lock falhou) e depois libera o próprio objeto driver com `1b0b60` e zera `+0x80`. O `19f970` tem um único call site no DLL inteiro (`1adc9d`, no caminho de falha do `1adb60`) e não libera o objeto em si — quem libera o objeto na falha é o `1b0b60` em `1adca5`. No nosso: o teardown normal e o caminho de falha duplicam o mesmo loop de liberação em vez de partilhar a função.
807. **Novo (95ª rodada):** o guarda `1b0cd0` do destrutor — tenta o lock do heap (`TryEnterCriticalSection(&2dae08)`; -1 se o heap `2dae30` não existe, -2 se o lock está ocupado, 0 se travou); se != 0, o destrutor pula direto para o epílogo comum (`19fd49`), que drena três arrays de buckets (`+0x60`/`+0x50`, `+0x40`/`+0x30`, `+0x28`/`+0x18`) nos dois caminhos; o `1b0b40` é um no-op (um só `ret`, chamado com `+0x68` e `+0x48`); o lock do heap nunca é devolvido — de propósito, no shutdown. No nosso: o teardown só acontece se o lock do heap for obtido, e o epílogo drena os buckets mesmo quando o lock falha.
808. **Novo (95ª rodada):** o par alloc/free do Core — `1b0c20` (alloc) e `1b0b60` (free) usam `HeapAlloc`/`HeapFree` no heap próprio (`2dae30`) com flags = 1 (`HEAP_NO_SERIALIZE`, sem zero) sob a CS `2dae08`; o alloc devolve NULL se o heap não existe; o free é no-op para ponteiro NULL ou heap inexistente. No nosso: o allocador próprio usa um heap com lock manual e não zera a memória — cada campo tem que ser inicializado pelo código.
809. **Novo (95ª rodada):** o Ghidra não descompilou a `1a0bcb` nem a `1b0b60` — o projeto `CoreR50d` não tinha função nenhuma nesses endereços (`NO FUNCTION AT ...`), e criar as funções devolveu só `WARNING: Control flow encountered bad instruction data` / `halt_baddata()` (a listagem não tem instruções desmontadas ali); a análise foi feita toda no disassembly (`/tmp/bc_core_dis.txt`), que está completo, com a tabela de atributos extraída por simulação de registradores (`~/.cache/bc95/extract3.py`). No nosso: nada — é registro de método (o disassembly é a autoridade quando o Ghidra falha).
810. **Novo (95ª rodada):** C232 — o `cuDevicePrimaryCtxRelease` recebe o CUdevice int em `+0x00` (carga de 32 bits, `mov (%rdi),%ecx`), não o primeiro qword da entrada (precisa a R94 §2.8). No nosso: nada — é correção de registro.
811. **Novo (95ª rodada):** P94d — 10ª fonte pública para os GUIDs sem nome novo (busca pelos GUIDs nus `6bd5fb6c` / `a094798c` / `42d85a81` só devolve os mesmos 2 tópicos do fórum da NVIDIA; o post de 2011 confirma a forma — um export-table ID por tabela, só 3 ponteiros no caso CUFFT/CUBLAS). No nosso: nada — os GUIDs seguem sem nome.
812. **Novo (95ª rodada):** P94e — 10ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (busca nua só devolve o servidor de símbolos da NVIDIA, `driver-symbols.nvidia.com` — PDBs do `nvapi.dll` por build, não uma tabela de IDs; nada baixado). No nosso: nada — os nomes continuam sem fonte.
813. **Novo (95ª rodada):** os 18 atributos que o Core NÃO pergunta ao driver (em 1..129): 20 `COMPUTE_MODE`, 44 `CAN_TEX2D_GATHER`, 92–94 os stream-mem-ops v1, 98 `CAN_FLUSH_REMOTE_WRITES`, 102–105 VMM + handle types, 107 `GENERIC_COMPRESSION_SUPPORTED`, 110 `GPU_DIRECT_RDMA_WITH_CUDA_VMM_SUPPORTED`, 122–124 os stream-mem-ops v2 + `DMA_BUF_SUPPORTED`, 126–128 `MEM_SYNC_DOMAIN_COUNT` / `TENSOR_MAP_ACCESS_SUPPORTED` / `GPU_DIRECT_RDMA_FABRIC_SUPPORTED`; o attr 0 não existe. No nosso: a tabela de capacidades do nosso backend não precisa desses 18 — o Core também não os lê.

814. **Novo (96ª rodada):** a `1a19b0` por inteiro (16 linhas) — lê `obj+0x70`; se != 1 devolve 0 sem tocar em mais nada; se == 1 lê `obj+0x88` e chama `1b11a0(obj+0x88, &out, 0)` (sem retry). Único caller: `19dba7`, no `19da70` (o wrapper de lançamento). É o que lê o registro quando `+0x70 == 1`. No nosso: o lançamento só pede o contexto corrente se a camada de backend já estiver inicializada, e sem retry.
815. **Novo (96ª rodada):** o que o `1b11a0` faz com `+0x88` — nada dentro dele: o `+0x88` é lido pelos 3 callers no objeto global e passado como `param_1` (o gerenciador de contextos) — `1a19b0` (r8 = 0), `1b2280` (r8 = 1), `1b2380` (r8 = 1, por tail-jump). Dentro dele, `param_1` é a vtable (`+0x10` = get-context virtual) e é repassado ao `1b1270`/`1b1510` no retry; o `1b1270` lê `param_1+0x38` (o array de registros de ctx). No nosso: o gerenciador de contextos é o próprio argumento do getter, não um campo que ele lê.
816. **Novo (96ª rodada):** a máquina de estados `+0x70` (0/1/2) e o `19fec0` — 0 = não inicializado (o ctor), 1 = pronto (só pelo `lock cmpxchg` do `19fec0`), 2 = falhou (erro em `+0x74`). O `19fec0` (só via call-once do `1a1c50`): cria o global, `1adda0` (o DLL do driver), `1adb60` (o objeto driver + a enumeração), `cmpxchg 0→1`, `1adf70` (a validação); falha → `+0x74 = erro`, `+0x70 = 2` (terminal). No nosso: o estado do backend é um inteiro de 3 estados com o erro guardado, e a transição para pronto é atômica.
817. **Novo (96ª rodada):** o `1a1c50` (o portão) + o tail-jump para o `1a0230` — 18 callers (17 wrappers de entrada CUDA `19ce30`–`19e7e0` + `1b0960`): call-once `19fec0`; se `+0x70 == 2` devolve `+0x74`; senão tail-jump para o `1a0230`. No nosso: toda entrada do backend garante o init e o flush antes de trabalhar, num portão único.
818. **Novo (96ª rodada):** o `1a0230` (o flush) por inteiro — SRWLock em `+0x48` (shared → exclusive, com fast path se as contagens de elementos dos mapas A e B são 0); o mapa A destruído com o `1ae9b0` por entrada; o mapa B carregado com o `1b2cf0`/`1ae1f0` por entrada (quando `[nó+0x08+0x64] != 0` ou `global+0xc9 == 0`); nós liberados, campos zerados. Só alcançado pelo tail-jump do `1a1c50`. (C236.) No nosso: o flush de cada quadro usa lock compartilhado com fast path e trata cada mapa de um jeito (um destrói, o outro carrega).
819. **Novo (96ª rodada):** o `1ae9b0` (destrói um dado-da-função) e o `1a0920` (remove do mapa C) — o `1ae9b0`: por nó da lista `+0x50` chama o `1a0920`; depois `cuLibraryUnload(entrada+0x08)` (slot `2d9ee8`, ver 12000); libera as listas `+0x50`/`+0x40` e a entrada. `funcData+0x08` = o handle da `CUlibrary`. O `1a0920`: `AcquireSRWLockExclusive(global+0x68)`, lookup duplo com o `19f6f0` no mapa C, free do valor `*(elo+0x10)`, unlink, `decq +0x58` (a contagem de elementos), `1ae890(&baldes-contagem+0x50, elem-count)` (o encolhe/rehash), release. No nosso: destruir um dado-da-função remove os módulos do mapa e descarrega a biblioteca.
820. **Novo (96ª rodada):** o `1adf70` + a `1a0490` (a validação por HMAC) — o `1adf70` (único caller: o `19fec0`): `1df1aa`/`1df180`, o ponteiro `2da608` (o blob `0x180252fb0`), 3 métodos `vtable+0x08`, a `1a0490` (16 bytes: HMAC com pads `0x36`/`0x5c` sobre um bloco de 48 bytes — `global+0xb8`, `0x2f32`, PID, TID, `global+0x90`, o ponteiro do objeto, `fp-obj+0x08`, `arg2` — e, por dispositivo em ordem ordinal, `PCI_DOMAIN_ID` + UUID + `PCI_BUS_ID` + `PCI_DEVICE_ID`); compara por dobra SSE com `*(fingerprint+0x20)`; qualquer diferença → `0x67` (103). O hash (o nome do primitivo, 16 bytes de saída) fica como ponto fino. No nosso: a validação do backend amarra o init ao GPU físico (PCI + UUID) e ao processo (PID/TID).
821. **Novo (96ª rodada):** as 11 cargas mortas de `global+0x70` — tabela com os 11 endereços (`1b2291`, `1b2391`, `1b22de`, `1b2300`, `1b23d5`, `1b23f8`, `1b13ce`, `19eaf9`, `1a05f5`, `1a063b`, `1a06d4`): o valor é carregado e sobrescrito na instrução seguinte, nunca usado. Só 3 usos vivos: a `1a19b0`, o `19fec0`, o `1a1c50`. Inferência (não prova): cópia por valor de um struct ou acessor inline que devolve o par estado + ponteiro. No nosso: nada — é registro de método (o disassembly é a autoridade).
822. **Novo (96ª rodada):** o `19f6f0` nos drenos do destrutor — um só call site: `19fbf4`, no dreno 3 (mapa C, baldes `+0x60`, contagem de baldes `+0x50`). Por nó: chave = `nó+0x08`, `link = 19f6f0(...)`; se achou, libera `*(link+0x10)` com o `1b0b60`; se não achou, libera 0 (no-op). Os drenos 1–2 (mapas D/A) usam o `1ae9b0` por nó, sem lookup; o mapa B não tem passe de valores. No nosso: o teardown re-busca a chave no mapa para liberar o valor, em vez de liberar o campo direto.
823. **Novo (96ª rodada):** os 4 mapas do objeto global + o epílogo com 4 drenos (C235) — formato de 24 bytes por mapa: `{int bucket_count; int ?; qword elem_count; void** buckets}` — D (`+0x00`/`+0x08`/`+0x10`), B (`+0x18`/`+0x20`/`+0x28`), A (`+0x30`/`+0x38`/`+0x40`), C (`+0x50`/`+0x58`/`+0x60`). O epílogo (`19fd49`) drena os nós dos QUATRO, nesta ordem: C, A, B, D — zerando baldes, contagem de elementos e contagem de baldes de cada um. O campo do meio (`+0x04`/`+0x1c`/`+0x34`/`+0x54`) nunca é lido nem escrito em lugar nenhum visto até aqui. No nosso: o objeto global tem 4 mapas do mesmo formato de 24 bytes, e o teardown drena os quatro.
824. **Novo (96ª rodada):** a `1a19f0` (4 callers; no `1b1270` é o fragmento `1b13c1`, índice 0) — `1a19f0(array, out, i)`: `i < 0` ou `*array <= i` → 101; senão `*out = array[i+1]`. Callers: `19eb03` (no `19ead0`), `1b13d8` (no `1b13c1`), `1b2315` (no `1b22b0`), `1b240d` (no `1b23b0`). No `1b1270`, o uso é quando não há registro para o ctx corrente E o índice preferido (`TLS+0x84`) != −1 — e o índice passado é 0 (o dispositivo 0), não o preferido; depois `1b21f0(mgr, registro)` o torna corrente. Sem entrada no `.pdata` (o vão `1a19ea`–`1a1a10`). No nosso: o fallback de contexto é sempre o dispositivo 0; o preferido só diz se existe preferência.
825. **Novo (96ª rodada):** C234 — o ctor `19f7f0` ZERA o `+0x08` (não o `+0x10`): `mov %rbp,0x8(%rax)` em `19f83a` (rbp = 0). Mapa de campos da entrada de 0x458 bytes corrigido: escritos `+0x00` = 0, `+0x08` = 0, `+0x18` = 0, `+0x48` = 0, `memset(+0x50, 0, 0x408)`, CS em `+0x20`; buracos `+0x04`, `+0x10`–`+0x17`, `+0x19`–`+0x1f`, `+0x38`–`+0x47`, `+0x4c`, `+0x16c`–`+0x16f`. O método 2 da tabela `+0x90` recebe um campo zerado; o Core nunca lê o `+0x08` de volta (checado no `19f7f0`, no `19f970` e na `1a0490`). Precisa o MAP §5 item 819 ("`+0x08` é um dos campos que o ctor não inicializa"), que fica como história. No nosso: a entrada do dispositivo tem o campo de backend zerado pelo ctor, não lixo do heap.
826. **Novo (96ª rodada):** C233 — o `.pdata` da `1a0bcb` termina em `1a1995`: a entrada é (`1a0bcb`, `1a1995`), 0xdca bytes — não (`1a0bcb`, `1a1b6d`), 0xAA2. A função tem três fragmentos: (`1a0ba0`, `1a0bcb`), (`1a0bcb`, `1a1995`), (`1a1995`, `1a19a6`). A `1a19f0` não tem entrada no `.pdata`; o destrutor `19f9f0` tem 7 fragmentos. No nosso: nada — é correção de registro (o `.pdata` não é a lista completa de funções).

827. **Novo (97ª rodada):** o `1a1c90` — a tabela de nomes → slots do driver, extraída mecanicamente do disassembly (445 pares nome/versão/slot, 360 nomes distintos). Passe 1 via `cuGetProcAddress_v2` (slot `2d9840`): `nome, &tmp_2d95xx, versão, 0`; falhou ou nulo → stub `19ff30`; senão o valor vai para o slot `2d9exx`. Passe 2 via `GetProcAddress` puro (`*2291e8`, com o HMODULE em `rbx+0x78`, `cmove` para o stub). Família das bibliotecas: `cuLibraryLoadData` v12000 → `2d9e90`, `cuLibraryLoadFromFile` v12000 → `2d9ec8`, `cuLibraryUnload` v12000 → `2d9ee8` (escrito nos dois passes, `1a2a76`/`1a9696`, lido só em `1aea08`, no `1ae9b0`), `cuLibraryGetKernel` v12000 → `2d9f00`, `cuLibraryGetModule` v12000 → `2d9f20`; vizinhos: `cuModuleGetLoadingMode` v11070 → `2d9e60`, `cuModuleGetGlobal` v3020 → `2d9df8`, `cuInit` v2000 → `2d97e0`, `cuGetProcAddress` v11030 → `2d9808` / v12000 → `2d9840`, `cuDriverGetVersion` v2020 → `2d9940`, `cuGetExportTable` v3000 → `2da608` (C99). No nosso: o resolvedor do backend guarda cada função do driver num slot nomeado, com stub quando a resolução falha — e o descarregamento da biblioteca tem um só ponto de chamada.
828. **Novo (97ª rodada):** o `1ae890` (o encolhe/rehash) e o `1b2130` (o cresce): gêmeos. Os dois fazem o mesmo resize: menor primo da tabela maior que a contagem (`253110`/`256640`/`256510`, 24 primos idênticos — `0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161`), `calloc(novo, 8)`, re-hash por `nó+0x18 % novo`, free dos baldes velhos; igual ao atual → no-op; `calloc` falhou → o mapa fica como estava; contagem 0 → 0 baldes. O `1ae890` é chamado depois de decrementar (`1a0920`); o `1b2130`, depois de incrementar (`1b1840`). No nosso: o resize do mapa é uma só operação (achar o primo, realocar, re-hashar) — crescer e encolher são o mesmo código.
829. **Novo (97ª rodada):** o `1df1aa`/`1df180`/`1df186` são thunks da IAT: `_time64`, `calloc`, `free`. `1df1aa` → `_time64` (IAT `229be8`); `1df180` → `calloc` (IAT `229838`); `1df186` → `free` (IAT `229850`); bônus: `1df3c6` → `atoi` (IAT `229798`). A `1adf70` corrigida (C237, C238): `tempo = _time64(0)`; `mem = calloc(1, 0x30)`; 3 chamadas `vtable+0x08` com 3 argumentos (código, tempo, `mem+i*0x10`); `free(mem)` no fim. No nosso: a validação usa tempo + alocação + tabela de exportação + HMAC — e as chamadas ao CRT passam por thunks, não por funções próprias.
830. **Novo (97ª rodada):** o valor esperado `*(fingerprint+0x20)` é o 3º identificador. É `mem+0x20` do buffer do `calloc`, escrito pelo objeto da tabela de exportação na consulta de código `0x2f32` (`i = 2`). Vem do driver via `cuGetExportTable` (slot `2da608`, v3000, C99) com o CUuuid `d4082055-bde6-704b-8d34-ba123c66e1f2` (`252fb0`); a comparação é direta de 16 bytes (C215); qualquer byte diferente → `0x67` (103). Os 2 primeiros identificadores só precisam retornar 0. No nosso: o valor esperado da validação vem do backend em runtime, não é uma constante gravada — a identidade da máquina é consultada, não embutida.
831. **Novo (97ª rodada):** o hash da `1a0490`: HMAC com hash próprio de S-box, não SHA1. `19ffb0` (init: zera o estado de 48 bytes e o índice `+0x40`); `1a0130` (o passo por byte: mistura com a S-box de 256 bytes em `252fc0` — uma permutação, não a S-box do AES — e, a cada 16 bytes, 18 rounds de difusão sobre os 48 bytes do estado); `19fff0` (o update por buffer); `19ff40` (o final: padding no estilo PKCS#7, alimenta os 16 bytes de `+0x30`, o digest é o estado `+0x00..+0x0f`). O nome do primitivo não está no Core (C214, R90, confirmado aqui). No nosso: a verificação de integridade usa HMAC com um hash próprio de S-box (não SHA1) — o desenho é o mesmo, sem copiar as tabelas deles.
832. **Novo (97ª rodada):** o `global+0x78` é o HMODULE da `nvcuda.dll`. Único escritor: o `1adda0` (`mov %rax,0x78(%rdi)` em `1adde1`, com o retorno do `LoadLibraryExA("nvcuda.dll", NULL, 0x800)`); zerado na falha (`1adf3a`) e no teardown da falha do passo 2 (`1adb60`, `FreeLibrary` + zero em `1adcc5`). Leitor: o passe 2 do `1a1c90` (`mov 0x78(%rbx),%rcx` + `GetProcAddress`). O ctor o zera. No nosso: o objeto global guarda o handle da biblioteca do backend — e é ele que o resolvedor usa no segundo passe.
833. **Novo (97ª rodada):** o `global+0xc9` é o flag de lazy loading (1 = ligado, 0 = eager). Escrito no `1adda0`: `cuModuleGetLoadingMode` (slot `2d9e60`, v11070) — retorno `0x24` → `+0xc8 = 0`; retorno 0 → `+0xc8 = (modo == 2)`; depois `+0xc9 = +0xc8` (`1adef5`); e a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` (`GetEnvironmentVariableA` + `atoi` != 0 → `movw $0x101, +0xc8`, ou seja, força `+0xc8 = 1` e `+0xc9 = 1`). As duas cópias terminam sempre iguais. No nosso: o carregamento preguiçoso de módulos é um flag, com o driver como primeira fonte e uma variável de ambiente como override.
834. **Novo (97ª rodada):** os leitores do `+0xc9`/`+0xc8`: o desenho eager/lazy inteiro. `1a0230` (`1a042d`): carrega a entrada do mapa B se `[entrada+0x64] != 0` ou `+0xc9 == 0`; `1ae0b0` (`1ae0e7`): a mesma condição, e se for carregar chama o `1af060`; `1af9c0`/`1afad0` (`1afa23`/`1afb23`): chamam o `1afd80` só se `+0xc9 != 0`; `1aee40` (`1aef91`, lê o `+0xc8`): chama o `1af770` só se `+0xc8 == 0` (eager). Eager carrega agora; lazy adia para o `1afd80`. No nosso: eager carrega tudo no início; lazy resolve na hora do uso — o mesmo flag decide os dois caminhos.
835. **Novo (97ª rodada):** o `1afd80` (o resolvedor preguiçoso de uma função). Se `funcData+0x38 != 0` → return 0; senão resolve com o `1b0490`, copia `entrada+0x08` para `funcData+0x10`, e se o byte local for != 0 chama o `cuModuleGetGlobal` (slot `2d9df8`, v3020) para buscar o ponteiro em `funcData+0x08`; retorno 500 → 13; sucesso → `funcData+0x38 = 1`. Dois call sites (`1afa32`, `1afb32`), os dois guardados pelo `+0xc9`. O `1b2cf0` tem só 2 call sites (`1a0449`, `1ae1ae`). No nosso: a resolução preguiçosa de uma função é um flag + uma busca no mapa + o carregamento sob demanda, com 500 tratado como "não achado, tudo bem".
836. **Novo (97ª rodada):** o campo do meio dos mapas é padding de alinhamento. Nenhuma função de mapa toca o `+0x04`/`+0x1c`/`+0x34`/`+0x54`: nem o insert, nem o resize, nem o remove, nem a busca, nem o rebuild, nem o destrutor. O mapa é `{int bucket_count; int pad; qword elem_count; void** buckets}` — o `int` só alinha o qword de `+0x08` em 8 bytes. No nosso: o mapa tem um campo de padding de alinhamento — o formato é `{int, int pad, qword, ponteiro}`.
837. **Novo (97ª rodada):** o mapa B no destrutor: índice não-dono sobre os mesmos dados-da-função do mapa A (em estrutura; a prova por endereço fica para a 98). As entradas do B têm o formato do dado-da-função (`+0x08` handle, `+0x10` erro, `+0x14` once-flag, `+0x64` flag de load) e são carregadas pelo `1ae1f0`, que insere no mapa C (`1a07e0` ← `1ae4ac`); o flush destrói os valores do A (`1ae9b0`) e só libera os NÓS do B; o destrutor faz o mesmo. Só fecha sem vazar e sem double-free se o B for um índice não-dono sobre os mesmos objetos do A. O insert em `global+0x18` não foi localizado (os únicos 2 inserts do DLL miram o mapa do gerenciador em `+0x68` e o mapa C em `+0x50`). No nosso: um mapa pode ser um índice não-dono sobre os objetos de outro mapa — o dono destrói, o índice só aponta.
838. **Novo (97ª rodada):** C239 — a `1a1a60` NÃO lê o `+0xc9`. O disassembly por inteiro (56 linhas) não tem nenhuma referência a `+0xc9`: ela lê o `+0x70` (duas vezes, morto), o `+0x88` e o `mgr+0x08`; traduz o `CUcontext` para um id via `vtable+0x10` do objeto em `mgr+0x08` e acha o registro por busca linear (`entrada+0x08 == id`). Os leitores do `+0xc9` são 4 (`1a0230`, `1ae0b0`, `1af9c0`, `1afad0`); o do `+0xc8` é a `1aee40`. No nosso: nada — é registro de método (o disassembly é a autoridade).
839. **Novo (97ª rodada):** bônus — o `1ae950` (o teardown do global via `atexit`) e o portão de versão do driver. O `1ae950`: guarda com o `1b0c00`; se é a primeira vez, `19f9f0(global)` + `free(global)` + `2d9208 = 0`, e volta pelo `jmp 1b0c80`. O `1adda0` exige driver >= 12000 (CUDA 12.0, `cmpl $0x2ee0, +0xb8; jl fail` → `0x23`) e põe `global+0xbc = versão×1381 + 1373` (sem leitor conhecido). O `1b0b50` é um thunk para `EnterCriticalSection` (IAT `2293a0`). No nosso: o objeto global morre no fim do processo (atexit) e o backend exige uma versão mínima do driver.


840. **Novo (98ª rodada):** as 18 entradas que chamam o `1a1c50` são a superfície da API de runtime CUDA. Os 17 wrappers `19ce30`–`19e7e0` + o `1b0960` (`cudaEventCreateWithFlags` `0x86`, `cudaEventDestroy` `0x88`, `cudaEventRecord` `0x87`, `cudaFree` `0x16`, `cudaGetDevice` `0x11`, `cudaGetDeviceProperties_v2` `0x1b8`, `cudaGetDriverEntryPointByVersion` `0x1d4`, `cudaGetErrorString` `0x0c`, `cudaGetLastError` `0x0a`, `cudaLaunchKernel` `0xd3`, `cudaMalloc` `0x14`, `cudaMemcpyAsync` `0x29`, `cudaMemcpyToSymbol` `0x27`, `cudaMemsetAsync` `0x33`, `cudaPeekAtLastError` `0x0b`, `cudaStreamSynchronize` `0x83`, `cudaStreamWaitEvent` `0x93` — e o `1b0960` = `cuGetExportTable`). Os nomes já estavam na R91 (P91c); a R98 acrescenta o helper e o slot de cada um. No nosso: a superfície de entrada do backend é a API de runtime — cada entrada tem nome, código de trace, helper e slot do driver.
841. **Novo (98ª rodada):** a estrutura comum das entradas. `1a1b40` (NULL → 4) → `1a1c50` (o portão) → o flag DESTA API no objeto em `global+0xa8` (um offset por API) → vtable `*0x10` no `global+0xa0`, `*0x20` e `*0x8` no `global+0x98` (e `*0x18` para resolver a stream, nas cópias) → o helper → o slot do driver → os vtable de novo → return. O descritor de trace na pilha leva a string do nome, o código e o ponteiro `1b0960`. No nosso: toda entrada do backend passa por um portão único e por ganchos de trace antes e depois da chamada real.
842. **Novo (98ª rodada):** o resolvedor em dois passes (`1a1c90`). Passe 1 via `cuGetProcAddress` (slot `2d9840`) com a versão do driver; passe 2 via `GetProcAddress` (KERNEL32) com o HMODULE em `[rbx+0x78]`; o mesmo slot é escrito nos dois passes — passe 1 com o nome simples, passe 2 com o `_v2` (o `2d9df8` = `cuModuleGetGlobal` / `cuModuleGetGlobal_v2`; o `2da198` = `cuMemAlloc` / `cuMemAlloc_v2`); falhou → stub `19ff30`. A ordem dos passes ainda não foi cravada. No nosso: o resolvedor do backend guarda cada função do driver num slot, com stub quando falha — e a versão `_v2` pode sobrescrever a simples.
843. **Novo (98ª rodada):** o slot `2d9df8` e o slot `2d9dd8` (C241, C248). `2d9dd8` = `cuModuleGetFunction` (a string em `253620` é `'cuModuleGetFunction'`); `'cuModuleGetGlobal_v2'` está em `253638` e resolve no `2d9df8` no passe 2; `253610` = `'cuModuleUnload'` → `2d9db0`; `2535f8` = `'cuModuleLoadFatBinary'` → `2d9da0`. A tabela da R97 §1.2 tem essas linhas deslocadas de uma linha. No nosso: nada — é correção de registro.
844. **Novo (98ª rodada):** a assinatura de 4 args do `cuModuleGetGlobal` (C244) e o layout do dado-da-função. `cuModuleGetGlobal(dptr, bytes, hmod, name)`; na `1afd80`: `rcx = &funcData+0x08`, `rdx = 0` (bytes = NULL), `r8 = entrada+0x08` (o hmod), `r9 = funcData+0x18` (o nome). Dado-da-função: `+0x00` flag byte, `+0x08` CUdeviceptr, `+0x10` CUmodule, `+0x14` once-flag, `+0x18` nome, `+0x20`/`+0x30` args do `1b0490`, `+0x38` resolvido, `+0x64` load, `+0x90` mapa. O registro de kernel é outro struct (`+0x08` CUfunction, `+0x10` flag, `+0x28` CUmodule, `+0x30` nome, `+0x48` entrada). No nosso: o dado de um símbolo global carrega o ponteiro, o módulo, o nome e o flag de resolvido — e o registro de kernel é um struct à parte.
845. **Novo (98ª rodada):** as gêmeas `1af9c0` / `1afac0` (C240). A `1af9c0` devolve o ponteiro (`funcData+0x08`); a `1afac0` devolve o tamanho (chama o `cuModuleGetGlobal` inline em `1afb4f` e compara o dptr devolvido com `funcData+0x08` — diferente → 13). A gêmea começa em `1afac0`, não `1afad0` (`.pdata` `1afac0–1afbe6`). Chamadas só de `19f040`. No nosso: o getter de um símbolo global tem duas formas — ponteiro e tamanho — e a do tamanho confere o ponteiro antes de devolver.
846. **Novo (98ª rodada):** o `19ead0` (`cudaGetDeviceProperties_v2`) e o `1aeac0`. `19ead0(dst, idx)`: `1a19f0(global, &local_40, idx)` + `1aeac0(local_40)` + cópia de 0x30c bytes de `elemento+0x50` para `dst`. O `1aeac0` chama `cuDeviceGetAttribute` (slot `2d98e8`) 5 vezes: attr 13 (`CLOCK_RATE`) → `+0x1ac`, 17 (`KERNEL_EXEC_TIMEOUT`) → `+0x1d8`, 20 (`COMPUTE_MODE`) → `+0x1e4`, 36 (`TCC_DRIVER`) → `+0x2b0`, 87 → `+0x2ec` (nome não cravado). O ordinal do dispositivo é `[elemento+0x00]`. No nosso: as propriedades do dispositivo são um bloco copiado de 0x30c bytes, com os atributos preenchidos por consulta ao driver na hora.
847. **Novo (98ª rodada):** o `19ec60` (`cudaGetErrorString`) é uma busca na tabela (C245). Tabela em `0x1802ad6e8` (contagem em `0x180256720`, entradas de 0x18 bytes `{código, +0x10 = string}`); não achou → `'unrecognized error code'` (`0x180252f78`). A `19ec60` NÃO chama a `19ed30` — a `19ed30` é o lançamento real, chamada pela `19ecd0`. No nosso: a mensagem de erro é uma busca linear numa tabela, com um texto padrão quando o código não existe.
848. **Novo (98ª rodada):** `cudaGetLastError` lê e limpa; `cudaPeekAtLastError` só lê. `19eca0`: `1b2660` + `1b2360` (lê e limpa); `19f260`: `1b2660` + `1b2490`, e o `1b2490` é só `mov 0x80(%rcx),%eax; ret` (lê `[obj+0x80]` sem limpar). O `1b2660` obtém o objeto de erro da thread; o `1b2650` o reporta. No nosso: o último erro vive num objeto por thread, e "ler" e "ler sem limpar" são duas funções diferentes.
849. **Novo (98ª rodada):** o `cudaLaunchKernel` por inteiro. `19da70` → `19ecd0` (empacota gridDim/blockDim) → `19ed30`: `1b2380` + `EnterCriticalSection` + `1b00b0` (o resolve-de-kernel, 2º caller do `1af770`) + `cuLaunchKernel` em `*2d94f8` (ver `0x1b58`) ou `*2d94b0` (ver `0xfa0`), escolhido por um flag em `[rsp+0x100]` (ainda não identificado). A `19da70` é a única caller da `1a19b0` e da `1af6a0`. No nosso: o lançamento resolve o kernel sob uma seção crítica antes de chamar o driver — e guarda dois slots do mesmo símbolo, escolhidos por um flag.
850. **Novo (98ª rodada):** o `cudaMalloc`, o `cudaMemcpyAsync` e o `cudaMemsetAsync`. `19eed0` → `1b2280` + `1b26b0` (o wrapper do `cuMemAlloc`, slot `2da198`; tamanho 0 → `[out] = 0`, return 0). `19ef60` → `19ef80` → `1b2280` + `1b29e0` (despacha para `cuMemcpyAsync`/`cuMemcpyDtoDAsync`/`cuMemcpyDtoHAsync`/`cuMemcpyHtoDAsync`, 4 tipos × 2 slots). `19f1a0` → `19f1c0` → `1b2280` + `1b2c70` (o slot do memset ainda não foi lido). No nosso: alocar, copiar e preencher passam pelo mesmo esqueleto (adquirir o contexto, chamar o driver, reportar o erro) — e a cópia despacha pelo tipo de origem/destino.
851. **Novo (98ª rodada):** o `1b0960` (`cuGetExportTable`) com o cache de 3 UUIDs. Checa a tabela em `0x1802565e0` (3 entradas `{uuid_ptr, table_ptr}`) antes de chamar o driver: `b646c6a2-110b-294a-890a-2e89ad00abd0` → `0x180259ef8` (0x20), `ff5530a2-83de-5b45-a44d-9276caefbbbd` → `0x180259ed8` (0x10), `10cdde21-b3aa-314c-b4e3-d5b587cd3679` → `0x180259ee8` (0x10). Não achou → `1a1b40` + `1a1c50` (falhou → 999) → tail-jump para `*2da608`. No nosso: as tabelas de exportação que o backend usa vivem num cache de 3 entradas antes de pedir ao driver.
852. **Novo (98ª rodada):** os thunks confirmados pela tabela de importação. `1b0aa0` = `AcquireSRWLockShared`, `1b0ab0` = `AcquireSRWLockExclusive`, `1b0d70` = `ReleaseSRWLockShared`, `1b0d80` = `ReleaseSRWLockExclusive` (KERNEL32); `1df114` = `memset` (VCRUNTIME140); `1b0b60` = `free` com NULL check; `1b0ac0` = `calloc`; `1b0c20` = `malloc`; `*2291e8` = `GetProcAddress`. O `1b0b40` (`DeleteCriticalSection`) é um stub que não faz nada. No nosso: as primitivas de sincronização e de heap do backend passam por thunks da IAT — e o "delete" da seção crítica pode ser um no-op.
853. **Novo (98ª rodada):** os 4 mapas do global e o rebuild (C242, C243). D (`+0x00`), B (`+0x18`, o índice não-dono), A (`+0x30`, o dono — os valores são destruídos via `1ae9b0`), C (`+0x50`). A `1b1900` reconstrói o mapa do gerenciador (`mgr+0x68`) A PARTIR do mapa do ctx (`ctx+0x40`) — direção corrigida. Os únicos 2 inserts do DLL são a `1b1840` (← `1b0dc0` → mapa do gerenciador) e a `1adce0` (← `1a07e0` → mapa C). A prova por endereço do mapa B continua pendente. No nosso: o objeto global tem 4 mapas do mesmo formato, um deles é um índice não-dono sobre os objetos de outro, e o rebuild copia de um mapa para outro — a direção importa.
854. **Novo (98ª rodada):** o `+0xbc` é write-only no Core (P97e, re-verificação). O único acesso no Core é a escrita na `1adda0` (`versão×1381 + 1373`); a amostra `0xbe174` é uma função de tempo sobre outro struct. A R92 (P92b) já tinha chegado à mesma conclusão. No nosso: nada — é registro de método.
855. **Novo (98ª rodada):** o mapa de callers do caminho de lançamento. `1a19b0` só de `19dba7` (na `19da70`); `1af6a0` só de `19dbcf` (na mesma); `1af770` de `1aefa3` (na `1aee40`) e `1b0192` (na `1b00b0`); `1a19f0` com 4 callers (`19eb03`, `1b13d8`, `1b2315`, `1b240d`); `1ae190` só de `1af8be` (na `1af860`); `1af940` de `1b19ce`/`1b1d05`/`1b1e95` (o trio rebuild/poda); `1b2280` de 9 helpers; `1b2660`/`1b2650` de todos os helpers. No nosso: o caminho de lançamento pede o contexto e carrega o módulo antes de resolver o kernel — e o mapa de callers é o que prova quem usa o quê.
856. **Novo (99ª rodada):** a prova por endereço do mapa B (P98a). O `1ae570(global, funcData)` insere o MESMO ponteiro nos mapas `+0x00` e `+0x18` (B) — nós de 0x18 bytes `{+0x00 = próximo, +0x08 = valor, +0x10 = hash}`, via `19f6f0` (FNV-1a) + `malloc(0x18)`; EnterCS `2dad98`, `AcquireSRWLockExclusive(global+0x48)`; se `[global+0x70] == 1` chama `1b1f50([global+0x88], hash)`. Chamado via `19f550` a partir de 5 sites fora do Core (`0xde593`, `0xe9156`, `0x155756`, `0x171f3c`, `0x17257c`), cada um pareado com uma chamada a `19f520` por perto. No nosso: o registro de um símbolo escreve o mesmo ponteiro em dois índices — um de consulta e um de registro — e notifica o gerenciador quando o sistema já está no estado 1.
857. **Novo (99ª rodada):** a identidade do mapa em `global+0x00` (P98a). É o índice "vivo": os mesmos ponteiros que o B, consultado pelas gêmeas via `1a1be0` como fallback quando o B erra (busca plana por baldes, não por hash-slot); valores destruídos via `1ae9b0` no dreno 1 do destrutor, enquanto os nós de B só são liberados. No nosso: o índice de consulta é uma varredura plana por baldes — não precisa de hash quando o conjunto é pequeno e a consulta é de fallback.
858. **Novo (99ª rodada):** o inseridor do mapa A e o ciclo de vida (P98a). O fragmento `1a0b07` (da mesma função que o `1a09d0`) insere a entrada (`rdi`) no mapa A (`+0x30`) quando a chave está AUSENTE de B; depois salta para `1a0ab9` (a remoção de `+0x00`). A e B são disjuntos por construção. Ciclo de vida: entra em `+0x00` e B via `1ae570` → o `1a09d0` remove de B e de `+0x00`; se estava em B → liberado na hora; se não estava em B → estacionado em A, valores destruídos depois pelo flush/destrutor via `1ae9b0`. No nosso: o que sai do índice vivo sem estar no índice de registro vai para um mapa de estacionamento — e é destruído depois, não na hora.
859. **Novo (99ª rodada):** o mapa do ctx e os wrappers de registro (P98a). O `1afe30(ctx, valor)` insere no mapa do ctx em `+0x40` (EnterCS em `obj+0x88`; callers `0x1b16bc` e `0x1b1fb4`, em `1b1f50`); o `1aff00` é o removedor gêmeo no mesmo mapa (caller `0x1b2044`, em `1b1fe0`). O rebuild `1b1900` itera `ctx+0x40` → `mgr+0x68`. Wrappers: `19f550` (register, 5 sites externos) e `19f6c0` → `1aea60` (unregister, site `0x19f6de`). Callers do `1ae7d0` (resize): `1a09d0`, `1a0b07`, `1ae570`, `1afe30`, `1aff00`. No nosso: o registro e o unregister são wrappers finos sobre um inseridor e um removedor com trava — e o resize é compartilhado por todos.
860. **Novo (99ª rodada):** os dois passes do `1a1c90` são alternativas (P98b, C250). Sonda: `GetProcAddress(hmod, "cuGetProcAddress")` → slot `2d9840`; se NULL → fase 2; sonda `cuGetProcAddress("", &temp, 0, 0)`; se retorna `0x22` (34) → fase 2. Fase 1 (`1a1c90–1a8d17`, via `cuGetProcAddress`) até o `ret` em `1a8d17`; fase 2 (`1a8d18–1adb5b`, via `GetProcAddress`) só se a sonda falhar. Únicas entradas na fase 2: os dois `je 1a8d18` (`1a1cd2`, `1a1cf8`). Nenhum slot é escrito duas vezes numa mesma execução. No nosso: a resolução de símbolos tem dois caminhos — o moderno (por versão) e o legado (por nome) — e a escolha é feita por uma sonda, não por tentativa e erro.
861. **Novo (99ª rodada):** a contagem final do resolvedor (P98b, C251). Fase 1 = 445 slots / 360 nomes (confirma a R94, corrige a R59: 444/361); fase 2 = 445 slots / 445 nomes; o mesmo conjunto de slots nas duas fases. 135 slots mudam de nome entre as fases: 133 variantes de sufixo + 2 `_v3` (`cuStreamGetCaptureInfo` em `2d9720`/`2d9750`). Fase 2 tem 65 nomes `_v2`. No nosso: o mapa de símbolos tem 445 entradas — e a contagem é a prova de que o mapa está completo.
862. **Novo (99ª rodada):** os valores finais dos slots-chave (P98b). `2d9df8` = `cuModuleGetGlobal` v3020 / `cuModuleGetGlobal_v2`; `2da198` = `cuMemAlloc` v3020 / `cuMemAlloc_v2`; `2d94f8` = `cuLaunchKernel` v7000 / `cuLaunchKernel_ptsz`; `2d94b0` = `cuLaunchKernel` v4000 / `cuLaunchKernel`; `2d9dd8` = `cuModuleGetFunction` v2000 nas duas; `2d9840` = `cuGetProcAddress` v12000 / `cuGetProcAddress_v2`; `2d9da0` = `cuModuleLoadFatBinary` v2000; `2d9db0` = `cuModuleUnload` v2000. Verificado à mão no bloco da fase 2 em `1aad65`. No nosso: cada símbolo do driver tem um slot fixo — e a versão mínima pedida na fase 1 diz qual API o código espera.
863. **Novo (99ª rodada):** o flag da `19ed30` (P98c). `[rsp+0x100]` = 7º argumento de pilha (5 pushes + `sub 0xa0` → `rsp = R-0xc8`); a `19ecd0` escreve byte 0 ali; teste em `19ee4a`: == 0 → `*2d94b0`, != 0 → `*2d94f8`. Único caller da `19ed30` é a `19ecd0` (site `0x19ed21`) → pelo caminho `cudaLaunchKernel`, sempre `*2d94b0` (`cuLaunchKernel` v4000); o ramo `*2d94f8` (v7000) é morto por esse caminho. No nosso: o lançamento do kernel usa sempre o mesmo slot — o segundo slot existe no código, mas nenhum caller vivo o escolhe.
864. **Novo (99ª rodada):** o `1b2c70` e os 4 slots do memset (P98d). `[rsp+0x50]` = 5º arg (1 = async), `[rsp+0x58]` = 6º arg (flag de versão: != 0 → v7000, 0 → v3020); `2daa78` `cuMemsetD8` v7000, `2daa58` `cuMemsetD8` v3020, `2daad0` `cuMemsetD8Async` v7000, `2daab0` `cuMemsetD8Async` v3020; `r8` (count) == 0 → return 0. A `19f1c0` escreve byte 1 (sempre async) e repassa seu 5º arg de pilha como 6º; a `19f1a0` escreve byte 0 como 5º arg da `19f1c0` → sempre `*2daab0` = `cuMemsetD8Async` v3020; os outros três slots são mortos por esse caminho. No nosso: o preenchimento de memória é sempre assíncrono e sempre na versão 3020 — os outros três caminhos são código morto por esse caminho.
865. **Novo (99ª rodada):** o nome do atributo 87 e a correção do 36 (P98d, C249). Attr 87 = `CU_DEVICE_ATTRIBUTE_SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO` (vizinhos 86 `HOST_NATIVE_ATOMIC_SUPPORTED`, 88 `PAGEABLE_MEMORY_ACCESS`); o `1aeac0` preenche 13 → `+0x1ac`, 17 → `+0x1d8`, 20 → `+0x1e4`, 36 → `+0x2b0`, 87 → `+0x2ec` — os 5 agora têm nome. **C249: attr 36 = `MEMORY_CLOCK_RATE`, não `TCC_DRIVER`** (o `TCC_DRIVER` é o 35). No nosso: as propriedades do dispositivo que o backend lê são 5 — e o nome certo de cada uma importa para não confundir frequência de memória com modo TCC.
866. **Novo (99ª rodada):** o `esi` da `1af7f6` (P98e). `esi` = 4º argumento (`r8d`) da `1af770`; se `esi == 0` e `cuModuleGetFunction` retorna 500 (`CUDA_ERROR_NOT_FOUND`) → return 0 (perdoado). `1b00b0` (lançamento) põe `r8d = 1` → NOT_FOUND é erro; `1aee40` (validação) põe `r8d = 0` → NOT_FOUND perdoado. No nosso: o resolve-de-kernel tem um flag "exigir o kernel" — o lançamento exige, a validação perdoa.
867. **Novo (99ª rodada):** a `1af770` por inteiro (P98e). Se `[rdx+0x10] != 0` → return 0; `1b0490(rdx+0x38, rbx+0x48, &local_38)`; se `eax != 0` → erro `19f380`; se `!local_38`: `[rbx+0x28] = [entrada+0x08]` (CUmodule), return `19f380([entrada+0x18])`; senão `cuModuleGetFunction(&rbx+0x08, hmod, nome)` (slot `2d9dd8`); `esi == 0 && eax == 500` → return 0; `eax == 0` → `1b0dc0(manager, [rbx+0x08], rbx)`, `[rbx+0x10] = 1`, return 0; senão `19f380(eax)`. No nosso: resolver um kernel é pedir o contexto, carregar o módulo, resolver a função e registrar o handle — com perdão do NOT_FOUND só na validação.
868. **Novo (99ª rodada):** o `1a1be0(table, key)` por inteiro (P98e). Varredura plana por baldes (`r8 = [rcx+0x10]`, contagem = `[rcx]`, fim = `r8 + contagem*8`); primeira entrada não-nula `r9`; `r10 = [r9+0x08]`; percorre a lista via `[rax+0x40]` comparando `[rax] == rdx`; achou → devolve `r10`; não achou → 0. `rcx` = global (mapa `+0x00`). Callers só as gêmeas (`1afa64`, `1afb90`), com a chave = primeiro qword do 1º argumento da `19f040` (wrapper do `cudaMemcpyToSymbol`). Se NULL → caminho `ebx = 13`. Os nós da lista `+0x40` são alocações de 0x18 bytes da cauda da `1aee40`. No nosso: a busca de um símbolo pelo endereço é uma varredura plana — e o fallback das gêmeas é o que decide se o símbolo já está registrado.
869. **Novo (99ª rodada):** as correções C249–C252 desta rodada. C249 (attr 36 = `MEMORY_CLOCK_RATE`); C250 (as fases do `1a1c90` são alternativas — o slot não é preenchido duas vezes); C251 (445 slots / 360 nomes na fase 1 — confirma a R94, corrige a R59); C252 (há mais inserters além dos 2 helpers — `1ae570`, `1a0b07`, `1afe30`). No nosso: cada correção é um erro de leitura anterior que o executável desfez — e o registro delas é o que impede o erro de voltar.

## 8. Teste interno com vídeos — o que foi feito e achado

Relatório completo em `v0.3.1/TESTE_VIDEOS.md`. 7 vídeos gratuitos (Pexels,
licença livre), cortados para ≤20 s em 960×540: reunião, homem olhando para a
tela, fone olhando para baixo, telefone, mulher de óculos olhando para o laptop,
óculos com luz fraca, vista de lado com óculos. Harness `testar_videos.py` roda
warp E geometric nos mesmos quadros (1 em cada 5, 640×480).

- Funcionou: v02 e v04 (de frente, perto) — correção visível nos dois modos,
  sutil, sem deformar a íris e sem apagar o brilho. Detecção 98–99%,
  corrigindo 93–99%. v06/v07 (luz fraca, lado, reflexo): correção desligou
  corretamente, não inventou olho nem estragou a imagem. Nada travou.
- 3 maiores problemas: (1) warp lento e oscilante (p90 72–76 ms vs geometric
  3–10 ms; total 50–85 ms/quadro neste computador); (2) rosto some e volta fora
  do caso ideal (detecção v01 1%, v03 8%, v07 25%, v06 56%); (3) rosto longe =
  correção invisível (v05, olho com 12 px, corrige 85% mas nada muda nos pixels).
- Melhorias da v0.3.1 (testadas antes/depois nos mesmos 7 vídeos): segura o
  rosto 0,25 s (v06 56,4% → 82,1%, v07 25% → 42%); aviso de rosto pequeno
  (olho < 18 px); troca automática para o Geometric se continuar lento.
- Ressalva: ms da 2ª rodada ficaram maiores porque a inspeção do Broadcast
  rodava junto neste computador. Não comparar ms entre rodadas. Este VM tem
  poucos núcleos compartilhados — o Xeon de 8 núcleos do Tonny deve ser mais
  rápido. O número real só existe no PC dele.

## 9. Fluxo / rotina — seguir até o objetivo

1. ~~Baixar o Broadcast e inspecionar~~ — CONCLUÍDO (seção 7.1).
2. ~~Teste interno com vários vídeos~~ — CONCLUÍDO (seção 8) → v0.3.1.
3. ~~Mapear o pipeline do Broadcast~~ — CONCLUÍDO (seção 7.2).
4. **Avisar o Tonny** ao fim de cada etapa: o que aconteceu, o que funcionou,
   o que falhou, o que melhorou. Ele pediu expressamente para ser avisado.
5. **Aplicar o que foi aprendido** do Broadcast + vídeos na v0.4 (prioridades
   na seção 7.3), sempre 100% Windows 10/11, sempre CPU, sempre 640x480 como padrão.
6. **Primeiro teste no PC do Tonny** (só ele pode fazer): instalar.bat →
   verificar.bat → iniciar.bat, anotar ms, testar G (liga/desliga), V (warp/geometric),
   H (reflexo), O (oclusão), depois chamada de teste no Zoom/Teams/Meet com OBS Virtual Camera.
7. **Coleta e treino do modelo pessoal** só depois que o modo warp ficar natural ao vivo:
   coletar.bat (8 rodadas) → treinar.bat → comparar com M e comparacao.png.
   Se o teste honesto mostrar melhora zero, NÃO usar o modelo pessoal.
8. **Repetir o ciclo** (testar → analisar → melhorar) até: olho natural ao vivo,
   abaixo de 33 ms/quadro no Xeon, funciona no Win10 e no Win11, aparece como
   câmera no Zoom/Teams/Meet.

## 10. O que ainda só o teste real pode provar

- Se fica natural num rosto real ao vivo.
- Quantos ms/quadro dá no Xeon E5-2630 (não no servidor de teste).
- Se a OBS Virtual Camera aparece e funciona no Windows dele.
- Óculos, luz fraca, mão/cabelo cobrindo o olho, cabeça virada — na vida real.

## 11. Arquivos principais — onde buscar

- Este arquivo: `~/workspace/projetos/contato-visual/PLANO_MESTRE.md`
- `~/workspace/projetos/contato-visual/v0.2-original/` — original, intocado
- `~/workspace/projetos/contato-visual/v0.3/` — v0.3 entregue
- `~/workspace/projetos/contato-visual/v0.3.1/` — v0.3.1 entregue (TESTE_VIDEOS.md)
- `~/workspace/projetos/contato-visual/contato-visual-v0.3.zip` — zip da v0.3
- `~/workspace/projetos/contato-visual/contato-visual-v0.3.1.zip` — zip da v0.3.1
- `~/workspace/projetos/contato-visual/inspecao-broadcast/` — download + INSPECAO_BROADCAST.md + INSPECAO_BROADCAST_PROFUNDA.md + INSPECAO_BROADCAST_RODADA2.md + INSPECAO_BROADCAST_RODADA3.md + instalador v2.3.0
- `~/workspace/projetos/contato-visual/PIPELINE_BROADCAST.md` — pipeline 10 passos + adaptação
- `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md` — análise individual do Broadcast: tudo sobre ele num arquivo só para consultar direto, sem ficar preso só na memória; complemento do Plano Mestre
- `~/workspace/projetos/contato-visual/MAPEAMENTO_COMPLETO.md` — mapeamento completo concluído 2026-12-04 04:00, atualizado na 2ª e 3ª rodadas: 8 DESCONHECIDOS (2 resolvidos, 4 parcialmente, 2 continuam), trava RTX (limiar do driver é o inteiro 57261; hosts file), pesos, o que muda na v0.4
- `~/workspace/research_notes/github-eye-contact-50-repos-20261204-0458/report.md` — pesquisa dos 50 repos
- `~/workspace/research_notes/eye-contact-alternatives-amd-20261204-0133/report.md` — pesquisa de alternativas

## 12. Regra Mestre — Loop de 100 rodadas (extremamente importante)

**Registrado em 2026-12-04 04:58 a pedido do Tonny. Seguir esta linha de raciocínio sempre.**

- A inspeção do Broadcast funciona em **rodadas, quase um loop infinito: até 100 rodadas**.
- Cada rodada testa de uma forma **diferente**: verifica, tenta, busca alternativa,
  sempre mexendo no executável, trabalhando com ele, destrinchando totalmente
  o arquivo do NVIDIA Broadcast.
- Sempre focado no **executável** e sempre no **direcionamento dos olhos**,
  mas pegando **tudo que aparecer na frente** — todas as informações do executável.
- Se tiver dúvida sobre um assunto, vai pesquisar na internet sobre aquele
  assunto e **volta para a rodada e para o objetivo**, sempre focado.
- Ao fim de cada rodada, documentar o que foi feito e o que ainda falta, para
  a próxima rodada começar de onde esta parou, com um ângulo diferente.
- Não parar no "desconhecido" sem tentar outra forma. O objetivo sempre é
  extrair o máximo possível do executável, anotando tudo, sem faltar nada.
- **Documentar em tempo real (regra do Tonny, 2026-12-04 05:40):** cada achado,
  ferramenta, erro e log é salvo no arquivo na hora, não só no final da
  rodada, para não perder nada se cair a energia ou o trabalho parar. O que
  já foi feito fica salvo e registrado, e a próxima rodada continua de onde
  parou até ter 100% do executável da NVIDIA.
- **REGRA BLOQUEADA (Tonny, 2026-12-04 06:29): NÃO perguntar e NÃO sugerir
  RTX (nem 2060, nem nenhuma), NÃO sugerir comprar placa, NPU ou qualquer
  hardware, NÃO sugerir nada pago e NÃO sugerir nada que peça cartão de
  crédito. Tonny não tem cartão de crédito, não vai comprar cartão, não vai
  gastar dinheiro com isso. Tudo que gasta dinheiro já está removido/bloqueado
  automaticamente — não perguntar novamente. Foco só no objetivo: verificar
  o arquivo executável e criar o nosso próprio programa, gratuito, no PC que
  ele já tem.**
- **Caminho do nosso próprio sistema (regra do Tonny, 2026-12-04 06:13):**
  NÃO recriar os arquivos do Broadcast sem a trava nem burlar a checagem
  deles — mesmo se desse, não adiantaria, porque o modelo não está no
  instalador e precisa de CUDA/Tensor Cores que a RX 580 não tem. O caminho
  é criar o NOSSO próprio sistema, com a mesma estrutura do Broadcast e sem
  trava, rodando no processador (CPU), sem RTX e sem NPU — igual ao contorno
  do bloqueio NPU do Windows Studio Effects. A engenharia reversa serve para
  copiar a estrutura/metodologia, não o arquivo deles. Quando a base do
  executável estiver completa (100% rastreado), aplicar tudo na v0.4 do nosso
  projeto (Contato Visual).
- **Alternativas ao CUDA / ponto em comum (anotado 2026-12-04 06:18):** o ponto
  em comum entre NVIDIA (CUDA/Tensor Core) e Windows Studio Effects (NPU) é
  a inferência de rede neural — a mesma matemática (multiplicação de matriz),
  só muda o hardware que acelera. Alternativas ao CUDA para o nosso sistema,
  a investigar por qualidade/velocidade no PC do Tonny: ONNX Runtime em CPU
  (o que já usamos), DirectML (roda na RX 580 via DirectX 12, promissor),
  OpenVINO (CPU), Vulkan/ROCm (limitados no Windows). Qualidade tem que ser
  igual à do Broadcast, senão não vale. Windows Studio Effects é um segundo
  ângulo a analisar depois (não destravar NPU que não existe, e sim entender
  a estrutura dele) — o foco agora continua 100% no rastreamento do
  executável do Broadcast.
- **Pensamento do programador / caminho da instalação (regra do Tonny,
  2026-12-04 06:34 — base da base, fundamental):** entender o núcleo da
  instalação — o programador colocou um bloqueio sim/não (tem placa? sim →
  instala, não → trava), e depois da checagem vem o caminho e a ordem: quais
  programas ele checa, em que ordem, o que instala primeiro, o que gera
  depois. Se entender o caminho, entende a tecnologia, porque entende o
  pensamento de quem programou. Isso tem que estar registrado nos arquivos.
- **Ordem de prioridade dos 5 parciais (Tonny, 2026-12-04 11:04):** PRIMEIRO
  o 2 (arquitetura exata do modelo), o 3 (número interno da oclusão) e o 4
  (normalização exata pela pose) — são os mais importantes, porque através
  deles dá para buscar as outras informações. O 1 (pesos) só se descobre
  depois de saber toda a estrutura e ter o código, com o tempo. O 5
  (latência no PC dele) não dá para analisar sem placa — só testando, e para
  testar precisa ter toda a informação primeiro. Então: 2, 3 e 4 primeiro,
  depois o restante.
- **REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37 — já tinha sido
  pedida antes e não foi seguida):** ao fim de CADA rodada, avisar o Tonny
  IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem dos 8
  DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só aviso, nunca
  pular uma rodada, nunca deixar o Tonny descobrir que rodadas terminaram
  só quando ele pergunta. As rodadas 24–27 foram feitas mas o aviso não
  chegou — ele só soube quando perguntou "E aí?" às 17:35. Isso não pode
  se repetir. O aviso é parte da rodada: a rodada só está completa quando
  o Tonny foi avisado.
- **REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
  toda vez que uma rodada terminar, subir também os arquivos atualizados
  direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
  nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
  deixar tudo registrado lá, em formato correto, e não perder nada. Nada
  pode se perder. O upload para o GitHub é parte da rodada, como o aviso:
  a rodada só está completa quando os arquivos estão no GitHub e o Tonny
  foi avisado. Usar a API do GitHub (bulk upload em
  `~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`),
  nunca o .exe (198 MB, acima do limite) e nunca pesos copiados.
- **REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item pendente NÃO
  trava a rodada nem o upload. Achou uma informação que depende de outra?
  Sobe assim mesmo, deixando BEM CLARO, com observação explícita, o que
  ficou faltando, item por item. Senão nunca se passa para a próxima
  rodada — o trabalho é sempre puxar um novelo, cada rodada puxa uma
  informação nova. Marca-se o que falta, com clareza, e segue.
- **O TRABALHO É UM QUEBRA-CABEÇA (Tonny, 2026-12-04 18:00):** pode ficar
  pendente, mas tem que continuar de onde parou, com a observação. Uma
  função vai para um caminho, mas você não tem todo esse caminho — você
  pega a parte do caminho que achou e registra o que encontrou, deixa
  guardado e bem claro: "tem que voltar nesse ponto aqui para achar
  algumas coisas". O Ghidra pega parte do programa até achar algumas
  coisas, e assim se cria um fluxo: encontra os pedaços de cada coisa e
  vai montando, como um quebra-cabeça. Essa é a melhor forma, e tem que
  ficar bem claro em todo lugar.
- Rodadas feitas até agora: 1 = inspeção inicial, 2 = radare2/pefile/objdump,
  **3 = concluída (Ghidra + alternativas — ver §7.5, incl. run 4 do Ghidra
  com o decode NvAPI do `isTensorCoreGPU()`, registrada em tempo real)**,
  **4 = concluída (ver §7.6 — `CheckConstraint`, init NvAPI, fim dos 2
  desconhecidos restantes: reflexo resolvido, oclusão parcialmente
  resolvida; contagem nova 3/5/0)**.
  Próximas rodadas: 5 a 100, cada uma com um ângulo diferente, até não
  haver mais informação nova ou o Tonny pedir para parar.
- Cada rodada entrega um relatório `inspecao-broadcast/INSPECAO_BROADCAST_RODADA<N>.md`
  e atualiza `BROADCAST_ANALISE.md` e `MAPEAMENTO_COMPLETO.md`.

## 13. Histórico de atualizações deste arquivo

- 2026-12-04 (criação): objetivo, PC, situação, projeto v0.3, repositórios, regras, fluxo.
- 2026-12-04 04:00: mapeamento completo concluído, com prioridade corrigida
  pelo Tonny (fonte principal = o executável, internet só como complemento).
  Inspeção profunda do binário: strings e PE de `NvBroadcastCore.dll`, OTA
  utility, MCP exe, câmera virtual, `.nvi`; cabeçalho JSON do `app.asar`
  (17.860 arquivos). Trava RTX dupla (técnica + intencional, 5 camadas,
  critério Tensor Cores + driver ≥ 572.61). Pesos: não estão no instalador;
  oferecidos em parte via NGC/NIM v1.5.1 e AR SDK, formato TensorRT, conta
  NGC + chave obrigatórias — não baixar nem reutilizar. 8 DESCONHECIDOS:
  2 resolvidos, 3 parcialmente, 3 continuam. Novo item p/ v0.4: sensibilidade
  de tamanho do olho (2–6, padrão 3). Detalhe em MAPEAMENTO_COMPLETO.md §7.4.
- 2026-12-04 (3ª rodada): Ghidra 12.2 instalado (JDK 25), DIE 4.0.0,
  descompilação do Core e do ThinClientExt — setup do GazeWarp
  (`FUN_1801672a0`: ModelDir primeiro, UseCudaGraph=0, OutputHeadTranslation),
  latência (`FUN_1801286a0`: janela deslizante, cooldown > 120 s confirmado),
  `isTensorCoreGPU` (`FUN_10004ff0`) e portão RTX+driver (`FUN_1000c46c`,
  limiar inteiro **57261**), hosts file (`127.0.0.1
  maxine-plugin-extensions.nvidia.com`). Arquivo completado com todas as
  áreas (fundo, áudio/voz, enquadramento, luz, arquivos, telemetria,
  Stream Deck/S2S/LivePortrait). Contagem mantida: 2 resolvidos, 4
  parcialmente, 2 desconhecidos (5 e 6). Novos itens p/ v0.4: aviso de
  latência alta (110%, 36,67 ms) e expor a translação da cabeça. Detalhe
  em §7.5, BROADCAST_ANALISE.md §3.6 e MAPEAMENTO_COMPLETO.md §4.5.
  Run 4 do Ghidra **concluída e registrada em tempo real** após o
  fechamento inicial: `isTensorCoreGPU()` usa **NvAPI** (correção da
  2ª rodada), 0x20010/0x20050/351 resolvidos, `FUN_1000c563` é epílogo
  de sucesso; novos desconhecidos: 3 IDs NvAPI privados.
- 2026-12-04 (4ª rodada): `CheckConstraint` descompilado (Ghidra run 5a,
  `FUN_1000b520` — 6 constraints, incluindo a nova `RTXVoiceRemovalCheck`
  e o código de falha 7); init NvAPI + 4 thunks (hooks de tracing pré/pós
  em toda chamada NvAPI; `nvpowerapi.dll` e modo 1 são código morto neste
  build); **17 variantes de hash, 0 acertos — IDs NvAPI não são
  deriváveis do nome**; duas cópias do ThinClientExt idênticas; `.rsrc`
  do instalador/`setup.exe`; telemetria do gateway MCP (não vaza caminhos
  de arquivo); divergência VAD (`.inf` 1.1.0.1 vs `.nvi` 1.0.1.42).
  **Os 2 desconhecidos restantes mudaram de status:** nº 5 (reflexo)
  RESOLVIDO como negativo documentado e nº 6 (oclusão) PARCIALMENTE
  RESOLVIDO (flag `DetectClosure`, padrão On no AR SDK). **Contagem nova:
  3 resolvidos, 5 parcialmente, 0 desconhecidos.** Novos itens p/ v0.4:
  transição linear Low→High, oclusão como flag, `EyeSizeSensitivity`
  2–6 com divergência documentada. **Confirmação do Tonny (05:54): FOCO
  TOTAL 100% no executável** — nada de comprar/NPU; engenharia reversa
  completa primeiro, repositórios depois. **Reforço do Tonny (06:01): o
  desconhecido tem que ser descoberto — análise linha por linha, código
  por código, até 100% do executável.** Runs 6 e 7 do Ghidra no Core
  concluídas (classe `NvMaxineGazeWarp`: `getOTAPaths`, fábrica de
  efeitos, criação preguiçosa, Run por quadro com mutex de 5.000 ms e
  reload na mudança de sensibilidade, roteador de parâmetro, executor do
  pipeline; `FUN_180143190` sem papel confirmado — **resolvido na rodada
  5 (montador da cadeia)**. Imports do Core: 0 NvAR — **SDK dinâmico
  via `nvARPose.dll`, não estático (correção da rodada 5)**. Detalhe em
  §7.6, BROADCAST_ANALISE.md §3.7 e
  MAPEAMENTO_COMPLETO.md §1, §4.6 e §5.
- 2026-12-04 (6ª rodada): as 3 variantes de "processar um quadro"
  **RESOLVIDAS** — os 3 modos de reconcile do grafo de nós (`fresh` /
  `incremental` / `resolution-retarget`); `FUN_180144300` (destruir nós
  obsoletos) e `FUN_180144cd0` (busca no mapa) **RESOLVIDOS**; run 11 do
  Ghidra (`FUN_180144000`, `FUN_180120490`, `FUN_18014c1b0` — fps
  para o Face Track [registrado como proporção largura/altura —
  corrigido na rodada 12], erro -12); **capa com backend
  `pefile` no ThinClientExt ENCERRADO**; manifesto do `setup.exe`
  **RESOLVIDO** (5 GUIDs `supportedOS`; Win 10 vive no `setup.cfg`);
  `NvBroadcastContainer` **RESOLVIDO** (entrada legada de
  desinstalação); flags da OTA utility mapeadas por strings (teste
  offline **pende da decisão do Tonny**); **caminho completo da
  instalação mapeado passo a passo** e **pensamento do programador
  REGISTRADO** (portões sim/não, ordem ambiente → SO/arquitetura →
  driver/GPU → pacote → migração → instalar; "preparar → colocar →
  configurar → ligar"). **REGRA BLOQUEADA do Tonny (06:29):** nada de
  RTX, nada de comprar hardware, nada pago, nada de cartão de crédito.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5 parcialmente,
  0 desconhecidos. Novo item p/ v0.4: logs por falha no estilo do
  reconcile. Detalhe em §7.8, BROADCAST_ANALISE.md §3.9 e §10.22,
  MAPEAMENTO_COMPLETO.md §4.8 e §5 item 19.
- 2026-12-04 (9ª rodada): vtable do `NvMaxineGazeWarp` inteira
  RESOLVIDA (0x1802478c0, 15 slots); **o 2º argumento do slot 2 (3º
  do roteador) é o CUDA stream**; ordem exata do configurar (preset
  → criar → ModelDir = string do preset → CUDAStream →
  `UseCudaGraph`=0 → `Landmarks_Size`=68 → `EyeSizeSensitivity`=3 →
  `EnableLookAway` → `NvAR_Load` → saídas); fábrica do nó RESOLVIDA
  (12 tipos por `strcmp`, GazeRedirection = 0x1b0, padrões 68 e 3 no
  construtor; `FUN_180141e80` = "constrói tudo ou desfaz tudo");
  verificação de assinatura RESOLVIDA (`WinVerifyTrust` + override
  por registro com o GUID `{41FCC608-...}`); `FUN_100ce720`
  RESOLVIDO linha por linha (DllManager, correção: é do NVI2);
  3ª interface — papel RESOLVIDO (`QueryInterface` em
  `CNVCustomPhase::InvokePhase`, caminho de build Jenkins/VS2022),
  nome continua sem nome; `FUN_1801a1b40`/`FUN_1801b11a0`
  RESOLVIDOS. Ghidra runs 21, 22b, CoreR9b (EXIT=0). Incidente: run
  22 lançada por engano sobre o Thin — descartada, relançada como
  22b. Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Novo item p/ v0.4: separar criar →
  configurar → rodar → liberar e guardar o contexto no nó
  (MAPEAMENTO_COMPLETO.md item 22). Detalhe em §7.11,
  BROADCAST_ANALISE.md §10.28, MAPEAMENTO_COMPLETO.md §4.11 e §5
  item 22.
- 2026-12-04 (rodada 10): os 4 ângulos da rodada 9 TODOS RESOLVIDOS.
  (1) +0x140 não é flag — é o size da `std::string` do preset;
  0x180169400 é trecho do Run, não função de recarga (correção da
  rodada 2). (2) Testador de build (`VerifyVersionInfoW` +
  `CurrentBuildNumber`), signingTime (OID 1.2.840.113549.1.9.5),
  pinning (6 chaves RSA DER), override COMPLETO (chave por build +
  `RegEnumValueW`); tabela final dos limiares 6000/9200/14212/17130.
  (3) Os 10 GUIDs do NVI2: um IID por classe de ação/fase (RTTI);
  nomes das interfaces sem prova. (4) +0x14 = fps (só
  FaceTrack) [registrado como aspect ratio — corrigido na rodada
  12]; slot 10 = "sensível à resolução". radare2 5.5.0
  instalado. Ghidra runs 24–25. Contagem dos 8 originais sem
  mudança: 3 resolvidos, 5 parcialmente, 0 desconhecidos. Novos
  itens p/ v0.4: fallback em camadas; preset como string com flag
  "sujo"; fps só no FaceTrack [correção da rodada 12]; recalcular recorte ao mudar
  a resolução (MAPEAMENTO_COMPLETO.md item 23). Detalhe em §7.12,
  BROADCAST_ANALISE.md §10.29, MAPEAMENTO_COMPLETO.md §4.12 e §5
  item 23.
- 2026-12-04 (11ª rodada — completada após parar no meio, sem
  relatório final): verificador 100% interpretado; localizadores
  D3DKMT/SetupAPI/registro; escritor do fps achado [registrado como
  aspect ratio — corrigido na rodada 12]
  (`FUN_180122460`, retarget); nomes das interfaces: 8 confirmados,
  3 parciais. Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Novo item p/ v0.4: fotografar a
  resolução nova no retarget (MAPEAMENTO_COMPLETO.md item 24).
  Detalhe em §7.13, BROADCAST_ANALISE.md §10.30,
  MAPEAMENTO_COMPLETO.md §4.13 e §5 item 24.
- 2026-12-04 (12ª rodada): pedido de retarget **RESOLVIDO**
  (`FUN_180076bc0` = construtor de cópia do struct 0x80 bytes;
  `FUN_180121d30` = cópia-atribuição; `FUN_180122200` = fps como
  double em grafo+0x230); **correção da rodada 11: pedido+0x0c/+0x10
  = fps num/den, não largura/altura; slot 14 do FaceTrack = fps,
  não aspect ratio**; 3 call sites por função (`FUN_18012b5b0`,
  `FUN_18012cd70`, `FUN_18012ec50`); GUID base **RESOLVIDA** como
  `LIBID_NVI2Lib`; `IID_INVExtension`, `IID_INVExtensionSite`,
  `IID_INVMsiPhase` e `IID_INVStandardPropertyAction`
  **RESOLVIDOS**; enigma `0x64` **RESOLVIDO**; D3DKMT
  **corrigido** (31=`PHYSICALADAPTERDEVICEIDS`,
  48=`QUERYREGISTRY`); campo +0x21c continua sem papel confirmado.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Novo item p/ v0.4: o FaceTrack
  recebe o fps — e o pedido de retarget (resolução + fps juntos) é
  o modelo a copiar. Detalhe em §7.14, BROADCAST_ANALISE.md
  §10.31, MAPEAMENTO_COMPLETO.md §4.14.
- 2026-12-04 (13ª rodada): parse do `.tlb` refeito do zero (correção
  de base: 300 typeinfos, 275 GUIDs, 1186 nomes); 7 tis sem nome
  resolvidas; {6E9CBF32}=INVMsiPhase2 confirmado; ti 0x3fac=
  INVStandardPropertyAction; DLL[0..63] mapeado (só DLL[0,1,2] sem
  nome); mapa `.data` com 64 slots; `FUN_1801286a0` = "Process Next
  frame" (**cooldown corrigido para 60 s**); `FUN_180122200` retorna
  o fps (não escreve +0x230); `FUN_18014c1b0` = reconcile FNV-1a;
  slot 14 do FaceTrack recebe o fps float; orquestrador com os 3
  modos nomeados; D3DKMT empírico (31/48 provados pela forma dos
  buffers). Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Detalhe em §7.15,
  BROADCAST_ANALISE.md §10.32, MAPEAMENTO_COMPLETO.md §4.15.
- 2026-12-04 (14ª rodada): `FUN_180132ec0` = `QueueManager::Push`
  (descarta o mais antigo ou espera até 300 ms; o primeiro quadro
  espera); orquestrador `NodeGraphRetention` inteiro (portão
  fresh/incremental/retarget, log com modo e contadores); 4 funções
  do meio resolvidas (loops FG/BG com catch-up do BG; BG Stop com
  código −7505; BackgroundSourceSwap prepare com erros −41/−40/
  −7509/−7510); executor com 7 estágios por hash FNV-1a e máscara
  AIGS; init/retarget de grafo. **Ângulo 3 FECHADO no essencial —
  correção da rodada 13: NÃO há divergência "+1"** (UAPI Linux +
  winapi-rs 0.3.7). **Parciais 2/3/4 na ordem do Tonny:**
  inventário NvAR (15 strings); `Temporal`=1 é da detecção de rosto,
  não do olhar; formato `.trtpkg` confirmado; pacote OTA
  `nvbcast_ar_gw_v0_8`; prova negativa reforçada (0 `closure`/
  `occlu`/`blink`/`confiden`, 0 `normali`/`frontal`/`quaternion` no
  Core); tabela completa AR SDK 1.1.0 + NIM 1.1.0 (`DetectClosure`
  On vs 0; `EyeSizeSensitivity` 2–5 vs 2–6; limiares Low/High com
  semântica exata; arquitetura conceitual completa; pose usada 2
  vezes). Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novos itens p/ v0.4 (§7.3 itens 8–10;
  MAPEAMENTO_COMPLETO.md itens 25–27). Detalhe em §7.16,
  BROADCAST_ANALISE.md §10.33, MAPEAMENTO_COMPLETO.md §4.16.

- 2026-12-04 (15ª rodada): Run do GazeWarp completo (só
  imagem+largura+altura por quadro, sem suavização no cliente);
  sample público `GazeRedirectionApp` do AR SDK (MIT) com limiar de
  confiança 0,15 e fórmulas quaternion→matriz e média de quaternions;
  loader do `nvARPose.dll` decodificado com 3ª prova negativa do
  limiar de fechamento; gap exato da pose em 5 itens; FaceTrack
  (escala 3/4–1/1 com cache FNV-1a, correção do +0x848 da rodada 14);
  argumento da thread provado (struct `{grafo, função}` + trampolim
  `FUN_1800bdd20`, primeiro erro em `grafo+0xb1c`); pipeline offline
  `[MDFLIO]`; BackgroundSourceSwap e rebind com replay. Contagem dos
  8 originais sem mudança: 3 resolvidos, 5 parciais, 0 desconhecidos.
  Novos itens p/ v0.4 (§7.3 itens 11–16; MAPEAMENTO_COMPLETO.md itens
  28–33). Detalhe em §7.17, BROADCAST_ANALISE.md §10.34,
  MAPEAMENTO_COMPLETO.md §4.17.

### 7.18 Décima sexta rodada (2026-12-04) — 9 workers do pipeline offline, produtora de fundo, divisor do FaceTrack, sinal de parada, Initialize e flags de modo

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA16.md`,
`BROADCAST_ANALISE.md` §10.35, `MAPEAMENTO_COMPLETO.md` §4.18.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Pipeline offline `[MDFLIO]` agora mapeado por
  inteiro (workers, Initialize, construtor, mux, sinal de parada,
  cadeia de anéis).
- **Ghidra runs CoreR16 / CoreR16b / CoreR16c (todos EXIT=0):
  5.815 + 3.769 + 464 linhas, projetos `ghidra_proj31/32/33`.**
  9 workers com nome de thread no próprio código: `processPCMAudio`
  (`d2eb0`), `decodeAudio` (`c7510`, MFT, renegociação máx. 4x),
  `processAudioFrames` (`d2b40`), `encodeAudioPCM` (`cc710`,
  timestamp, anel `+0xa20`), `encodeAudio` (`cac10`, AAC via MFT),
  `decodeVideo` (`c8a80`, CUDA/NVDEC), `processVideoFrames`
  (`d34a0`, callback `+0x50` ou `receiveVideoPacket`),
  `encodeVideo` (`ccc40`, CUDA/NVENC, rotação com scratch),
  `mux` (`d0060`, SinkWriter em `+0x20`, sempre nasce). Cadeia:
  demux → filas → encode → mux; todos saem com `+0xb18 != 0`.
- **Produtora de fundo:** `0x18012b050` é um thunk de 9 bytes
  (`→ FUN_18012d180`, BG Start Streaming, rodada 14); vizinho
  `0x18012b060` é o par do FG. Trampolim `FUN_180016610`
  (`função(arg)` + `_Cnd_do_broadcast_at_thread_exit()` + free).
  `FUN_18012ade0` = move de 24 bytes.
- **Divisor `+0x850` do FaceTrack — fórmula exata:**
  `(clamp(x, 0, 100) + 100) × 0,01`, [1.0, 2.0], inicial 1.0f;
  escala `+0x848` por limiares 1.42/1.76/2.5 (bucket 3
  inalcançável); mesma função aplica a força (`-1` → 0.5
  padrão, senão clamp [0, 1] → `+0x704` + `"Strength"` no efeito).
- **Sinal de parada `FUN_1800d6080`:** `+0xb18 = 1` atômico +
  broadcast em 14 condvars; 7 call sites.
- **Initialize `FUN_1800c2880` + construtor `FUN_1800be390`:**
  `+0x154` pela extensão (`.mp4`→0, `.m4a`/`.m4v`/`.wav`→1,
  `.mp3`→2, outra→3 = erro −10006); `+0x148` 1=passthrough /
  2=decode; `+0x14c` 2=decode+re-encode; `+0x151` 0=re-encode puro
  / 1=efeitos ligados; AV1 → HEVC. `FUN_1800d4550` = cleanup.
  `receiveVideoPacket` (primeiro erro −9112) e
  `receiveAudioPacket` (gap-fill, máx. 8).
- **CORREÇÃO da rodada 15:** `+0x0` = entrada, `+0x20` = saída
  do pipeline offline (a 15 inverteu). Erros −91xx: −9102,
  −9103, −9104, −9107, −9109, −9110, −9111, −9112; −10006;
  −7512/−7600.
- **Novos itens p/ v0.4 (§7.3 itens 17–19):** sinal de parada
  global (flag atômica + broadcast em todas as filas); divisor
  do recorte 1.0–2.0 com limiares 1.42/1.76; passthrough vs
  re-encode pelo codec da fonte vs do container.
- **Faltam para a rodada 17:** nuance da classe 1 de saída
  (`.m4a`/`.m4v` passam mesmo pelo empacotador PCM?); nomes dos
  codecs de áudio 0..3; `FUN_180023170`; `encodeVideo` e
  `decodeVideo` por inteiro (já descompilados, não lidos);
  quem chama `FUN_1800bbce0` (entrada do File Processor).
  OTA offline só com decisão do Tonny.

### 7.19 Décima sétima rodada (2026-12-04) — mux, encodeVideo/decodeVideo, codecs de áudio, entrada do File Processor, sonda e probe

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA17.md`,
`BROADCAST_ANALISE.md` §10.36, `MAPEAMENTO_COMPLETO.md` §4.19.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** A rodada 17 fechou o File Processor, não o
  modelo dos olhos.
- **Ghidra runs CoreR17 / CoreR17b (todos EXIT=0): 530 + 1.648
  linhas, projetos `ghidra_proj34/35`.** Reutilizado o descompilado
  da rodada 16 para `mux`, `encodeVideo` e `decodeVideo`.
- **`mux` (`FUN_1800d0060`) por inteiro:** SinkWriter com a URL =
  arquivo de saída `+0x20` (falha → −9111); dreno intercalado por
  PTS (anéis +0xa20 áudio / +0xa48 vídeo, menor timestamp +0x18
  primeiro; stream 0 = áudio, 1 = vídeo); Finalize → `+0xb28` = nº
  de amostras de vídeo, `+0x3df` = 1. **Nuance da classe 1 FECHADA:
  o `mux` não distingue `.m4a`/`.m4v` de `.wav`** — só testa
  `+0x154 == 1` → PCM (`{00000001-...}`, 16 bits); caminho AAC usa
  `{00001610-...}`, espera a flag `+0x588`, copia o blob
  `+0x4d0..+0x4d8` para `MF_MT_USER_DATA`, profile level 0x29 = 41
  (AAC LC).
- **`decodeVideo` (`c8a80`) por inteiro:** NVDEC, codec 0→4 (H264),
  1→8 (HEVC), 2→0xb (11, AV1), outro→0xc (12); anel de pacotes do
  demux `+0x268..+0x280`; fim põe `+0x3da = 1` + broadcast +0x7a0.
  `+0x490` = fonte de vídeo do demux; `+0x3e0` = par de áudio.
- **`encodeVideo` (`ccc40`) por inteiro:** GUIDs NVENC por VA —
  0 → H264 `{6BC82762-...}`, 1 → HEVC `{790CDC88-...}`, 2 → AV1
  `{0A352289-...}`; **preset `NV_ENC_PRESET_P4_GUID`
  `{90A7B826-DF06-4862-B9D2-CD6D73A08681}`** — P4 = "Medium /
  Balanced (recommended)"; `+0x4b8` = altura, `+0x4bc` = largura;
  rotação com scratch `+0x4b0 × +0x4ac × 4` (`+0x4ac` = largura,
  `+0x4b0` = altura), ângulo = `360 − +0x4a0` (contra-rotação);
  sequence header AV1 RECONSTRUÍDO (parseia OBUs, extrai com
  `c3900`, reconstrói com `bdb30`, publica com `c0770` em
  `+0x590..+0x598` + flag `+0x640`); duração do quadro =
  `+0x4c4×10^7/+0x4c0` (`+0x4c0` = fps num, `+0x4c4` = fps den);
  pacotes de 0x28 bytes para o anel +0xa48 via `d38c0` (AV1 via
  `c17f0`, que descarta OBUs de sequence header e temporal
  delimiter).
- **`Initialize` conferido no assembly:** os offsets reais são
  `+0x148/+0x150/+0x14c/+0x151/+0xf8/+0x40` — a tabela da rodada 16
  está certa, só a transcrição do Ghidra estava errada (aviso "Type
  propagation not settling"). **Correção: o 2º argumento de
  `FUN_1800cfbd0` é `+0x88` (classe do container de entrada), não
  `+0x154`.**
- **Codecs de áudio 0..3 — RESOLVIDOS: 0 = AAC** (`{00001610-...}`),
  **1 = MP3** (`{00000055-...}`), **2 = PCM** (`{00000001-...}`),
  **3 = Opus** (`{0000704F-...}`), **4 = IEEE Float**
  (`{00000003-...}`), outro → −1. Float nunca passa direto.
- **`FUN_180023170` = destrutor de `std::vector`** (elementos de
  0x2c0 = 704 bytes); destrói a fonte de fundo antiga antes do move
  para o slot `+0x888`.
- **`FUN_1800ba210` = `NvMxnCltMediaFileIO_CreateHandle`** (ponto de
  entrada exportado; portões: handle nulo → −4, params nulos → −41,
  info de saída nula → −41); **único chamador de `FUN_1800bbce0`
  em todo o Core: `0x1800ba36c`**. Quem chama o CreateHandle vive
  fora do Core (fronteira).
- **Sonda `FUN_1800c1a10`:** `+0x88` = classe do container de
  entrada; portões em ordem (extensão → streams → codec de vídeo
  → bit depth → tamanho do quadro → codec de áudio), cada um soma
  1 motivo em `+0xd8` via `FUN_1800c7420`; **vídeo só entra como
  .mp4 (classe 0) + H264 (codec 0)**; resolução 360p–4096, par.
- **Classe de entrada (`FUN_1800db810`): `.mp4`→0, `.m4a`→1,
  `.mp3`→2, `.wav`→3, outra→−1 — sem `.m4v` na entrada.**
- **Probe `FUN_1800c3bf0` + `extractStreamMetadata`
  (`FUN_1800dac30`):** arquivo existe/é arquivo/não está vazio →
  SourceReader → metadados; **MP4 fragmentado detectado por
  `FUN_1800dc8a0`** (retorna 2 → flag `+0x8e`); struct de vídeo
  (base `+0x90`): largura, altura, fps num/den, bitrate, PAR
  num/den, bit depth, rotação, codec; struct de áudio (base
  `+0xb8`): rate, canais, bits, bitrate_bps, codec; duração em
  `+0xd0`; motivos em `+0xd8`/`+0xdc..` (máx. 6, sem duplicar).
- **Correção de GUIDs:** `MF_MT_FRAME_RATE` = `{C459A2E8-...}`
  (dd08) e `MF_MT_PIXEL_ASPECT_RATIO` = `{C6376A1E-...}` (dd18) —
  a rodada 17 tinha invertido os dois no relatório antes de
  corrigir. Chave `{D7388766-...}` (blob de 16 bytes, `MFVideoArea`)
  — identidade exata não confirmada, candidato
  `MF_MT_MINIMUM_DISPLAY_APERTURE`.
- **Novos itens p/ v0.4 (§7.3 itens 20–22):** preset P4 +
  contra-rotação (360° − ângulo) antes de codificar; validar a fonte
  com portões em ordem contando todos os motivos de rejeição; probe
  da fonte antes de tudo, com a distinção MP4 fragmentado vs normal.
- **Faltam para a rodada 18:** quem cria `+0x3e0`/`+0x490`; campos
  de encode `+0x4c0`/`+0x4c4`/`+0x498`/`+0x49c`/`+0x4b8`/`+0x4bc`/
  `+0x4b4`/`+0x4c8` e a ligação da rotação `+0x124` → `+0x4a0`;
  elemento de 0x2c0 do vetor; `FUN_1800dc8a0`; chave
  `{D7388766-...}`; helpers NVDEC/NVENC. OTA offline só com decisão
  do Tonny.

### 7.20 Décima oitava rodada (2026-12-04) — demux, campos de encode, `run`, andador de boxes, chave de aperture, helpers NVDEC/NVENC, `BackgroundSourceSwap` e `NodeGraphRetention`

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA18.md`,
`BROADCAST_ANALISE.md` §10.37, `MAPEAMENTO_COMPLETO.md` §4.20.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).** A rodada 18
  fechou o File Processor de ponta a ponta, não o modelo dos olhos.
- **Ghidra runs CoreR18 / CoreR18b (todos EXIT=0): 1.793 + 2.074
  linhas, projetos `ghidra_proj36/37`.**
- **Demux (`FUN_1800c92f0`) por inteiro:** `MFStartup(0x20070, 0)`
  (falha → −9107) → `MFCreateSourceReaderFromURL` (falha → −10002)
  → `GetNativeMediaType` → clones em `+0x3e0` (áudio) e `+0x490`
  (vídeo — **correção: é um `IMFMediaType` clonado, não o objeto
  demuxer**); `output_fps_multiplier` (`+0x68`, 1–4); força PCM16
  no re-encode p/ PCM/Opus; estimativas `+0xa18`/`+0xa10`.
- **Campos de encode (demux, só em re-encode):** `+0x498`/`+0x49c`
  = fonte; `+0x4b8`/`+0x4bc` = saída (**correção da 17: `+0x4b8`
  é largura, `+0x4bc` é altura**); `+0x4a0` = rotação (`+0x124`);
  `+0x4b4` = 1 com efeitos e rotação; `+0x4c0`/`+0x4c4` = fps
  (fonte × multiplicador); `+0x4c8` = bitrate (fonte escalado pela
  razão de áreas, teto 60 Mbps; senão 0,1 bpp, piso 1 Mbps).
- **`run` (`FUN_1800d5120`) por inteiro:** 7 threads + demux
  síncrono; erro `+0xb1c` (primeiro vence).
- **MP4 fragmentado (`FUN_1800dc8a0`):** `moov` com `mvex` +
  `moof` = fragmentado (2); máx. 1024 boxes.
- **Chave `{D7388766-...}` RESOLVIDA: `MF_MT_MINIMUM_DISPLAY_APERTURE`.**
- **Helpers NVDEC/NVENC:** `NvDecoder::Decode`, construtor
  (abre `sei_message.txt` com o flag SEI), destrutor;
  `NvEncoderCuda`, `CreateDefaultEncoderParams` (ramos H264/HEVC/
  AV1), `GetSequenceParams`, `CopyToDeviceFrame`. Repositório
  interno: `maxine-thin-client`, lib `mediafile_io`.
- **Elemento de 0x2c0 bytes = bloco de parâmetros de um nó do
  grafo:** `+0x888` = cópia retida (`NodeGraphRetention`),
  `+0x290` = preparo; `BackgroundSourceSwap` (primeiro quadro do
  fundo); `update params` (reconciliação incremental; completa via
  `12f330` só se parado ou se falhar). Mapa campo a campo continua
  desconhecido.
- **`receiveVideoPacket` (`FUN_1800d4380`):** backpressure 16
  pacotes, erro **−9112**. **Correção:** as escritas
  `+0x4b4=0`/`+0x4c0=30`/`+0x4c4=1` são do cleanup
  `FUN_1800d4550`, não do `d4380`.
- **Novos itens p/ v0.4 (23–26 no §7.3):** clones dos tipos
  nativos + PCM16; bitrate alvo; MP4 fragmentado +
  `MF_MT_MINIMUM_DISPLAY_APERTURE`; parâmetros retidos +
  backpressure de 16 pacotes + erro −9112.
- **Abertos para a 19:** `FUN_18012f330` e `FUN_180129510`; quem
  escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`; callbacks
  NVDEC e helpers de plano; `FUN_1800d4550` por inteiro;
  `FUN_18012b070` e `FUN_180115590`. OTA offline só com decisão
  do Tonny.

### 7.21 Décima nona rodada (2026-12-04) — reconciliação completa e incremental por dentro, quem escreve os campos do `NvEncoder`, callbacks NVDEC por inteiro, helpers de plano, cleanup e PushVideoFrame

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA19.md`,
`BROADCAST_ANALISE.md` §10.38, `MAPEAMENTO_COMPLETO.md` §4.21.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).**
- **Ghidra runs CoreR19 / CoreR19b (todos EXIT=0): 1.680 + 1.618
  linhas, projetos `ghidra_proj38/39`.**
- **Reconciliação completa (`FUN_18012f330`) e incremental
  (`FUN_180129510`) por inteiro:** portão frame generation
  (−7382), flag `+0x101`, para/sobe thread BG, aplica no nó via
  `FUN_180128fb0`, objeto 0xd0 bytes em `+0x8a0` (thread
  `FUN_180016820`); incremental com portões
  "basic-not-initialized"/"null-node-manager" (retorno 2), hash
  FNV-1a, preset ausente → retorno 2. Retornos: 0/2/status.
- **Quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` RESOLVIDO:**
  construtor base `FUN_1800e3640`; encoder sempre ARGB, delay 3,
  NVENC API 13; `FUN_1800c4a10` = sonda `QuerySupportedVideoCodecs`.
  **Correções da 18 (anotadas no trecho antigo):** `+0x10` =
  `m_hEncoder` (tabela `m_nvenc` em `+0xa10`); `+0x58` =
  `nvEncGetEncodeCaps` (`capsToQuery` = 30).
- **Callbacks NVDEC por inteiro:** 4 thunks; `HandleVideoSequence`
  (formatos 0–5 = NV12/P016/YUV444/YUV444_16Bit/NV16/P216,
  nº de planos de croma (1 para 420/422, 2 para 444)
  **[correção da rodada 21 — o rótulo antigo "deinterlace
  Bob/Adaptive" estava errado; ver §3.3.2 do relatório da
  21]**); `HandlePictureDecode` (espera de
  reconfiguração até 1000 ms, display imediato); `HandlePictureDisplay`
  (despejo SEI, `cuvidMapVideoFrame64`, 2–3 cópias); `GetOperatingPoint`
  (só AV1). **5 helpers de plano por inteiro** (NV16/P210
  confirmados, U8 fora dos switches).
- **Cleanup (`FUN_1800d4550`) por inteiro:** retorna o antigo
  `+0xa18`, preserva config/metadados. **PushVideoFrame por
  inteiro:** 2 camadas, reconstrução a partir dos retidos, log de
  descarte 1/1000. **Classe do grafo = `NodeGraphRetention`.**
- **Novos itens p/ v0.4 (27–31 no §7.3):** encoder sempre ARGB;
  push com 2 camadas + reconstrução + log 1/1000; incremental como
  caminho normal; display imediato + espera de reconfiguração +
  helpers de plano; reset que preserva config e devolve o total de
  quadros.
- **Abertos para a 20:** `FUN_1800dfa50` (handler SEI) e o alvo do
  1º slot da vtable do `NvDecoder`; `FUN_1800e23b0`
  (reconfiguração do decoder); `FUN_18012caa0` (push normal);
  `FUN_180128fb0`; `FUN_1800c4a10` (resto); `PushVideoFrameOffline`;
  `FUN_18012de20`/`FUN_18012df60` e o objeto 0xd0 bytes em
  `+0x8a0`; enum `NV_ENC_CAPS` valor 30; tipos SEI 136/137/144/
  147; o 2 em `uReserved1[0]`; dwords AV1 em +0x40/+0x44; mapa
  completo do bloco 0x2c0. OTA offline só com decisão do Tonny.

### 7.22 Vigésima rodada (2026-12-04) — handler SEI, reconfiguração do decoder, push normal, aplicar-no-nó, sonda H264-somente, pipeline offline, parar/notificar, objeto de ociosidade e enums conferidos

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA20.md`,
`BROADCAST_ANALISE.md` §10.39, `MAPEAMENTO_COMPLETO.md` §4.22.

- **Ghidra run CoreR20 (EXIT=0): 13 funções, 1.529 linhas, projeto
  `ghidra_proj40`.**
- **Handler SEI (`FUN_1800dfa50`) por inteiro** — 2 slots por
  quadro × 32 quadros, sem interpretar tipos. **1º slot da vtable
  do `NvDecoder` RESOLVIDO** (`0x1800e0f60` =
  `HandleVideoSequence`, vtable de um único slot). Os 4 callbacks
  do parser estão todos resolvidos.
- **`ReconfigureDecoder` (`FUN_1800e23b0`) por inteiro** — portões
  de bit depth/croma/resolução, exceção VP9, retorno `+0x910`.
- **Push normal (`FUN_18012caa0`) por inteiro** — sem cópia do
  quadro, descritor com contador global + timestamp QPC, erro novo
  −7381. **Aplicar-no-nó (`FUN_180128fb0`) por inteiro** — a
  completa reconstrói a tabela do zero; eager load do frame-gen
  opcional.
- **Sonda `QuerySupportedVideoCodecs` por inteiro** — H264-somente
  (GUID `{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}`), `hevc=0, av1=0`
  sempre. **Pipeline offline por inteiro** — falha de vídeo fatal,
  falha de áudio só desvia; telemetria de tempo por fase com QPC.
- **`12de20`/`12df60` por inteiro** — liberar buffers retidos,
  segunda thread do grafo, mapa novo do bloco 0x2c0 (ints +0x2a0/
  +0x2a4 do efeito 2). **Objeto 0xd0 bytes em `+0x8a0` RESOLVIDO
  como temporizador de ociosidade** (30 s, `"Timeout. Idling
  camera effects down to save resources"`).
- **`param_6` parcialmente resolvido** — campo de 8 bytes do
  descritor, atravessa sem ser lido. **Enums conferidos no header
  do SDK 13** — `NV_ENC_CAPS` 30 = `ASYNC_ENCODE_SUPPORT`; SEI
  136/137/144/147 resolvidos (144 com divergência de tamanho:
  DLL escreve 8, payload padrão é 4).
- **Correção à 19 (anotada no trecho antigo):** o 2 do parser não
  é `uReserved1[0]` — é o bit 1 do dword de flags no offset 20 do
  `CUVIDPARSERPARAMS`, e o flag `+0x90f` é sempre 0 nos dois call
  sites do construtor — a espera de reconfiguração é código morto
  nesta build. **Dwords AV1 em +0x40/+0x44 parcialmente
  resolvidos** — máximo corrido de largura/altura do stream AV1;
  a origem dos bytes no driver não foi confirmada.
- **Novos itens p/ v0.4 (32–33 no §7.3):** push sem cópia +
  contador global e timestamp QPC; completa reconstrói a tabela do
  zero; desvia sem efeitos, vídeo-fatal/áudio-não-fatal, telemetria
  por fase com QPC.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e 7),
  5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 21:** `FUN_180115300` (push offline real),
  `FUN_1800739e0` (caminho ao vivo do callback de mídia),
  `FUN_1800e5b30` (consulta por GUID da sonda),
  `FUN_1800df910`/`FUN_1800df960` (fator de altura de croma /
  nº de planos de croma por formato), `FUN_18012e600` (idle-down de fato),
  **[Correção da rodada 21:** o rótulo antigo "deinterlace por
  formato" estava errado — o `+0x38` é o nº de planos de croma
  (1 para 420/422, 2 para 444). Ver §3.3.2 do relatório da 21.]
  `FUN_1800558f0` (função da thread do objeto 0xd0),
  `FUN_180016610` (trampolim da thread BG), `FUN_180122370`/
  `FUN_180122eb0`/`FUN_180128450`/`FUN_1801286a0` (push/desmonta/
  sentinela da fila `+0x618`), `FUN_18007e120`/`FUN_18007d390`/
  `FUN_18007a670` (init vídeo/áudio offline), `FUN_1800739f0`
  (StartPipeline), `FUN_180126460`/`FUN_180125970`/`FUN_180125550`
  (init/finaliza/limpa do nó). Identificar: nome do invólucro
  `0x1800bc8e0`; sentido do bit 1 do flags dword do parser (offset
  20); conteúdo que o driver escreve em `raw_seqhdr_data[0..8]`
  para AV1; sentido exato do `param_6`; resto do mapa do bloco
  0x2c0; chaves dos mapas limpos pelo `d4550`. OTA offline só com
  decisão do Tonny.

### 7.23 Vigésima primeira rodada (2026-12-04) — push offline/ao vivo e `param_6`/`param_7`, fila ring buffer, threads FG/BG, sonda por GUID, croma, grafo de nós por inteiro e `ProcessMediaFile`

- **Push offline/ao vivo e `param_6`/`param_7` — RESOLVIDO:**
  `FUN_180115300` = guarda-NULL + tail-jump para o
  `PushVideoFrame` (o push offline não tem corpo próprio);
  `FUN_1800739e0` = thunk puro para o `FUN_1800baae0`
  (`NvMxnCltMediaFileIO_ReceiveVideoPacket`: handle NULL → −4,
  senão `FUN_1800bca30()`); `FUN_180122370` = guarda da fila
  (`*(grafo+0x408) == 0` → 34) + repasse ao `FUN_180132ec0`. O
  `PushVideoFrame` tem **7 parâmetros, não 6**: `param_6` =
  ponteiro de função (callback), copiado para o descritor
  (`desc+0x38`), nunca chamado nem lido — sempre NULL nos
  chamadores observados, sentido fino sem confirmação;
  `param_7` = "input layer" (0 = vídeo normal, 1 = fundo, outro
  → −40). Log `"Queue is not created. Not pushing the frame."`
  **1 vez a cada 1000 tentativas**; **cada quadro de vídeo
  reinicia o temporizador de ociosidade de 30 s**
  (`FUN_180114280(grafo+0x8a0)`).
- **Fila ring buffer (`QueueManager::Push`, `FUN_180132ec0`) —
  RESOLVIDO:** slots de 0x50 bytes; cheia + flag 0 →
  **descarta o mais antigo** (log `"Dropping frame: "`); cheia
  + flag 1 → **espera bloqueante com timeout de 300 ms**
  (timeout → log `"Localprocessing frame push timeout
  occurred."`, retorno 5); conversão **BGRA→BGR** no push via
  `FUN_18011d9d0(desc+0x30, slot+0x30, 1.0f, 0)` (falha →
  retorno 20). Descritor de quadro (0x50 bytes): `+0x00` =
  {0, tipo 3}, `+0x08` = {altura, largura}, `+0x30` = ponteiro
  do objeto de memória CPU, `+0x38` = `param_6`, `+0x40` =
  contador sequencial global, `+0x48` = timestamp QPC em ns.
- **Ociosidade e threads — RESOLVIDO:** `FUN_18012e600` =
  desligar por ociosidade = reconcilia o grafo com lista vazia
  em modo override; `FUN_180114280` = reiniciar o temporizador
  — CONFIRMADO (grava QPC em ns em `obj+0xc8`);
  `FUN_180016610` = trampolim da thread BG — CONFIRMADO (struct
  16 bytes; `LAB_18012b060` → `FUN_18012d360(grafo)`,
  `LAB_18012b050` → `FUN_18012d180(grafo)`).
  `FUN_18012d360` = thread **FG** (fila `+0x3b8`): pop,
  catch-up de BG com fórmula e abandono após 99 falhas (log
  `"BG pull stalled: ..."`), post-process-execute/transfer,
  entrega via callback `+0x128`. `FUN_18012d180` = thread
  **BG** (fila `+0x618`): pop com `+0x3a8 == 0` é o
  sentinela/EOS — a thread sai.
- **Sonda por GUID (`FUN_1800e5b30`) — RESOLVIDO:** wrapper do
  `nvEncGetEncodeCaps` (`NV_ENC_CAPS_PARAM` com `version =
  0x7001000d`); no call site da sonda, `capsToQuery = 0x10 = 16
  = NV_ENC_CAPS_WIDTH_MAX` — pergunta a largura máxima para o
  H264, `h264 = (maxWidth > 0)`. Não é consulta de preset.
- **Croma — RESOLVIDO, com CORREÇÃO à 20:**
  `FUN_1800df910` = fator de altura de croma (1.0f para 444/422,
  0.5f para 420); `FUN_1800df960` = nº de planos de croma (2
  para 444, 1 no resto). **O `+0x38` do decoder NÃO é
  "deinterlace" — é o nº de planos de croma** (prova: o
  `e00d0` usa o `+0x38` como multiplicador da altura de croma;
  o `HandleVideoSequence` escreve 1 por padrão, 2 só para os
  formatos 2 e 3 — os valores coincidiam com o enum
  `cudaVideoDeinterlaceMode` e geraram o palpite errado).
  Formatos de saída em `decoder+0x4c`: 420 → 0/1, 444 → 2/3,
  422 → 4/5.
- **Grafo de nós por inteiro — RESOLVIDO:** `FUN_180122eb0` =
  desmontar/limpar o nó (junta a thread do nó — a terceira
  thread do grafo —, destrói fila, node manager, pipeline e
  interpolador de frame-gen); `FUN_180126460` = inicializar o
  grafo (dispatch por id: 22 = no-effect, resto desconhecido =
  **erro fatal 2**; três modos fresh/incremental/
  resolution-retarget; pós-processo VSR com presets por nome —
  `"VideoSuperRes"` → 21, `"GreenScreen"` → 0, Vignette → 17);
  `FUN_180125970` = ativar o frame-gen (**lazy load**: se a
  superfície não existe, `"first frame will load"`; configura
  com `fgxMultiplier` em `+0xe4` e 2º parâmetro em `+0xe8`).
- **`ProcessMediaFile` (`FUN_180039f20`, 11.236 bytes) —
  RESOLVIDO por inteiro:** portões de entrada (−41, −10001,
  −9106 para já-em-andamento); junta a thread do run anterior;
  loop por efeito (entrada de 0x18 bytes; nome via
  `FUN_18002a840`); switch por id de ENTRADA: 1/2/3 =
  background, 4 = face zoom, **5 = VSR (portão de GPU,
  capability 20; se 0 → `"requires Amepere or newer"` — typo no
  binário — −7388)**, 12/18 = relight, **15 = strength +
  faceTracking (candidato ao contato visual — NÃO confirmado)**,
  **20 = frame-gen (portão de GPU, capability 21; se 0 →
  `"requires Ada or newer"`, −7387)**; áudio MicDenoise/
  MicEchocan/MicStudiovoice; `CreatePipeline` (handle em
  `+0xf568`); **passthrough do pipeline ao vivo** para o run
  offline; **modelo + StartPipeline numa background thread**.
  O `"king"` é a cauda da string `"faceTracking"`, não nome de
  parâmetro. **CORREÇÃO da 22, anotada aqui: o efeito 15 NÃO é
  o contato visual — é a vinheta (`CamVignette`); os olhos são
  o id 8 (`CamEyecontact`).** **CUIDADO:** `39f20` e `126460`
  usam `__chkstk` — offsets do bloco derivados da pilha do
  Ghidra não são confiáveis.
- **Tensão 5 vs 21 (VSR) — RESOLVIDA: três numerações.** Id de
  ENTRADA 5 = `CamSuperres`; nó 5 = o nó de pós-processo, que
  vem do id de entrada 7 (`CamEffect7`, sem nome próprio);
  preset 21 = o id na lista de presets do pós-processo. A
  conversão vive no `FUN_180123c50` (descompilado na 22), que
  pula o id 5 — o VSR não vira nó, é só pós-processo.
  GreenScreen (0) e Vignette (17) têm o mesmo id nas duas.
  **CORREÇÃO da 22, anotada aqui: não são duas numerações —
  são três (a redação da 21 está corrigida).**
- **Invólucro `0x1800bc8e0` — PAPEL RESOLVIDO, NOME
  IRRESOLVÍVEL PELO EXECUTÁVEL:** três adaptadores de ABI em
  cascata (`73920` → `ba820` → `bc8e0` → `c4a10`) para o mesmo
  `QuerySupportedVideoCodecs`; 38 exports só por ordinal, sem
  name table.
- **Empurradores de fundo — RESOLVIDO:** `FUN_18002bf70` (só
  se `+0xf572 == 0`) e `FUN_18002bff0` empurram como camada de
  FUNDO (`param_7 = 1`); `FUN_180079e80` = push offline com
  checagem (senão −7379); `FUN_180039690` = callback de
  EOS/falha do processador offline de vídeo (status 5 e 18 =
  fim de stream); `FUN_180073930` = invólucro do StartPipeline.
- **Mapas do `d4550` — PARCIALMENTE RESOLVIDO:** 7 mapas por
  swap-com-vazio; layout `{+0x08 = buckets, +0x10 = nº de
  buckets, +0x18 = size/seed, +0x20 = nº de elementos}`; mapa
  `+0x148`/`+0x160` consultado por chave int (id de efeito);
  chaves dos outros 5 mapas não identificadas.
- **Bloco 0x2c0 (atualizado):** `+0x00` = id, `+0x08` =
  enabled, `+0x2b8` = multiplier do frame-gen (default 2, ≤4),
  `+0x2bc` = modelType do frame-gen (default 1, >2 → 1); ids
  (entrada): 1 = `CamBkgblur`, 2 = `CamBkgreplace`, 3 =
  `CamBkgremoval`, 4 = `CamAutoframe`, 5 = `CamSuperres`, 6 =
  `CamDenoise`, **8 = `CamEyecontact`**, 12 = `CamRelighting`,
  15 = `CamVignette`, 18 = `CamVirtualdesklight`, 20 =
  `CamFrameGen`; nós internos: 0 = GreenScreen, 1 = autoframe,
  2/13 = fundo, 5 = VSR (do id 7), 6 = denoise/superres,
  **7 = olhos**, 17 = Vignette, 19 = desk light, 21 = VSR
  (preset), 22 = no-effect. **CORREÇÃO da 22, anotada aqui: o
  efeito 15 é a vinheta, não os olhos; o id 6 é o denoise; os
  olhos são o id 8 (nó 7).**
- **Novos itens p/ v0.4 (§7.3 itens 34–36):** fila ring buffer
  com descarte-mais-antigo vs espera de 300 ms e conversão
  BGRA→BGR no push; reinício do temporizador de ociosidade a
  cada quadro + desligamento por reconciliação com lista vazia
  em modo override; lazy load do frame-gen, erro fatal 2 para
  efeito desconhecido, log de "Queue is not created" 1 vez a
  cada 1000.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 22:** `FUN_1800bca30`, `FUN_1800ba830`,
  `FUN_180123c50`, `FUN_1801286a0`, `FUN_180128420`,
  `FUN_18002a840` + mapa id→nome (nome do efeito 15 e dos ids
  6/7/13/19); call sites do `FUN_180114280`; 2º parâmetro fgx
  em `nó+0xe8`; chaves dos 5 mapas restantes; resto do mapa do
  bloco 0x2c0; sentido fino do `param_6`. OTA offline só com
  decisão do Tonny.
  **Todos resolvidos na 22 (§7.24), exceto: chaves dos 5–6
  mapas restantes do `d4550`, resto do mapa do bloco 0x2c0 e o
  sentido fino do `param_6` (segue aberto).**

### 7.24 Vigésima segunda rodada (2026-12-04) — o tradutor de ids e a tabela id→nome (os olhos são o id 8), o corpo ao vivo por inteiro, o pop com pacing e latência, o áudio e o frame-gen

- **A tabela id→nome (`FUN_18002a840`) — RESOLVIDO — o maior
  achado da rodada:** um `switch` puro que preenche uma
  `std::string` com o nome do efeito — **não há mapa**: o
  `local_728` do `39f20` é a string de saída desta função (a
  pista da 21, "descobrir onde o mapa é populado", estava
  errada). Ids 1..20 por jump table (`0x18002ab10`); id 0 e
  id > 20 → default `"CamEffect"` + nº decimal (via
  `FUN_180055d30`, conversão int→string com a mágica
  `0xcccccccd`, + `FUN_180013570`). Tabela: 1 =
  `CamBkgblur` (lido do `.rdata` em `0x18022bbf8`), 2 =
  `CamBkgreplace`, 3 = `CamBkgremoval`, 4 = `CamAutoframe`,
  5 = `CamSuperres`, 6 = `CamDenoise`, **8 =
  `CamEyecontact`**, 12 = `CamRelighting`, 15 =
  `CamVignette`, 18 = `CamVirtualdesklight`, 20 =
  `CamFrameGen`; 0, 7, 9, 10, 11, 13, 14, 16, 17, 19, 21+ =
  `CamEffect<N>`. **CORREÇÃO à 21: o efeito 15 NÃO é o
  contato visual — é a vinheta (`CamVignette`); os params
  "strength + faceTracking" do case 15 do `39f20` são os da
  vinheta. Os olhos são o id 8 de entrada.**
- **O tradutor (`FUN_180123c50`) — RESOLVIDO:** itera o mapa
  de efeitos de entrada em `+0x148`/`+0x160` e insere cada
  bloco 0x2c0 na tabela de presets em `+0x60` via
  `FUN_1801209d0` (o `insert` do `unordered_map<int, Bloco>`:
  FNV-1a da chave de 4 bytes, nó de 0x2d0 bytes, chave em
  `+0x10`, valor em `+0x18`). Tabela de tradução (jump table
  `0x180124b98`, conferida no DLL — o Ghidra fundiu os cases
  5 e 6): 0 → 22; 1 → 0, depois 2; 2 → 0, depois 13; 3 → 0;
  4 → 1; **5 → nada (pulado — o VSR não vira nó, é só
  pós-processo)**; 6 → 6; 7 → 5; **8 → 7 (os olhos viram o nó
  7, na 1ª categoria do dispatch do `126460`)**; 15 → 17 (só
  se `!bVar9`); 18 → 19; 20 → frame-gen (só flags, sem nó);
  9, 10, 11, 12, 13, 14, 16, 17, 19 → `"Invalid Effect in
  JSON"` + erro fatal 6. Preâmbulo: procura os ids 5 e 3 no
  mapa e a chave 15 na tabela de slots; se 5 e 3 existem e
  estão habilitados e a chave 15 existe → `bVar9 = true` e a
  vinheta (nó 17) NÃO é inserida (o porquê não está no
  executável). **Tensão 5 vs 21, fechamento final — são três
  numerações:** entrada/API 5 = `CamSuperres`; nó 5 = o nó de
  pós-processo, que vem do id de entrada 7 (`CamEffect7`, sem
  nome próprio); preset 21 = o id na lista de presets do
  pós-processo. O id 12 (`CamRelighting`) é rejeitado na
  conversão ao vivo (erro 6) mas aceito offline.
- **O corpo ao vivo por inteiro — RESOLVIDO:**
  `FUN_1800ba830` = `NvMxnCltMediaFileIO_Initialize` (NULL →
  −41; aloca o objeto de 0x130 bytes, construtor
  `FUN_1800bb5b0`, loga `"NvMxnCltMediaFileIO_Initialize
  successful"`, retorno 0). `FUN_1800bca30` = invólucro de
  posse/liberação em volta de `FUN_1800d4380`: resolve o
  handle de 64 bits para a sessão via `FUN_1800bd0d0`
  (busca num `unordered_map<uint64, shared_ptr<Sessão>>` com
  **hash FNV-1a de 64 bits** — basis
  `0xcbf29ce484222325`, primo `0x100000001b3` — chave em
  nó+0x10, valor em nó+0x18; não achou → −4) e solta o
  `shared_ptr` no fim. `FUN_1800d4380` = `receiveVideoPacket`:
  data/size nulos → log, `*(+0xb1c) = −9112` e
  `FUN_1800d6080` (strip down); senão trava `+0x920` e
  **espera enquanto a fila em `+0x918` tiver > 15 pacotes
  (backpressure: no máximo 16)**, empurra `{data, data+size}`
  na fila em `+0x8f8` (`FUN_1800bdec0`), `+0xa00++`,
  broadcast em `+0x970`; se já houve erro → `"Pipeline
  already errored out. Dropping video packet."`.
- **O pop (`FUN_1801286a0`) — RESOLVIDO:** tira o quadro via
  `FUN_1801322e0(queueMgr, 300, &desc)`; queue manager nulo →
  0x22; node manager nulo → `"Error running node graph"`,
  0x10; roda o grafo via `FUN_180144520` (itera a árvore
  ordenada em `manager+0xf8`, busca cada nó na hash map por id
  e chama `FUN_1801478c0`; falha → `"Could not process node
  graphs"`). **Medidor de latência com o código exato:** ring
  buffer de doubles (`+0x218`/`+0x220`, soma em `+0x238`),
  média / nº de amostras, fps via `FUN_180122200` (razão
  num/den em `+0x198`/`+0x19c`), orçamento = `1000.0/fps`,
  **limiar = orçamento × 1.1** (o double `1.1` em
  `0x180245be0`); se a média passa e já passou > 60 s desde a
  última notificação (`+0x248`), chama o callback em `+0x240`
  com o **evento 25** (`"video-effects-quality-drop-lowend-GPU"`,
  37 chars) e loga `"Sending high effect latency notification
  (VIDEO, event 25) | average frame latency = X ms exceeds
  threshold Y ms (frame budget Z ms + 10%) | fps = W, window =
  N frames, frame = M"`. Fila vazia → log `"The frame queue is
  empty."` **1 vez a cada 100**. O dequeue (`FUN_1801322e0`)
  tem **pacing**: espera até 95% do intervalo do quadro
  (`(1000/fps − (1000/fps)×0,05) × 1.000.000 ns`, a constante
  `0.05` em `0x180247000`), **limitada a 50 ms** (log 1 vez a
  cada 300); se a geração da fila (`+0x76`) muda durante a
  espera → `"Queue pop interrupted by queue reset during
  pacing"` + retorno 5; **detecção de fora de ordem** (`"Out
  of order frame detected in QueueManager - Popped frame = X,
  Previously popped frame = Y"`); falha na cópia da imagem →
  `"Copy camera image failed | NvCV_Status=X ..."` 1 vez a
  cada 300, retorno 20; timeout → 5; vazio sem espera → 3.
- **Os 2 call sites do `FUN_180114280` — RESOLVIDO (os dois
  são do ÁUDIO):** `0x1801098e5` em `FUN_1801092a0` = a thread
  `Run()` do processador de áudio (loop enquanto `+0xd0 != 0`;
  dorme 10 ms em polling sem modelo; espera amostras no ring
  buffer em `+0xa0`; roda o modelo via `FUN_18010afa0` —
  falha → `"Audio Model Run is failing. Status: X"` 1 vez a
  cada 100 + passthrough; passthrough → `"Running in
  Passthrough mode"` 1 vez a cada 1000; profiling
  `"Audio-Buffer-Mic-Local"` (22 chars) se `+0x2c0 == 0` ou
  `"Audio-Buffer-Speaker-Local"` (26 chars) se `== 1`;
  relatório de estatísticas a cada ≥1500 ms via
  `FUN_180107f30`; log final `"Processing time X secs for Y
  secs audio (Z secs processing time per sec of audio) for
  model : <nome> on <mic|spkr> pipeline <...>"` + `"Run()
  thread Ended"`; lançada por `FUN_180110ce0`, que loga
  `"Setting best GPU index = ..."` e `"Function pointers
  already fetched."`). `0x18010b88e` em `FUN_18010b840` = o
  processador de um quadro de áudio (confere amostras/canais
  do modelo, senão −42; modelo ausente → `FUN_180113440` +
  passthrough `FUN_180108910`). Chamadores do `10b840`:
  `FUN_1800785d0` (`"DrainNvAfx: PushAudioFrame failed: "`) e
  `FUN_180078f80` (`"[CRMAIN] Audio effect failed."`, 2
  chamadas). **O temporizador de ociosidade de 30 s é
  reiniciado por cada quadro de vídeo, cada quadro de áudio e
  cada reconciliação** (4 call sites no total).
- **Frame-gen — RESOLVIDO:** `nó+0xe8` = **`fgxModelType`**
  (e `nó+0xe4` = `fgxMultiplier`): o case 20 do `123c50`
  escreve `+0xe4` de bloco+0x2b8 e `+0xe8` de bloco+0x2bc;
  o `152f70` limita multiplier a [2,4] (`pipeline+0x10c`) e
  modelType a >2 → 1 (`pipeline+0x110`), com 8 parâmetros no
  total (largura/altura → `+0x114`/`+0x118`, mais 3 campos do
  descritor de superfície → `+0x11c`/`+0x120`/`+0x124`;
  defaults lazy 0, 0, 7, 1, 0). `FUN_18014dd90` = a sonda de
  disponibilidade do frame-gen, **cacheada (só roda uma vez
  por processo**, double-checked locking em `DAT_1802c49a0`/
  `DAT_1802c49f0`; sucesso → `"Frame generation availability
  probe succeeded | elapsedMs=X"`; falha → `"... probe failed
  with NvCV status X"`); se ela falha, o `123c50` rejeita a
  combinação inteira (retorno 2) antes de mudar o modo de
  saída.
- **Mapas do `d4550` — PARCIALMENTE RESOLVIDO:** o mapa
  `+0x148`/`+0x160` é o mapa de efeitos de entrada, chave =
  id (numeração JSON), nós `{próximo @+0x00, ? @+0x08, id
  @+0x10, payload @+0x18}`; o construtor `FUN_1800be390`
  inicializa os 7 mapas vazios; `FUN_1800cc710` opera o
  `+0xa20` e `FUN_1800ccc40` o `+0xa48`. Chaves dos outros
  mapas seguem sem identificação.
  **CORREÇÃO da 23 (§7.25): `+0xa20` e `+0xa48` NÃO são
  mapas e não têm chaves** — são ring buffers circulares de
  pacotes com timestamp (áudio PCM e vídeo codificado), com
  o mesmo layout do ring `+0x8f8`; `cc710`/`ccc40` são as
  threads `encodeAudioPCM`/`encodeVideo` do processador de
  arquivo offline. Restam 3 mapas sem chave identificada
  (`+0x268`, `+0x730`, `+0x830`). **CORREÇÃO da 24
  (§7.26): os 3 também NÃO são mapas — são rings
  (`+0x260` ring de pacotes de vídeo do demux, `+0x728`
  ring de quadros decodificados, `+0x830` ring PCM);
  não resta nenhum mapa sem chave no `d4550` além do
  `+0x148`.**
- **Bloco 0x2c0 (atualizado):** `+0x00` = id, `+0x08` =
  enabled, **+0x2b8 = multiplier do frame-gen (uint, default
  2, ≤4), +0x2bc = modelType do frame-gen (uint, default 1,
  >2 → 1)** — provado nos dois sentidos (o `39f20` escreve,
  o `123c50` lê). Ids por nome (entrada): 1 = `CamBkgblur`,
  2 = `CamBkgreplace`, 3 = `CamBkgremoval`, 4 =
  `CamAutoframe`, 5 = `CamSuperres`, 6 = `CamDenoise`, **8 =
  `CamEyecontact`**, 12 = `CamRelighting`, 15 =
  `CamVignette`, 18 = `CamVirtualdesklight`, 20 =
  `CamFrameGen`; nós internos: 0 = GreenScreen, 1 =
  autoframe, 2/13 = nós de fundo, 5 = VSR (do id 7), 6 =
  denoise/superres, **7 = olhos**, 17 = Vignette, 19 = desk
  light, 21 = VSR (preset), 22 = no-effect.
- **Novos itens p/ v0.4 (§7.3 itens 37–39):** reinício do
  temporizador de ociosidade por cada quadro de vídeo, de
  áudio e cada reconciliação; medidor de latência com o código
  exato (média móvel, limiar 110%, aviso 1 vez por minuto, log
  detalhado); pacing no pop da fila (esperar até 95% do
  intervalo, clamp de 50 ms) + detecção de fora de ordem.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 23:** `FUN_1801478c0` (o processamento de
  um nó — onde o nó 7 dos olhos executa), `FUN_1800d6080`
  (strip down pipeline), `FUN_1800bdec0` (push na fila de
  pacotes ao vivo), `FUN_1800cc710`/`FUN_1800ccc40` (chaves
  dos mapas `+0xa20`/`+0xa48`); os campos `[3]`, `[4]` e o
  byte `+0x17` do descritor de superfície do frame-gen; a
  identidade fina do id de entrada 7 (`CamEffect7` → nó 5);
  quem preenche o mapa de efeitos `+0x148`/`+0x160`; o
  motivo da supressão da vinheta (`bVar9`); o id 12
  rejeitado ao vivo; sentido fino do `param_6`. OTA offline
  só com decisão do Tonny.

### 7.25 Vigésima terceira rodada (2026-12-04) — o processador de nó, o strip down, os rings de pacotes, o descritor do frame-gen, o id 7, o default 12, o reconcile e o commit

- **Processador de nó — RESOLVIDO:** `FUN_1801478c0` =
  "processar um nó do grafo" (1.708 bytes): copia o vetor de
  sub-nós para a pilha e itera a cópia; valida os bindings do
  pós-processo (mesmo nº de elementos, senão −1); por sub-nó,
  chama a **virtual no slot 6 da vtable (`*(subNó+0x30)`)**
  — é aí que o nó 7 dos olhos executa. **Não existe `147d60`
  como função separada.**
- **Bindings, segundo chamador e commit — RESOLVIDO:**
  `147700` (ligar os bindings, flag 0 = só ligar, flag != 0
  = converter com 1.0f); `144a90` (sem call site direto;
  modo `+0xf0`: 0 → nada, 1 → commit); `134830` (portões:
  `handle+0x1d0` e 3 superfícies resolvíveis; < 256 bindings:
  vazio → `1562f0`, não-vazio → `155db0`).
- **Strip down e push — RESOLVIDO:** `d6080` (flag `+0xb18`
  + broadcast em 14 condvars); `bdec0` = push no ring com
  CÓPIA do pacote (correção à 22: não é `push_back` de
  vetor) + grow `c62f0`/`c6110` + pop `d2a40`.
- **Encode — RESOLVIDO (CORREÇÃO à 22):** `cc710` =
  `encodeAudioPCM`, `ccc40` = `encodeVideo` (codec por
  `+0x40`, GUIDs NVENC confirmados, preset P4, rotação,
  OBU AV1); **`+0xa20`/`+0xa48` são rings de pacotes com
  timestamp, não mapas** (push `d38c0` com MOVE).
- **Descritor do frame-gen — RESOLVIDO (campos) e PARCIAL
  (preenchedor):** `NvCVImage`: pixelFormat default 7 BGRA,
  componentType default 1 U8, byte `+0x17` = `planar`
  (**CORREÇÃO da 26:** a 25 lia `reserved`; o `reserved`
  é `+0x1a`–`+0x1b`); portão "resolvível" + defaults
  (0, 0, 7, 1, 0); `125b70` singleton, `125b10` seletor
  (`+0x38`/`+0xb8`), `125970` eager load, `12d360` "FG
  Start Streaming", `125670`
  executor (não o preenchedor), `121fd0` reset do pipeline.
  Handle com 4 descritores espaçados de 0x40.
- **Id 7 e default 12 — RESOLVIDO (mecanismo):** case 7 =
  case 6 (só muda a chave, 7→nó 5); sem case 7 no `39f20`,
  sem nome no `2a840` — o motivo não está no executável.
  Default 12 do `126460` com frame-gen ligado e sem VSR de
  entrada (único produtor do nó 12).
- **Reconcile — RESOLVIDO:** `128fb0` (reconcile completo,
  preenche `+0x130` a partir do vetor), `129510` (update
  rápido, no lugar; falha → "requires full reconcile"),
  `122460` (retarget com portão; `+0x230 = fps × 5.0`); os
  3 modos com as strings exatas: fresh / incremental /
  resolution-retarget.
- **Entradas — RESOLVIDO:** `12f330` = `SetEffectCombinations`
  (sonda `14dd90`, thread `16610`, reconcile no `+0x3b8`,
  timer de ociosidade de 30 s + `114280`); `130100` =
  despachante "reter ou reconciliar"; `33a40` =
  **`InitLocalProcessorOffline` (nome confirmado)**;
  `7e120` (insere em `param_2+0x28`, id 2 via callback,
  `115520`); `7d390` (áudio L/R, 48000 Hz); `12b5b0` =
  `BackgroundSourceSwap` (default chave 2 em `+0xa8`,
  retarget em `+0x618`); `122eb0` teardown; `125550` limpar
  cache.
- **Mapa `+0x148` — SEM PRODUTOR após 5 runs:** nenhum
  caminho observado escreve nele. Próximos alvos: `20e70`,
  `1154a0`, `115520`, `76430`, `77b30`.
- **Novos itens p/ v0.4 (§7.3 itens 40–46):** cópia do vetor
  + validação de bindings + virtual no slot 6; superfície
  encadeada + conversão 1.0f; ring com cópia no push + grow
  com rotação; reter-no-lugar vs reconcile completo; retarget
  com portão + reset do pipeline; commit com portão; descritor
  com defaults lazy ("first frame will load").
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 24:** a vtable do sub-nó (`subNó+0x30`);
  `1562f0`/`155db0`; `146e10`; `125bf0`/`125690`/`134a10`;
  quem preenche o mapa `+0x148` (`20e70`, `1154a0`,
  `115520`, `76430`, `77b30`); os 3 mapas restantes; o papel
  fino do nó interno 12; o 4º argumento do `1209d0`; quem
  chama o `144a90`. OTA offline só com decisão do Tonny.

### 7.26 Vigésima quarta rodada (2026-12-04) — os destinos do commit, o check global, o construtor fresh, o inicializador de nó, o finalizador, o inicializador de sub-nó e a vtable do sub-nó

- **Destinos do commit — RESOLVIDOS:** `1562f0` (bindings
  vazio = cópia direta, portões de formato, erro −9) e
  `155db0` (bindings não-vazio: 1º válido copia via
  `1573d0` se modo == 2 ou `157230` se modo == 7; nenhum
  → −7). A struct em `nó+0x110` é `{modo, bindings}`.
  **Check global — RESOLVIDO:** `146e10` = "nó PP existe e
  tem sub-nós". **Despachante-mestre — RESOLVIDO:**
  `134470` (destinos `155770`/`155db0`/`155a00`/`1562f0`/
  `1560e0`). **Verificador — RESOLVIDO:** `146e30` (decide
  incremental vs fresh). **Candidatos ao descritor —
  RESOLVIDOS (nenhum escreve):** `125bf0` (contexto do nó
  PP — **CORREÇÃO da 24: o retorno é usado**), `125690`
  (frame-gen: pipeline vs `NvMaxineFrameGeneration`),
  `134a10` (post-process-transfer). **Quem chama o `144a90`
  — RESOLVIDO:** o `125670` (guarda + tail-jump —
  **CORREÇÃO da 24: o descompilado da 23 fundiu o corpo do
  `144a90`**).
- **Construtor fresh — RESOLVIDO:** `146450` (set params →
  init nós → init PP → finalizador). **Inicializador de nó
  — RESOLVIDO:** `1453e0` (fia a cadeia `+0x50`/`+0x58`
  com o buffer temporário `nó+0x20`; não cria sub-nós).
  **Finalizador — RESOLVIDO:** `14d110` com a **tabela
  id→nome**: 6 Denoising, 12 Transfer, 7 GazeRedirection, 1
  FACE_TRACK, 19 RELIGHTING, 0 GreenScreen, 2 NPP_BLUR —
  a ordem da execução, chaveada por seletor; gaze ligado ao
  facetrack via `14cad0`; máscara AIGS via slots 11 e 12.
- **Nó 12 — RESOLVIDO:** é o `"Transfer"` (pass-through;
  o default `enabled = 0` é inerte por isso).
  **Inicializador de sub-nó — RESOLVIDO:** `144d80`
  chama a virtual do **slot 2** = `initialize(subNó, nó,
  caminhoDoModelo)` — gaze → `manager+0x949`. **Insert —
  RESOLVIDO (com CORREÇÃO):** `1206f0` só insere
  descritores no mapa; o factory é o `135e30` (alvo da 25).
  **Resets — RESOLVIDOS:** `1444e0` e `13c9c0` (slot 13).
- **Vtable do sub-nó:** slot 2 = initialize, slot 6 =
  processar quadro, slot 11 = setar máscara, slot 12 =
  setar flag, slot 13 = reset. O corpo do slot 6 do nó 7
  vive no efeito, fora do DLL.
  > **CORREÇÃO (rodada 25, §7.27): o corpo do slot 6 do
  > GazeWarp NÃO vive fora do DLL — é o `168a60` (5.536
  > bytes), e o slot 2 é o `1672a0`, ambos NESTE DLL.**
- **CORREÇÃO da 24: os 4 "mapas" são rings; não existe 4º
  argumento do `1209d0`.** **Produtor do `+0x148` — continua
  sem identificação** (novo suspeito: cluster `13b4a0`).
  > **REFUTADO na rodada 25 (§7.27): o `13b4a0` é o
  > destrutor do `NvMaxineBlur`. O produtor continua sem
  > identificação. E o factory NÃO é o `135e30` (é o
  > inicializador das camadas de saída; o factory é o
  > `13bbc0`).**
- **Novos itens p/ v0.4 (§7.3 itens 47–53):** commit com
  dois destinos + portões de formato; check de existência
  do nó PP para escolher o descritor; verificador de
  igualdade (reusar vs reconstruir); construtor em 4 passos;
  fiação por tabela id→nome + casos especiais; inicializador
  que entrega o caminho do modelo pela virtual slot 2;
  reset com array de flags por sub-nó.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 25:** o factory `135e30`; os destinos do
  commit `155770`/`155a00`/`1560e0` e os kernels de cópia;
  os construtores `149230`/`14b770`; o preenchedor do
  descritor `handle+0x38`; o produtor do `+0x148` (cluster
  `13b4a0`); o `13c720` e os caminhos de modelo no manager;
  os slots restantes da vtable do sub-nó. OTA offline só com
  decisão do Tonny.

### 7.27 Vigésima quinta rodada (2026-12-04) — o inicializador de camadas de saída, os 3 destinos do commit, os construtores incremental/retarget, o frame-gen, o factory de efeitos, os slots do GazeWarp e o snapshot

- **`135e30` NÃO é o factory — CORREÇÃO à 24:** é o
  inicializador das camadas de saída (`NvMaxine_NUM_LAYERS`
  = 4; `NvCVImage_Alloc` por tipo, formatos 2 e 5). **O
  factory de verdade é o `13bbc0`** (12 nomes por `strcmp`;
  `GazeRedirection` → GazeWarp 0x1b0, `EyeSizeSensitivity`
  padrão 3, 68 landmarks; pós-criação `140410`).
- **`13b4a0` NÃO é o produtor do `+0x148` — hipótese da 24
  REFUTADA:** é o destrutor do `NvMaxineBlur`. O produtor
  continua sem identificação.
- **API `NvCVImage` por delay-load** (stubs `11d600`/
  `11d8e0`/`11d6f0`/`11d440`); **`13c720` = setar parâmetro
  string do sub-nó por nome**; **RTTI: 13 classes
  `NvMaxine*`, vtables completas (slots 0–14)** — o sub-nó
  É o `NvMaxineNode`; slot 7/8 só o FaceTrack; slot 10 do
  GazeWarp só os olhos.
- **Destinos do commit — RESOLVIDOS:** `155770`, `155a00`,
  `1560e0` (o byte é a contagem de bindings; kernels são
  lançadores CUDA, o código de pixel é SASS).
- **Construtores incremental/retarget — RESOLVIDOS:**
  `149230` reusa os nós; `14b770`/`149c80` só reinicializam
  os nós "resolution-sensitive" (log `"Retargeted"`).
- **Frame-gen — RESOLVIDO:** `153020` enfileira (ring com
  descarte do mais antigo); `151410` interpola (fator 2–4,
  passthrough no 1º quadro); `125690` despacha (fila vs
  direto); trabalhadora `153310`. O preenchedor do
  descritor `handle+0x38` continua aberto (candidata
  `12d360`).
- **Slots do GazeWarp — RESOLVIDOS (lidos linha por linha):**
  slot 1 (`166f00`) cria o handle (`+0x150`); slot 2
  (`1672a0`) ajusta 9 parâmetros (`UseCudaGraph = 0`,
  Landmarks_Size 68, EyeSizeSensitivity, EnableLookAway,
  Load, buffers de saída, ModelDir condicional); slot 5
  (`167230`) cleanup; **slot 6 (`168a60`) por quadro —
  CORREÇÃO à 24: o corpo ESTÁ neste DLL** (seta
  Input/Output_Image e W/H; **mudar a sensibilidade exige
  recarregar o modelo**; Run via `1551f0`); o cliente não
  passa landmarks por quadro. Layout do GazeWarp (0x1b0)
  consolidado.
- **Snapshot — RESOLVIDO:** `13fc00` busca o nó id 1 e
  clona o FaceTrack via `13d790` (slot 7 = clone,
  `160b40`); `125c00` (string + retorno −1); `1221c0`
  (dtor da base).
- **Novos itens p/ v0.4 (§7.3 itens 54–60):** factory por
  seletor de nome + pós-criação; camadas de saída por tipo;
  retarget sem reconstruir; fila ring com descarte + log
  "worker behind"; recarregar o modelo ao mudar a
  sensibilidade (**confirma o item 7 do §7.3 — o nosso
  desenho já está certo**); clone do FaceTrack ao
  reconstruir; setter de parâmetro por nome.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 26:** kernels CUDA restantes e helpers de
  lançamento; nomes dos slots 1/3/4/7/8/9/10/14; produtor do
  `+0x148`; escritor dos caminhos de modelo; site exato do
  `handle+0x38` (`12d360`); enums `NvCVImage` (header
  público); worker `153310` e helpers do frame-gen; como os
  landmarks chegam ao GazeWarp (`14cad0`). OTA offline só com
  decisão do Tonny.

### 7.28 Vigésima sexta rodada (2026-12-04) — o fatbin CUDA, os lançadores, os enums NvCVImage, o VIOPipeline, os nomes dos slots, o alimentador de quadros, o worker do frame-gen e o buffer temporário do nó 7

- **Fatbin CUDA no DLL:** seções `.nv_fatb` (255.968 bytes)
  e `.nvFatBi`; o código de pixel dos kernels é SASS dentro
  do próprio DLL. Os 5 lançadores dos destinos do commit +
  os 5 helpers (cadeia push → lançador → pop →
  `cudaLaunchKernel` → `cudaPeekAtLastError`, erro −1209).
- **Enums `NvCVImage` confirmados no header público:**
  PixelFormat 2 = A, 5 = BGR, 7 = BGRA; MemSpace 1 = GPU.
  **CORREÇÕES à 25:** `memSpace=1` é GPU (não CPU_PINNED),
  `+0x17` é `planar` (não `reserved`), os portões leem
  `numComponents`/`planar`/`gpuMem`/`pixelBytes`.
- **Sessão = `mediafile_io::VIOPipeline`:** `be390` = o
  produtor ESTÁTICO do `+0x148`; o produtor DINÂMICO
  continua sem identificação. **Hipótese `7d800`
  refutada:** é o ResolutionRetarget ao vivo (3 caminhos,
  logs).
- **Nomes dos slots fechados:** slot 1 = criar o handle;
  slot 3 = setter (GazeWarp: sensibilidade 2–6, `+0x1ac = 1`
  dispara o reload; Relighting: carrega o HDRI); slot 4 =
  getter; slot 7 = clonar; slot 8 = copiar para si; slot 9
  = invalidar; slot 10 = booleano (só os olhos retornam 1);
  slot 11 = setar máscara; slot 12 = setar flag; slot 13 =
  no-op; slot 14 = selecionar preset. Faltam os slots 9 do
  Blur e do Upscaler.
  **CORREÇÃO (rodada 27, §3.3/§3.4): slot 10 =
  "resolution-sensitive"** (o nó é destruído e recriado
  quando a resolução muda); **os slots 9 do Blur e do
  Upscaler foram resolvidos** (Blur: 7 Deallocs + destrói o
  handle `+0x138`; Upscaler: 4 Deallocs).
- **Escritor dos caminhos de modelo:** cadeia mapeada
  (`128fb0` → `126460` → `14b770` → `149c80` → `144d80`);
  o ponteiro do manager vive em `VIOPipeline+0x58`;
  nenhum escritor no DLL.
- **Alimentador `12d360`** ("FG Start Streaming") monta o
  descritor por quadro e alimenta o despachante `125690`
  ou o callback `+0x128`; sincroniza o fundo por catch-up.
- **Worker do frame-gen `153310`** (construtor + loop) e
  helpers: `153ca0`, `150740`, `152800`, `14e590` (liga o
  flag `+0x1c0 = 1`), `14df70` (avança o histórico),
  `153760`/`1537f0` (cria/para a thread).
- **Landmarks para o GazeWarp:** não há caminho de
  landmarks no cliente — o `14cad0` inicializa o buffer
  temporário de destino do nó 7 (os olhos); o cliente liga
  as superfícies; os landmarks são extraídos dentro do
  SDK/do modelo.
  **PRECISÃO (rodada 27, §3.6):** o `14cad0` é chamado para
  o nó 6 (Denoising) E o nó 7 (GazeRedirection), só para o
  primeiro nó do caminho e só quando o FACE_TRACK existe no
  grafo.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens no §7.3 (61–63):** inicializador de buffers
  de trabalho + flag "inicializado"; histórico de quadros;
  setter com clamp e flag "mudou" para todo parâmetro.
- **Abertos para a 27:** slots 9 do Blur (`15bb40`) e do
  Upscaler (`15dc60`); produtor dinâmico do `+0x148`;
  escritor dos caminhos de modelo; slots 5/6/8 da vtable
  do `VIOPipeline`; os 2 slots de kernel sem lançador;
  o significado exato do slot 10; o `14d110` por inteiro;
  o `153ab0` e o trampolim `16610`; o `1517c0`. OTA offline
  só com decisão do Tonny.

### 7.29 Vigésima sétima rodada (2026-12-04) — os 2 lançadores restantes, o registrador de kernels (modos 2/7 = Multiply/DarkenAlpha), o slot 10 ("resolution-sensitive"), os slots 9 do Blur/Upscaler, a vtable da sessão corrigida, o `14d110` por inteiro, o snapshot e o insert genérico

- **Os 2 lançadores "sem dono" EXISTEM:** `157720` (12 args,
  `compositeOverConstantGPU`, → `0x2c4d18`) e `157a80` (9
  args, `compositeOverZeroGPU`, → `0x2c4d20`) — array de
  kernels completo (11/11)
  **[CORREÇÃO (rodada 28, §3.5): 15 slots (`0x2c4d00`–
  `0x2c4d70`), não 11 — e os lançadores SÃO chamados por
  `call` direto]**. **O registrador `1567e0`**
  registra 15 kernels com os nomes mangled do fatbin; **os
  modos 2/7 são Multiply e DarkenAlpha**.
- **Slot 10 = "resolution-sensitive" (RESOLVIDO):** call
  sites `14a35a`/`14b095` no `149c80`; se 1, o nó é
  destruído e recriado com reload quando a resolução muda.
  Só o GazeWarp retorna 1.
- **Slots 9 do Blur e do Upscaler (RESOLVIDO):** Blur =
  7 Deallocs + destrói o handle `+0x138` via `19d250`;
  Upscaler = 4 Deallocs; ambos `+0x10 = 0`. Slot 9 fechado
  em todas as classes.
- **Vtable do `VIOPipeline` CORRIGIDA:** tem SÓ 4 slots
  (`_Destroy`, `_Delete`, deleting dtor, `_Get_deleter` =
  NULL). Os "slots 4/7/13/16/20" da 26 eram os COLs das
  vtables vizinhas (`Concurrency::invalid_operation` e
  `Concurrency::details::_DefaultPPLTaskScheduler`).
- **O `14d110` por inteiro:** tabela id→nome de 7 entradas
  (0 GreenScreen, 1 FACE_TRACK, 2 BLUR, 6 Denoising, 7
  GazeRedirection, 12 Transfer, 19 RELIGHTING); fiação por
  máscara AIGS (erro `"AIGS mask is invalid"`); `14cad0`
  para o nó 6 E o nó 7 (só para o primeiro nó do caminho e
  só com FACE_TRACK).
- **O snapshot `13fc00` e o insert genérico `13d1a0`:**
  o `13fc00` clona o FaceTrack e insere a chave 1 no mapa
  `VIOPipeline+0x1d0` (retorna 7); o `13d1a0` tem só 3 call
  sites e NENHUM insere no mapa `+0x130` — o produtor
  dinâmico do `+0x148` continua sem identificação (os
  leitores buscam a chave 5 = VSR).
- **O `CreateHandle` `ba210`** (único chamador do `bbce0`):
  cadeia de criação fechada — nenhum dos três seta
  `VIOPipeline+0x58`, então o escritor dos caminhos de
  modelo vive fora do DLL.
- **`153ab0`** (limpeza da fila) **e `1517c0`** (eager load
  do frame-gen, −7 sem dimensões) fecham o ciclo de vida
  da thread e o carregamento do modelo do frame-gen.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens no §7.3 (64–67):** reset/invalidação por
  estágio; flag "sensível à resolução"; modos de blend com
  nome; eager load com adiamento.
- **Abertos para a 28:** os gêmeos `140670`/`141280`; o
  `13d470`; o `156540`/`156660` (conversão de cor); o
  `155730` e quem o chama; os kernels `157fa0`/`157e80`
  (setAlphaValue/setAlphaMask); o `13c9c0` e o `146f0`; o
  `128fb0` por inteiro. OTA offline só com decisão do
  Tonny.

### 7.30 Vigésima oitava rodada (2026-12-04) — os gêmeos get-or-create, o insert do mapa, a conversão de cor, o inicializador CRT, os 15 kernels fechados e o `EffectCombinationUpdate` por inteiro

- **Os gêmeos `140670`/`141280`:** get-or-create de nó de camada
  no grafo (output-layer / blend-layer). Portão
  `*(param_6+8)==0` → −1; busca o id no mapa de nós do grafo
  (FNV-1a); se não achou, cria o stream (`154ec0`) e o grafo do
  nó (`142050`/`141e80`), tag `holder+0x144 = id`, insere nos
  dois índices (`13d1a0` no `unordered_map +0xb8`, `13d470` no
  `std::set +0xf8`, chave `{ordinal_da_camada, id}`); se achou,
  religa via `147f70`. Chamados só pelo `143190` (11 sites, ids
  6, 7, 7, 1, 1, 19, 0, 12, 13, 2 e 17-blend). **Descartados
  como produtores do `+0x148`.** O id 13 não foi identificado.
- **O `13d470`:** insert do `std::set` (árvore rubro-negra,
  nó de 0x28 bytes, só a chave, sem valor) — não é o par do
  `13d1a0` no mesmo mapa.
- **Conversão de cor (`156540`/`156660`):** wrappers com
  portões de formato (formato, nº de componentes, GPU, planar)
  e grade 16×16; o blur trabalha em espaço pré-multiplicado
  (`straight → premult → blur → premult → straight`). O `171f60`
  (o blur em si) fica para a 29.
- **O `155730`:** inicializador estático C++ — o CRT o executa
  no carregamento do DLL (`1b3494` → `_initterm`/`_initterm_e`
  sobre a tabela `0x180229e88`–`0x18022a638`); registra os 15
  kernels antes de qualquer efeito rodar.
- **Os 15 kernels fechados:** `157fa0`/`157e80` TÊM lançador
  (mesmo molde dos outros 13); correção à 27 — o array de
  globais tem 15 slots (`0x2c4d00`–`0x2c4d70`), não 11; os
  lançadores SÃO chamados por `call` direto; os 4 sem chamador
  direto (`157720`, `157a80`, `157e80`, `157fa0`) são código
  morto nesta build.
- **O `128fb0` (`EffectCombinationUpdate`) por inteiro:** limpa
  o mapa de entrada (`7d0c0`), reinserir todas as entradas via
  `76000` (o produtor do `+0x148` — **resolvido**), destrói o
  cache do snapshot (`125550`), reconstrói o grafo (`126460`).
  O mapa é reconstruído do zero a cada `SetEffectCombinations`.
- **CoreR28c (10 funções):** `76000` (insert do mapa de
  entrada, cópia de 0x2c0 bytes por valor), `7d0c0` (`clear`),
  `142050`/`141e80` (criadores do grafo do nó), `147f70`
  (rebind por comparação de descritor inteiro), `1472c0` (log
  "Created"/"Rebound"), `125550` (destruidor do cache),
  `125b70` (getter do singleton TLS), `154ec0` (criador do
  stream CUDA via `NvAR_CudaStreamCreate`, −11 se ausente),
  `13ca00` (liberador dos handles a jusante).
- **Correção de registro:** a 27 afirmou ter atualizado os
  mestres (§10.46/§4.29/§7.29), mas a conferência no início da
  28 mostrou que essas seções não existiam — os três mestres
  foram atualizados com o conteúdo da 27 durante a 28.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens no §7.3 (68–69):** conversão de cor em volta de
  operação pré-multiplicada; registro central de recursos na
  inicialização do módulo; rebind por comparação de descritor.
- **REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item
  pendente NÃO trava a rodada nem o upload — marca-se o que
  falta, com clareza, item por item, e segue para a próxima.
- **Abertos para a 29:** o `171f60` (o blur em si); o `143190`
  por inteiro e o id 13; o `143cc0`; o `125970`/`134290`/`122eb0`;
  os slots 6 do Resize/AIGS. OTA offline só com decisão do
  Tonny.

### 7.31 Vigésima nona rodada (2026-12-04) — o blur separável, o criador de camadas por inteiro com o id 13 resolvido, o desanexador, os dois fins do `EffectCombinationUpdate` e os slots 6 do Resize e do AIGS

- **O `171f60` (o blur em si):** separável em 2 direções com
  intermediário transposto, 4 lançamentos por quadro; os 2 call
  sites no `15bbd0` são ramos alternativos pelo flag `+0x440`.
- **O `143190` por inteiro:** 9 buscas FNV-1a verificadas; ordem
  fixa de criação; **o id 13 é o segundo Transfer (resolvido)**;
  o Denoising exige o FaceTrack no mapa_2; `*(manager+0x108)` =
  contagem final de camadas.
- **O `143cc0` por inteiro:** desanexador (sync do stream, mutex,
  reset + slot 5 por sub-nó, destrói o stream). **CORREÇÃO à 28:**
  o 2º `13c9c0` é do `143f00`, não do `143cc0`.
- **O `125970` / `134290` / `122eb0`:** os dois fins do `128fb0`
  (eager load do frame-gen; teardown do compositor; stop
  processing and clear — os dois últimos idênticos aos da 21).
- **Os outros 4 call sites do `76000`** conferidos (retarget,
  init offline, troca de fundo ×2).
- **Os slots 6 do Resize (`15a790`) e do AIGS (`159af0`)** por
  inteiro (ROI/letterbox/despacho por formato; portões e bind once).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens no §7.3 (70–72):** blur separável com intermediário
  transposto; ordem fixa de fiação com portão de presença; destruir
  por reset + cleanup + dtor sob mutex.
- **REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item
  pendente NÃO trava a rodada nem o upload — marca-se o que
  falta, com clareza, item por item, e segue para a próxima.
- **Abertos para a 30:** os inicializadores `171ed0`/`172510`; o
  `13f270` por inteiro; o `143f00` no Ghidra e o `13d560`; os flags
  `+0x440` (Blur) e `+0x190` (AIGS); as funções `121fd0`, `133d70`,
  `12df60`, `12fc90`; o `121000`. OTA offline só com decisão do
  Tonny.

### 7.32 Trigésima rodada (2026-12-04) — os inicializadores (correção à 29), o destrutor do manager, o `143f00` no Ghidra, o guarda de mutex, os flags `+0x440`/`+0x190`, os 4 chamadores do teardown e o find do mapa_2

- **Os inicializadores `171ed0`/`172510` — CORREÇÃO à hipótese da
  29:** cada um registra UM kernel só (`172370` fastBlur; `172810`
  vinheta DarkenAlpha `OptEllParaboloidSeg`); os outros 5 lançadores
  são lazy-init na primeira chamada (globais + resolvedor `1b39a4`).
- **O `13f270` por inteiro:** destrutor do manager (set → holders →
  mapa → `shared_ptr` → set/mapa → 2 mutexes). O 2º `13ff10` é do
  `13ee20` (construtor/reset).
- **O `143f00` no Ghidra:** log `"[OFEFCT] <verbo> post-process
  node: <nome>"` (verbos `Clearing`/`Removed`/`Discarding`); depois
  `13c9c0`, slot 5, slot 0 com arg 1.
- **O `13d560` por inteiro:** guarda de mutex com
  `WaitForSingleObject` 5.000 ms e exceção (`"Wait for mutex
  failed "` + código).
- **Os flags `+0x440` (Blur) e `+0x190` (AIGS):** seta o slot 12 via
  `14d110` (`dl = 1`), limpa o slot 13 via o reset `13c9c0`; sem
  limpeza por quadro. As 3 vtables lidas no `.rdata`.
- **As 4 funções chamadoras:** `121fd0` (reset do retarget),
  `133d70` (destrutor do compositor), `12df60` (BG Stop, erro
  −7505), `12fc90` (Stop mestre FG+BG, limpa os mapas `+0x28` e
  `+0xa8`).
- **O `121000` por inteiro:** find FNV-1a do mapa_2 (chave em
  `nó+0x10`, sentinela em `*(mapa+8)`).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens no §7.3 (73–75):** flags em par setar/limpar; teardown
  em ordem fixa; guarda com timeout e registro em dois modos.
- **REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item
  pendente NÃO trava a rodada nem o upload — marca-se o que
  falta, com clareza, item por item, e segue para a próxima.
- **Abertos para a 31:** os 4 call sites do slot 12 fora do
  `14d110`; os campos `+0x2a0`/`+0x2a4` da entrada do Blur; o
  `13f3f0`; o 3º argumento do `11e450("SrcImage0")`; o chamador
  do `133d70` e a cadeia `115280` → `115130` → `12fc90`; o
  `13cde0`; o registrador `ece10`. OTA offline só com decisão do
  Tonny.

### 7.33 Trigésima primeira rodada (2026-12-04) — os 4 call sites do slot 12 (correção), os campos `+0x2a0`/`+0x2a4`, o logador `13f3f0`, Src/Dst do AIGS, o destrutor via `atexit`, o slot 12 do Relighting e o registrador YUV→RGB

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA31.md` (931 linhas). Ghidra CoreR31: 9/9 funções, 2.244 linhas, EXIT=0. Escrita por dois agentes em paralelo (§§3.1–3.3 e §§3.4–3.7, fechadas pelas §§3.8/4/5/6) e fundida numa só versão consolidada (§§0–6, 3.0–3.8, sem duplicatas). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0 desconhecidos.

- **Slot 12:** correção à 30 — só os 4 sites dentro do `14d110` são slot 12 de efeito; os outros 4 são offsets `0x60` de outras vtables (MF SourceReader `GetPresentationAttribute`, fonte MF, captura VIDSRC) ou um campo de função (resampler de áudio).
- **`+0x2a0`/`+0x2a4`:** registro genérico por tipo (slots 3/4 por nó). Blur = fps num/den; SuperResolution = int `+0x188` (sem nome) + força do VSR float padrão 0,5 (validador com log `"[OFEFCT] Invalid non-finite VSR strength; using default: "`).
- **`13f3f0`:** logador de erro NvCV (`"<msg> | NvCV_Status=<n> (<texto>)"`).
- **AIGS:** Src ← `+0x50`, Dst ← `+0x58` (correção à 30).
- **Compositor:** singleton `0x1802c4620`, construído na primeira necessidade, destruído só na saída via `atexit`. `115280`/`115130` = destruidor/destrutor da sessão.
- **Relighting:** slot 12 = `13cde0`, `xchg` atômico de `+0x260`. **SuperResolution identificado** (vtable `0x180247a78`, RTTI `.?AVNvMaxineSuperResolution@@`).
- **`ece10`:** 49 kernels YUV→RGB + 3 constantes. **`1b39a4` = `_Init_thread_header`** (correção à 30 e à §3.7 da 31).
- **Método RTTI:** COLs guardam RVA32 — usar para identificar vtables novas.
- **v0.4:** par getter/setter por tipo com flag de sujo; validador de float; compositor no molde construir/destruir-na-saída; tabela YUV→RGB.

  §7.33. Abertos para a 32: o par do Blur (`13cc50`/`13ca80`); o int do SuperRes (`+0x188`); o `+0x58` do AIGS; as 4 chamadoras do `115280` e o salto para o thunk `0x18021b4a0`; confirmar o IID `{279A808D...}` no `mfobjects.idl`; o stub `11e510`. **Resolvido na própria 31:** o GUID `{6C990D33...}` é o `MF_PD_DURATION` (a duração do arquivo, lida pelo `0dac30` via `GetPresentationAttribute`). OTA offline só com decisão do Tonny.

### 7.34 Trigésima segunda rodada (2026-12-04) — o par do Blur (força com sentinela −1,0 e raio = força×14+1), o int do SuperRes (nível de qualidade do VSR), o slot 2 do AIGS por inteiro (Mode + CudaGraph 0), as 4 chamadoras do `115280`, o stub `NvVFX_SetObject` e os dois GUIDs

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md` (531 linhas). Ghidra CoreR32: 11/11 funções, 2.217 linhas, EXIT=0; CoreR32b: 1/5 (`158620`, 687 linhas) + 4× "NO FUNCTION AT". Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0 desconhecidos.

- **Par do Blur `13cc50`/`13ca80`:** força float 0–1, sentinela −1,0 → padrão 0,5, clamp; raio = força×14+1 em `+0x130`, força em `+0x134`, `+0x10 = 0`; getter devolve só a força. **CORREÇÃO à §3.5 item 4 da 31:** quarteto da entrada em `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4`; `+0x280..+0x28c` é o destino no pipeline.
- **SuperRes `+0x188` = nível de qualidade do VSR** (log `"Setting VSR quality level to: "` no slot 6 `16f5e0`); slot 6 com caminho sujo, guardas −12 e "Must set source and destination buffers", `11e220` = Run; slots 1/2 criam `"VideoSuperRes"` e configuram (stream → CudaStream → Load).
- **AIGS:** `+0x58` = Dst, `+0x50` = Src; slot 11 (`13cb00`) = ponteiro da imagem em cache em `+0x188`. Quem escreve o `+0x58` continua aberto (não é o slot 2 nem o executor `1478c0`).
- **4 chamadoras do `115280`:** `76d80`, `774e0` (destrutor do objeto dono da sessão), `7a790`, `7e120` (substituir sessão / aplicar nova combinação). Nomes das 4 chamadoras de 2º nível continuam abertos.
- **Thunk `0x18021b4a0`:** tabela em `.rdata` (VA `0x1802867d5`) com 48 registros de 5 bytes (`0x2e` + RVA32); zero referências de 8 bytes; não é tabela CFG.
- **Stub `11e510` = `NvVFX_SetObject`** (string + GetProcAddress).
- **GUIDs:** IID `{279A808D...}` = `IID_IMFMediaSource` (no `mfidl.idl`, não no `mfobjects.idl`); `{6C990D33...}` = `MF_PD_DURATION` (confirmação independente da 31).
- **Par do AIGS `13cc40`/`13ca70`:** byte `registro+1` ↔ `nó+0x1d8` = parâmetro `"Mode"` do GreenScreen.
- **Slot 2 do AIGS `158620` por inteiro:** criar → ModelDir (preset) → Mode → CudaGraph 0 → stream → Load → estado de saída realocado.
- **v0.4:** itens 79–81 em §7.3.

  §7.34. Abertos para a 33: quem escreve o `+0x58` do AIGS; os nomes das 4 chamadoras do `115280`; a identidade da tabela de 48 registros em `.rdata` (VA `0x1802867d5`); a semântica do "Mode" do GreenScreen; os nomes dos stubs lazy `11e750`/`11e390`/`11e220`/`11e2d0`/`11e170`/`11dce0`/`11e690`/`11dc30`/`11ded0`. OTA offline só com decisão do Tonny.

  §7.35. Rodada 33 (2026-12-04). Itens 59–72; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
- **Ângulo 1 RESOLVIDO:** quem escreve Src/Dst dos nós é o
  `149c80` (retarget), via tabela de bindings de 0x18 bytes.
- **Ângulo 3 PARCIAL + correção C1:** tabela de thunks tem 47
  registros (não 48), início VA 0x1802865d5; nada no DLL a
  referencia; identidade oficial pendente. **[CORREÇÃO C4, rodada
  34: são 48 registros (15+19+14); a 32 estava certa.]**
- **Ângulo 4 RESOLVIDO:** "Mode" do GreenScreen: 0 = Quality,
  1 = Performance.
- **Ângulo 5 RESOLVIDO:** os 9 stubs lazy nomeados
  (`AllocateState`, `CreateEffect`, `DeallocateState`, `Load`,
  `Run`, `SetCudaStream`, `SetF32`, `SetString`, `SetU32`).
- **Ângulo 2 RESOLVIDO:** `24290` = destruidor do singleton,
  `278c0` = rollback do `InitLocalProcessorOffline`, `45ef0` =
  parar o stream de fundo, `33a40` = `InitLocalProcessorOffline`
  (re-provado), `45f50` = `StopProcessMediaFile` (nome
  confirmado), `5fdf0` = aplicador de fundo, `1e0bd0` =
  parar-e-limpar o holder.
- **Correções C2/C3:** dígito faltando nos endereços (o Ghidra
  da 32 falhou por isso); o 2º chamador do `7a790` é o `45f50`,
  não o `45ef0`.
- **v0.4:** itens 82–83 em §7.3.

  §7.35. Abertos para a 34: P1 (primeiros Src/Dst), P2 (`1e0bd0` +
  slot 7), P3 (tabela de 47), P4b (`registro+1`), P5b (stubs lazy
  completos), P6 (`43280`/`42c00`, `atexit`). OTA offline só com
  decisão do Tonny.

  §7.36. Rodada 34 (2026-12-04). Itens 73–88; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
- **P1 RESOLVIDO:** primeiros Src/Dst = ZERO na criação; os reais
  chegam via `149c80` do vetor de bindings do singleton TLS.
  Cadeia de criação mapeada (`13ed00`/`141e80`/`140410`/`140670`/
  `141280`/`142050`/`147f70`/`143190`/`128fb0`/`133b20`).
- **P2 RESOLVIDO:** `1e0bd0` descompilado — confirma o assembly da 33.
- **Correção C4:** tabela de thunks tem **48 registros** (15+19+14);
  a 32 estava certa, a 33 errou. Padrão MSVC confirmado em vários
  DLLs do pacote.
- **Correção C5 + P5b RESOLVIDO:** inventário completo dos stubs
  lazy — 26/26 (9 NvCVImage + 17 NvVFX).
- **P6 RESOLVIDO:** `43280` = "reportError", `42c00` =
  "reportCompletion" (telemetria, lambdas e campos do singleton
  mapeados).
- **P4b RESOLVIDO no mecanismo:** slots 3/4 chamados pelo `14c1b0`
  (registro = entrada+0x18); roteador aplica parâmetros nomeados e
  não toca no Mode.
- **Pendências para a 35:** P1b (quem preenche `+0x1b0`), P4c (byte
  de origem do "Mode"), P2b (nome do slot 7), P3 (nome oficial da
  tabela), P6b (`atexit` + eventos).
- **v0.4:** item 84 em §7.3 (zerar a fiação na criação do nó; ligar
  só no retarget/reconcile, via tabela de bindings; sincronizar
  nó↔registro por setter/getter separados).

  §7.36. Abertos para a 35: P1b, P4c, P2b, P3, P6b (ver §5 da
  rodada 34). OTA offline só com decisão do Tonny.

  §7.37. Rodada 35 (2026-12-04). Itens 89–102; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
- **P1b RESOLVIDO:** `137460` preenche o vetor de bindings `+0x1b0`
  (único chamador: `126460`); `1376b0` = o limpador; `135e30` =
  inicializador das output layers. Entrada de classificação
  `[7, 1, 2, 1, 0x11]` (GreenScreen, máscara alfa A/U8).
- **Correção C6:** a entrada de binding é `[kind @+0][não escrito
  @+4][imagem @+8][flag byte @+0x10][padding @+0x11][id @+0x14]` —
  a leitura da 34 (`[Src][Dst][flag][id]`) estava errada; o loop COM
  bindings do `149c80` fica em dúvida.
- **P4c PARCIAL:** `14c1b0` fechado no mecanismo (registro =
  entrada+0x18, Mode = +0x19, força = +0x1c, coleção =
  `grafo+0x60`); `14ced0`/`14cf40` (sincronizador CUDA)/
  `1389b0` não escrevem a coleção — quem escreve segue aberto.
- **P2b PARCIAL:** escritores diretos dos holders só o construtor
  `0x18007fce0`; +0x2b48 parece um mutex (LockCount=-1). Nome do
  slot 7 segue sem prova.
- **P3 PARCIAL:** cada corrida da tabela de 48 é precedida por um
  registro `[0x36][RVA]`; nome oficial segue sem fonte pública.
  **Adendo:** a run de rótulos do Ghidra NÃO rotulou a tabela.
- **P6b PARCIAL:** `24290` = destruidor completo do singleton
  offline (join das 2 threads, flag `+0xf589`, telemetria,
  destruidor virtual em `+0xf7a0`); atexit e nomes dos eventos dos
  lambdas seguem pendentes.
  **Adendo (item 102): o atexit RESOLVIDO** — thunk `0x1802269d0`
  (tail-jump para o `24290`) registrado via `_register_onexit_function`
  / `_crt_atexit` (IAT provada por script); 5 cópias inline do init
  de magic static — registro exatamente uma vez. Restam só os nomes
  dos eventos dos lambdas.
- **Pendências para a 36:** P1b-restante (loop COM bindings do
  `149c80`), P4c (quem escreve `grafo+0x60` — o `76000`), P2b (store
  indireto + nome do slot 7), P3 (DLL mínima MSVC), P6b (só os
  `operator()` dos lambdas).
- **v0.4:** item 85 em §7.3 (tabela de bindings reescrita no
  retarget; máscaras como buffers alocados por uso, com limpeza
  explícita antes de repreencher).

  §7.37. Abertos para a 36: P1b-restante, P4c, P2b, P3, P6b (ver §5
  da rodada 35). OTA offline só com decisão do Tonny.

  §7.38. Rodada 36 (2026-12-04). Itens 103–118; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P1b RESOLVIDO: loop COM bindings do `149c80` relido — Src =
    `binding[0]` com carry do nó anterior, Dst = `binding[1]`;
    quem preenche é o construtor `142390` a partir do descritor do
    `126460` (GreenScreen `[7, ?, ?, 1, 0x11]`); `14b770` = driver
    do retarget. Correção C7: a leitura da 34 estava certa para o
    vetor do grafo; C6 só para o TLS.
  - P4c: `76000` = insert genérico de `unordered_map` — hipótese
    REFUTADA (não escreve `grafo+0x60`); fonte do byte +0x19 segue
    sem prova.
  - P2b RESOLVIDO (mecanismo): store indireto = `1e0990`
    (`0x1801e0ab9`, único chamador `0x180038234`); `1e0fb0` =
    inicializador (flag `+0x78=1`); `"[VIDSRC] "` → P é fonte de
    vídeo; `1df580` = destruidor (slots 7 e 2 de Q). Correção C8:
    as escritas do `7fce0` são no sub-objeto `singleton+0x3200`.
  - P3: tabela `[tag][RVA]` é emissão padrão do MSVC (55/1.340/45
    runs; 0 nas DLLs em C). Nome oficial segue sem fonte.
  - P6b parcial: vtable do `Func_impl` mapeada (6 slots);
    `operator()` = worker `270f0` → slot 37 do `ITelemetry` com
    (telemetry, captura, `"undefined"`, 0); nomes dos eventos
    seguem abertos (vivem no `NvTelemetry64.dll` ou em runtime).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA36.md`.
- **Pendências para a 37:** P4c (quem escreve a lista de
  `grafo+0x60` — lado `14c1b0`/`129510`, o `rdi` do `128fb0`), P2b
  (nome da classe de Q e dos slots 6/7, via `1e0de0`/`37a90`),
  P1b-resto (o 1º qword das entradas 0x28 do descritor), P6b
  (slot 37 do `ITelemetry` no `NvTelemetry64.dll`), P3 (nome
  oficial da tabela de 48).
- **v0.4:** item 86 em §7.3 (carry do Src para pular nó sem
  reescrever a tabela; par ligar/parar do holder como regra
  explícita).
  §7.39. Rodada 37 (2026-12-04). Itens 119–134; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P1b-resto RESOLVIDO: o 1º qword (+0) das entradas 0x28 é o
    ponteiro para o nome do efeito; o `142390` copia só `[8..0x20)`.
  - P4c RESOLVIDO (escritor): quem escreve a lista de `grafo+0x60`
    é o `120220` = `unordered_map::emplace` (call sites `121df0` e
    `129510`); a coleção é `std::unordered_map<int,
    Descritor0x2c0>` (base +0x60 — correção à 36, não +0x50). A
    lista em `+0xa8` é o `_List` de OUTRO unordered_map (base
    +0xa0, 2 chaves por elemento). Fonte do byte +0x19 (Mode) segue
    sem prova direta. `1285a0` = cópia + regra do VSR (padrão
    3840×2160).
  - P2b RESOLVIDO: classe de Q = `SourceReaderCallback`; slot 6 =
    StartCapture (`fd500`, `"Starting capture"`, `ReadSample` no
    1º stream de vídeo), slot 7 = StopCapture (`f81b0`, `"Ending
    capture"`, libera reader + Q+0x128 + D3D em Q+0xc0); slot 4 =
    Open (`fc140`, `MFCreateSourceReaderFromURL` +
    `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` +
    `MF_SOURCE_READER_ASYNC_CALLBACK` = o próprio objeto); slot 12
    = RegisterCallback (`207250`); slot 20 = SetFPS (`2072c0`,
    30/1, travado no FPS da fonte); slot 22 = GetInfo (`207170`);
    slot 23 = SetDimensions (`207280`); slot 5 (`fc830`) segue sem
    nome. `1df770` = carregador de imagem estática (WIC, 32bppBGRA,
    EXIF tag 274). A fonte de vídeo de fundo usa D3D11.
  - P6b RESOLVIDO (implementação): o `ITelemetry` vive no Core
    (`NvTelemetry::Maxine::Telemetry`, vtable `0x18023fa90`); slot
    37 = SendEvent (thunk `fc890` → `fc8b0`, anonymized=0); slots
    36/38 = SendAnonymousEvent / SendAnonymousEvent_2 (nome
    `"undefined"`, singleton global); `fc8b0` descompilado (942
    linhas): guarda de anonimato + JSON (`ProcessMediaFileSessionInfo`,
    `GDPRCategory`, `parameters`, `inputFileInfo`,
    `outputFileInfo`, `videoEffects`). Correção à 36: a
    implementação NÃO está no `NvTelemetry64.dll`.
  - P3 — PARCIAL (avanço grande): a "tabela de 48" NÃO é uma
    tabela — o padrão `[0x2e][RVA→thunk]` aparece 316 vezes em
    todo o `.rdata` (75 destinos distintos). Nome oficial segue sem
    fonte pública.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA37.md`.
- **Pendências para a 38:** P2b-resto (slots 5/3/8/9/10/11 de Q,
  quem chama o slot 23, o `1f66c0`), P4c-resto (fonte do byte +0x19/
  Mode — o chamador do `126460` e o `11ff60`), P6b-resto (o envio
  real da telemetria — `f71d0`/`f7050`), P3 (nome oficial — DLL
  mínima MSVC), o `1e0de0` descompilado.
- **v0.4:** itens 87–90 em §7.3 (tamanho de saída do upscaler com
  fallback 3840×2160; processamento de vídeo com Media Foundation
  + `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` e callback
  assíncrono no próprio objeto; par StartCapture/StopCapture com
  o "start" sendo o primeiro `ReadSample` assíncrono e o "stop"
  liberando reader + dispositivo D3D; FPS alvo 30/1 travado no FPS
  da fonte — não fixar FPS antes de ler o da fonte).
  §7.40. Rodada 38 (2026-12-04). Itens 135–150; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P2b-resto RESOLVIDO (só slots 3 e 11 de Q pendentes): slot 5
    (`fc830`) = inicializador do leitor (escada nativo → retry →
    padrões → falhar); slot 8 (`f2b70`) = ConfigureSourceReader;
    slot 9 (`f85d0`) = EnumerateSourceReaderModes (lista 0x30
    bytes); slot 10 (`f4a50`) = ConfigureNativeModes; `1f66c0` =
    ConfigureSourceReaderDefaults (tabela de 4 GUIDs +
    NV12/YUY2/IYUV/I420). `MFRequireProtectedEnvironment` no
    descritor — conteúdo protegido → E_FAIL. Correção C9: GUID
    `IID_IMFMediaSource` = `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`
    ("C7AE" da 37 estava errado).
  - `1e0de0` RESOLVIDO (descompilado): cria Q, resolver →
    `CreateObjectFromURL`, QI → media source, slot 8 =
    CreatePresentationDescriptor, slot 23 (só se P+0x10 != 0 —
    PENDENTE o escritor), slot 12 (RegisterCallback), slot 4
    (Open), slot 20 (SetFPS 30/1); retorno 0 ou -200. Chamador:
    `1e0fb0` (via `.pdata`; chamado do `1e0990`).
  - P4c-resto RESOLVIDO EM PARTE: `11ff60` = emplace do mapa +0xa0
    (FNV-1a, nós 0x18 bytes); chamador único `121df0`. `126460`
    tem 3 chamadores: `122460`, `128fb0` e o wrapper `126390`
    (novo — portão do preset +0x140, erro 293). Fonte do byte
    +0x19/Mode — NÃO RESOLVIDA (a chave de 4 bytes do `11ff60` é
    argumento de pilha do `126460` — PENDENTE).
  - P6b-resto RESOLVIDO, com 2 correções à 37: `f71d0` = builder
    "GetMediaFileInfo"; `f7050` = slot 38. C10: slots 36/38 NÃO
    funcionam como anônimos — jogam exceção (flag 1); só 37/39
    (flag 0) funcionam. C11: o tail chama campos de callback do
    objeto (+0x70/+0x78/+0xb0, +0x30), NÃO os slots 14/15/22 da
    vtable (prova em assembly). O transporte é injetado em tempo
    de execução — fora do Core (PENDENTE o escritor dos 4 campos).
    Vtable de Telemetry (40 slots) lida por completo; família de
    eventos completa: 5 builders, mesmo esqueleto.
  - P3 — PARCIAL (avanço grande): varredura de todo o pacote —
    padrão `[tag][RVA→thunk]` SÓ em binários C++ 64-bit MSVC
    (Core 572 registros: 493× 0x2e, 79× 0x36; 0 nos C/32-bit/
    terceiros). Nome oficial e significado de 0x2e/0x36 seguem sem
    fonte pública. MSVC indisponível — DLL mínima não compilada.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA38.md`.
- **Pendências para a 39:** P4c-resto (a chave de 4 bytes do
  `11ff60` e o escritor de P+0x10), P6b-resto (quem escreve os
  callbacks +0x70/+0x78/+0xb0/+0x30 do objeto Telemetry),
  P2b-resto (`1f1610` e o retorno 120 do slot 3), P3 (nome oficial),
  `1e0fb0` e `126390` no Ghidra.
- **v0.4:** itens 91–95 em §7.3 (escada de abertura da câmera/fonte
  com degraus e logs; rejeitar conteúdo protegido em vez de travar;
  só reconciliar com preset; um builder por evento de log no mesmo
  molde; guarda de anonimato — nenhum dado pessoal no canal
  anônimo).
  §7.41. Rodada 39 (2026-12-05). Itens 151–165; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P4c-resto RESOLVIDO (chave): ids de entrada 5 = CamSuperres, 3
    = GreenScreen, 15 = CamVignette; ids internos 21/0/17 (o 21 é
    o que a desativação procura no mapa em grafo+0x78). PARCIAL
    (escritor de P+0x10): holder P nasce zerado; `1e0fb0` não
    escreve; único chamador do `1e0990`: call em `0x180038234` no
    `37a90`. Layout do holder P fechado (+0x00 = Q; +0x08/+0x0c =
    largura/altura; +0x10 = flag "dimensões informadas"; +0x18 =
    string; +0x48/+0x50/+0x58 = vector; +0x60..0x6c = 4 dwords;
    +0x70 = caminho; +0x78 = flag "carregado").
  - P6b-resto RESOLVIDO: `f0cf0` carrega todos os ponteiros do
    Telemetry por `GetProcAddress` na `NvTelemetry64.dll`
    (+0x70 = `NvTelemetrySendEvent`; +0x78 = `NvTelemetrySendEvent_2`;
    **+0xb0 = `FreeTelemetryString`**; +0x100/+0x108 = subscribe/
    unsubscribe; +0x68 = `UninitializeTelemetry`; mais 19
    ponteiros — tabela completa em §10.58 do BROADCAST_ANALISE.md).
    Portão do +0x30: o bloco `_2` + subscribe só existe com
    assinante. `f1b00` = carregador da DLL; `f1cd0` = callback de
    notificação (tipos 0..5 → vtable 0..5 do assinante).
    `NvAFXPLUGIN_RegisterTelemetryCallback` = EXPORT do Core
    (ordinal 31, RVA 0xa2ab0), grava no singleton AUDAPI `9d460`;
    único chamador interno: `6cc30` (só chamado pelo `36cd0`).
  - P2b-resto RESOLVIDO (slot 11): `1f1610` = deleting destructor
    do SourceReaderCallback. PARCIAL (slot 3): `fc130` retorna 120,
    zero chamadores diretos — só via vtable.
  - P3 — PARCIAL (avanço): thunk de 32 bytes, forma única
    (`mov rcx,[rdx+X]; add rcx,imm; jmp alvo`); tag sem correlação
    com o conteúdo do thunk; registros espalhados por quase todo o
    `.rdata` (0x229008–0x2ab03d; 903 candidatos, 572 válidos) — não
    uma tabela única; mecanismo = adjustor thunk da ABI de herança
    múltipla do MSVC; nome oficial segue sem fonte.
  - `1e0fb0` RESOLVIDO (entrada de load, -200 em falha);
    `126390` RESOLVIDO (wrapper do `126460`, erro 293);
    `1e0ce0` RESOLVIDO (getter de dimensões via slot 22; NÃO
    escreve P+0x10).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA39.md`
    (595 linhas).
- **Pendências para a 40:** P+0x10 (o `37a90` inteiro, o slot 6 de
  Q, o reaproveitamento do holder, o slot 22), P3 (estrutura que
  contém as corridas; tag × alvo do `jmp`), slot 3 de Q (o
  significado do 120), o callback em +0x20 da struct de áudio
  (quem preenche no objeto maior), o nome oficial dos ids internos
  21/0/17. OTA offline só com decisão do Tonny.
- **v0.4:** itens 96–100 em §7.3 (telemetria/log com dois modos —
  simples e completo com liberação da resposta; o liberador só é
  exigido se alguma função devolver string; um carregador único de
  ponteiros de função por nome, com checagem por membro; portão de
  preset antes de montar qualquer grafo; escada de abertura da
  câmera com degraus e logs).
  §7.42. Rodada 40 (2026-12-05). Itens 166–180; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P+0x10 RESOLVIDO (negativo): não existe escritor no Core. `37a90`
    inteiro; `1e0990` (reuso sem zerar confirmado); `1e0de0` (flag
    `P+0x10` só lida, `cmp %r12b,0x10(%rdi)`); `1e0fb0`/`1df580`/
    `1e0bd0` só destroem; slots 6/7 de Q (`fd500`/`f81b0`); `31780`
    (único chamador do `37a90`, 3 call sites, `param_2=NULL` — saída
    nunca usada); `df770` (WIC); varredura de todo o `.text` (únicos
    `movb $1,+0x10` são cor de nó da `std::_Tree`). **O ramo do
    `SetDimensions` no `1e0de0` é código morto nesta build no caminho
    do BG.** Região de BG da sessão: +0x2a38 spec (272 B), +0x2b48 slot
    do holder, +0x2b50 mutex do holder, +0x2ba0 data callback, +0x2ba8
    mutex do BG.
  - Mecanismo das dimensões PROVADO: slot 23 = `207280`
    (`SetDimensions`): `Q+8=1; Q+0x10=largura; Q+0x14=altura`; slot 22
    = `207170` (`GetInfo`): `out={0, 3, largura, altura, …}`; slot 20
    = `2072c0` (`SetFPS`, 3 mensagens de erro); slot 12 = `207250`
    (`RegisterCallback` → Q+0xe0/+0xe8/+0xcc). `207d00` (carregador
    paralelo) USA o padrão ao vivo (`flag +0x11`, largura +0x14,
    altura +0x18); referenciado pela tabela em `0x180263fa8` — método
    virtual, não código morto. `1f16e0`/`1ff200` RESOLVIDOS
    (`SourceReaderCallback` 0x1a0 B; `SourceReaderCallbackForDShowDevices`
    0x168 B, `ISampleGrabberCB`; ambos retornam `Q+8`).
  - Vtable de Q completa (`0x180262148`, 26 slots): 0=`f2a74`,
    1=`f16d0`, 2=`f2b2c`, 3=`fc130` (120), 4=`fc140` (`Open` → Q+0x78),
    5=`fc830`, 6=`fd500`, 7=`f81b0`, 8=`f2b70`, 9=`f85d0`, 10=`f4a50`,
    11=`f15b8`, 12=`207250`, 13=`fd480`, 14=`fb2f0`, 15=`faec0`,
    16=`fd4c0`, 17=`fb2e0`, 18=`fae60`, 19=`fae00`, 20=`2072c0`,
    21=`207400`, 22=`207170`, 23=`207280`, 24=`205b70`, 25=`2071f0`.
  - P3 — PARCIAL (avanço): 572 registros; tags TODAS ≡ 6 mod 8; 165
    corridas; 64 bytes antes: todas "outro" (registros soltos no
    `.rdata`); 402 thunks diretos, 170 com 1 salto; 117 alvos, nenhum
    como VA no arquivo; 571/572 alvos em nenhuma vtable; 0 refs, 0
    relocações. Mecanismo = adjustor thunk do MSVC; nome oficial sem
    fonte.
  - Slot 3 de Q — PARCIAL: `fc130` = `return 0x78;` (120); VA 6× em
    3 vtables; slots 0–2 = IUnknown; slot 4 é `Open`, não `OnFlush` —
    não é `IMFSourceReaderCallback`. Significado aberto.
  - `36cd0` — PARCIAL (código morto nesta build): 0 chamadores, 0
    referências VA8 (só a `.pdata`). Objeto maior e `pai+0xfc10..`
    abertos.
  - `1df4c0` — NÃO é função (C14): thunk adaptador de 12 bytes.
    Correções C12–C15 (3 args do `1f16e0`; struct de callback do slot
    12; `1df4c0` thunk; flag de dimensões em DOIS níveis: P+0x10 e Q+8).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA40.md`.
- **Pendências para a 41:** P+0x10-resto (quem preenche a spec do BG;
  identificar o construtor em `0x1800815e0` e o `-1` em +0x2b48),
  P3-resto (nome oficial), slot 3-resto (significado do 120),
  `36cd0`-resto (exports; o objeto maior), slots 13/14/15/17/18/19/21/
  24/25 de Q, a tabela de métodos em `0x180263fa8`, a vtable em
  `0x180262038` (provável `SourceReaderBase::vftable`), o nome oficial
  dos ids internos 21/0/17. OTA offline só com decisão do Tonny.
- **v0.4:** itens 101–105 em §7.3 (holder de fonte de vídeo com flag
  "dimensões informadas" + largura + altura no padrão
  `SetDimensions`/`GetInfo`; `SetFPS` só com fps da fonte conhecido;
  callback de leitura com thunk adaptador de 12 bytes; reuso do holder
  ao trocar o BG — lógica do `1e0990`; loader de imagem estática via
  WIC para BG estático).
  §7.43. Rodada 41 (2026-12-05). Itens 181–196; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Singleton global do Core RESOLVIDO: `1f0a0` (construtor, 908
    linhas) do objeto global `0x1802b2f70`; acessador `2e520()`
    ("magic static" MSVC); destrutor `24290` (via thunk `2269d0`,
    `atexit`); **sem vtable** (sem nome oficial de classe no RTTI;
    identificador é a tag `[CRMAIN] `). `1f0a0` chama `07fce0` em
    `this+0x3200` = **a sessão**. Monta timestamp `AAAA-MM-DD_HH-MM-SS`
    + `"audio_no_effect"` + `".wav"` (nome de arquivo `.wav` com
    timestamp). Mapa de campos: `+0x5C38` spec do BG, `+0x5D48` slot
    do holder do BG (nasce `-1`), `+0xf2e0` estado da GPU, `+0xf2e4`
    nome da GPU, `+0xf3f0` Device ID, `+0xf3f4` subSystemId, `+0xf538`/
    `+0xf540` thread `2b450`, `+0xf548` HWND, `+0xf550` device
    notification, `+0xf578`/`+0xf580` thread `377d0`, `+0xfc10`
    sub-objeto. Construtor em `0x1800815e0` RESOLVIDO: é `07fce0`
    (inicializador por zeramento, `-1` em `+0x2b48`); **o `-1` em
    sessão+0x2b48 RESOLVIDO (C22):** o holder nasce
    `0x????????FFFFFFFF`. Quem preenche a spec do BG segue pendente
    (fora do Core).
  - `36d70` ("Maxine Core initialization", 444 linhas): `4a840()`/
    `524b0()` → `SetPriorityClass(ABOVE_NORMAL)` → singleton/mutex
    `+0xf108` → `2d9a0` (estado da GPU) → tabelas `+0xf400` →
    `344c0` → 4 threads → `3e480`. **4 threads** (`_beginthreadex` +
    trampolim `16610`): `2b450` = janela de troca de dispositivo
    (HWND `+0xf548`, `RegisterDeviceNotificationA` `+0xf550`,
    `GetMessageA` até `WM_QUIT`); `36cd0` = áudio (`6cc30`);
    `377d0` = monitor de performance da GPU (nome `+0xf2e4`, Device
    ID `+0xf3f0`, subSystemId `+0xf3f4`); `36d50` = sessão (`33830`,
    só se `90dd0 != 0`). `90dd0` = portão da thread da sessão (2
    filas, 704 B por entrada, em `+0xbc00`/`+0xbc30`). **`36cd0` NÃO
    é código morto (C21):** é a thread de áudio. O objeto maior até
    +0xfc50 RESOLVIDO: é o singleton global.
  - 120 RESOLVIDO: `fc130` = `return 120` — **120 =
    `ERROR_CALL_NOT_IMPLEMENTED`** (Win32, Microsoft Learn). Os 3
    slots da base que retornam 120 são os 3 Inits (slot 3 = InitDShow,
    slot 4 = InitFromFile/URL, slot 5 = InitFromMediaSource); cada
    derivada sobrescreve só os que suporta. `03380` (Init DShow):
    `IFilterGraph`, `ICaptureGraphBuilder2::SetFiltergraph`,
    SampleGrabber, `ISampleGrabber`. `fc140` (Init de arquivo):
    `MFCreateSourceReaderFromURL` + `MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING`
    + `MF_SOURCE_READER_ASYNC_CALLBACK`; `"Successfully initialized
    source reader for file playback"`. `fc830` (Init de dispositivo):
    `MFCreateSourceReaderFromMediaSource` + **recusa DRM**
    (`MFRequireProtectedEnvironment`).
  - Vtable de Q 100% mapeada (26 slots): primária @ `0x180262110`
    (6 slots: `f2a60` QueryInterface, `f16c0` AddRef — ANOMALIA,
    `f2a80` Release — ANOMALIA, `f2510` OnReadSample — ANOMALIA,
    `fec0` OnFlush, `fec0` OnEvent); secundária @ `0x180262148` (26
    slots: `f2a74`/`f16d0`/`f2b2c` thunks, `fc130`, `fc140`, `fc830`,
    `fd500` StartCapture, `f81b0` EndCapture, `f2b70` SetMediaType,
    `f85d0` EnumerateModes, `f4a50` ConfigureNativeMediaType, `f15b8`
    → `f1610` (exceção de telemetria, caminho-fonte
    `C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\
    src\nv_maxine_client_telemetry.cpp`, linha 2191), `07250`,
    `fd480`/`fb2f0`/`faec0`/`fd4c0`/`fb2e0` (getters/setters),
    `fae60` GetSourceReader, `fae00` GetMediaSource, `072c0` SetFPS,
    `07400`, `07170` GetMode, `07280` SetMode, `05b70`
    CreateD3DDevice, `071f0` FindModeIndex (tabela de 12 modos)).
    `fa130` = telemetria `MicPerfInfo` (não é método de Q).
    Tabela em `0x180263fa8` RESOLVIDA: é o COL da vtable
    `CameraSourceReader` (14 entradas). Vtable em `0x180262038`
    RESOLVIDA: é o slot 3 de `SourceReaderBase::vftable`
    (`0x180262020`, 10 slots). `CameraSourceReader` herda de
    `IInputSource`, não de `SourceReaderBase`.
  - P3 — PARCIAL (avanço): 711 registros; Load Config do PE: RVA 0x0
    — **não existe CFG; a tabela NÃO é a `GuardCFFunctionTable`**.
    `adjustor thunk` confirmado como nome oficial (Raymond Chen).
    Nome oficial da TABELA continua aberto. Ids 21/0/17 — PARCIAL
    (sem avanço).
  - Método novo: varredura RTTI completa (240 COLs, `rtti_out.txt`);
    leitura direta de bytes do DLL. Scripts novos:
    `DecompileAddrsR41d.java`, `DecompileContainingR41e.java`,
    `ListDisasm.java`/`ForceDisasm.java`.
  - Correções C18–C23 (slots 13–19 de Q não apontam para `fa130`;
    slot 3 da primária de Q não é `return 120`; base tem 10 slots;
    `36cd0` não é código morto; `-1` em +0x2b48 resolvido; vtable
    `CameraSourceReader` tem 14 entradas).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA41.md`.
- **Pendências para a 42:** anomalia da vtable primária (`f16c0`/
  `f2a80`/`f2510` — re-desmontar `f1600..f2600`, prioridade o
  `OnReadSample`); quem escreve a spec do BG (fora do Core); P3-resto
  (nome oficial da tabela; tag × alvo); as filas da sessão (`90dd0`,
  704 B por entrada) e o `33830`; `6cc30` (áudio), `173f40`/`175b90`/
  `3fdf0` (perf), `344c0`/`3e480`/`2d9a0`; helpers de modo (`fbc40`,
  `f14a0`, `f1150`, `fd6c0`, `fd4d0`, `fd750`, `f1970`, `f2d90`,
  `f66c0`); o `f1610` e a árvore de build; o resto do `1f0a0` (tabela
  `+0xf400`, vetores `+0x3020`, sub-objeto `+0xfc10`). OTA offline só
  com decisão do Tonny.
- **v0.4:** itens 106–108 em §7.3 (3 inicializadores separados por
  tipo de fonte com erro padrão "não implementado"; checar antes de
  abrir — logar o motivo exato se a câmera não abrir; modo arquivo
  como caminho oficial de teste).

  §7.44. Rodada 42 (2026-12-05). Itens 197–212; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Anomalia da vtable primária RESOLVIDA (C24): não existia — a
    r41 usou o endereço errado (`0x1800fXXXX`); o certo é
    `0x1801fXXXX`. AddRef `0x1801f16c0`, Release `0x1801f2a80`,
    OnReadSample `0x1801f2510`, QI thunk `0x1801f2a60`. Lição:
    endereço curto "fXXXX" é ambíguo — sempre `0x1801fXXXX`.
  - OnReadSample lido por inteiro: CS em `+0xf8`; fim de stream →
    seek (SetCurrentPosition, GUID_NULL, VT_I8 = `+0x70`) e re-arma
    ReadSample — loop do vídeo de fundo; erro 0xC00D3704 →
    `"Hardware MFT failed to start streaming - device likely in
    use"` + callback de erro; normal → GetTotalLength (45),
    GetBufferByIndex (40), QI IMF2DBuffer, `f1de0`, callback de
    quadro `+0xe8`.
  - Slots MF confirmados via IDL pública do Wine; QI = `QISearch`
    do SHLWAPI (ordinal 219, C27); QITAB de 1 entrada.
    `f2240` = "In FPS: X" a cada 150 quadros + "Frame_Ingest" a
    cada quadro. `f1de0` = trava o buffer, normaliza top-down,
    inverte stride negativo com buffer temporário em cache.
  - Mapa de Q corrigido (C26): `+0x120` refcount, `+0x128` leitor,
    `+0x130` fonte. `fc830` (Init dispositivo) e `fc140` (Init
    arquivo) mapeados; DRM recusado só no dispositivo
    (`MFRequireProtectedEnvironment`, -0x7fffbffb). Slot 11 =
    destrutor `f1610` (C25).
  - `33830` (iniciador de sessão), `90f10`/`90dd0` (fila, 704 B),
    `173f40`/`175b90`/`3fdf0` (perf/telemetria, ETW
    "maxine_profiling_session"), `344c0` (telemetria, -7512 se não
    TensorCore), `3e480`/`2d9a0` (OTA/GPU) mapeados. Áudio `6cc30`
    (maior parte): NVVAD, EnumAudioEndpoints, StartPipeline.
    Helpers de modo mapeados (`fbc40`, `f14a0`, `f1150`, `fd6c0`,
    `fd4d0`, `f1970`, `f66c0`, `fd750`/`f2d90`).
  - Spec do BG: o Core só lê — quem escreve é fora do Core
    (aplicação/UI). P3 segue sem nome oficial (tabela órfã, 684
    registros, tag sem correlação). Ids 21/0/17 sem avanço.
  - Abertos para a 43: P42a (quem escreve a spec do BG — outros
    DLLs); P42b (nome oficial da P3); P42c (corpo do `347e0`);
    P42d (`7e110`, `106a80`); P42e (`f66c0` campo a campo); P42f
    (meio do `6cc30`); P42g (`1f0a0` campo a campo); P42h (OTA
    offline — só com decisão do Tonny).
  - v0.4: v0.4-42a (ADVANCED_VIDEO_PROCESSING=1); v0.4-42b (loop
    de vídeo com seek I8 + re-armar ReadSample); v0.4-42c
    (inversão de stride negativo em cache); v0.4-42d (guarda de
    DRM com log claro); v0.4-42e (log "In FPS: X" a cada 150
    quadros).

  §7.45. Rodada 43 (2026-12-05). Itens 109–120 da §7.3; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Validador OTA e enumerador de GPU fechados por dentro: cadeia
    `7e110` → `1152f0` → `12b040` → `122230` → `130a30` (singleton OTA
    0x1802ac400) + `130aa0` → `130ad0`; `130ad0` monta 6 features OTA
    (`NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`,
    `nvbcast_vfx_lld`, **`nvbcast_ar_gw`** — os olhos —,
    **`nvbcast_vfx_rl`**), driver mínimo 572.61 (double), `11c000`
    (getOTAPaths), `"VFX Ver: X AR Ver: Y Nvcv: Z"`; resolve a pergunta
    antiga do `nvbcast_vfx_rl` (o Core o adiciona em tempo de
    execução). `106a80`: filtro `arch > 351` E `tensorCores != 0`;
    `106df0` = {index, ccMajor, ccMinor, smCount}; `106dd0` ordena
    decrescente por (ccMajor, ccMinor, smCount); `1063d0` casa PCI
    bus+device com as GPUs do sistema (NvAPI).
  - Worker de telemetria `347e0` lido por inteiro: init de uma só
    passada, app `"NVIDIA Broadcast 2.3"`, `1ad00` (fábrica SDK),
    `292e0` (consentimento), `49570` (pendente), thread `{param_1,
    32380}`, `41d10` (relator de crash), `44260` (info do sistema),
    drena a fila (`2a520`, slot 0x10 envia, slot 0x20 limpa),
    +0xf700=1. **C33:** `32380` é o handler de eventos da sessão,
    não o envio de telemetria.
  - `f66c0` campo a campo (Q: +0x18 largura, +0x1c altura, +0x20/+0x24
    fps num/den, +0x28/+0x30 cópias, +0x60 chave do modo, +0xd0 = 1,
    +0xe0 modo escolhido); meio do `6cc30` (endpoints Spk/Mic,
    erro -407 → retry uma vez); `1f0a0` campo a campo (captura padrão
    1280×720@30, .wav com timestamp + "audio_no_effect", 48000 Hz,
    "global_config.bin", "DisplayAdaptorNotiWindow").
  - Spec do BG: prova negativa completa — escritor não está no Core
    (só 33830 escreve +0x168); **C30** (spec é singleton+0x2a38, não
    sessão+0x2a38) e **C31** (7fce0 sem 0x2a38). Segundo site `lea
    37a90` resolvido: `39f20` (execução offline). 6ede0/a3920 segue
    hipótese (fundo ou áudio?).
  - P3 em 6 binários do pacote (Core 572, NVPrxy64 225, dxil 151,
    OTA utility 150, câmera virtual 29, MCP 26; 0 nas bibliotecas C);
    padrão é emissão padrão do MSVC; nome da tabela segue aberto.
    **C32** (opencv 0 na validação estrita).
  - Ids 21/0/17 sem avanço (pista: 21 em singleton+0x2f50, sem prova).
  - Abertos para a 44: P43a (escritor da spec — MCP/UI/exportação/OTA
    utility); P43b (6ede0/a3920 por inteiro); P43c (despacho do 32380);
    P43d (49570, 1ad00/ef0e0); P43e (11c000 getOTAPaths); P43f (nome
    oficial da tabela P3); P43g (ids 21/0/17); P43h (OTA offline —
    só com decisão do Tonny).
  - v0.4: itens 109–113 (backfill da 42: ADVANCED_VIDEO_PROCESSING=1;
    loop de vídeo com seek I8; inversão de stride negativo em cache;
    guarda de DRM; log "In FPS: X" a cada 150 quadros) e 114–120
    (43: ConfigureSourceReaderDefaults equivalente; enumeração de
    áudio com retry; captura padrão 1280×720@30; nome de debug com
    timestamp; ranking de backends por ms/quadro; lista de features
    por nome + log de versões; relator de crash no reinício).

  §7.46. Rodada 44 (2026-12-05). Itens 121–126 da §7.3; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Spec do BG: cadeia fechada — `8f270` funde 3 vetores de efeitos
    (0x2c0 B) e chama `7b770`; `7b770` aplica via `7ba20` ou adia
    (vetor pendente em `obj+0x190`, log "deferred while offline
    resources are active"); `7ba20` = BackgroundSourceSwap (portões
    id 2 / loader, -40 / -7503, commit `115500`, rollback, log
    "committed | generation=... media=... effectCount=...
    elapsedMs=..."); `33830` confirmado (3 callbacks, `37a90` com a
    spec como contexto, `*(obj+0x2ba0) = 2bf70`). O escritor final é
    o IPC (imagePath da UI → entrada de efeito id 2). **C34**
    (6ede0 é áudio, não backgroundSourceUpdate).
  - 6ede0/a3920 RESOLVIDO (áudio): `6ede0` = `NvAFXPLUGIN_StartAudioDump`
    (-405 em handle ruim); `a3920` = despachante de áudio.
  - Despacho do `32380` RESOLVIDO: 39240 = MicSessionStart, 39100 =
    MicSessionEnd, 29f80 = CamSessionStart, 29dc0 = CamSessionEnd,
    2ba40 = EnableGpuCpuPerfAvgFlag, 45a50 = SpkrSessionEnd. Falta o
    SpkrSessionStart.
  - Telemetria RESOLVIDO: `49570` busca JSON em
    `localized-config-api.gx.nvidia.com` (typo "Mising
    feedbackAttachmentsUrl"), slot 0x58; `1ad00`/`ef0e0` = fábrica/
    construtor (`NvTelemetry::Maxine::Telemetry`,
    `InitializeTelemetryStandalone_2`, `nv_maxine_client_telemetry.cpp`
    linhas 2131/2135).
  - getOTAPaths: `11c000` sem função no Ghidra (assembly, -3 em
    falha, "[OTAU]"); `11b760` resolve por feature
    (`NVSDK_NGX_OTA_UPDATES_GetPath` por `GetProcAddress`) — a
    resolução vive na DLL NGX; `11b6e0`/`11b3c0` = vector de
    `FeatureDesc0x28`.
  - P3: hipótese UNWIND_INFO **morta** (0/661 em slots de handler;
    **C35**); tabela caracterizada (entradas de 5 B, maior corrida 61,
    661 registros / 551 thunks, adjustor thunk MSVC); nome oficial
    segue aberto.
  - Id 21 RESOLVIDO: `64cc0` = enableVSR, `+0x2f50` = "qualityLevel",
    2 ou 21 → "performance", 4/0x13/0x17 → "quality"; `1f0a0`
    escreve `+0x2f50`/`+0x2f54`. Ids 0 e 17 sem prova.
  - Backfill §5 do MAPEAMENTO feito (itens 110–122, r39–r41; r43
    renumerada 123–129); **C36** (§4.44: itens da r42 são 109–113 do
    PLANO §7.3).
  - Abertos para a 45: P44a (case do `SetObject` que cria a entrada
    id 2); P44b (nome oficial da P3); P44c (SpkrSessionStart); P44d
    (nome do float `+0x2f54`); P44e (ids 0 e 17); P44f (backfill §5
    com os itens da r42); P44g (OTA offline — só com decisão do
    Tonny); P44h (`115500` e `2bf70` por dentro).
  - v0.4: itens 121–126 (44: BackgroundSourceSwap prepare/commit/
    rollback; update adiado com vetor pendente + log "deferred";
    fundir 3 listas de efeitos; presets performance/quality por
    qualityLevel; endpoints de config por JSON; carregamento
    preguiçoso por GetProcAddress). Backfill do MAPEAMENTO §5 feito
    na 44 (itens 110–122, r39–r41; r43 renumerada 123–129).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA44.md`.

  §7.47. Rodada 45 (2026-12-05). Itens 127–132 da §7.3 (MAPEAMENTO §5:
  136–140 = backfill da r42; 141–146 = novos da 45); contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P44a (case 0x1c → `5fdf0`, RESOLVIDO EM PARTE): descritor de 0x38 B
    (type em +0x08, escrito pela UI/MCP por IPC); portão do tipo 2 →
    -42; mensagem tipo 12 para a sessão; `588d0` traduz (type,
    path/size) em string; struct de combinação de 176 B; `5a640` →
    lambda (`5d590`) → `5a390` = telemetria (slot 0x80, tag
    "undefined"), não aplicação (**C39**); a entrada id 2 nasce na
    sessão (`130100` → `12f330` → `128fb0` → `7ba20`) — o carimbo
    exato fica para a 46.
  - P44b (P3, PARCIAL): existe em 8 binários MSVC/C++ (Core 572, MCP
    26, Telemetry 379, OpenCV 14.659, OTA Utility 150, NVPrxy64 225,
    dxil 151, câmera virtual x64 29) e em zero binário C; 711
    registros no Core, tags ≡ 6 (mod 8), 0x36 = início de grupo;
    o tag não é o imediato nem o disp do thunk; nome oficial segue
    aberto; **C41** (a C32 da r43 está errada — o OpenCV tem P3).
  - P44c (SpkrSessionStart, RESOLVIDO): case 4 do `32380` (flag
    +0xf9b8, timestamp em +0xf868, `2ba40` = EnableGpuCpuPerfAvgFlag,
    `"Audio Buffer Speaker Local"` via `173a40`); case 5 = End.
  - P44d (float +0x2f54, RESOLVIDO): é o `strength` do VSR (padrão
    0.5f).
  - P44e (ids 0 e 17, RESOLVIDO): switch do `123c50` — 0→22 (VSR),
    2→2 (BG), 8→7 (olhos), 15→17 (vinheta), 20→frame generation,
    default → "Invalid Effect in JSON"; id 0 (entrada) = VSR
    (hipótese "0 = GreenScreen" refutada, **C37**); id 17 (entrada)
    não existe; id 17 (interno) = vinheta.
  - P44f (backfill §5, FEITO): itens 136–140 (r42), anexados no fim
    para não renumerar a §5.
  - P44h (`115500` e `2bf70`, RESOLVIDO): `115500` = portão de nulo
    (-7503) + tail-jump para o `12e750` (**C40**); `2bf70` =
    data_callback da spec do BG (portão +0xf572 → `79e80` → `115300`,
    senão -7510).
  - Correções: C37, C38 (P3 completa: 711 registros), C39, C40, C41.
  - Abertos para a 46: P45a (carimbo do id 2 no `130100`); P45b (nome
    oficial da P3); P45c (`115300`); P45d (nomes dos ids 1, 3, 4, 5,
    6, 7 e 18; flag +0x108 do tradutor); P45e (`12e750`); P45f
    (`2ba40` — nome conhecido, falta o corpo); P45g (OTA offline —
    só com decisão do Tonny).
  - v0.4: itens 127–132 (45: mensagem tipo 12 para trocar o BG;
    struct de combinação de 176 B; telemetria da troca com tag
    "undefined"; tradutor entrada→interno por switch; par
    qualityLevel + strength com presets; data_callback com portão +
    forward).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA45.md`.

  - Rodada 46 (2026-12-05): P45a RESOLVIDO (o id 2 não é carimbado
    no `130100` — o vetor já chega com o id, da sessão via mensagem
    tipo 12; o `123c50` carimba só ids internos no mapa de presets;
    `7ba20` completo: (1,1) live swap com prepare/commit/rollback,
    (1,0) update via `130100`, (0,x) caminho local); P45b PARCIAL
    (layout `[tag][RVA]` confirmado, 0/119 no teste de borda; tag por
    registro, viés 5 = 69%; nome da P3 pendente de toolchain
    Windows); P45c RESOLVIDO (`115300` = PushFrame: camada 0→vídeo
    `12caa0`, 1→fundo com cache + `12b5b0`, outro→-40; log de fila
    não criada 1/1000 quadros); P45d RESOLVIDO (ids 1–8, 12, 15, 18,
    20; id 7 = `CamEffect7` sem nome, vira nó 5 (não é o VSR;
    o VSR é a chave 21 no mapa — **C47 (48ª)**); `+0x108` do
    tradutor = contador de camadas do processador FG, ≠ `+0x108` do
    grafo = handle da thread FG — **C46 (47ª): só metade; do
    `126460` ele lê grafo+0x108 = handle da thread FG, do `129510`
    lê FG+0x108 = contador de camadas; ver §7.48**); P45e RESOLVIDO (`12e750` = prepare
    da troca de fundo: snapshot, geração, broadcast, join da thread
    BG; -7505 ocioso, -7506 troca pendente); P45f RESOLVIDO (`2ba40`
    = `EnableGpuCpuPerfAvgFlag`, one-shot, flag `+0xf9e8`, guarda
    `+0xf9e9`); ajudantes (`115590`, `115520`, `115580` stop total,
    `1155f0`, `115130` destrutor, `79ea0` offline). Contagem: 3
    resolvidos, 5 parciais, 0 desconhecidos — inalterada.
  - Correções: C42, C43, C44, C45.
  - Abertos para a 47: P46a (chamadores do `7ba20`: `79f80` e
    `7b770`); P46b (`12f220` e `130600`); P46c (`*r13` no `126460`);
    P46d (`45cb0`); P46e (tag da P3: bits altos; teste MinGW-w64);
    P46f (OTA offline — só com decisão do Tonny).
  - v0.4: itens 133–137 (46: despachante update-params vs.
    reconciliação completa; live swap com prepare/commit/rollback;
    push do quadro com portão por camada + cache de fundo; log
    limitado a 1/1000 quadros; stop total com broadcast de
    estado 4/status -7505).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA46.md`.

  §7.48. Rodada 47 (2026-12-05). Itens 133–143 da §7.3 (133–137 = backfill
  da r46, que não tinham sido lançados; 138–143 = novos da 47; MAPEAMENTO
  §5: 147–151 = backfill da 46, 152–157 = novos da 47); contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - P46a (`7b770` e `79f80`, RESOLVIDO): `7b770` = aplica-agora-ou-adia
    (holder+0x289 == 0 → `7ba20`; senão guarda no pendente +0x190 e
    põe +0x28a/+0x28b = 0x0101); `79f80` = ResumeLiveProcessors
    (aplica o adiado pelo caminho local, `7ba20(holder, &clone, 0, 0)`).
  - P46b (`12f220` e `130600`, RESOLVIDO): `12f220` = wrapper do
    `12f330` (lock + move + call + free); `130600` = espera do 1º
    quadro (condition variable +0x2c8, deadline absoluto em ns com
    clamp em INT64_MAX, struct de estado 0x18 B; timeout 5000 ms se
    vídeo, 0 se imagem).
  - P46c (`*r13` no `126460`, RESOLVIDO COM CORREÇÃO **C46**): `*r13`
    é o **manager** em `graph+0x58`, não `graph+0x3b8`; o `+0x108` do
    tradutor `123c50` lê **dois campos diferentes**: do `126460` é o
    handle da thread FG (grafo+0x108); do `129510` é o contador de
    camadas (FG+0x108 = grafo+0x4c0). A leitura da 46ª só valia para
    o caminho do `129510`.
  - P46d (`45cb0`, RESOLVIDO): lança a thread do monitor GPU/CPU
    (worker `2a620`, flag de parada +0xf9d0, handle +0xf9d8, id
    +0xf9e0; duplo lançamento → `terminate()`); `2ba40` é o portão
    one-shot. Cauda do `126460` lida por inteiro (singleton TLS,
    ramo frame-gen, no-effect id 22, despacho dos 3 modos, epílogo
    `13f850`/`129d00`).
  - P46e (tag da P3, PARCIAL): teste cross MinGW-w64 FEITO — o MinGW
    **não** gera o padrão `[tag][RVA]` (0 registros na DLL de teste,
    com adjustor thunk presente no `.text`); o padrão é emissão
    específica do MSVC (ou clang-cl em modo MSVC, sem teste aqui);
    tag de grupo no 1º registro da corrida (tags 1/6/7/25/26 só na
    posição 0; tag 5 em todas); 0xCE/0xD6 sempre em trios com o mesmo
    `thisoff`; sem correlação com seção de destino, `thisoff`,
    `addimm`, alinhamento ou vizinhança; nome oficial segue aberto.
  - Correções: C46 (ver P46c).
  - Abertos para a 48: P47a (`2a620` por dentro); P47b (assinatura do
    `14b770` no assembly); P47c (`13ff80`); P47d (chaves 3 e 15 do
    `121000` + valores 7/5/2); P47e (`129d00` e `13f850`); P47f (nome
    oficial da P3); P47g (OTA offline — só com decisão do Tonny).
  - v0.4: itens 138–143 (47: aplica-ou-adia + retomada; wrapper =
    lock + move + call + free; espera do 1º quadro com condition
    variable + deadline absoluto; struct de estado da troca; monitor
    em thread separada com portão one-shot; tradutor lê campos
    diferentes conforme quem chama) + backfill 133–137 (46).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA47.md`.

  - Rodada 47 (2026-12-05): P46a RESOLVIDO (`7b770` aplica-ou-adia,
    `79f80` = ResumeLiveProcessors aplica o adiado); P46b RESOLVIDO
    (`12f220` wrapper do `12f330`; `130600` = espera do 1º quadro com
    condition variable + deadline absoluto + struct de estado 0x18 B);
    P46c RESOLVIDO COM CORREÇÃO C46 (`*r13` é o manager em graph+0x58,
    não graph+0x3b8; o `+0x108` do tradutor lê dois campos diferentes
    conforme o chamador); P46d RESOLVIDO (`45cb0` lança a thread do
    monitor, worker `2a620`); P46e PARCIAL (MinGW não gera o padrão P3
    — emissão MSVC; tag de grupo no 1º registro; nome oficial segue
    aberto); cauda do `126460` lida por inteiro. Contagem: 3
    resolvidos, 5 parciais, 0 desconhecidos — inalterada.
  - Correções: C46.
  - Abertos para a 48: P47a (`2a620`); P47b (`14b770`); P47c (`13ff80`);
    P47d (chaves 3 e 15 do `121000` + valores 7/5/2); P47e (`129d00`,
    `13f850`); P47f (nome oficial da P3); P47g (OTA offline — só com
    decisão do Tonny).
  - v0.4: itens 138–143 (47: aplica-ou-adia + retomada; wrapper lock +
    move + call + free; espera do 1º quadro com condition variable +
    deadline absoluto; struct de estado da troca; monitor em thread
    separada com portão one-shot; tradutor lê campos diferentes
    conforme quem chama).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA47.md`.

  §7.49. Rodada 48 (2026-12-05). Itens 144–149 da §7.3 (MAPEAMENTO
  §5: 158–163); contagem inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - Rodada 48 (2026-12-05): P47a RESOLVIDO (`2a620` = só um relógio:
    sono absoluto de 50 ms, trabalho a cada 500 ms via `173f40`/
    `1764b0`; nenhuma média de GPU/CPU no loop); P47b RESOLVIDO
    (`14b770` = RetargetNodeManager, assinatura confirmada no call
    site: `int 14b770(manager, &presets, &map)`; `14c1b0` + `149c80`
    por nó + `14d110`, cada um com a sua mensagem de erro); P47c
    RESOLVIDO (`13ff80` = ClearPostProcessing: testa objeto E flag
    ativo, chama `19e4f0()`, limpa cada nó com `143f00(nó,
    "Clearing")`, zera os campos); P47d RESOLVIDO COM CORREÇÃO C47
    (chaves 3 = CamBkgremoval e 15 = CamVignette no `126460`;
    valores 7/5/2 = nós 7 GazeRedirection, 5 CamEffect7, 2 Blur;
    **o nó 5 NÃO é o VSR — o VSR é a chave 21 no mapa**); P47e
    RESOLVIDO (`129d00` = ApplyPresetsToNodes, cópia de 696 B por
    tipo com hashes FNV-1a verificados, tabela entrada→interno
    0→22, 1→2, 2→2, 4→1, 5→21, 6→6, 7→5, 8→7, 15→17, 18→19;
    `1285a0` = default 4K do VSR; `13f850` = LinkFaceTrackNodes
    pela virtual nº 8; `134a90` = RebuildPostProcessChain com bitset
    e buffers GPU/CPU via `11d440(..., 7)`); P47f PARCIAL (clang-cl
    testado: 0 registros `[tag][RVA]` nos 3 DLLs — o clang não emite
    os thunks MSVC; PDB do `dxil.dll` lido por dentro: os registros
    caem num vão de ~57 KB sem símbolo público, cluster do
    `DxilValidation.obj` com descritor `[0x28][início][fim]`; nome
    oficial segue aberto). Contagem: 3 resolvidos, 5 parciais, 0
    desconhecidos — inalterada.
  - Correções: C47 (o nó interno 5 NÃO é o VSR; o VSR é a chave 21
    no mapa).
  - Abertos para a 49: P48a (`14c1b0`, `149c80`, `14d110`); P48b
    (`19e4f0`); P48c (`143f00(nó, "Clearing")`); P48d (`173f40`/
    `1764b0`); P48e (`11d440`/`11d600`/`11d780`/`11d6f0`, o modo 7);
    P48f (nome oficial da P3); P48g (OTA offline — só com decisão
    do Tonny).
  - v0.4: itens 144–149 (48: monitor em thread separada com sono
    absoluto de 50 ms + trabalho a cada 500 ms; retarget em camadas
    com erro próprio por camada; desativar o pós-processo com dois
    portões + limpeza nó por nó; reconstruir o pós-processo por
    comparação com bitset; preset do VSR sem resolução sobe para
    3840×2160; ligar o FaceTrack de um grafo ao do outro pela
    virtual nº 8).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA48.md`.

  §7.50. Rodada 49 (2026-12-05). Itens 150–155 da §7.3 (MAPEAMENTO
  §5: 164–169); contagem inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - Rodada 49 (2026-12-05): P48a RESOLVIDO (`14c1b0` = aplicador de
    presets, FaceTrack via slot 14 com fps, guarda de contagem de
    presets do pós-processo; `149c80` = retarget dos buffers, dims
    de 24 B, log "Retargeted" só quando a dimensão muda, `desc+0x00`
    é o CUDA stream, bindings de 24 B, destroy+recreate só se a
    dimensão mudou E o flag por nó; `14d110` = executor, hash FNV-1a
    provado sobre o int, tabela de 7 estágios, amarração da máscara
    AIGS, empilha o holder `+0x18` no vetor `+0x20` do nó, erro do
    `14cad0` engolido exceto no último nó); P48b RESOLVIDO (`19e4f0`
    = sync da stream CUDA — `cuStreamSynchronize`/`_ptsz` via
    ponteiro global, driver carregado dinamicamente, sem cudart
    estático; **C81 (rodada 55): 25 call sites, não 3** — `13ff80`, `137c10`, `149c80` são só 3 dos 25); P48c
    CONFIRMADO (`143f00` já estava resolvido; 3 call sites:
    "Clearing", "Removed", "Discarding"); P48d RESOLVIDO (`1764b0`
    = 5 métricas com min/max/média acumulada/count, mutex `+0x1f8`,
    5ª métrica é tempo do processo via `OpenProcess(0x410)`; `2a620`
    entrada / `2a64d` corpo do loop do monitor); P48e RESOLVIDO
    (família de 4 wrappers NvCVImage; **modo 7 = NVCV_BGRA** —
    buffers intermediários BGRA U8 chunky em GPU, alignment 1;
    `11d600` aloca objeto novo, `11d440` inicializa um existente);
    P48f PARCIAL (PDB do OpenCV 4.10.0: 14.074 registros, maior
    corrida 41, mas o PDB não nomeia — via PDB esgotada; descritor
    `[0x28]` não é universal — era do dxil.dll). Correções: C48
    (log "Retargeted" só quando a dimensão muda); C49 (descritor
    `[0x28]` não é universal); C50 (média do monitor é acumulada,
    não EMA); C51 (erro do `14cad0` só retorna no último nó); C52
    (duas guardas de contagem distintas); C53 (terceiro chamador do
    `19e4f0` é o `137c10`, não o `134a90`); C54 (`2a620` entrada /
    `2a64d` corpo).
  - Correções: C48, C49, C50, C51, C52, C53, C54 (ver acima).
  - Abertos para a 50: P49a (grupo da chave 0 `+0xa0` + vetor `+0x20`
    do nó); P49b (2º Create do `12b5b0`, `*(obj+0x880)+7`, + outros
    7 call sites do `11d600`); P49c (5ª métrica do monitor + nomes
    das 5 métricas); P49d (`160d20` + `14cad0` por dentro); P49e
    (formatador de log e as constantes `__LINE__`); P49f (P3 — só
    com fonte nova); P49g (OTA offline — só com decisão do Tonny).
  - v0.4: itens 150–155 (49: retarget em camadas com destroy+recreate
    só quando a dimensão realmente mudou; parar a stream antes de
    realocar qualquer buffer; buffers intermediários BGRA U8 chunky
    em GPU, alignment 1; monitor de performance com média acumulada
    min/max/média/count por métrica; log com linha do fonte
    embutida; hash FNV-1a sobre o int da chave).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA49.md`.

  §7.51. Rodada 50 (2026-12-05). Itens 156–161 da §7.3 (150–155 =
  backfill da 49, escritos agora na lista — estavam só no resumo
  da §7.50); contagem inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - Rodada 50 (2026-12-05): P49a RESOLVIDO (grupo da chave 0:
    `grupo+0xa0` é o descritor-alvo do grupo; o escritor é o
    `147f70` — chamado só pelo `140670` (output-layer) e pelo
    `141280` (blend-layer); o `146e30` compara o grafo pedido com
    o atual; o vetor `+0x20` do nó é a lista de holders a montante
    — o "retained-graph"; o vetor `+0x38` do nó guarda eventos
    CUDA, C61); P49b RESOLVIDO (`12b5b0` = BackgroundSourceSwap
    com 2 Creates BGRA/7 — o `*(obj+0x880)+7` é a constante 7,
    C55; `12caa0`, `12ec50`, `131e40`, `133300` por dentro;
    `11d8e0` = `NvCVImage_Realloc`; os 9 call sites do `11d600`
    fechados); P49c RESOLVIDO (a 5ª métrica é o WorkingSetSize
    do processo, C56; os 5 nomes com hífen, C59 — o mapa
    nome→slot segue pendente); P49d RESOLVIDO (`160d20` =
    `FaceTrack+0x838` — o retângulo de recorte `{centro,
    tamanho}`, C60, com o suavizador `161b00`; `14cad0` =
    encadeamento com o template `+0xa0`, args corrigidos, C57);
    P49e RESOLVIDO (formatador `1472c0` + tabela de códigos de 3
    letras — 7 = EC; prefixo glog no `191760`; o Flush `194110`
    prova o **Google glog linkado estaticamente**; constantes
    `__LINE__` confirmadas; os 3 logadores de erro nas linhas
    103/107/110); P49f PARCIAL (P3 — nada novo; via PDB
    esgotada); P49g (OTA — só com decisão do Tonny).
  - Correções: C55, C56, C57, C58 (endereço certo do insert é
    `0x1800146f0`, não `0x180146f0`), C59, C60, C61 (ver §7.50
    acima e `INSPECAO_BROADCAST_RODADA50.md`).
  - Abertos para a 51: P50a (`126460` por inteiro + `123c50` +
    `136910`); P50b (mapa nome→slot das 5 métricas); P50c
    (`144d80` + `1444e0` + cabeça do `140670`/`141280`); P50d
    (`11d810` + `11d9d0` + `NvCVImage::copyFrom`); P50e (`160b40`
    + outros slots da vtable do FaceTrack); P3 — só com fonte
    nova; OTA offline — só com decisão do Tonny.
  - v0.4: itens 156–161 (50: retângulo de recorte com EMA +
    detecção de salto; zoom→escala com buckets de aspecto e dims
    pares; fila ring buffer BGR com drop-oldest vs espera de
    300 ms; monitor com 5 métricas nomeadas + WorkingSetSize; 3
    logadores de erro irmãos + prefixo glog; camadas retidas com
    rebind + comparador de grafo).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA50.md`.
  §7.52. Rodada 51 (2026-12-05). Itens 162–167 da §7.3; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Rodada 51 (2026-12-05): P50a RESOLVIDO (`126460` por inteiro
    — o reconciliador com fresh/incremental/resolution-retarget;
    `123c50` — a tabela entrada→preset, VSR sem produzir nada,
    frame-gen só com flags; `136910` — o init do compositor com
    4 imagens BGRA + preto opaco); P50b PARCIAL (getters por
    campo fechados + os dois repórteres PRFMON; o literal
    "WorkingSetSize" não existe no DLL, C64; o mapa nome→slot
    segue aberto); P50c RESOLVIDO (`144d80` — o roteador por
    nome; `1444e0` — o sync de vetor; `140670`/`141280` — os
    gêmeos output-layer/blend-layer); P50d RESOLVIDO em parte
    (`11d810` = `NvCVImage_InitView`, `11d9d0` =
    `NvCVImage_Transfer` com -11; o `copyFrom` de imagem segue
    pendente); P50e RESOLVIDO (vtable do FaceTrack nos 15 slots;
    herança múltipla de 3 bases; `161920` — o seletor por fps,
    constantes dobram a 60 fps, C66).
  - Correções: C62, C63, C64, C65, C66, C67 (ver §7.51 acima e
    `INSPECAO_BROADCAST_RODADA51.md`).
  - Abertos para a 52: P51a (cadeia de criação/apply: `143190` +
    `146450`/`149230`/`14b770` + `13f850` + `142390` + `134a90`);
    P51b (nome→slot das métricas: repórteres PRFMON por inteiro
    + funções de registro + `17c480`); P51c (`1206f0` + `120ca0`
    + `121df0` + `1285a0` + `125b70` + `1377c0`/`137460`/`1376b0`
    + `135e30`); P51d (slots 10–13 da vtable + `13ba50` +
    `161f80` + `161b00` por inteiro); P51e (`NvCVImage::copyFrom`
    de imagem + enum memSpace contra o `NvCVImage.h` + quem
    preenche os buffers de caminho do `144d80`); P3 — só com
    fonte nova; OTA offline — só com decisão do Tonny.
  - v0.4: itens 162–167 (51: reconciliador com
    fresh/incremental/resolution-retarget e VSR como pós-processo
    separado; conversor entrada→preset com frame-gen como flags +
    portão de rejeição; roteador por nome com GreenScreen e
    Relighting no mesmo nó; compositor com preto opaco inicial;
    FaceTrack com constantes do suavizador por fps; métricas com
    getters por campo + repórteres PRFMON).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA51.md`.

  §7.53. Rodada 52 (2026-12-05). Itens 168–177 da §7.3; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Rodada 52 (2026-12-05): P51a RESOLVIDO (cadeia de
    criação/apply do grafo: `143190` com 9 chaves FNV-1a
    verificadas e ordem fixa, contador de camadas em `+0x108`;
    `146450`/`149230`/`14b770` com verbos de erro distintos;
    `13f850` liga o FaceTrack via slot 8; `142390` cria o
    pós-processo com holder de 0x148 B; `134a90` com portão de
    reuso + bitset); P51b RESOLVIDO (nome→slot das métricas:
    5 nomes ETW + 5 grupos de sistema; worker de 500 ms com
    média acumulada; snapshot; formatador do HUD; HUD desenhado
    por cima do quadro; `17c480` = WorkingSetSize; inícios
    reais via .pdata, C68); P51c RESOLVIDO (`1206f0`, `120ca0`,
    `121df0`, `1285a0`, `125b70`, `1377c0`, `137460` só ids
    0/2/7, `1376b0`, `135e30` com `NvMaxine_NUM_LAYERS = 4`);
    P51d RESOLVIDO (slots 10–13 stubs; `13ba50`; `161f80`;
    `161b00` suavizador por inteiro com tabela por fps;
    `160b40`); P51e RESOLVIDO (`160ed0` por inteiro; memSpace
    provado na DLL: 1=GPU, 2=CPU_PINNED, 0=CPU; `160a30`;
    `161990`; `160a20`; `15f230`; Src/Dst do `144d80`
    preenchidos pelo `1453e0`).
  - Correções: C68, C69, C70, C71, C72, C73 (ver §7.52 acima e
    `INSPECAO_BROADCAST_RODADA52.md`).
  - Abertos para a 53: P52a (`1484b0` reconciliador do
    pós-processo); P52b (8 dwords extras do snapshot + cor do
    HUD); P52c (`176740` + `176f80`); P52d (buffer de 31,75
    MiB em `+0x2f10`); P52e (8 args do `11d440` no `135e30`);
    P52f (alvo do `160a20`); P3 — só com fonte nova; OTA
    offline — só com decisão do Tonny.
  - v0.4: itens 168–177 (52: HUD de performance sobre o
    quadro; limiares de cor configuráveis; mín/máx/média por
    métrica com reset por snapshot; latência por fase nomeada;
    suavizador com detecção de salto; escala com arredondamento
    para par; temporária realocada só quando o tamanho muda;
    portão de reuso antes de realocar; staging CPU↔GPU pinned;
    erro por fase com verbo distinto).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA52.md`.

### 7.54 Rodada 53 (2026-12-05). Itens 178–187 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P52a — `1484b0` reconciliador do pós-processo (RESOLVIDO):**
  portão -12 sem holder; vetor de flags por nó (`holder+0xd8`,
  1 byte por nó); tabela LCS (N+1)×(M+1) por nome com `13cad0`
  (1=igual, C76); caminhada de reconstrução; criação via fábrica
  `140410` (`"Added post-process node: "`, desfaz com
  `"Discarding"` se falhar); destruição com `"Removed"`
  (`143f00`); commit por `memmove`; erro de destruição →
  `"Could not destroy removed post-process node"` (tag `"[NM]   "`).
  Último buraco da cadeia de criação/apply — fechada por inteiro.
  Pendente: o significado do flag por nó (P53a).
- **P52b — 8 dwords + cor do HUD (RESOLVIDO):** os 8 dwords são o
  grupo E (CPU-Mem) como pares low/high + contagem + padding
  (`+0x1f4` nunca escrito). Cor do `putText`: **verde puro opaco
  RGBA (0, 255, 0, 255)** — constante (0.0, 255.0) em 0x18024b420;
  fonte 2, espessura 1, LINE_8.
- **P52c — `176740` + `176f80` (RESOLVIDO, corrigido na 54 —
  C77):** registrar é silencioso sem tracer (o `176740` insere
  o nome no mapa — a 53 dizia "remover", errado); ligar só se
  ainda não estiver ligado (`17a5d0` → `17a130`) + inicia o
  coletor (`17f110`). Os 4 chamados internos ficam para a 54
  (P53b).
- **P52d — buffer de 31,64 MiB (RESOLVIDO):** 0x1fa4000 =
  33.177.600 B = exatamente 3840×2160×4 (C74 corrige a 52).
  Escritor: `97e90` (resize OpenCV INTER_LINEAR + `memcpy`,
  só `32a20`/`3d0d0`). Leitores: `952e0` (adota em
  `singleton+0x3190`) e `297d0` (publica — **C78 corrige a 53: o
  `95440` é o destroy, não o publish**), com
  guarda de corrida no ponteiro.
- **P52e — 8 args do `11d440` no `135e30` (RESOLVIDO, no
  assembly):** `(img, *(grafo+0x38), *(grafo+0x3c),
  formato=(tipo==0?2:5), 1/U8, 0/CHUNKY, 1/GPU, 1)` — **2 = A
  (tipo 0), 5 = BGR (tipos 1–3)**.
- **P52f — alvo do `160a20` (RESOLVIDO):** slot 8 (não 7) da
  vtable do FaceTrack; slot 7 = `160b40` (C75 — a 52 os trocou).
  Thunk: `160a20(dst, src)` → `160b40(dst, dst, src)`. Único call
  site: `13f850` (0x18013fa96) — `*param_1` = FaceTrack do grafo
  destino (B), `param_2` = FaceTrack do grafo origem (A).
- **Correções:** C74 (tamanho do buffer), C75 (slots 7/8),
  C76 (`13cad0` é igualdade booleana 1=igual, não strcmp).
- **Reparo de numeração:** itens 168–177 da 52 escritos agora
  (§7.3) e 182–191 na §5 do MAPEAMENTO; equivalência MAP = PLANO
  + 14 registrada como regra permanente no cabeçalho da §7.3.
- **v0.4: itens 178–187** (reconciliar por LCS; o "extra" era o
  5º grupo; HUD verde puro opaco; remover medidor é silencioso;
  ligar só se ainda não estiver ligado; scratch 4K pré-alocado;
  formato vem do tipo da camada; copiar o estado do suavizador
  na remontagem; igualdade booleana; flag por nó que sobrevive à
  reconciliação).
- **Abertos para a 54:** P53a (flag por nó em `holder+0xd8`);
  P53b (`1780e0`, `17a5d0`, `17a130`, `17f110` por dentro); P53c
  (`95440` e o struct em `singleton+0x3190`); P53d (`140410` e
  `143f00` por dentro); P53e (`1444e0` e o vetor `+0xd8` do
  grupo); P3 — só com fonte nova; OTA offline — só com decisão do
  Tonny.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA53.md`.

### 7.55 Rodada 54 (2026-12-05). Itens 188–197 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P53a — flag por nó em `holder+0xd8` (RESOLVIDO):** é **"já
  inicializado"** — 1 = roteado pelo `144d80`, 0 = pendente.
  Escrevem 1: `1453e0` (init) e `149c80` (retarget), depois do
  `144d80`; o retarget só destrói+recria (slot 5 + slot 1) se for
  1. Mapa do grafo estendido (`+0x20`/`+0x60` temporárias,
  `+0xa0` descritor de saída, bindings de 0x18 B com validação),
  logs do retarget (`"Initializing post-process node after output
  retarget"`, `"Could not recreate/destroy/reinitialize..."`,
  `"Retargeted"`), `144d80` sempre com 3 args (**C80, rodada 55**).
- **P53b — os 4 chamados do tracer (RESOLVIDO):** `1780e0` =
  `unordered_map::insert` (FNV-1a); `17a5d0` = abrir a sessão ETW
  (erros -10009/-10008); `17a130` = abrir a thread consumidora
  (`OpenTrace`/`ProcessTrace`); `17f110` = coletor com duas
  threads (CPU via PDH 500 ms + bateria; GPU via NVML dinâmico
  1–2 s). Bônus: `173a40` lê-e-reseta, mapa do tracer, `176f80`
  com os args certos.
- **P53c — `95440` + struct de quadro (RESOLVIDO, C78):** o
  `95440` é o destroy, não o publish; o publish é o `297d0`
  (índice PIP 0/1): valida-ou-recria e copia (`952a0`), mutex
  `+0x3140`, tag `"[CRMAIN] "`. Struct de 0x20 B com `owns`;
  `952e0` aloca/copia/adota; `2c060` limpa com `0xFF000000`.
- **P53d — fábrica e destruidor (RESOLVIDO):** `140410` cria por
  nome e deleta no erro; `143f00` loga com verbo, desmonta,
  destrói recursos e deleta.
- **P53e — `1444e0` (RESOLVIDO):** mesmo padrão do holder —
  sincroniza o vetor `+0xd8` com o nº de nós.
- **Correções:** C77 (`176740` é registrar, não remover),
  C78 (`95440` é o destroy, não o publish), C79 (endereços com
  zero caído + args perdidos pelo Ghidra).
- **v0.4: itens 188–197** (flag "já inicializado"; registrar é
  insert e silencioso; ETW em duas fases; coletor em duas
  threads; publish é validar-ou-recriar + copiar; struct com
  "owns"; fábrica cria por nome e destrói no erro; destruidor
  loga com verbo; mesmo vetor de flags; ler-e-resetar).
- **Abertos para a 55:** P54a (outros publicadores do `95440`:
  `2a220`, `2a3c0`, `2b290`, `3dca0`, `5b170`); P54b (roteador
  `144d80` por dentro + `13ca00` + bytes `+0x11`/`+0x13`); P54c
  (descritor de saída e logs do retarget: `1472c0`, `1475c0`);
  P54d (`19e4f0` e `11d6f0`); P54e (callback do `ProcessTrace` e
  o `177ac0`); P3 — só com fonte nova; OTA offline — só com
  decisão do Tonny.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA54.md`.

### 7.56 Rodada 55 (2026-12-05). Itens 198–208 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P54a — os outros publicadores do `95440` (RESOLVIDO — novo):** dois despachantes de mensagens — o `5b170` (payload, ~35 casos) e o `5d000` (valor inteiro, 15 casos). Reset de PIP em gêmeos: `2a220` (com trava do mutex `+0x3140`) e `2a3c0` (sem trava); os dois destroem o PIP 0 e recriam o PIP 1 com as dims atuais ou as dims-alvo (modo 4), limpando em linha com `0xFF000000`. O `2b290` destrói só o PIP 1 (preview modo 1). O `3dca0` copia as dims pedidas para as dims-alvo do PIP e recria a saída temporária. O `58030` (`ApplyFrameGenOutputState`: multiplicador [2,4], `modelType` [0,1]) e os quatro toggles `60650`/`5e6c0`/`5f120`/`5d690`/`5f790` (comandos 8/9/10/11, erro -901 ao ligar o que já está ligado **ou** enquanto o flag `+0x2f6b` está ligado) completam o mapa. **[C83–C85, rodada 56: a config é `{enable, tipo, 3}`; são quatro irmãos, não três — o EC é o `60650` (tipo 8) — e o BGBlur tem duas portas; o `-901` tem dois sentidos. C88: o `+0x2f6b` não tem escritor no Core.]** Mapa dos 10 call sites do `95440` confirmado.
- **P54b — o roteador `144d80` por dentro (RESOLVIDO — releitura com correções):** tabela nome→fonte da 50 (P50c) confirmada, com **C80: o `144d80` sempre recebe 3 args** (o "2 args" da 54 e de rodadas mais antigas era artefato do Ghidra; o 3º arg é `*grafo` = o `CUstream`) e **C82: o registro duplo é do Relighting, não do GreenScreen** (o GreenScreen registra só a si mesmo, final `+0x22d`; o Relighting registra os dois nomes, final `+0xf61`). Olhos (`GazeRedirection`) usam `manager+0x949`; sem o flag `+0x128`, rota direta com string vazia. O `13ca00` confirmado (esvazia o vetor de sub-objetos do nó). Bytes `nó+0x11`/`+0x13` sem leitor localizado — o rastro era falso (loops de hash FNV-1a).
- **P54c — o descritor de saída e os logs do retarget (RESOLVIDO — confirmação da 49, com detalhes novos):** `1472c0` e `1475c0` já estavam resolvidos na 49 (P49e); a releitura confirma tudo e acrescenta os offsets exatos do descritor (0x16 B), a estrutura de tabela de salto do `1475c0` (sem entrada no `.pdata`) e os 7 call sites do `1472c0`. Tabela de 23 códigos de 3 letras + `UNK` confirmada — **`EC` (7) é o contato visual**. **C86 (rodada 56): não existe `operator<<` do descritor — `old_output`/`new_output` imprimem o endereço do descritor, não os campos. C87: o `128460` é o gêmeo do `1475c0`, exceto idx 5 (`"AR"`) e 6 (`"VDN"`).**
- **P54d — o `19e4f0` e o `11d6f0` (RESOLVIDO — aprofundamento da 48/49, com 1 correção):** `19e4f0` já era "sincronizar o stream CUDA" desde a 48/49; esta rodada leu o `19f290` por dentro e contou os call sites: **25, não 3 (C81)**. `11d6f0` já era o wrapper preguiçoso do `NvCVImage_Dealloc` desde a 7/49; esta rodada confirmou e contou **148 call sites**.
- **P54e — o consumidor ETW por dentro (RESOLVIDO — novo):** thunk `LAB_180177560` (12 B); `179170` casa start/stop por (nome, quadro) — **rodada 56: a chave é `{nome, quadro}` cravada; o 0 do ring é empurrado uma vez por evento, na criação da entrada** — portão de tamanho mínimo 0x114, mapa de starts (árvore, corta acima de 100), ring de 20 durações por evento, agregados contagem/mín/máx/média no mapa de recebidos, aviso `"Stop event without matching start"`. Ajudantes: `177ac0` (get-or-create do mapa de recebidos), `177dd0` (ring), `178fb0` (starts), `177630` (find), `1790b0` (comparador da chave composta), `1783d0` (erase), `178ee0` (move-assign do vetor do ring).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C80 (`144d80` sempre com 3 args — corrige a 54 e as ocorrências mais antigas); C81 (`19e4f0` tem 25 call sites, não 3 — corrige a 48/49); C82 (o registro duplo é do Relighting, não do GreenScreen — corrige a 50, P50c).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 56:** P55a (os três toggles por dentro: `88c80`, `577a0`, `2aec0`/`2a820`/`2b280`); P55b (o flag `manager+0x128`, as strings-fonte do roteador, o `13c720`, o vetor `nó+0x38`/`+0x40`); P55c (o leitor dos bytes `nó+0x11`/`+0x13` — slot 2 ou slot 10); P55d (o `operator<<` do descritor e os códigos de preset sem significado); P55e (o `1a1b40`/`1a1c50`, o `11c650`, o `1b0960`); P55f (a chave do mapa de starts e o 0 do ring); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA55.md`.

### 7.57 Rodada 56 (2026-12-05). Itens 209–219 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P55a — os três toggles por dentro (RESOLVIDO — com 3 correções à 55):** são quatro irmãos, não três — e o quarto é o próprio contato visual. O `88c80` (0x180088c80–0x18008d055, 36 call sites) é o aplicador de efeitos da ponte (`singleton+0x3200`): portão de tipo (→ -47), portão global `88370`, portão `8d060(ponte, tipo, enable)`, primeiro switch por família, trava "already in flight" (byte em `ponte + tipo*0x268`), cópia da config para o slot (`876c0`) e `87ec0` (varre os 26 tipos via `88290`), segundo switch de consolidação sobre os slots em `ponte+0x1348` (0x268 B cada), log `"[CLDCFG] Update video effect secure "` e `90d70` ao ligar. **C83: a config é `{enable, tipo, 3}`** (provado no assembly). O `8d060` traduz o tipo no bit: **8 → 0x2 EC, 9 → 0x4 BGBlur, 10 → 0x400 ASL, 11 → 0x200 BGRem**; sem bit (2, 5, 6, 0x10, 0x13, 0x16–0x19) → `"Effect not mapped: <tipo>"` + -45. **C85: os quatro irmãos** — `60650` (flag `+0x2f6c`, tipo 8 = **EC**), `5e6c0`/`5f120` (flag `+0x2f6d`, tipo 9 = BGBlur — duas portas de entrada), `5d690` (flag `+0x2f6e`, tipo 10 = ASL), `5f790` (flag `+0x2f6f`, tipo 11 = BGRem). **C84: o -901 tem dois sentidos** (já ligado, ou `+0x2f6b` ligado). **C88: o `+0x2f6b` não tem escritor no Core** — só 3 leituras. O `577a0` (63 call sites) é o copy-assign da config (0x12c B); o `876c0` é a mesma cópia duplicada. Os vizinhos `2aec0`/`2a820`/`2b280` são thunks para o objeto em `singleton+0x2660` (`ba190`/`ba390`/`ba4c0`, não lidos — P56a). O `90f60` é a checagem de GPU por efeito (tabela de 8 ints vs arch/tensorCores da ponte; ação 3 → `-0x1d5a`).
- **P55b — o roteador, parte 2 (PARCIAL — 1 de 4 resolvido):** o `13c720(nó, nome, fonte)` registra/atualiza nome→fonte no `unordered_map` do nó (`+0xf0`, via `138a00`, nó de 0x50 B). O flag `manager+0x128` continua sem escritor localizado (a cadeia para no `126460`). As strings-fonte só têm `lea` dentro do `144d80`; a única outra leitura é o `8f610` (`+0x949` = 1º byte da fonte do GazeRedirection, `+0x930` = float). Descartados: `0fc8b0` (telemetria JSON) e `134a90` (mutexes). Pista forte, não cravada: o manager é a própria ponte (`singleton+0x3200`). O vetor `nó+0x38`/`+0x40` continua sem conteúdo identificado.
- **P55c — os bytes `nó+0x11`/`+0x13` (PARCIAL — escritas cravadas, leitor não achado):** escritas no `1453e0` (`+0x11 = 1`, `+0x13 = 0`) e no `149c80` (`+0x11 = 1`, `+0x13 = retorno do slot 9`; segundo loop: só `+0x13 = 0`). O campo é um int em `nó+0x10` (`+0x12` nunca tocado). Nenhum leitor do campo do nó existe no Core. Candidatos: o slot 2 ou o slot 9 da vtable do nó (camada NvAFX); a vtable não foi localizada (a fábrica `140410` não a instala visível).
- **P55d — o descritor e os códigos de preset (RESOLVIDO — com 2 correções):** **C86: não existe `operator<<` do descritor** — o `26300` é o inserter genérico de 64 bits do `ostream`, e o `1472c0` passa o **endereço** do descritor — `old_output`/`new_output` imprimem o endereço, não os campos. **C87: o `128460(idx)` é o gêmeo do `1475c0`, exceto idx 5 (`"AR"` vs `"ARF"`) e idx 6 (`"VDN"` vs `"DNO"`)**. A tabela de nomes longos prova 16 dos 17 tipos da ponte: 8 `eye_contact` → **EC**, 9 `bg_blur`, 11 `bg_remove`, 12 `bg_replace`, 13 `relighting`, 14 `virtualDeskLight` → VKL, 15 `auto_frame`, 17 `vignette`, 18 `video_denoise`, 20 `videoSuperResolution`, 21 `videoFrameGeneration` → FGX, 0/1/3/4 áudio, 7 `studio_voice` → MicSV; o tipo 10 (ASL) é o único sem nome longo. Três tabelas: tipo da ponte (0..25), bit da máscara (`908d0`), preset do grafo (`1475c0`/`128460`, 0..22 + `UNK`). Sem significado provado: ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP — e, no enum de bits, ASL e 3DVC.
- **P55e — o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960` (RESOLVIDO):** `1a1b40()` (47 call sites) = getter preguiçoso do objeto CUDA (init uma só vez via `1a08c0`, devolve `DAT_1802d9208`). `1a1c50(objeto)` (18 call sites): se `*(objeto+0x70) == 2` devolve `*(objeto+0x74)`, senão `1a0230(objeto)`. `11c650()` (9 call sites): wrapper preguiçoso que devolve `11c6c0()` — fixa o diretório com `SetDllDirectoryW`, `PathAppendW` para `NVCVImage.dll` do diretório do programa (falha → `"An error occured while loading NVCVImage dll . Error = "` [sic]). `1b0960(out, tarefa)` = função da tarefa `0x83` — tabela de 3 entradas, fallback indireto via `DAT_1802da608`, 999 se falhar.
- **P55f — a chave do mapa de starts e o 0 do ring (RESOLVIDO):** a chave é `{string nome (0x20 B), uint64 quadro (+0x20)}` (0x28 B; nó 0x50 B, timestamp em `+0x48`) — cravado pelo log de órfão, que imprime o quadro da mesma variável da chave; a duração é `(stop - *(nó+0x48)) / 10000` ms. O 0 é empurrado exatamente uma vez por nome de evento, na criação da entrada do ring — o ring nasce `[0, duração]`; o motivo do 0 continua sem prova no Core.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C83 (a config dos toggles é `{enable, tipo, 3}` — corrige a 55); C84 (o -901 tem dois sentidos — corrige a 55); C85 (são quatro irmãos, não três; o BGBlur tem duas portas — corrige a 55); C86 (não existe `operator<<` do descritor — corrige a 55); C87 (o `128460` difere do `1475c0` em 5/6 — completa a 49/55); C88 (o `+0x2f6b` não tem escritor no Core — novo).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 57:** P56a (o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`); P56b (o flag `+0x2f6b` e os significados de ASL e 3DVC); P56c (o leitor dos bytes `nó+0x11`/`+0x13` — vtable do nó — e o vetor `nó+0x38`/`+0x40`); P56d (o flag `manager+0x128`, as strings-fonte e o manager==ponte); P56e (o resto do caminho CUDA — `1a08c0`/`19fec0`/`1a0230`, `173f40`/`176780`, `88290`); P56f (os códigos de preset sem significado — ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 209–219 (§7.3 do PLANO) / 223–233 (§5 do MAPEAMENTO).
- **Correção da 57 (C89):** o manager NÃO é a ponte — a "pista forte" da 56 caiu (o `8f610` lê o estado mesclado do `86ea0`, e o `+0x140` conflita). **Correção da 57 (C91):** o slot 9 retorna sempre 0, então o `+0x13` do `149c80` é sempre 0.
- **Correção da 58 (C93–C98):** C93 — o `+0x2f6b` TEM escritor (só a inicialização a 0 no construtor `1f0a0`) — corrige C88; C94 — o `+0xf2e0` é um descritor de GPU de 0x120 bytes (gêmeo em `+0xf400`), não um índice de prévia — refuta C92; C95 — o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57; C96 — o `DAT_180252fb0` é um CUuuid, não um nome — corrige a §5.5.2/§5.5.4 da 57; C97 — o blob de padrões é zeros, as fontes chegam vazias — corrige a §4.3 da 57; C98 — o escritor do -1 é o `2d9a0` (na falha) — completa C94.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA56.md`.

### 7.58 Rodada 57 (2026-12-05). Itens 220–233 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P56a — o objeto `+0x2660` e os métodos `ba190`/`ba390`/`ba4c0` (RESOLVIDO):** os casos `0x50`/`0x51`/`0x52` são Create/Control/DestroyPreview — a prévia como objeto de interface em `singleton+0x2660` (implementações `bbba0`/`bbe80`/`bc410`, com mapa id→prévia e contador em `+0x128` do objeto). O ponteiro só é zerado no Core, nunca preenchido. **C92:** o `+0xf2e0` (índice da prévia, -1 = sem prévia) também não tem escritor no Core.
- **P56b — o flag `+0x2f6b` e os nomes ASL e 3DVC (PARCIAL):** o loop bit→flag do `5a7b0` não tem caso para o `+0x2f6b` (nem para ASL `0x400` nem 3DVC `0x800`) — o flag não é restaurável por batch. **ASL = `CamAsl`** (nome de relatório do toggle `5d690`) e **3DVC = o nome do bit `0x800`** (switch do `908d0`) — os nomes estão provados; a expansão/o significado continua sem prova.
- **P56c — a vtable do nó e o vetor (RESOLVIDO):** fábrica `13bbc0` por nome (GazeRedirection: 0x1b0 B, `NvMaxineGazeWarp`); vtable em `0x1802478c0` com 15 slots — slot 2 configurar/carregar (ModelDir, CUDAStream, UseCudaGraph = 0, Landmarks = 68, EyeSizeSensitivity = 3, LookAway = 0, `NvAR_Load`, saídas), slot 3/4 set/get de params (sensibilidade 2–6, -1 → 3; flag `+0x1ac` = params sujos), slot 5 descarregar, slot 6 rodar por quadro (`NvAR_Run`, com re-aplicação da sensibilidade se `+0x1ac`), slot 9 liberar imagem e retornar 0 (**C91:** o `+0x13` é sempre 0), slot 10 retorna 1, slot 14 escreve `+0x14`. **C90:** o `+0x140` é o `_Size` da string-fonte. O vetor `+0x38`/`+0x40` guarda eventos CUDA (o `19cf90` destrói cada um via `"cudaEventDestroy"`).
- **P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte (RESOLVIDO — com 1 correção):** **C89: o manager NÃO é a ponte** — o `8f610` lê o estado mesclado do `86ea0`, não a ponte, e o `+0x140` conflita (effectMapSize vs o 3 constante). O flag `+0x128` é do grafo (`*(manager+0x58)`), escrito pelo `126460` junto com um blob de 0xf3c B em `+0x129` que cobre as 5 strings-fonte. Os 3 modos de reconciliação (`126390` init, `122460` retarget, `128fb0` EffectCombinationUpdate) foram lidos por dentro.
- **P56e — o resto do caminho CUDA e do bit (RESOLVIDO):** o `88290` é a segunda tabela tipo→bit (diverge do `8d060` em 8 tipos); o `87ec0` monta a máscara atual e o `74ba0`/`74030` aplicam (3 = ok, senão -901); o `176780` é um contador de bits com monitor de GPU (avisos de carga/memória alta); o `1a08c0` constrói o objeto CUDA (0xd0 B), o `19fec0` verifica em 3 passos (`adda0` carrega a `nvcuda.dll`, `adb60` cria o contexto, `adf70` confere a impressão da máquina, erro `0x67`), o `1a0230` limpa as tabelas hash sob SRW; `155140`/`1551f0` são `NvAR_Load`/`NvAR_Run` via `GetProcAddress` (falta → -11).
- **P56f — os códigos de preset (PARCIAL):** os 10 códigos só existem nas 3 tabelas (referências contadas — nenhum outro uso no Core); a divergência do `128460` é deriva de cópia-e-cola (ele reutiliza `"AR"` do pool de kind e `"VDN"` do pool de bits, enquanto o `1475c0` usa o próprio pool `"ARF"`/`"DNO"`).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C89 (o manager NÃO é a ponte — corrige a 56, §2.3); C90 (o `+0x140` do nó é o `_Size` da string-fonte — novo esclarecimento); C91 (o slot 9 retorna sempre 0, então o `+0x13` é sempre 0 — completa a 56, §3); C92 (o `+0xf2e0` não tem escritor no Core — novo, mesmo padrão do `+0x2f6b`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 58:** P57a (quem escreve o `+0x2f6b` e o `+0xf2e0`); P57b (a expansão de ASL e o significado de 3DVC); P57c (o leitor do int `nó+0x10` e quem empilha o vetor de eventos); P57d (a alocação do manager e o conteúdo do blob de padrões); P57e (o `746b0`/`747d0`, o `1a0490`/os 3 identificadores da impressão, o `8d200`); P57f (o enum de entrada de cada impressor de preset); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 234–247 (§5 do MAPEAMENTO) / 220–233 (§7.3 do PLANO).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA57.md`.

### 7.59 Rodada 58 (2026-12-05). Itens 234–245 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P57a — quem escreve o `+0x2f6b` e o `+0xf2e0` (RESOLVIDO — com 2 correções):** **C93:** o `+0x2f6b` TEM escritor — o construtor `1f0a0` escreve 8 bytes zerados em `+0x2f68` (com `r15 = 0`) — nunca é ligado a 1 no Core. **C94:** o `+0xf2e0` NÃO é um índice de prévia — é o primeiro int de um descritor de GPU de 0x120 bytes (índice CUDA, -1 = nenhuma), com gêmeo em `+0xf400`, preenchido pelo `333f0` e pelo `2d9a0` ("Finding best GPU device", que escreve -1 na falha — C98). O `2aec0` grava o índice da GPU em `payload+8` antes do CreatePreview; o `36d70` tenta a pré-seleção e cai para "OTA validation fallback across tensor-core GPUs" na falha. O `8d200` é o BatchEffectUpdate (26 slots de 0x268 B, switch por efeito, portão de GPU recomendada `87b20`).
- **P57b — ASL e 3DVC (PARCIAL):** as duas strings só existem no `NvBroadcastCore.dll` — zero nas outras DLLs, no MCP, no cliente fino e no `app.asar` da UI. 3DVC avançou por complemento da internet: é o projeto de pesquisa da NVIDIA "AI-Mediated 3D Video Conferencing" (contato visual mútuo por NeRF) — o executável só prova o nome como rótulo do bit `0x800`. ASL continua sem expansão.
- **P57c — o vetor de eventos e o int `nó+0x10` (PARCIAL):** o destruidor-base `13b2d0` libera dois vetores (`+0x20` e `+0x38`/eventos); o reset `13c9c0` zera os bytes `+0x12`/`+0x13` do int de estado; o `005250` era crescimento de string (beco sem saída); a destruição de eventos tem dois caminhos (`cuEventDestroy` direto via `19e880`, ou tarefa `"cudaEventDestroy"` id `0x88` via `1b0960`); a tabela de runtime tem 358 funções `cuda*` com a versão de introdução (3020…12080); o leitor do `+0x10` e o `push_back` dos eventos continuam sem ser localizados.
- **P57d — o manager e o blob de padrões (PARCIAL):** o manager é embutido (`+0x3b8` na sessão, `+0x618` no fundo); o `12f330` é o SetEffectCombinations, o `12cd70` a entrada do retarget, o `12ec50` o retarget do fundo, o `12b5b0` a troca da fonte de fundo; a cadeia subiu até o thin-client/NvCVImage sem chegar ao alocador da sessão. **C97:** o blob de padrões é zeros (`04cbc0` = `+8`; só um -1 de cabeçalho fora da cópia) — as 5 fontes chegam vazias e o `ModelDir` é pulado. O grafo é `malloc(0x1068)` + `13ee20` dentro do próprio `126460`, com o flag `+0x128` nascendo 0.
- **P57e — os aplicadores e a impressão da máquina (RESOLVIDO):** o `746b0` testa um grupo de bits e o `747d0` um bit exato — os dois consomem o vetor e devolvem 1/0, e o `74030` recopia a máscara a cada teste. O `1a0490` é um HMAC (chave de 4 tabelas XOR, hash próprio de S-box, 18 rounds, saída de 16 bytes). **C95:** o `1adf70` compara só os 16 bytes do terceiro identificador (`0x2f32`) — não os 0x30 bytes. **C96:** o `DAT_180252fb0` é um CUuuid (`d4082055bde6704b8d34ba123c66e1f2`), não um nome; o `DAT_1802da608` é o `cuGetExportTable`. O `1a1c90` (o resolvedor gigante) não descompilou no Ghidra.
- **P57f — o enum de cada impressor de preset (RESOLVIDO):** os dois recebem o índice do preset (0..22). Mapa completo do `128460` lido da jump table (0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 AR, 6 VDN, 7 EC, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK); o `1475c0` é idêntico exceto 5 = ARF e 6 = DNO.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C93 (o `+0x2f6b` TEM escritor — só a inicialização a 0 — corrige C88); C94 (o `+0xf2e0` é um descritor de GPU, não um índice de prévia — refuta C92); C95 (o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57); C96 (o `DAT_180252fb0` é um CUuuid, não um nome; o `DAT_1802da608` é o `cuGetExportTable` — corrige a §5.5.2/§5.5.4 da 57); C97 (o blob de padrões é zeros — as fontes chegam vazias — corrige a §4.3 da 57); C98 (o escritor do -1 é o `2d9a0`, na falha — completa C94).
- **Correção da 59 (C99–C100):** C99 — o `cuGetExportTable` é resolvido com versão 3000 (`0xbb8`), não 7000 — corrige a §5.4 da 58; C100 — a tabela de runtime `cuda*` é dado morto no Core (nenhuma referência a `0x18025ab60` no arquivo) — a criação de eventos passa pelo `cuEventCreate` de driver (v2000, slot `DAT_1802d9648`), não pela tabela — corrige a §3.5/§9 da 58 e o item 259 (§5 do MAPEAMENTO) / 245 (§7.3 do PLANO).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 59:** P58a (o escritor do -1 na perda de dispositivo ao vivo — hot-plug `30e50`); P58b (a expansão de ASL — 3DVC avançou por complemento da internet, falta cravar pelo binário); P58c (o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20`); P58d (quem aloca o objeto de sessão que embute o manager; a função `2e5a0`); P58e (o `1a1c90` não descompilou; a identidade da tabela do CUuuid `d4082055bde6704b8d34ba123c66e1f2`; o layout exato do HMAC no `1a0490`); P58f — FECHADO (o enum de preset foi confirmado); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 248–259 (§5 do MAPEAMENTO) / 234–245 (§7.3 do PLANO).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA58.md`.

### 7.60 Rodada 59 (2026-12-05). Itens 246–256 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P58a — o escritor do -1 na perda de dispositivo ao vivo (RESOLVIDO):** a janela oculta `DisplayAdaptorNotiWindow` (classe registrada pelo `2b450`, WndProc `4aad0`, filtro `GUID_DEVINTERFACE_DISPLAY_ADAPTER`, HDEVNOTIFY em `+0xf550`) despacha `DBT_DEVICEARRIVAL` (`0x8000`) → `30e50` e `DBT_DEVICEREMOVECOMPLETE` (`0x8004`) → `31180`; o `4aad0` também trata `WM_POWERBROADCAST` (suspender → restaurar o volume do mic; retomar → invalidar os handles de áudio). O `31180` enumera as GPUs via `2e070` e, se a GPU em uso sumiu, escreve **-1 no `+0xf2e0`** e **0 no serial `+0xf3e8`**, e pede restart à UI (notificação `0x10` via `3fc60`). Os seriais guardados são os campos `+0x108` dos dois descritores (atual `+0xf3e8`, gêmeo `+0xf508`); o `30e50` não restaura o índice — só loga, e a re-seleção é no próximo `333f0`/`2d9a0`. O `3fc60` aceita os códigos 1–0x12 e 0x16–0x1a (sem callback → -65313; inválido → -65314); o `408d0` só telemetria os códigos 0x11/0x12/0x19 (carga alta de GPU).
- **P58b — ASL (PARCIAL — o mecanismo fechou, a expansão não):** o toggle `5d690` aplica o tipo 10 com config `{enable, 10, 3}` pelo caminho genérico e só liga o flag `+0x2f6e` se o apply retornar 0; o único leitor do flag fora do toggle é o predicado "algum vídeo ligado" (`52430`, 12 flags), usado pelo refresh de telemetria `470c0` (contadores `Frame-Ingest`/`Frame-Output`/`Video-Frame-Local`/buffers de áudio) e pelo cache `+0x308a`. O `2e5a0` (lista de efeitos ativos) não tem caso para ASL. A expansão continua sem prova: zero ocorrências reais no thin client, no MCP e no `app.asar` (só falsos positivos), e nada nas páginas da NVIDIA.
- **P58c — o empilhamento dos eventos e o vetor `+0x20` (RESOLVIDO, com 1 correção):** o `13ce60` garante 1 evento por stream (cria via `19ce30` com flags=2, empilha **inline**, cresce via `eeba0`), grava cada evento na sua stream (`19d0d0`, tarefa `0x87`) e faz a stream do nó esperar (`19e650`, tarefa `0x93`); o `+0x20` é o vetor de `CUstream`. Criar/destruir têm dois caminhos (direto ou tarefa `0x86`/`0x88`). **C100:** a tabela de runtime `cuda*` é dado morto — a criação passa pelo `cuEventCreate` de driver (v2000, slot `d9648`). O leitor do int `nó+0x10` e quem preenche o `+0x20` continuam abertos.
- **P58d — o processador e a sessão (PARCIAL):** o processador de vídeo ao vivo é embutido em `singleton+0x2668` e a sessão é `*(+0x26a8)`; o setup `33830` (chamado na init do MTC e pelos toggles) lê o índice da GPU (`+0xf2e0`) para o config e chama o orquestrador `7d800` (retarget com deferred, skipped e attempt); `115310`/`115590`/`1154a0` são só encaminhadores (`12cd70`/`130100`/`12e2c0`). Quem aloca a sessão continua sem ser alcançado.
- **P58e — o `1a1c90` e o HMAC (RESOLVIDO, com 1 correção):** o resolvedor foi lido inteiro por disassembly — 444 resoluções por `cuGetProcAddress_v2` (361 nomes, versão por símbolo, stub `19ff30`) + 445 por `GetProcAddress` puro no fallback, com auto-atualização do próprio ponteiro (v12000); a lista completa está salva. **C99:** o `cuGetExportTable` é v3000, não v7000. O layout do HMAC foi cravado byte a byte (mensagem 0x30 + 28 B por dispositivo; update é o `19ffe0`, `1a0130` é thunk). O CUuuid é dado do cudart estático (os mesmos 16 bytes no `NvBroadcastInstallerOTAUtility.exe`) — sem nome em nenhum binário; os códigos de consulta são 12080/12081/12082.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C99 (o `cuGetExportTable` é resolvido com versão 3000 — corrige a §5.4 da 58); C100 (a tabela de runtime `cuda*` é dado morto no Core; a criação de eventos passa pelo `cuEventCreate` de driver v2000 — corrige a §3.5/§9 da 58 e o item 245 da v0.4).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 60:** P59a (o leitor do int `nó+0x10`; quem preenche o vetor de streams `+0x20`; o `eeba0` por dentro); P59b (a expansão de ASL — esgotada no pacote; só restaria a documentação do Maxine SDK, sem baixar nada novo); P59c (quem aloca a sessão `*(singleton+0x26a8)` — o escritor de processador+`0x40`, os helpers `72470`/`20f90`, o construtor em `+0x2668`; o `408d0` código `0x19`; os códigos `0x13`–`0x15` do `3fc60`); P59d (o `1a1c90` sem decompile no Ghidra; o probe inicial; a identidade da tabela do CUuuid); P59e (os callbacks de quadro do `33830` e o quinto predicado `52310`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 260–270 (§5 do MAPEAMENTO) / 246–256 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (270 = 256 + 14).
- **Correção da 60 (C101–C107):** C101 — o `push_back` no vetor de streams existe — corrige a §3.1/§9.1 da 59; C102 — o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59; C103 — o `115300` é o push de quadro, não um encaminhador — corrige a §4.2 da 59; C104 — o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59; C105 — o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59; C106 — o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100; C107 — os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA59.md`.

### 7.61 Rodada 60 (2026-12-05). Itens 257–271 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P59a — o leitor do `nó+0x10` e quem preenche o `+0x20` (RESOLVIDO — com 1 correção):** o `+0x10` é o flag "inicializado": o run do BGBlur (`15bbd0`) lê e faz a init de uma vez antes de pôr 1; FaceTrack (`160ed0`) e AutoFrame (`16a1f0`) leem e põem 1 direto; GazeWarp (`168a60`) e GreenScreen (`159af0`) não leem. O ligador do grafo `14d110` (tabela de ordem de 7 entradas: Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur, hash FNV-1a) encadeia src = dst do anterior e empilha a stream do anterior (`+0x18`) no `+0x20` do atual (inline, cresce via `eeba0`), com `+0x13 = 1`. O `eeba0` é o insert genérico de vetor (cresce 1,5×). **C101:** o push_back existe — a 59 errou a forma do grep. O run do GazeWarp trava o mutex global com timeout de 5 s e só recarrega quando a sensibilidade muda; o BGBlur usa kernel ímpar `(ceil(força)+0.5)*2+1` com dois caminhos.
- **P59b — ASL (SEM AVANÇO):** zero ocorrências nos docs de referência do pacote e nenhum documento do Maxine SDK no disco; a busca pública lista os efeitos Maxine e nenhum "ASL". Nada baixado.
- **P59c — quem aloca a sessão, o `0x19` e os `0x13`–`0x15` (RESOLVIDO — com 4 correções):** a sessão (0x928 B) é alocada pelo `1150f0` (`malloc` + `114da0`) na construção do processador `76840` (que roda no construtor do singleton) — **C104/C105:** o `20f90` é um struct de config e o `72470` é um wrapper de 2 linhas, não helpers da sessão. O `115300` é o push de quadro (duas camadas: 0 = vídeo via `12caa0`, 1 = BG em cache; "Queue is not created" sem fila) — **C103:** não é encaminhador de retarget, e o `1154a0` não checa sessão nula. O código `0x19` é a notificação de latência (Video vs Audio pelo nome exato "video-effects-quality-drop-lowend-GPU"). Os códigos `0x13`–`0x15` não têm nenhum chamador de constante entre os 14 call sites do `3fc60` (**C107**); `0x11`/`0x12`/`0x19` só chegam via o `3fdf0` da camada da sessão. **C106:** o `cuStreamCreate` é resolvido mas nunca chamado — as streams vêm dos nós.
- **P59d — o probe do `1a1c90` (PARCIAL — o probe cravado):** `cuGetProcAddress_v2("", out, versão 0, 0, 0)`; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress` (que TEM `cuDeviceGet`); qualquer outro → loop principal. O guarda `1a1c50` (todo wrapper `cu*`) é init-once + teste de estado (`+0x70==2`). O `1a1c90` continua sem decompile no Ghidra; o CUuuid continua só no driver.
- **P59e — os callbacks de quadro e o `52310` (RESOLVIDO — com 1 correção):** tabela exata do `33830` por `90dd0` (count de efeitos, entradas de 0x2c0 B) e `90f10` (int de estado): `31770` (stub, devolve 1), `32a20` (VideoSourceOnDataCallback — contadores 1..300, VSR split, screenshot → notificação 6, rotas 0..6), `3d0d0` (entrada — heartbeat, com efeitos → `79e80`, sem → encaminha ao `+0xfbf0`), `3ce40` (quadro processado — buffer via `297d0` ou ponte `3cb80`). Bônus: o run do FaceTrack `160ed0` e o getter da posição do rosto `15f230` (`+0x1d8` = tem rosto, `+0x1d0` = posição em cache). **C102:** o `52310` não é um predicado — é um formatador byte→hex.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C101 (o `push_back` no vetor de streams existe — corrige a §3.1/§9.1 da 59); C102 (o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59); C103 (o `115300` é o push de quadro, não um encaminhador — corrige a §4.2 da 59; o `1154a0` não checa sessão nula); C104 (o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59); C105 (o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59); C106 (o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100); C107 (os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 61:** P60a (o resto do ligador `14d110` — `14cad0`, `146f0`, `160d20`, os slots 11/12, por que o FaceTrack vem depois do Gaze); P60b (a expansão de ASL — esgotada); P60c (a sessão `0x928` por dentro — `114da0`, `12caa0`, `12f220`, `1a0230` — e os 5 códigos variáveis do `3fc60` rastreados até o valor); P60d (o `1a1c90` sem decompile; o CUuuid só no driver); P60e (os runs que faltam — `161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 271–285 (§5 do MAPEAMENTO) / 257–271 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (285 = 271 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA60.md`.

### 7.62 Rodada 61 (2026-12-05). Itens 272–286 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P60a — o resto do ligador (RESOLVIDO — com 1 correção):** o `14cad0` inicializa o buffer temporário do primeiro nó (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo); o `146f0` é o gêmeo do `eeba0` (insert de vetor, 1,5×, alocador new/delete) — sem função no Ghidra, lido por disassembly; o `160d20` é 1 linha (`nó+0x838`); os slots 11/12 já estavam na 31 (11 = máscara, 12 = flag) — novos os 3 call sites e a fonte da máscara; o FaceTrack vem depois do Gaze porque só Relighting e FaceTrack podem consumir a saída do Gaze; sem Relighting, o GreenScreen fica fora da cadeia. **C108:** a 60 errou o caso do `160d20` — é Relighting→GreenScreen.
- **P60b — ASL (SEM AVANÇO):** uma busca pública na documentação do Maxine SDK e nenhum "ASL". Esgotada com os meios disponíveis. Nada baixado.
- **P60c — a sessão por dentro e os 5 códigos variáveis (RESOLVIDO):** o construtor `114da0` (mapa completo dos 0x928 B: 4 mutexes, 2 filas, 3 trios `{0, 0x15, 0.5f, lista, -1}`); o `12caa0` (push de vídeo: buffer de CPU `+0x878`, pacote tipo 3, fila `+0x3b8`); o `12f220` (swap sob mutex `+0x8a8` + `12f330`); o `1a0230` (onexit do objeto CUDA); os 5 códigos variáveis rastreados — 1/2, 7/8, 6, 6 e o encaminhado — **nenhum é `0x13`–`0x15`, fechando a ressalva da C107**. Bônus: o `2fd10` é o `AudioIOEventCallback`.
- **P60d — o `1a1c90` (SEM AVANÇO):** nova tentativa — `DECOMPILE FAILED` de novo (3ª confirmação). O CUuuid continua só no driver.
- **P60e — os runs que faltam (RESOLVIDO):** o `161b00` (suavização: deque de deltas, média + desvio-padrão, salto com `alfa = 1/N`, interpolação em N quadros); o `1725a0` (deslocamento elíptico, kernel `172810`); o `171f60` (blur separável com transposição, kernels `171cd0`/`171dd0`); o `156660` (máscara, `1580c0`) e o `156540` (compósito, `157d60`); o `19e4f0` (`cudaStreamSynchronize` + range de profiling id `0x83`). Bônus: `19f460`, `19f290`, `11d6f0` (`NvCVImage_Dealloc`).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C108 (o `160d20` é o caso Relighting→GreenScreen — corrige a §1.6 e a `## RODADA 60` da 60); C107 FECHADA (os 5 códigos variáveis rastreados; nenhum cai em `0x13`–`0x15`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 62:** P61a (os kernels CUDA — `172810`, `171cd0`/`171dd0`, `172370`, `1580c0`, `157d60`, `19e3c0`, `14800`); P61b (o resto da sessão — `12f330`, `12b5b0`, `114280`, `11c650`); P61c (os dois hashes de bucket do `14d110`); P61d (`1a1c90` sem decompile — só com ideia nova — e o CUuuid); P61e (a expansão de ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 286–300 (§5 do MAPEAMENTO) / 272–286 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (300 = 286 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA61.md`.

### 7.63 Rodada 62 (2026-12-05). Itens 287–301 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P61a — os kernels CUDA (RESOLVIDO — com 3 correções):** os `172810`/`172370`/`1580c0`/`157d60` são stubs de lançamento host, não o SASS; **C109:** os `171cd0`/`171dd0` são wrappers NPP de transposição, não kernels de blur (o kernel de blur é o `172370` — inverte a 61); o `171f60` é blur separável (blur → transpose → blur → transpose); o `19e3c0` é `cudaPeekAtLastError` + range id `0xb`; o par `19f390`/`19f460` é push/pop da config de lançamento; o `170fc0` carrega `nppidei64_12.dll` (fallback `11.dll`); **C112:** o `0x18014800` não é um insert — é meio da função de rebind `147f70` ("Rebound").
- **P61b — o resto da sessão (RESOLVIDO — com 2 correções):** o `12f330` (portão FGX kind 20, swap, threads FG/BG, watchdog 0xd0); o `14dd90` (sonda FGX — kind 20 = VideoFrameGeneration); o `125f20` (Basic init — o portão de GPU vive aqui: device id < 0 → 46); o `12b5b0` (BackgroundSourceSwap); o `114280` (heartbeat); o `11c650`/`11c6c0` (loader do NVCVImage.dll); o `12de20`/`12df60`; o `128fb0` (EffectCombinationUpdate); o `1286a0` (Process Next Frame: latência média, evento `0x19` = 25, gatilho `"video-effects-quality-drop-lowend-GPU"` — confirma a 60); o `122460` (retarget: rebind total vs só metadados, VSR kind 5); o `215ae0` (HPCtx); o `12e570` (timeout do watchdog, 30 s); as threads `12d180`/`12d360` (BG/FG — o FG sincroniza o vídeo de fundo por índice, guarda de 99 falhas); os wrappers `16610`/`16820` e os trampolins `12b050`/`12b060`. **C110:** o `+0x880` é o buffer de CPU do BG; o 0xd0 é o `+0x8a0`. **C113:** o `115300` é um thunk de 14 bytes; o corpo do push é o `12b070`.
- **P61c — os dois hashes de bucket (RESOLVIDO):** FNV-1a 64-bit sobre o int do kind (4 bytes LE) — kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42` (verificado em Python). **C111:** o `dc74` não pula o `14cad0` — a 61 errou a leitura.
- **P61d — o `1a1c90` (SEM AVANÇO):** tentativa com timeout de 600 s → `DECOMPILE FAILED` de novo (4ª confirmação). **C114:** não é timeout. O CUuuid continua só no driver.
- **P61e — ASL (SEM AVANÇO):** esgotada. **P3 — sem fonte nova. OTA offline — não executado.**
- **Correções desta rodada:** C109 (transposição NPP, não blur); C110 (`+0x880` é o buffer de CPU do BG; o 0xd0 é o `+0x8a0`); C111 (`dc74` não pula o `14cad0`); C112 (`0x18014800` não é insert — é meio da `147f70`); C113 (`115300` é um thunk; o corpo é o `12b070`); C114 (`1a1c90` não falha por timeout).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 63:** P62a (o watchdog por dentro — `558f0`, `12e600`, `29050`); P62b (o resto do vetor de 0x2c0 e da sessão — a função em `~0x1801484b0`, quem preenche o vetor em sessão+0x290, o sentido de +0x908/+0x910 e de +0x288/+0x28c, o terceiro call site do `12ade0` em `0x1801303fd`); P62c (o `1a1c90` por disassembly, cruzando com `~/.cache/bc59/resolver_1a1c90.txt`; o CUuuid só com ideia nova); P62d (o pós-processo do FG — `125670`, `129cf0`, `134a10`, `125bf0`, `125b10`/`125690`, `12ae30`); P62e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 301–315 (§5 do MAPEAMENTO) / 287–301 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (315 = 301 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA62.md`.

### 7.64 Rodada 63 (2026-12-05). Itens 302–316 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P62a — o watchdog por dentro (RESOLVIDO — com 2 correções):** o `558f0` é a thread do `NvTimer` genérico (AUDAPI; espera na condvar até o deadline, re-checa a última atividade, dispara o callback numa thread nova via `_beginthreadex` e sai — one-shot); o `12e600` é o idle-down (vetor vazio → log `"Already no effects enabled -- nothing to free"`; senão `12f220(sessão, &vetorVazio, 1, 1)`); **C117:** o 4º arg é **1** (não destruir o watchdog — seria suicídio); o `29050` é o destrutor do timer 0xd0 (flag +0x48, condvar, join, destrói mutex/condvar, free); **C118:** o objeto vai no **2º arg** (call sites `0x18012fbc7` e `0x18012fbf9`).
- **P62b — o vetor de 0x2c0 (RESOLVIDO — com 2 correções):** **C116:** não existe função começando perto de `0x1801484b0` (`.pdata`: `1484b0..14922c` = LCS, `149230..149c72` = incremental, `149c80..14b765` = retarget); a "cauda" em `0x180149e2` é log `"Retargeted"`, sync, cópia da lista de nós, `11d6f0` nas temporárias e o cheque bindings×nós (÷24, erro -1); **o insert com realocação existe, inlined na cauda da `149c80`** (cópia inline de 0x440 B, `17090` ×2, free do buffer antigo, update de begin/end/cap); **C119:** o `17090` existe e é o helper de cópia de 0x2c0 (3 call sites: `0x1800149c6`, `0x1800149dc`, `0x18009060f`); helpers `905c0` (realocação de 0x2c0), `90640` (destrói vetor de 0x0c B), `14a80` (realocação de 0x40 B), `14e60` (crescimento de 0x18 B — bindings).
- **P62c — quem preenche o vetor em sessão+0x290 (RESOLVIDO):** o **`12e750`** (prepare do BackgroundSourceSwap), via `77b30(sessão+0x290, vetorCombo)` — a resposta já estava na P45e do ANALISE; a 62 não a tinha localizado. Portões -41/-40/-7505/-7506; geração = ++`+0x2a8`; broadcast na condvar; log `"BackgroundSourceSwap | prepared | generation=…"`.
- **P62d — o sentido de +0x908/+0x910 (RESOLVIDO):** **+0x908 = numerador, +0x910 = denominador do fps do vídeo de fundo** (ulongs; +0x288/+0x28c os mesmos como ints; +0x280/+0x284 = largura/altura); provas: o `12b5b0` (num/den do produtor), a fórmula de catch-up no `12d360`, o `12df60` (copia do combo) e o construtor `114da0` (+0x910 = 1).
- **P62e — o terceiro call site do `12ade0` (RESOLVIDO):** confirmado em `0x1801303fd`, no despachante `130100`: no sucesso do `129510`, `12ade0(sessão+0x888, vetor)` move o vetor do chamador para o retido; as falhas caem no `12f330`.
- **P62f — o `1a1c90` por disassembly (RESOLVIDO — maior achado):** 0x1eccc bytes, 9.383 linhas, 893 calls; extração por script Python; **C115:** o count do caminho principal é **445, não 444** (faltava o `cuDeviceGet`); estrutura em 5 partes: prólogo (init-once, `GetProcAddress` do `cuGetProcAddress_v2`), sonda com nome vazio (retorno 34 = stub-library → fallback), caminho principal com 445 resoluções (o `cuGetProcAddress` 12000 sobrescreve o ponteiro do v2), fallback com 445 resoluções via `GetProcAddress` puro, epílogos (a falha da última resolução principal retorna — não é fall-through para o fallback).
- **P62g — o pós-processo do FG (RESOLVIDO):** `125670` (stub → `144a90`: -2 sem holder/nós/arg; `1478c0`; modo 1 → commit `134830`); `129cf0` (stub → `14cf40` → `cuStreamSynchronize(*holder)`); `125bf0` (stub → `144bd0`: retorna `*holder` = a stream CUDA); `134a10` (transfer: guardas, `11d9d0(+0xb8, +0xf8)`, sync); `125b10` (seletor: +0xb8 com nós, +0x38 sem nós); `125690` (despachante do frame-gen: `153020` legado / `151410` com o objeto `NvMaxineFrameGeneration` de 0x2d8 B); `12ae30`/`134940` (fallback VSR: log 1 a cada 300, entrega +0x78); **C120:** o `11d9d0` é o wrapper lazy do `NvCVImage_Transfer`, ordem **(dst, src)** — corrige a seta da linha 5564 do ANALISE; fluxo exato no `12d360` (mutex `DAT_1802c4800`, reasons `"post-process-transfer"`/`"post-process-execute"`); 4 descritores do timer global em +0x38/+0x78/+0xb8/+0xf8.
- **P62h — ASL (SEM AVANÇO):** esgotada. **P3 — sem fonte nova. OTA offline — não executado.**
- **Correções desta rodada:** C115 (445, não 444 — faltava o `cuDeviceGet`); C116 (não existe função perto de `0x1801484b0` — o código vive na `149c80`); C117 (4º arg do `12f220` no idle-down é 1); C118 (o objeto do `29050` vai no 2º arg); C119 (o `17090` existe — helper de cópia de 0x2c0, 3 call sites); C120 (o `11d9d0` é o `NvCVImage_Transfer`, ordem (dst, src) — corrige a linha 5564).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 64:** P63a (o `1478c0` relido com os args corretos e o `134830`); P63b (o `14cf60`/`144bf0` e o `149230`/`14b770` restantes); P63c (o `1a08c0` e o stub `19ff30`); P63d (o `153020`/`151410` e o `1210a0`/`11e870`); P63e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 316–330 (§5 do MAPEAMENTO) / 302–316 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (330 = 316 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA63.md`.

### 7.65 Rodada 64 (2026-12-05). Itens 317–331 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P63a — o `1478c0` relido e o `134830` (RESOLVIDO):** `1478c0(manager, nó, quadro)`: copia o vetor de sub-nós, valida bindings == sub-nós no pós-processo, liga via `147700` (4º arg = encadeada, provado pelo disassembly em `0x180147cee`), pula o inativo, roda o efeito na virtual do slot 6, log de falha com selector (linha 1999). O `134830` (timer, stream, 3 superfícies, bindings): portões (timer+0x1d0, pixels, bindings ≤ 255); vazio → `1562f0`, não-vazio → `155db0` (count == 1, byte 2/7 — micro-ponto).
- **P63b — o descritor timer+0x38 (RESOLVIDO):** nasce zerado no `133b20` e é preenchido a cada quadro pelo `134470` (compositores `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` ou cópia direta; na fila vazia, +0x38 → +0x78). O `1389b0` sincroniza a stream do timer (+0x1c8).
- **P63c — o 7º arg do `125690` (RESOLVIDO — fantasma, C121):** o despachante tem 6 args; o `in_stack_...` é fantasma do Ghidra e o memSpace dos `11d440` é a constante 0 (CPU).
- **P63d — o objeto `NvMaxineFrameGeneration` (RESOLVIDO):** mapa de campos cravado (multiplier +0x1a8 = 2, modelType +0x1ac = 1, timestamp-base +0x1b8, cópia salva do descritor +0x1c4..+0x1d4, 4 descritores); o `151410` detecta mudança de descritor por 5 campos, recarrega o modelo (log 1/300) e interpola com timestamps espaçados; o `150740` copia o quadro real para o 4º descritor e entrega `+0x2b8`.
- **P63e — o struct de 0x440 B (RESOLVIDO — por refutação, C123 + C124):** a cópia do insert é exatamente 0x2c0 B (5×0x80 + 0x40); o insert é a função própria `147f0` (não inlined na `149c80`), com único call site no `39f20`.
- **P63f — o `DAT_1802c4658` (RESOLVIDO):** é o descritor timer+0x38 (única referência no DLL: `0x18012d740`).
- **P63g — a direção do `11d9d0` (RESOLVIDO — C120 REFUTADA, C122):** a ordem é **(src, dst, escala, stream, tmp)** — prova decisiva: o log do `1322e0` rotula arg1 = srcImage e arg2 = dstImage; concordam o staging do `150740` e o fluxo quadro→entrega. Setas: `134a10` +0xb8→+0xf8; `134940` +0x38→+0x78 (restaura a linha 5564); `147700` encadeada→fonte.
- **P63h — ASL (SEM AVANÇO):** esgotada. **P3 — sem fonte nova. OTA offline — não executado.**
- **Correções desta rodada:** C121 (o "7º arg" não existe — fantasma do Ghidra); C122 (a ordem é (src, dst) — REFUTA a C120); C123 (o insert é a função própria `147f0` — refuta a §2.3 da 63); C124 (a cópia é exatamente 0x2c0 B — o "struct de 0x440 B" não existe).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 65:** P64a (o `152800`, o `14df70` e o `14e590`); P64b (os outros destinos do `134470` e o portão "count == 1" + byte 2/7 do `155db0`); P64c (quem escreve o timer+0xb8 e os campos w/h do timer+0x38); P64d (o `153020` e a trabalhadora `153310`); P64e (o `1210a0`/`11e870` e o `152e90`); P64f (o `39f20` e o call site do insert em `0x18003b951`); P64g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 331–345 (§5 do MAPEAMENTO) / 317–331 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (345 = 331 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA64.md`.

### 7.66 Rodada 65 (2026-12-05). Itens 332–346 da §7.3 (e reparo: itens 317–331 da 64, que nunca tinham virado entradas numeradas na §7.3 — escritos agora, junto com os da 65); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P64a — o `152800`, o `14df70` e o `14e590` (RESOLVIDO):** `152800(obj, desc)` ("upload current"): byte +0x1c0 == 0 ou desc == 0 → `"Frame-gen uploadCurrent before init / null input"` + -12; senão `11d9d0(desc, obj+0x218, 1.0f, stream)` (entrada → "current"). `14df70(obj)` ("advance history"): byte +0x1c0 == 0 → `"Frame-gen advance before init"` + -12; senão `11d9d0(obj+0x218, obj+0x1d8, ...)` (current → history) e byte +0x1b4 = 1. `14e590(obj)` (carregador do modelo, 0x1b48 B): w/h salvos == 0 → `"Frame-gen allocWorkBuffers with invalid format"` + -7; aloca os 4 descritores (formato 6; work com a7=1/a8=0x20, staging com a7=2/a8=1); pitch do staging != byte+0x14 × w → `"Frame-gen CPU staging buffer is not tightly packed | ..."` (linha 173) + `"Frame-gen CPU staging buffer pitch mismatch"` + -9 (prova: +0x08 = pitch, byte +0x14 = pixelBytes); `SetU32` InputWidth/InputHeight/Mode (o Ghidra omitiu o 3º arg do InputWidth; o disassembly em `0x18014f1be` prova R8d = w); `NvVFX_Load`; `SetImage "DstImage0"` → +0x258; `SetU32 "FrameMultiplier"`; sucesso → byte +0x1c0 = 1 + `"Frame generation initialized: ..."`. Vtable do FG em `0x180244bb8`: slot 0 `1220d0`, 1 `150ae0` (create), 2 `150fa0` (stream+path), 3 `1527c0` (mult setter), 4 `150f90` (getter), 5 `150ee0` (cleanup), 6 `151a70` (processNode), 7/8 `00fec0`, 9 `128680`. **C125: +0x180 é o handle NvVFX, não um flag** (refina a 64). `1517c0` (eager load): clamp [2,4], modelType > 2 → 1, w/h == 0 → `"Frame-gen eager load skipped (dimensions unknown); deferring to first frame"` (linha 263) + -7; único call site `0x18015352d`, no `153310`. Wrappers lazy NvVFX (NULL → -11): CreateEffect, DestroyEffect, Load, Run, SetImage, SetU32, SetCudaStream, CudaStreamCreate (`11dd90`), CudaStreamDestroy (`11de30`). **C127: a tupla do `11d440` é (desc, w, h, format, compType, byte+0x17, memSpace, X8)** — provado pelo disassembly no `153ca0`.
- **P64b — os outros destinos do `134470` e o portão count==1 / byte 2/7 (RESOLVIDO):** `155770` (2 sup. + bindings), `155db0` (3 + bindings), `155a00` (4 + bindings), `1560e0` (4, sem bindings); diretos: `11d9d0` (2), `1562f0` (3). **count == 1: exatamente um binding** (só a 1ª entrada é checada). **Byte 2/7: é o kind do cabeçalho do vetor de bindings de commit** (byte 0 = kind, entradas de 0x18 a partir de begin+8 — layout diferente do vetor do grafo +0xa8); kind 2 vs 7 = dois kernels, mesma grade de tiles. `155db0` soma byte surf2+0x14 == 1 (máscara); `155a00` soma p1[3] == p2[3] e byte p3+0x16 == 1. Despachos: `155770` 2→`156d20`/7→`156bb0`; `155db0` 2→`1573d0`/7→`157230`; `155a00` 2→`157060`/7→`156ea0`; `1560e0` → `157580`; erro CUDA → `0xfffffb47`. Micro-ponto: as identidades dos 7 kernels.
- **P64c — quem escreve o timer+0xb8 e os w/h do +0x38 (RESOLVIDO):** **não há write direto — w/h são escritos pelo `NvCVImage_Alloc` na (re)alocação.** `136910` (primeira alocação): +0x38 com fill preto opaco `1052e0(pixels, 0xff000000, (w×h)>>2, stream)`; +0xb8, senão `"Error allocating GPU post-processing output image"` + 2; +0xf8, senão `"Error allocating CPU post-processing output image"`. `137c10` (retarget): `"Compositor retarget rejected invalid dimensions <w>x<h>"` (linha 210) + 0x14; realoca tudo, `"Compositor retargeted to <w>x<h>"` (linha 277). `134a90`: aloca +0xb8/+0xf8. Chamadores: `137c10` ← `122460`; `136910`/`134a90` ← `126460` (reconcile, com `123c50` e log `"NodeGraphRetention | reconcile done | mode="` linha 690). **As dims nascem no struct de formato de vídeo da sessão (+0x188..0x1b4).**
- **P64d — o `153020` e a trabalhadora `153310` (RESOLVIDO):** `153020(fila, desc, timestamp, fpsNum, fpsDen, mult, modelType, stream, callback)`: guardas → -7; byte +0x18 == 0 → `1537f0()` + `153760(fila)`; count > 1 → descarta o mais antigo + `"Frame-gen pipeline: queue full (worker behind), dropping oldest queued frame"` (linha 214) + `154580`; `153ca0` clona; entrada de 0x28; ring de **capacidade 2** (base +0xc0, count +0xd8). `153ca0`: reaproveita o último descritor do **pool** (fila+0xe0, count +0x100, 2 por nó de 0x10); realoca se (w, h, format, compType, byte+0x17) diferem (falha → `"Frame-gen pipeline: failed to allocate queue buffer"`, 51 chars); `11d9d0(src, out, ...)` + sync (falha → `"Frame-gen pipeline: failed to stage frame into queue buffer"`, 59 chars). `154580`: pool < 2 → empilha, senão libera. `154510`: pop do ring. `1538d0`: crescimento do ring (dobra, mínimo 8, com rotação). `153ab0`/`153ba0`: drenos. `153760`: start via `_beginthreadex(16610)`; `1537f0`: stop (broadcast, join, drena). `153310`: cria a stream (`11dd90`), constrói o objeto FG, eager load via `1517c0` se byte +0x108 != 0, laço na condvar +0x70 com `151410` + `154580`; ao parar destrói o FG e a stream (`11de30`).
- **P64e — o `1210a0`/`11e870`/`152e90` (RESOLVIDO):** `1210a0()` cria a fila legada de **0x170 B**: mutex +0x20, condvar +0x70, ring +0xb8 e pool +0xe0, eager +0x108 = 0, mult +0x10c = 2, modelType +0x110 = 1, **format +0x11c = 7**, compType +0x120 = 1, descritor +0x128 (zeros), stream +0x168 = 0. `11e870`: move-assign do ponteiro da fila. `152e90`: destrutor — para a trabalhadora, drena ring e pool, `11d6f0(+0x128)` (duas vezes no decompile — provável artefato), destrói condvar/mutex e o objeto FG.
- **P64f — o `39f20` e o call site do insert (RESOLVIDO):** `39f20(ctx, request)` = `ProcessMediaFile`: portão de voo único (byte ctx+0xf575 → `"...already in progress"`, -9106); log de início (linha 2092); switch de efeitos offline (BG 1/2/3, zoom 4, VSR 5, relight 0xc/0x12, 0xf, frame-gen 0x14) — **o id 8 (olhos) não aparece**; **insert `147f0` com único call site em `0x18003b951`**; thread de fundo via `12b50` (entry `33a40`, handle → ctx+0xf578). Portões via `90f60(ctx+0x3200, ...)`: VSR código 0x14 (Ampere+), frame-gen código 0x15 (Ada+). `90f60(gpuInfo, code, *out)`: arch +0xbdb8, tensorCores +0xbddc, flags +0xbe18/+0xbe19; tabela global em heap (begin/end `DAT_1802c2d28`/`DAT_1802c2d30`) + mapa local com chaves 7/13/14; log `"GPU constraint check | effect=... arch=... tensorCores=... recommended=..."` (linha 3403) e `"No Tensor core GPU found!"` (linha 3423).
- **Correções desta rodada:** C125 (+0x180 é o handle NvVFX — refina a 64); C126 (`11d6f0` = `NvCVImage_Free`, só os pixels, não o struct de 0x40); C127 (a tupla do `11d440` é (desc, w, h, format, compType, byte+0x17, memSpace, X8) — provado pelo disassembly no `153ca0`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 66:** P65a (os kernels dos compositores); P65b (o `123c50` e o reconcile `126460`/`122460` por dentro); P65c (o `134220`/`137880`/`1377c0`); P65d (o `33a40` e o `1052e0`); P65e (o `90f60` por dentro — códigos 7/13/14 e a tabela global); P65f (o caso 0xf do `39f20` e os demais cases); P65g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 346–360 (§5 do MAPEAMENTO) / 332–346 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (360 = 346 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA65.md`.

### 7.67 Rodada 66 (2026-12-05). Itens 347–361 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P65a — os kernels dos compositores (RESOLVIDO, com pendência no SASS):** os 7 "kernels" são stubs de lançamento CUDA (`__cudaPushCallConfiguration` → stub → `__cudaPopCallConfiguration` → `cudaLaunchKernel` → `cudaPeekAtLastError`; erro de lançamento → sentinela própria `0xfffffb47` (-1209)). **Kind 2 = Multiply, kind 7 = DarkenAlpha.** Mapeamento stub→kernel do cubin (aridade + tipos): `156d20` = `blendSingleLayerGPU_Multiply_kernel` (10), `156bb0` = `blendSingleLayerGPU_DarkenAlpha_kernel` (9), `1573d0` = `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel` (12), `157230` = `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel` (11), `157060` = `compositeBlendSingleLayerGPU_Multiply_kernel` (14), `156ea0` = `compositeBlendSingleLayerGPU_DarkenAlpha_kernel` (13), `157580` = `compositeGPU_kernel` (11). **5 fatbins embutidos** (PTX 8.7, sm_52): frame_rotate, YUV→RGB (~50 kernels), compositor (15 kernels), fastBlur, vinheta (`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`). PTX parcialmente corrompido; matemática legível: `fma` + clamp 255, divisão na vinheta — **o SASS exato exige `nvdisasm`/`cuobjdump`, ausentes na VM (pendência)**.
- **P65b — o `123c50` e o reconcile por dentro (RESOLVIDO):** `123c50` relido por inteiro (1.039 linhas) — **confirma a 50 sem correções**: limpa o mapa convertido, `bVar6` (kinds 5 e 3 habilitados; hashes FNV-1a `0x2d401a55eec16520` e `0xed202287f403d086`, confirmados em Python) e `bVar9` (bVar6 + chave 0xf presente); tabela entrada→interno: 0→22, 1→0 e depois 2, 2→0 ou 13, 3→0, 4→1, **5→nada (break seco — VSR é pós-processo)**, 6→6, 7→5, **8 (CamEyecontact)→7**, 0xf→17 (só se !bVar9), 0x12→19, 0x14 (frame-gen)→só flags (e `14dd90()` != 0 → `"Frame generation unavailable; rejecting effect combination before output mode changes"` + retorno 2), default→`"Invalid Effect in JSON"` + 6. Helpers: `1209d0` find-or-insert (nó 0x2d0 B), `128380` find (FNV-1a), `7d0c0` clear. Reconcile já lido por inteiro na 65 (`decompiled_r65j.txt`, 1.588 linhas; §3.4 da 65).
- **P65c — o `134220`/`137880`/`1377c0` (RESOLVIDO):** `134220(timer+0x138)` = clear do vetor de `NvCVImage*` via `11d780` = **`NvCVImage_Destroy`** (wrapper lazy; provado pelo disassembly em `0x180134240`–`0x180134248`). `137880(timer)` = limpeza completa (vetor timer+0x00, byte +0x1d8, bitset +0x18/+0x30, `1376b0` no vetor +0x1b0). `1377c0(timer)` = só byte +0x1d8 + bitset (reset leve do reconcile, `0x18012652d`). `134290` = teardown do compositor: `"Deleting CUDA stream inside compositor"` (linha 131), `11de30` (NvVFX_CudaStreamDestroy), `11d6f0` em +0x38/+0x78/+0xb8/+0xf8, `134220(timer+0x138)`, `137880(timer)`, `"CUDA stream clear done"` (linha 149). Callers: `137880` ← `133b20` (construtor: vetor +0x00 com **4 entradas**, bitset com 4 bits via `137990(timer+0x18, 4)`), `134290`, `137c10`; `134220` ← `134290` e `137c10`. Micro-pontos: campo +0x00 das entradas dos vetores +0x00 e +0x1b0; `137990` não lido.
- **P65d — o `33a40` e o `1052e0` (RESOLVIDO):** `33a40` = **`InitLocalProcessorOffline`**, entry da thread de fundo do `39f20` (via `12b50`): vídeo (`7e120` initVideoProcessorOffline; erro → código em ctx+0xf58c, `278c0`, byte ctx+0xf588=0, `43280`), depois áudio (`7d390` initAudioProcessorOffline; falha → passa direto, byte ctx+0xf571=1), depois `739f0` = StartPipeline; cancelado → `"...cancel requested before StartPipeline -- rolling back"`; sucesso → `"Offline mode init time: Xms (videoInit=Yms audioInit=Zms startPipeline=Wms)"`. `1052e0` = wrapper lazy de **`cuMemsetD32Async`** (NULL → 500). **C128: o fill preto usa count = (pitch × h) >> 2, não (w×h)>>2 — corrige a 65 §3.1** (disassembly em `0x180136c43` e `0x180137fd3`; +0x40 = pitch, +0x3c = h).
- **P65e — o `90f60` por dentro (RESOLVIDO):** **triplas locais (chaves 7, 13, 14 — as mesmas 3): (0, 184, 400), (0, 272, 368), (0, 0, 432)** (`xor %edi,%edi` em `0x180090fa6`). **Arch = id NvAPI << 4:** 0x160 Turing, 0x170 Ampere, 0x190 Ada, 0x1B0 Blackwell (confirmado por complemento — nova-core: Turing=0x16, Ampere=0x17, Ada=0x19). Triplas: (0, 184 TC, Ada), (0, 272 TC, Ampere), (0, 0 TC, Blackwell); Turing passa. Flags: +0xbe18 = info carregada, +0xbe19 = (tc!=0 E arch >= 0x160). `87d60`: carrega via `1063d0(deviceIndex +0xbdb0, &+0xbdb4, &+0xbdc8)`; falha → `"Unable to read GPU information for device N"` (linha 3334) + 0; senão `"Detected GPU arch: A | Number of tensor cores: T"` (linha 3342). `1063d0`: init CUDA (`104ce0`), `1049e0` ("comupte capability" [sic]), PCI bus/device ID (`104910` 0x21/0x22), `19a380` enumera GPUs NvAPI, casa por (busId, deviceId), `19a450` com version 0x20010 (arch em +0xbdb8) e `19a790` com version 0x20050 (tensorCores em +0xbddc). Não achando: +0xbe19==0 → `"No Tensor core GPU found!"` (linha 3423) e **retorna 1 (permite!)** — só log (`jmp 0x1800917b5`). **C129: a tabela global É recuperável estaticamente — 2 entradas no inicializador `1250`: VSR {0x14, 0x1000, out 3, minArch 0x170 Ampere, [6]=30, minTC 0} e frame-gen {0x15, 0x2000, out 3, minArch 0x190 Ada, [6]=40, minTC 0} — refuta a 65 §6.3.** O [1] é lixo de pilha nunca lido; o [6] (30/40) é escrito mas nunca lido; o [7] (minTC) é 0 — o portão de tensor cores está desligado, só a arch barra. `87b20`: notificação (out[1] = 1 VSR / 2 frame-gen, callback +0x7d50, out==3 → `0xffffe2a6`). `92bc0`: "Initial GPU support check" (lista de não-suportados em +0x7d20, log linha 3360). Callers ao vivo: `88c80` (códigos 7 e 1/2/r12d), `92bc0`, `39f20` (0x14/0x15).
- **P65f — o caso 0xf do `39f20` (RESOLVIDO):** caso 0xf = **CamVignette (vinheta)** → nó interno 17: params 0x10 B, strength clampado a [0, 1.0f] e **quantizado em 3 casas: round(x × 1000) / 1000** (literais por RVA: `DAT_180232038` = 1.0f, `DAT_180232058` = 1000.0) → param `"strength"`; bool +4 → `"faceTracking"`; depois o tail comum (insert). A mesma quantização aparece nos outros cases de float do `39f20` (relight). No `123c50`, o 0xf só insere o nó 17 se !bVar9.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C128 (o count do fill preto é (pitch × h) >> 2 — corrige a 65 §3.1); C129 (a tabela global é recuperável estaticamente — 2 entradas, VSR/Ampere e frame-gen/Ada, out 3, minTC 0 — refuta a 65 §6.3).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 67:** P66a (o SASS dos kernels do compositor — a fórmula exata por pixel; precisa de `nvdisasm`/`cuobjdump` ou outra forma de ler o cubin); P66b (os slots 7/8/9 da vtable do FG — `00fec0`, `128680`); P66c (o `137990` — init do bitset — e a identidade das entradas +0x00 dos vetores timer+0x00 e +0x1b0); P66d (o `88c80` por inteiro — o aplicador ao vivo); P66e (o campo [6] (30/40) da tabela global e o ciclo de vida dela — `1df10e`/`1b31f4`/`226df0`); P66f (o `14dd90` — o cheque de frame-gen do case 20 do `123c50`); P66g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 361–375 (§5 do MAPEAMENTO) / 347–361 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (375 = 361 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA66.md`.

### 7.68 Rodada 67 (2026-12-05). Itens 362–376 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P66a — o SASS dos kernels do compositor (RESOLVIDO):** `nvdisasm`/`cuobjdump` obtidos do pacote Debian `nvidia-cuda-toolkit` 12.0.140 (85,8 MB; só os dois binários extraídos, sem instalar nada; o wheel pip `nvidia-cuda-nvcc-cu12` só tem o `ptxas`). As 15 fórmulas por pixel do compositor decodificadas do SASS, mais a vinheta e o fastBlur. A constante central é **K = `0x3B808080` = 65793/16777216, exatamente 1 ULP abaixo de float32(1/255)** — provado pelo imediato `FFMA` com `c[0x2][0x0]` e pelo despejo das seções `.nv.constant2` do cubin. **Verificação exaustiva em Python (todos os produtos 0..65025):** `trunc(fl32(prod)·fl32(K)) == floor(prod/255)` exceto nos 255 múltiplos não-nulos de 255 (1 a menos). Fórmulas: `blendSingleLayerGPU_DarkenAlpha` (9) `out[c] = trunc(in[c]·mask/255)`, alfa 0xFF se bpp == 4; `blendSingleLayerGPU_Multiply` (10) igual mas máscara por canal e maskBpp morto; `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha` (11) `t = trunc(s1[c]·s2·K + 0,5) & 0xFF`, `out[c] = trunc(t·mask/255)`, alfa = `min(s2, 255−mask)`; `..._Multiply` (12) igual com máscara por canal, alfa = s2; `compositeBlendSingleLayerGPU_DarkenAlpha` (13) lerp `t_c = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5) & 0xFF`, `out[c] = trunc(t_c·mask/255)`; `..._Multiply` (14) mesmo lerp com stride = maskBpp (param vivo); `compositeOverZeroGPU_setAlphaMaskGPU` (9) `out[c] = trunc(s1[c]·s2·K + 0,5)`, alfa = s2; `compositeOverConstantGPU_setAlphaMaskGPU` (12) lerp para a constante C, alfa = s2; `compositeOverZeroGPU` (9) e `compositeOverConstantGPU` (12) iguais mas **alfa 0xFF** (C136); `compositeGPU_kernel` (11) `out[c] = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5)`, sem `& 0xFF`, sem máscara. **A leitura "clamp 255" da 66 está refutada:** não há instrução de clamp no SASS. **C135: o `straightToPremultipliedColor` usa −K (`0xbb808080`, seção `.nv.constant2` em 0x4c60)** — `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)`; a máscara é uma transparência (0 = opaco). O `premultipliedToStraightColor` usa `.nv.constant2` = [`0x01ffffff`, `−1.0f`, `−0.0f`] e divide por `MUFU.RCP` + Newton: `out[c] = premult[c]·255/alfa`. **Vinheta** (`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`, 12 params, `.nv.constant2` = [1.0f, +INF, −0.0f]): escreve uma **máscara de 1 byte/px** — `v = dx²/A + dy²/B < 1` → 0xFF; `v ≥ 1` e `u = dx²/C + dy²/D ≥ 1` → `trunc((1−S)·255)`; na faixa → `t = (u−E)/(1−E)`, `trunc((1−S·t)·255)`. **FastBlur** (`fastBlur_kernel`, 11 params): 1-D separável com pesos float — `out[x] = trunc(Σᵢ w[i]·in[x+i−centro])`, centro `(raio−1)·0,5`, laço desenrolado por 4, clamp nas bordas.
- **P66b — os slots 7/8/9 da vtable do FG (RESOLVIDO):** vtable em `0x180244bb8` lida do arquivo — slots 7/8 = `0x18000fec0` (`xor eax,eax; ret`, retorna sempre 0), slot 9 = `0x180128680` (`NvCVImage_Free` da imagem em nó+0x70, retorna sempre 0).
- **P66c — o `137990` e as entradas +0x00 dos vetores do timer (RESOLVIDO, com 1 pendência):** `137990(bitset*, count, bool)` = setter de faixa estilo `std::vector<bool>` (palavras de 32 bits, cresce via `4d2f0`, encolhe via `135c40`); o construtor `133b20` chama `137990(timer+0x18, 4, 0)` — o bitset nasce com 4 bits zerados. **Vetor +0x1b0 RESOLVIDO (C137):** entradas de 0x18 = {kind int +0x00 (0/2/7), descritor +0x08, flag byte +0x10, extra int +0x14} — provado pelo `137460` e pelo `134470` (só processa kind 2/7 com flag != 0); +0x04 e +0x11..0x13 são padding. **Vetor timer+0x00 PARCIAL (C138):** 4 entradas de 0x10 {qword +0x00, descritor +0x08}; o construtor preenche as 4 com {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas (provável campo reservado/morto); o escritor de um descritor não-nulo em +0x08 não foi localizado — pendência (P67c).
- **P66d — o `88c80` por inteiro (RESOLVIDO):** `0x180088c80..0x18008d055`, 36 call sites, decompile completo em `decompiled_r67c.txt` (3.544 linhas). Portão de tipo: `*(msg+4) > 0x19` → −47. **C132/C133: o `88370` é um find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó 0x28 B, chave +0x1c, valor +0x20, `_Isnil` +0x19), global `DAT_1802c2ce0`, construída pelo inicializador estático `86470` e destruída pelo `226c50` (atexit); retorno 0 → primeiro switch, 1 (árvore vazia) → segunda metade, outro → −1 (`0x18008cf96`). Portão de bits `8d060`. **Primeiro switch:** 0/1/2 → `caseD_0` (`8f150(sessão, msg, 1)`, contadores `+0xbc58`/`+0xbc54`); 3/4/5/7 → `7fc50` + `8f150(sessão, msg, 0)` (tipo 7 habilitando passa pelo `90f60` com código 7; falha → "Action required: " + callback + out==3 → −0x1d5a; contadores `+0xbc58`/`+0xbc50`); 8/9/0xb/0xc/0xd/0xe/0xf/0x11/0x12/0x14/0x15 → `86ea0` + `8f610` (**C131:** tipos {13,14,20,21} habilitando passam pelo `90f60` com **o próprio código do efeito**, out[1] = 1 se 0x14, 2 se 0x15); default → `caseD_6`. **Trava in-flight:** byte em `sessão + tipo*0x268`; segunda mudança em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591) e guarda a msg em `+0x138`. `87ec0` varre os 26 tipos via `88290` (3 = ok, senão −901). **Segundo switch** (slots em `sessão+8+tipo*0x268`): 0/1/2 → `8f100` + contador `+0xbc60` sob mutex `+0xbcb8`; 3/4/5/7 → `8f100` + `90d20`/`90830`; 6 → `577a0` + `90830`/`90d20`; 8/9/0xa/0xc/0xd/0xe/0xf → log `"[CLDCFG] Update video effect secure "` + `86ea0`/`873a0` + `90880` se desligando; 0x10/0x18 → `90880`/`90d70`; 0x16 → só `577a0`; 0x17 → escreve a config "secure" (`+0xe78` = enabled, `+0xe7c` = 6, `+0xe80` = 1, `87440`, `+0xf6a`/`+0xf6b` de `msg[0xf2]`/`msg[0xf3]`, `+0xf70` de `msg+0xf8`); **default (0xb, 0x11, 0x12, 0x14, 0x15, 0x13, 0x19) → −0x28 (−40)**. Epílogo (`LAB_18008ce99`): zera o in-flight, destrói a msg (`874a0`), `23c40(msg+0x70)`, retorna iVar7. Estruturas: estados em `sessão+0x7d60+tipo*0x268`, requisições em `sessão+tipo*0x268` (in-flight +0x00, config atual +0x08, config anterior +0x138, tudo 0x12c B por config).
- **P66e — o campo [6] (30/40) e o ciclo de vida da tabela global (RESOLVIDO):** **C130: o `1df10e` é o thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61) — corrige a 66 ("memcpy"); prova: call em `0x1800012ea` → `0x1801df10e`, bytes `ff 25 e4 a5 04 00`, slot IAT `0x1802296f8`. `1b31f4` = adaptador `atexit` (0 no sucesso, −1 na falha); `226df0` = destrutor da tabela global registrado via `atexit` (free via `1b2e84`, zera begin/end/cap `DAT_1802c2d28`/`30`/`38`); `1250` confirma os literais (VSR {0x14, 0x1000, 3, 0x170, 0x1e}, frame-gen {0x15, 0x2000, 3, 0x190, 0x28}, malloc 0x40, memmove, `atexit(226df0)`); `1b2e48` = malloc, `1b2e84` = free. **O campo [6] não tem nenhum outro leitor no Core** — só o `90f60` (lê [5] e [7]), o `92bc0` (copia o qword [6]|[7] para o registro de não-suportados em `obj+0x7d20`), o `1250` e o `226df0`. A hipótese de bug latente (minTC gravado como qword, lido só o dword alto = 0) continua não provada, mas consistente.
- **P66f — o `14dd90` e os wrappers NvVFX (RESOLVIDO):** `14dd90()` = double-checked locking (flag `DAT_1802c49f0` + mutex `DAT_1802c49a0`, QPC em ns); **sucesso cacheado para sempre, falha NÃO cacheada**; `11dce0("VideoFrameGeneration", &local_78)` e, se handle != 0, `11df80(handle)`; retorno 0 / −12 / status NvCV. **C134: `11dce0`/`11df80` são os wrappers lazy de CreateEffect/DestroyEffect** (init-once `1b39a4`/`1b3944` + ponteiros cacheados `DAT_1802c4508`/`DAT_1802c4518`, estados `DAT_1802c4510`/`DAT_1802c4520`; nulo → −11 / retorno silencioso; tail-jump para o ponteiro); o `11df80` recebe o handle (o Ghidra mostra 0 args — artefato). Call sites do `11dce0`: `0x18014de46` (`14dd90`), `0x180150b3f` (`150ae0`, create do FG), `0x180158283` (com `"GreenScreen"`); strings em `.rdata`: `0x180244c30` = `"VideoFrameGeneration"`, `0x180244b80` = `"GreenScreen"`.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C130 (`1df10e` é o thunk do `memmove` — corrige a 66); C131 (o 2º call site do `90f60` passa o próprio código do efeito ∈ {13,14,20,21} — corrige a 66); C132 (o `88370` é um find-or-insert numa árvore rubro-negra, não um portão — refuta a 55); C133 (o retorno do `88370` decide o caminho do `88c80`: 0 = primeiro switch, 1 = segunda metade, outro = −1); C134 (`11dce0`/`11df80` são os wrappers lazy de Create/DestroyEffect; o `11df80` recebe o handle); C135 (o `straightToPremultipliedColor` usa −K — a máscara é uma transparência); C136 (as variantes plain do `compositeOverZero`/`compositeOverConstant` escrevem alfa 0xFF, só as setAlphaMask escrevem alfa = s2); C137 (as entradas do vetor +0x1b0 são {kind, descritor, flag, extra}); C138 (o vetor timer+0x00 nasce com 4 entradas {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 68:** P67a (o `91840` — a função de 0xcc4 B chamada pelo `7fc50` com a árvore — e quem escreve valores não-nulos nos nós da árvore de tipos, o `88470` e o populador `2dab0`); P67b (os lançadores da vinheta e do fastBlur: o 2º param `uchar` da vinheta vs o stride de linha, e a origem do array de pesos float + os 3 uints do fastBlur); P67c (o escritor de um descritor não-nulo no vetor timer+0x00); P67d (os helpers do segundo switch do `88c80` por dentro — `90d70`, `90880`, `90d20`, `90830` — e o `87ec0`/`74ba0`/`74030`); P67e (os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro); P67f (os casos-limite da divisão do `premultipliedToStraightColor` e a sequência exata de saturação float→uint; os slots 10/13/14 da vtable do FG); P67g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 376–390 (§5 do MAPEAMENTO) / 362–376 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (390 = 376 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA67.md`.

### 7.69 Rodada 68 (2026-12-05). Itens 377–391 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P67a — o `91840`, o `88470` e o populador `2dab0` (RESOLVIDO, com 1 correção à 67):** o `91840` (`0x180091840..0x180092b04`, 0x12c4 B) é o **carregador do `global_config.json`**: caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json` (+ o caminho `global_config.bin`), parse JSON (nlohmann), chave `"effect_processor_type"`, popula 3 mapas no struct global `DAT_1802c2ce0`. **C139: a 67 errou o chamador e o tamanho** — único call site `0x180086453`, dentro do **construtor da sessão `7fce0`** (`0x18007fce0..0x180086462`, ~0xbe1a B; sentinelas 0xffffffff; mutexes +0xbc68/+0xbcb8/+0xbd10/+0xbd60; único call site em `0x18001f6e7`, dentro do `1f0a0` — o mesmo da C93), e NÃO do `7fc50` (copy-assign de msg, 8 B + 4×0x130 B = 0x4c8 B). O `88370` confirmado por disassembly (árvore vazia → 1 sem inserir; achou → valor em +0x20; não achou → malloc 0x28, chave +0x1c, **valor = 0**, insert, retorna 0). O `88470(tree, keys[], count)` aloca `4×count` bytes e, por chave, busca na árvore 2 (se achou → `88370(tree1, valor)`; se não achou → log `"The processor type of the effect: <key> is not declared in the config. Setting default processor type | "` e out[i] = 1). O `2dab0(obj, out)` (0x50 B): out nulo → −41; senão out = {`*(obj+0x31f0)` chaves, `*(obj+0x31f8)` count, `88470(...)`}; único chamador via tail-jump em `0x180059362`, no despachante `592b0` (switch de dois níveis, chave [27,85], 11 blocos; **chave 48 → `2dab0`**; 11 call sites, todos na `92f0`). **Ninguém escreve valor não-nulo nos nós da árvore de tipos:** todos os inserts escrevem 0; o insert da árvore 1 pelo `91840` usa como valor o conteúdo da árvore 4, que é **memória malloc não-inicializada, nunca escrita** (`906c0` não zera) — o caminho "outro → −1" do `88c80` (C133) é, na prática, morto/indefinido.
- **P67b — lançadores da vinheta e do fastBlur (RESOLVIDO, com 2 correções à 61/62):** mapa stub→kernel provado pelos nomes de registro (`__cudaRegisterFunction` = `19f570`): os 15 kernels do compositor confirmados exatamente como a 65 mapeou por aridade (registro `1567e0`; `de4e0` 2 calls frame_rotate; `ece10` 49 calls YUV→RGB; `171ed0` 1 fastBlur; `172510` 1 vinheta; 68 chamadores de `19da70`). `172370` = stub do `fastBlur_kernel` (11 params, `DAT_1802c4e08`); `172810` = stub da vinheta (12 params, `DAT_1802c4e30`). **C140: a 61/62 atribuiu o `172810` ao frame_rotate e o `1725a0` a "deslocamento elíptico / AutoFrame" — errado**; frame_rotate tem `de780`→`RotateHalfTurnKernel` e `de8a0`→`RotateQuarterTurnKernel` (via `de4e0`); o `1725a0` é o **despachante da vinheta**. Despachante `1725a0`: guardas (byte descDst+0x17 != 0 → −1), grade `((w+15)>>4,(h+15)>>4,1)`, bloco 16×16×1, args (out, stride, h, w, S, cx, cy, A=(w·f7·0.5)², B=(h·f7·0.5)², C=(w·(f7+f8)·0.5)², D=(h·(f7+f8)·0.5)², E=(f7/(f7+f8))²); **o 2º param `uchar` vs stride está resolvido**: o slot do ABI tem 4 bytes e o chamador escreve o pitch (dword) ali. Chamador `16a1f0`: guardas (pixels nulos → −3; dims diferentes → −16), `13ce60(nó)`, `15f230` (4 floats do FaceTrack) → offx/offy em nó+0x320/+0x324 — **a vinheta é centrada na face**; S = 1.0f, f7 = `1.0 − (nó+0x318/10.0)·4.5`, f8 = `((1.0 − nó+0x318)/5.0 + 0.2)·3.0` (nó+0x318 = provável strength, não rastreado até a config). Despachante do blur `171f60`: layout do descritor confirmado (+0x00 w, +0x04 h, +0x08 pitch, +0x0c format, +0x10 compType, +0x16 canais 3/4, +0x17 flag=0, +0x20 pixels); guardas → −9; blur → transpose NPP (`171dd0` C4 / `171cd0` C3) → blur → transpose; erro de lançamento −1209. **C141: o erro de transposição é −1999 (`0xfffff831`), não −1255** (o hex estava certo, o decimal errado). Stub `172370`: 11 params, os 3 uints são **(0, 0, canais)**; os pesos vêm do chamador `15bbd0` (nó+0x138, float* por nó, checado contra o ponteiro de entrada → −12 se diferente), kernelSize `2·round(|sigma|)+1` (sigma = `*(nó+0x130)`); o `15bbd0` não tem call sites diretos (vtable/ponteiro) — quem aloca/preenche os pesos ficou como micro-pendência. Tensão anotada: pixels do descritor em +0x20 aqui vs +0x38 na C128 (o rbx da C128 pode ser outra struct).
- **P67c — o escritor do descritor no timer+0x00 (PENDENTE — busca documentada):** o timer é um **singleton global** `DAT_1802c4620` (static com `_Init_thread_header(&DAT_1802c48f0)` + `atexit(LAB_1802277c0)`, getter `125b70()`). Varridos e descartados: construtor `133b20` (zera), `133980` (só cresce, só do construtor), `134470` (só lê; retorna `0x22` = 34 em erro, 0 em sucesso; lê entradas 0–2 em +0x08/+0x18/+0x28, fallback `timer+0x1a8`), `134830` (só despacha para `1562f0`/`155db0`; único chamador `144a90`), `134a90`/`134a10` (descs próprios +0xb8/+0xf8), `1389b0` (só destrói o evento em +0x1c8), `137880` (libera — e **prova que a entrada +0x08 é um desc alocado no heap**: `NvCVImage_Free` + `free`), `125b70` (getter), `125670` (executor do pós-processo → `134830` com as 3 superfícies do nó +0xf8/+0x100/+0x108 e bindings +0x110), `12d360` (laço de quadro do FG, único chamador do `134470`; catch-up do BG com cap de 100 iterações e log `"BG pull stalled: current_bg_idx_pull_=... target=... last_status=...; abandoning catch-up for this FG frame"`), `13bbc0` (fábrica de nós). O `11d440` tem 98 call sites em 37 funções — candidatos da 69: `13d790` (7 calls, 1.135 linhas, offline), `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, `126460` (reconcile).
- **P67d — helpers do segundo switch do `88c80` (RESOLVIDO, com 1 correção):** os 4 helpers são só inc/dec thread-safe de 2 contadores: `90d70`/`90880` = `sessão+0xbd0c`++/−− (mutex +0xbd60); `90d20`/`90830` = `sessão+0xbc5c`++/−− (mutex +0xbc68). `87ec0(sessão, msg)`: varre os 26 tipos, OR o bit de `88290(sessão, tipo)` na máscara, ajusta com o bit da própria msg, chama `74ba0`: 3 → 0, senão → −901. **C142: o mapa do `88290` é o da jump-table em `0x180088308` (23 entradas), não a ordem dos blocos `mov $imm`** — 0→0x20000, 1→0x40000, 2→0, 3→0x4000, 4→0x8000, 5→0, 6→0x400000, 7→0x10000, 8→0x2, 9→0x4, 10→0x400, 11→0, 12→0x8, 13→0x10, 14→0x20, 15→0x40, 16→0x80000, 17–21→0, 22→0x100000; o `88290` **concorda** com o `8d060` em 8→0x2 (EC), 9→0x4 (BGBlur) e 10→0x400 (ASL); a única divergência é o tipo 11 (0x200 no `8d060`, 0 aqui). Nuance C68: o `88290` não é uma função própria no `.pdata` — vive dentro do intervalo da `87ec0` (`0x180087ec0..0x180088370`). `74ba0` converte a máscara num vetor de bits setados (bits 1..24; o bit 0 é pulado) e chama `74030` — um **resolvedor de ordem de dependência** por faixas ([0x4000,0x10000) → `23060` e recomeça; [0x400000,0x1000000) → `23060` + flag; [0x80000,0x200000) → `23060` + `746b0(ctx, vec, 1)`; cadeia de portões `747d0` com bits 0x20, 0x10, 4, 8, 0x200, 0x200000, 0x10000, 0x4000, 0x8000, 0x400, 2 e `746b0(ctx, vec, 1|2)`); retorna 3 no passo completo, 1 em saída antecipada. `23060`/`746b0`/`747d0`/`73ec0` não foram lidos por dentro — ângulo da 69.
- **P67e — init-once e wrappers lazy NvVFX (RESOLVIDO):** `1b39a4` (begin: `EnterCriticalSection(&DAT_1802daea0)`; `*state==0` → −1 e assume; `*state==-1` → `Sleep(100)` e re-checa; senão registra a geração no TLS offset 0xa000) e `1b3944` (complete: `DAT_1802ad714`++ (geração global), `*state = nova geração`, registro no TLS, `LeaveCriticalSection`, tail-jump para `1b3a0c` — helper do CRT, não lido por dentro). **Dois mecanismos lazy convivem no Core:** CS+geração+TLS para os wrappers **NvVFX** (loader `11cac0` → `11cb30` → `NvVideoEffects.dll`) e `_Init_thread_header` do MSVC para os wrappers **NvCVImage** (loader `11c650` → `11c6c0` → `NVCVImage.dll`). O carregador `11cb30`: `GetEnvironmentVariableW("NV_VIDEO_EFFECTS_PATH")` — se for `"USE_APP_PATH"`, usa o diretório do próprio app; senão `GetEnvironmentVariableW("ProgramFiles")` + formato `"%s\NVIDIA Corporation\NVIDIA Video Effects\"` → `SetDllDirectoryW` (logs `"Setting the dll directory for nvvfx succeeded."` / `"Setting the dll directory for nvvfx has failed with the message "`) → `PathAppendW` com `"\NvVideoEffects.dll"` → `11a650` (verifica o arquivo: `GetFileAttributesW`/`CreateFileW`; falha loga `"An error occured while loading nvvfx dll. Error= "` — typo da NVIDIA). **Falha cacheada:** DLL ausente → handle 0 → ponteiros nulos → wrappers retornam **−11 para sempre, sem nova tentativa**. Inventário: 9 wrappers NvCVImage (`11d440` Alloc, `11d530` Composite, `11d600` Create, `11d6f0` Dealloc, `11d780` Destroy, `11d810` InitView, `11d8e0` Realloc, `11d9d0` Transfer, `11daa0` TransferRect) + 8 NvVFX (`11dce0` CreateEffect, `11dd90` CudaStreamCreate, `11de30` CudaStreamDestroy, `11e170` Load, `11e220` Run, `11e2d0` SetCudaStream, `11e450` SetImage, `11e750` **SetU** — o nome da proc é `NvVFX_SetU`, não "SetU32") + pequenos (DestroyEffect, DeallocateState, GetU, GetVersion, SetF, SetObject, SetString, SetStateObjectHandleArray, AllocateState). Pares extras sem atribuição: `DAT_1802c45a8`/`45b0`, `DAT_1802c4558`/`4560`, `DAT_1802c45e8`/`45f0` — micro-pendência da 69.
- **P67f — casos-limite da divisão do `premultipliedToStraightColor` e slots 10/13/14 da vtable do FG (RESOLVIDO):** SASS (`~/.cache/bc67/sass/composite.sass`, linhas 93–200): alfa **0 → (128,128,128)** (cinza médio, desvio `.L_x_2`, sem divisão); recíproco `MUFU.RCP` + **1 iteração de Newton** (erro ~2⁻²³), com slowpath `rcp_rn` para alfas minúsculos (constante 2⁶⁴); por canal: `out = min(trunc((c·255 + a·0,5)·(1/a)), 255)` — **round-half-up** (viés `+a·0,5`) com **clamp superior a 255 por `FMNMX`** (a leitura "não há clamp no SASS" da 67 valia para os `composite*`, não para este kernel). Verificação em Python (65.280 pares): difere do `round()` bancário em 301 casos — exatamente os empates .5, onde o kernel arredonda para cima. Slots 10/13/14 da vtable do FG (bytes brutos, fora do `.pdata`): slot 10 (`11030`) retorna 0 (byte), slot 13 (`ff20`) no-op, slot 14 (`129ce0`) copia `*arg2` para `obj+0x14` e retorna 0. **Vtable do FG completa por slot.**
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C139 (o `91840` é chamado pelo construtor da sessão `7fce0`, não pelo `7fc50`; tamanho 0x12c4 B, não 0xcc4 B); C140 (o `172810` é o stub da vinheta, não do frame_rotate; o `1725a0` é o despachante da vinheta — corrige a 61/62); C141 (o erro de transposição é −1999, não −1255 — corrige a 61/62); C142 (o mapa tipo→bit do `88290` é o da jump-table `0x180088308`, não a ordem dos blocos `mov $imm`; o `88290` concorda com o `8d060` em 8/9/10).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 69:** P68a (o escritor do timer+0x00 — `13d790`, `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, `126460`); P68b (os helpers `23060`/`746b0`/`747d0`/`73ec0` do resolvedor de ordem do `74030`); P68c (o construtor do nó de BG blur que preenche `+0x138` — os pesos do fastBlur — e o nó+0x318 da vinheta até a config); P68d (os wrappers NvVFX pequenos: atribuição dos pares estado/cache restantes, o loader `11c6c0`, o `1b3a0c`); P68e (a tensão C128: pixels do descritor em +0x20 vs +0x38); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 391–405 (§5 do MAPEAMENTO) / 377–391 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (405 = 391 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA68.md`.

### 7.70 Rodada 69 (2026-12-05). Itens 392–406 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P68a — o escritor do vetor timer+0x00 (RESOLVIDO, com 1 correção à 67):** o escritor é o **`135e30(timer, lista)`**, chamado **uma só vez, pelo reconcile `126460`** (call em `0x180126a8d`). Por nó de uma `std::list` (kind em `+0x18`, desc devolvido em `+0x20`): guarda timer não pronto (+0x1d0 == 0) → 2; kind > 3 → log `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` + 1; senão desc = `*(begin + kind*0x10 + 8)` — se vazio ou sem pixels, aloca desc novo (malloc 0x40 + `11d440` com zeros), **escreve o kind em entry+0x00 e o desc em entry+0x08**, depois `11d440(desc, w, h, formato, 1, 0, 1, 1)` com w/h do desc em timer+0x38 e **formato = 2 (NVCV_A) se kind 0, 5 (NVCV_BGR) se kind 1–3** (U8, chunky, GPU, alinhamento 1; falha → `"Failed to initialize GPU memory for output layer <kind>"` + 2); seta o bit do kind no bitset (timer+0x18). Retorna 0 em sucesso. **C146: o +0x00 do vetor NÃO é morto — o `135e30` escreve o kind ali (corrige a 67, C138).** O `136910(timer, dims)` inicializa os 4 descs próprios (+0x38/+0x78/+0xb8/+0xf8, BGRA/7, fill preto `0xff000000` no +0x38 via `1052e0`) e cria a stream (`11dd90`); chamadores `126460` ×2 e `137c10`. O `137c10(timer, dims)` é o **retarget do compositor**: dims inválidas → log + **0x14 (20)**; se não pronto/sem stream → `136910`; senão realoca os descs próprios e **chama `137880` (libera o vetor timer+0x00)** — o próximo reconcile o recria via `135e30`. O `126460(sessão, bool)` (reconcile fresh): QPC no início; timer = `125b70()`; se +0x108==0 → `136910` + `1377c0`; `123c50`; monta a lista de camadas + o vetor de entradas de 5 qwords; `135e30`; `137460` ou `1376b0`; `134a90`. Chamadores (3): `122460`, `126390`, `128fb0` (offline). **C144: o `13d790` é o segundo construtor do FaceTrack (o do caminho offline, via `13fc00` ← `128fb0`), não "o construtor do 'Upscale'" (corrige a 49)** — o "'Upscale'" é o sub-objeto em +0x4c8. O `13cb20` é o **slot 11 da vtable do Relighting** (`NvMaxine_EFFECT_STUDIO_RELIGHTING`): copia um desc para +0xb0..+0xec sob o mutex +0x2a8. O `13ed00` é um inicializador de struct de ~0x148 B (2 descs, int 22 em +0x144), chamado de `13fc00`/`141e80`/`142390`.
- **P68b — os helpers do resolvedor de ordem (RESOLVIDO):** `23060(vec)` = free do vetor. `746b0(ctx, vec, flag)` = "algum valor na faixa do flag?" — 1→[2, 0x2000], 2→[0x4000, 0x10000], 3→[0x20000, 0x40000], 4→[0x80000, 0x200000], 5→[0x400000, 0x1000000]; 1/0. `747d0(ctx, vec, bit)` = "o valor exato `bit` está no vetor?"; 1/0. `73ec0()` = getter do singleton de contexto `DAT_1802c2ca8` (`_Init_thread_header` + `atexit(226b40)`). Os três helpers **consomem o vetor** (liberam sempre) e o ctx não é usado por eles.
- **P68c — o construtor do blur, os pesos gaussianos e o set-params da vinheta (RESOLVIDO, com 3 correções):** o construtor do nó de BG blur é o **`1397b0`**: vtable `NvMaxineBlur`, **sigma default 10.0f (+0x130)**, +0x134 = 0.5f, **pesos +0x138 = NULL**, 6 descs zerados (+0x148/+0x188/+0x1c8/+0x208/+0x248/+0x288) e sub-objeto Resize em +0x2c8. O set-params do blur (`13cc50`, slot 3): strength −1.0 (sentinela) → +0x134 = 0.5 e sigma fica 10.0; senão **sigma = clamp(strength, 0, 1)·14 + 1**; invalida (+0x10 = 0) — confirma a 32. Os pesos são construídos sob demanda pelo **`15b4d0(nó, sigma)`** no primeiro quadro: **N = 2·(int)(ceilf(σ)+0.5)+1** taps; **σ_eff = 0.3·(round−1)+0.8**; **w[i] = exp(−0.5·(i/σ_eff)²)/(σ_eff·2π)**, normalizado para soma 1; **cudaMalloc em +0x138 (ponteiro de DEVICE) + cudaMemcpy H2D**; o array de host é liberado. **C145: +0x138 é um ponteiro de device, não um float* de host (corrige a 68).** O runner `15bbd0`: guardas −6/−3/−16; lazy-init aloca os descs de trabalho **downscaled (h' = 180, w' = w·180.0/h)** e os transpostos; **C143: o −12 é pesos == NULL** (`xor %esi,%esi` em `0x18015bc5b` antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1` — corrige a 68); **C147: o kernelSize usa ceilf(σ), não round(|σ|)** (corrige a 68); dois caminhos (+0x440==0: `171f60` direto; !=0: `156660` + `171f60` + `156540`); o nome de exibição do blur é **"Alpha mask aware blur"**. O set-params da vinheta (`13cd50`, slot 3; não está no `.pdata`): +0x2c→+0x314 (default **0.6625f**), +0x30→+0x318 strength (default 1.0f), +0x34→+0x31c (default 0.75f), +0x38 byte→+0x310 faceTracking; sentinela −1.0f em todos; invalida (+0x10 = 0); a fábrica `13bbc0` já inicializa os mesmos defaults. A vtable dos nós por slot: 0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = corpo do destrutor/limpeza, 6 = execute, 9 = reset, 10 = `11030`; o slot 2 copia o struct de stream de 48 B e mapeia erro CUDA **2→−1002, 0x65→−1003, resto→−1999**. O executor do Resize é o `15a790` (slot 6 da vtable `0x180247488`): ROIs inválidas → −8, ROIs customizadas → log + −2, dims iguais → `11d9d0`, senão NPP resize por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C143 (o −12 do `15bbd0` é pesos == NULL — corrige a 68); C144 (o `13d790` é o construtor do FaceTrack offline — corrige a 49); C145 (o +0x138 é um ponteiro de device — corrige a 68); C146 (o +0x00 do vetor timer+0x00 é o kind, não morto — corrige a 67, C138); C147 (o kernelSize usa ceilf(σ) — corrige a 68).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 71:** P70a (o call site do slot 11 do blur com o desc da máscara — os 5 sites `0xb0000`); P70b (o `123c50` por dentro, a parte da vinheta kind 17); P70c (os slots 2/6 do NvMaxineAIGS — `158620`/`159af0` — e o que o +0x188 dele alimenta); P70d (os helpers `04cbc0` e `11e810` do loader); P70e (o `14c1b0` — o "set node parameters" — por dentro); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 421–435 (§5 do MAPEAMENTO) / 407–421 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (435 = 421 + 14).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`.

### 7.71 Rodada 70 (2026-12-05). Itens 407–421 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P69a — o +0x314 da vinheta (RESOLVIDO: parâmetro morto no render):** só dois leitores no Core inteiro — o setter `13cd50` (slot 3, escreve de params+0x2c, default 0.6625f, sentinela −1.0f) e o getter `13cab0` (slot 4 da vtable da vinheta, fora do `.pdata` como o `13cd50`; copia nó+0x314→params+0x2c, nó+0x318→params+0x30, nó+0x31c→params+0x34; retorna 0). Irmãos: `13ca90` (+0x1c8→params+4), `13caa0` (+0x1a8→params+0x3c). O execute `16a1f0` → despachante `1725a0` nunca lê +0x314; f7/f8 derivam só de +0x318 (strength). Ou seja: +0x314 é armazenado e devolvido pelo get-params, nunca consumido pelo kernel — provável campo legado de config. Os outros hits de `0x314` são outra struct: a função `10bb90` (`0x18010bb90..0x18010c82c`) é **áudio NvAFX** (Studio Voice / BNR / REC): +0x314 (int) = último mic profile aplicado, +0x318 (byte) = flag "profile aplicado", +0x2c4 (int) = mic profile id (faixa −1..5, −1 = NONE/passthrough), +0x2b4/+0x2b8 floats = intensity_ratio, +0x308/+0x30c/+0x310 = últimos valores aplicados, +0x2c0 int escolhe o nome ("spkr" se 1); strings `"NvAFX_SetU32 NVAFX_PARAM_MIC_PROFILE_ID"`, `"Setting Studio Voice mic profile of "`, `"Setting REC strength of "`, `"Setting BNR strength of "`, `"Setting BNR + REC strength of "`, `"NvAFX_SetBool NVAFX_PARAM_USE_LEGACY_INTENSITY_RATIO is failing. Status = "`. `0x18009f042` é constante não relacionada; `0x1800819c0` é offset 0x3148.
- **P69b — o struct de params da vinheta: do case 0xf ao slot 3 (RESOLVIDO):** o case 0xf do `39f20` só põe strength (quantizado `round(x·1000)/1000`) + faceTracking no JSON; o tradutor é o `123c50` (**C150: "convert effect parameters"**, chamado pelo reconcile `126460` em `0x180126535` e pelo update-params `129510` em `0x1801298ba`); e o setter `13cd50` aplica os defaults por **sentinela −1.0f** (qualquer campo −1 vira 0.6625 / 1.0 / 0.75 — valores verificados nos bytes do DLL: `DAT_18023208c` = −1.0f, `DAT_180247af0` = 0.6625f, `DAT_180232038` = 1.0f, `DAT_180247af4` = 0.75f). Logo +0x2c/+0x34 ficam sempre nos defaults no caminho offline. O `123c50` (1.039 linhas, stack 998.117 B) faz lookups por hash de kind no mapa (kind 5 = ARF `0x2d401a55eec16520`, kind 3 = RSZ `0xed202287f403d086` — FNV-1a verificados em Python) e não referencia as constantes de default — os defaults são aplicados pelo setter. O `129510` (update-params ao vivo, `0x180129510..0x180129cd2`): loga "Setting effect parameters for N effects"; guardas +0x100==0 → "reason=basic-not-initialized", +0x58==0 → "reason=null-node-manager" + 2; por entrada 0x2c0 copia para o mapa retido (+0x130, via `11fce0`) e loga "Updated parameters for effect <id>"; `123c50` (erro → "Failed to convert effect parameters while updating node parameters"); percorre a lista em +0xa8 com **FNV-1a explícito no decompile** (base `0xcbf29ce484222325`, primo `0x100000001b3`, bucket `& *(param_1+0x160)`), chama `1285a0` + `120220`; checa presets via `144bf0` ("reason=missing-preset"); chama `14c1b0(*(param_1+0x58), &struct 0x30 B de +0x188..+0x1b4, param_1+0x60)` — "Failed to set node parameters with error <código>" em erro, 0 em sucesso. Cadeia ao vivo: entrada 0x2c0 → mapa retido → `123c50` → `14c1b0`.
- **P69c — os helpers `156660`/`156540` do runner do blur (RESOLVIDO, com o escritor do +0x140 e 1 pendência):** `156660(src, mid, dst, stream)` (subida RGB→RGBA com máscara): validação — src formato 4→dst 6 ou 5→dst 7; compType == 1 (U8); src numComponents (+0x16) 3, dst 4; w/h iguais; mid pixelBytes (+0x14) == 1; gpuMem (+0x18) == 1 (GPU); planar (+0x17) == 0 (chunky); falha → **−9**; grade ((w+15)>>4,(h+15)>>4,1), bloco (16,16,1); `19f460(grid, block, 0)`; kernel stub `1580c0`; `19e3c0()`; retorno 0 ou **−1209**. **Achado fino: o 4º arg (stream, r9, vindo de nó+0x448) é MORTO — nunca lido; o `19f460` recebe 0 — o up-converter lança no stream default.** `156540(src, dst, stream)` (descida RGBA→RGB): src 6→dst 4 ou 7→dst 5; src canais 4, dst 3; mesmas validações; `19f460(grid, block, stream)` (aqui a stream VAI); stub `157d60`; mesmo erro. Chamadas no runner `15bbd0`: `156660(src=nó+0x50, *(nó+0x140), nó+0x148, stream)` em `0x18015cc53` (dst = `lea 0x148(%rdi)` em `0x18015cc38`); `156540(nó+0x188, dst=nó+0x58, stream)` em `0x18015cd3c`. **C151: `19f460` = `cudaConfigureCall` (push da config grid/block/stream via TLS do runtime CUDA: `1b2660` pega o estado, `1b2540` empilha configs de 0x38 B com contador em +0x78) e `19e3c0` = `cudaPeekAtLastError` (string no corpo; chama `19f260()`).** O escritor do desc da máscara (blur +0x140) é o **slot 11 da vtable do blur (`13cb10`)** — `mov %rdx,0x140(%rcx); xor %eax,%eax; ret` — com o slot 13 (`13c9a0`) como clear; o ctor só zera; fábrica, slot-2 `15b9c0`, set-params `13cc50`, pesos `15b4d0`, criador `140410`, runner, executor `1478c0`, binding `147700` e rebind `147f70` não tocam +0x140 (grep exaustivo). O slot 11 é um "set auxiliary data" polimórfico: os dois únicos call sites diretos de `call *0x58(%rax)` são de outros nós — a telemetria (`49570`: lê `eventsUrl`/`feedbacksUrl`/`feedbackAttachmentsUrl`, trava o mutex em +0xf7a8, chama o slot 11 do nó em +0xf7a0; "Telemetry endpoints set successfully"/"could not be set") e um nó de áudio (`NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`, `9edd0`, nó em rdi+0xb8). **Pendência: o call site exato que invoca o slot 11 do blur com o desc da máscara** — os 5 sites que carregam o slot 11 (`mov 0x58(%rax),%r8/%rdi` em `0x1800b0f99`, `0x1800b2897`, `0x1800b2c0c`, `0x1800b5183`, `0x1800b534f`, após `09d460`). Vtables completas por slot (bytes brutos do DLL + RTTI): **NvMaxineBlur** (`0x180247520`, `.?AVNvMaxineBlur@@`, nome `"NvMaxine_NPP_BLUR"`): 0=`13b4a0`, 1=`00fec0`, 2=`15b9c0`, 3=`13cc50`, 4=`13ca80` (get: `*(params+4) = *(nó+0x134)` — a força), 5=`15b450`, 6=`15bbd0`, 7=`00fec0`, 8=`00fec0`, 9=`15bb40`, 10=`011030`, 11=`13cb10` (set +0x140), 12=`13cdd0` (set +0x440 Resize + invalida), 13=`13c9a0` (clear +0x140), 14=`129ce0` (set +0x14). **NvMaxineVignette** (`0x180247950`, `.?AVNvMaxineVignette@@`): 0=`13bb60`, 1=`16a000`, 2=`16a070`, 3=`13cd50`, 4=`13cab0` (get-params), 5=`16a050`, 6=`16a1f0`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`. **NvMaxineAIGS** (`0x180247408`, `.?AVNvMaxineAIGS@@`): 0=`13b440`, 1=`158220`, 2=`158620`, 3=`13cc40` (set: `*(nó+0x1d8) = *(params+1)` — um byte), 4=`13ca70` (get: `*(params+1) = *(nó+0x1d8)`), 5=`158570`, 6=`159af0`, 7=`00fec0`, 8=`00fec0`, 9=`159760`, 10=`011030`, 11=`13cb00` (set +0x188), 12=`13cdc0` (set +0x190, sem invalidar), 13=`13c980` (clear +0x188), 14=`129ce0`. O Resize embutido: `15a670` = slot 2 (stream em +0x18 E +0x140 do Resize — blur+0x408 — props em +0x148..+0x164; erro 2→−1002, 0x65→−1003, resto→−1999) e `15a790` = slot 6 (ROIs inválidas → −8, ROIs customizadas → log + −2, dims iguais → `11d9d0`, senão NPP por formato 5→`171a10`, 7→`171b70`, 2→`1718b0`; passa o +0x140 do Resize como 4º arg).
- **P69d — wrappers NvVFX, loader `11c6c0`, `1b3a0c`, import `0x180229e70` (RESOLVIDO):** `11ded0` = wrapper `NvVFX_DeallocateState` (par `DAT_1802c45f0`/`45e8`, nulo → −11, tail-call 2 args); `11e170` = wrapper `NvVFX_Load` (par `DAT_1802c45b0`/`45a8`, nulo → −11, senão `SetDllDirectoryW(&DAT_1802c4030)` antes do tail-call 1 arg); `11e510` = wrapper `NvVFX_SetObject` (par `DAT_1802c4560`/`4558`, 3 args, nulo → −11). O loader `11c6c0` (NVCVImage.dll, `0x18011c6c0..0x18011cab9`): `130a30()` + `04cbc0()` (diretório do app; se não vazio → `local_438`); se vazio → `GetEnvironmentVariableW("NV_VIDEO_EFFECTS_PATH")`; se == `"USE_APP_PATH"` (13 wchars incl. NUL, loop em `0x18011c790`) → **PULA o `SetDllDirectoryW`, `local_438` fica vazio, global `DAT_1802c4250` = ""** (o DLL carrega do diretório do app pelo search padrão); senão `GetEnvironmentVariableW("ProgramFiles")` + `11e810` formata `"%s\NVIDIA Corporation\NVIDIA Video Effects\"` → `local_438` → `SetDllDirectoryW` (import `0x229280`; falha → `GetLastError` `0x2291a8`, retorno ignorado); em qualquer caso `DAT_1802c4250` = `local_438` (0x104 wchars); `PathAppendW("\NVCVImage.dll")` + `11a650`; falha → log `"An error occured while loading NVCVImage dll. Error = "` (mesmo typo "occured" do loader nvvfx). `130a30` = getter do buffer estático `DAT_1802ac400` (`_Init_thread_header(&DAT_1802c4978)` + `atexit(DAT_180227990)`, TLS offset 0xa000). `1b3a0c` = **`_Init_thread_notify`** (CRT): se `DAT_1802daed0` (WakeAllConditionVariable) != 0 → chama-o com `&DAT_1802dae90`; senão `SetEvent` + `ResetEvent` (`DAT_1802dae98`). Cluster CRT (`0x1801b381c..0x1801b3ab3`): `1b381c` inicializador (`InitializeCriticalSectionAndSpinCount(&DAT_1802daea0, 0xfa0)`; `GetModuleHandleW("api-ms-win-core-synch-l1-2-0.dll")` com fallback `"kernel32.dll"`; `GetProcAddress` `"SleepConditionVariableCS"`→`DAT_1802daec8`, `"WakeAllConditionVariable"`→`DAT_1802daed0`; senão `CreateEventW`→`DAT_1802dae98`; `atexit(1b38ec)`); `1b38ec` destrutor; `1b3914` reset; `1b3944` complete (geração `++DAT_1802ad714`, `*state=gen`, TLS `gs:0x58`, slot `DAT_1802daed8`, offset 0xa000); `1b39a4` begin (0→−1 assume; −1→espera via `1b3a50(100)`); `1b3a50(ms)` espera (`SleepConditionVariableCS` ou `LeaveCS` + `WaitForSingleObjectEx` + `EnterCS`). É a implementação CRT de condition variable com fallback a evento. **O `0x180229e70` NÃO é import:** qword em `.rdata` (nenhum descritor de import o cobre — pdh FT termina em 0x229e30, wevtapi em 0x229e60), valor `0x1802162d0`, stub de 2 bytes `jmp *%rax`, usado por ~962 referências como alvo de tail-call indireto com o alvo real em RAX. Imports verificados com parser PE próprio (OFT): 0x229228=SetEvent, 0x2291b0=ResetEvent, 0x229498=WaitForSingleObjectEx, 0x229490=InitializeCriticalSectionAndSpinCount, 0x2291e0=GetModuleHandleW, 0x2291e8=GetProcAddress, 0x229230=CreateEventW, 0x229218=DeleteCriticalSection, 0x229220=CloseHandle, 0x2293a0/0x2293a8=Enter/LeaveCriticalSection, 0x2296f8=VCRUNTIME140!memmove (confirma C130), 0x229280=SetDllDirectoryW, 0x2291a8=GetLastError, 0x2292e8=GetEnvironmentVariableW (todos KERNEL32, exceto o memmove).
- **P69e — a tensão C128 (RESOLVIDO, com 1 correção):** os reads `136c43`/`137fd3` são sobre o **timer** (timer+0x38 é o primeiro desc embutido; +0x58 = desc+0x20 pixels, +0x40 = desc+0x08 pitch, +0x3c = desc+0x04 h; count = (pitch×h)>>2; stream em timer+0x1c8) — não há contradição com pixels em desc+0x20. Header público `nvCVImage.h` (`NVIDIA-Maxine/Maxine-VFX-SDK`, main, commit `f12bd18929e9065cff4f24cb93ac5f4202dc1c4a`, `nvvfx/include/nvCVImage.h`, lido pelos links da página do GitHub): **+0x38 = `bufferBytes` (unsigned long long)**, struct de 0x40 B (width +0x00, height +0x04, pitch +0x08, pixelFormat +0x0c, componentType +0x10, pixelBytes +0x14, componentBytes +0x15, numComponents +0x16, planar +0x17, gpuMem +0x18, colorspace +0x19, reserved +0x1a, pixels +0x20, deletePtr +0x28, deleteProc +0x30). **C148: o mapa de campos +0x14..+0x18 estava com os nomes trocados (corrige a 68/69)** — +0x14 = **pixelBytes** (não "planar"), +0x15 = componentBytes, +0x16 = numComponents, +0x17 = **planar** (não "flag": 0 = chunky, 1 = planar), +0x18 = **gpuMem** (não um byte misterioso: 0 = CPU, 1 = GPU, 2 = CPU_PINNED), +0x19 = colorspace. Consequência: os testes +0x18==1 são gpuMem==NVCV_GPU; +0x17==0 é planar==NVCV_CHUNKY; o mid +0x14==1 é pixelBytes==1. Formatos confirmados (2 = A, 4 = RGB, 5 = BGR, 6 = RGBA, 7 = BGRA) e memSpace (0/1/2) — concorda com a C147.
- **P69f — o `13ed00` e o grafo de pós-processo (RESOLVIDO, com 1 correção):** o `13ed00(struct, param_2)` inicializa o struct de **0x148 B**: `*+0x00 = param_2`; +0x08/+0x10/+0x18 = vetor de nós; +0x20 = desc (via `11d440` zerado); +0x60 = desc; +0x80 = 0; +0xa0..+0x120 zerados; +0x128.. spec copiada (0x18 B); **+0x140 = byte dirty**; **+0x144 (int) = 0x16 (22) = NONE** (tabela de 23 códigos de 3 letras). Chamadores (3): `13fc00` (offline FaceTrack: malloc 0x148 + `13ed00(...,0)`, acha `"NvMaxine_FACE_TRACK"` via `13cad0` no mapa hash em param_1+0xd0/+0xe8, nó FaceTrack malloc 0x858 + `13d790`, push_back, `13d1a0(..., {1, struct})`, retorna 7 no caminho FaceTrack, 0 senão); `141e80` (malloc 0x148 + `13ed00(...,param_3)`, nós via `140410` por elemento de `*param_4`, push_back; em falha destrói os nós e retorna o erro; em sucesso `*param_2 = struct`, `*(struct+0xa0) = param_5`, copia param_5 para +0x128..+0x140; chamadores `141280` em `0x180141b5f` e `142050` em `0x180142329`); `142390` (malloc 0x148 + `13ed00(...,0)`; `*(struct+0x144) = *param_2` — o id sobrescreve o default 22; `*(struct+0xa0) = *(param_2+2)`; log `1472c0("Created"/"Rebound", id, "post-process",...)`; `*(param_1+0xb0) = struct`). O rebind **`147f70(grafo, outputDesc, nome)`** (`0x180147f70..0x1801484a9`): compara a spec salva (+0x128..+0x140: {flag, w, h, format, compType, planar, gpuMem}) com o desc de saída; `*(grafo+0xa0) = outputDesc`; copia a spec (primeiro int = 1, "spec válida"); `*(grafo+0x140) = (old dirty || changed)`; log `1472c0("Rebound", id, nome, ...)`; se >1 nó E mudou: `11d6f0(grafo+0x20)` + `11d440(grafo+0x20, w, h, format, compType, planar, gpuMem, 1)` — args lidos direto do desc de saída no disassembly (`0x180148116–0x180148145`); erro → log `"Error rebinding node graph temporary image"` (`0x180248038`, 43 chars) + retorno; depois o **chaining**: `*(nó+0x50) = dst do nó anterior` (0 para o primeiro); último nó: `*(nó+0x58) = *(grafo+0xa0)` (o desc de saída); senão `*(nó+0x58) = grafo+0x20` (o desc temp). Chamadores do `147f70` (2): `140670` (`0x180140a14`) e `141280` (`0x18014161a`). **C149: o param_3 do `147f70` é um NvCVImage* (o desc de saída), não um struct de params; o +0xa0 do grafo é o ponteiro do desc de saída; a cópia em +0x128..+0x140 é a spec do desc de saída (corrige a 69).** O executor **`1478c0(manager, nó, quadro)`** (`0x1801478c0..0x180147f6c`): copia o vetor de nós; se é o grafo de pós-processo (`param_2 == *(manager+0xb0)`): checa o count de bindings — `(grafo+0xb0 − grafo+0xa8)/0x18 == (nó+0x10 − nó+0x08)/8`, senão log "Post-process graph binding count ..." + −1; por nó: se é o grafo → `147700(grafo, índice, quadro)`; senão se `param_3 != 0` E índice == 0 E (`+0x13==0` ou `+0x50==0`) → **`nó+0x50 = param_3`** (o quadro); se `*(nó+0x11) != 0` → slot 6 (execute) + `13cdf0(nó)`; erro → log "Post-process graph node failed: selector=<nó+8> err=<código>"; nó nulo → −12. O binding **`147700(grafo, índice, quadro, param_4)`** (`0x180147700..0x1801478b3`, único call site `1478c0` em `0x180147cee`): binding de 0x18 B {descA +0x00, descB +0x08, flag byte +0x10}; exige descA != 0 E `*(descA+0x20) != 0` E (descB == 0 OU `*(descB+0x20) != 0`); flag == 0: se descB != 0 → `nó+0x50 = descB`; senão se índice == 0 E quadro != 0 → `nó+0x50 = quadro`; senão se param_4 != 0 → `nó+0x50 = param_4`; flag != 0: se param_4 != 0 E descB != 0 → `nó+0x50 = descB` + `11d9d0(param_4, descB, 1.0f, *grafo, 0)`; senão → −6; guardas → −12.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C148 (o mapa de campos do NvCVImage +0x14..+0x18 — corrige a 68/69); C149 (o param_3 do `147f70` é o desc de saída — corrige a 69); C150 (o `123c50` é o "convert effect parameters" — identificação nova); C151 (o `19f460` é o `cudaConfigureCall` e o `19e3c0` é o `cudaPeekAtLastError` — identificação nova).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 71:** P70a (o call site do slot 11 do blur com o desc da máscara — os 5 sites `0xb0000`); P70b (o `123c50` por dentro, a parte da vinheta kind 17); P70c (os slots 2/6 do NvMaxineAIGS — `158620`/`159af0` — e o que o +0x188 dele alimenta); P70d (os helpers `04cbc0` e `11e810` do loader); P70e (o `14c1b0` — o "set node parameters" — por dentro); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 421–435 (§5 do MAPEAMENTO) / 407–421 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (435 = 421 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`.

### 7.72 Rodada 71 (2026-12-05). Itens 422–436 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P70a — o call site do slot 11 do blur é o `14d110` (o rewire do grafo), não os 5 sites de áudio (RESOLVIDO):** as 5 funções `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200` são áudio (`[AUDCAP]`/`[AUDREN]`/`[AUDUTL]`) e chamam o slot 11 do singleton de plugin-event `09d460`. O censo completo do slot 11 tem **10 sites diretos `call *0x58(%reg)`** (telemetria, áudio, muxer, streambuf, dois media writers, **três no `14d110`**, thread de captura) + 5 via `mov` do áudio + 1 via campo global. **O `14d110` é o roteador da máscara AIGS**: ordem canônica Denoising → Transfer → GazeRedirection → FaceTrack → Relighting → GreenScreen → Blur; a máscara flui Relighting (+0xb0) → GreenScreen (slot 11 → +0x188) → GreenScreen dst (+0x58) → [Resize com ROI do FaceTrack] → Blur (slot 11 → +0x140), sempre com slot 12 = 1. O `14cad0` aloca o temp do nó a partir da spec de saída do grafo. O +0x440 do blur é o flag "alpha-mask-aware" (C162).
- **P70b — o `123c50` por dentro: a tabela completa JSON id → kind (RESOLVIDO):** 0→22 (NONE), 1→0/2, 2→0/13, 3→0, 4→1, 5/6→6, 7→5, 8→7 (os olhos!), 0xf→17 (vinheta, só cópia + kind 17, com dedup bVar9), 0x12→19, 0x14→frame-gen (probe `14dd90`, que rejeita a combinação inteira se o efeito não estiver disponível). O case 0xf copia o struct de 0x2c0 B inteiro, sem conversão de params.
- **P70c — os slots 2/6 do NvMaxineAIGS (RESOLVIDO):** o init `158620` cria o efeito `"GreenScreen"` (Mode, CudaGraph = 0, CudaStream, ModelDir, AllocateState); o execute `159af0`, com +0x190 e +0x188, vira passthrough e copia a máscara para o dst via `11d9d0` — o +0x188 alimenta a cópia passthrough; sem a máscara, roda o modelo via NvVFX com sync de streams (`13ce60`, eventos CUDA). O `13ce60` é o sync cross-stream (C158). Os 7 wrappers NvVFX restantes foram identificados (C157). O singleton `9d460` é o registro de plugin-event com dois sinks, nunca registrado pelo Core (C159).
- **P70d — os helpers `04cbc0` e `11e810` do loader (RESOLVIDO):** o `04cbc0` é um acessor de 3 bytes (`return obj + 8`, o path do app) e o `11e810` é o formatador swprintf (C160).
- **P70e — o `14c1b0` por dentro (RESOLVIDO):** o "set node parameters" — FNV do kind, FaceTrack recebe o aspect via slot 14, depois slot 3 + slot 4 por nó, e checagem de contagem de presets do pós-processo (C154). **Bônus: o reconcile `126460` termina num dispatch de 3 vias** (`14b770` retarget / `149230` / `146450`), todas com a sequência set → init/retarget → rewire (C163).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C152 (o censo completo do slot 11: 10 sites diretos `call *0x58(%reg)` + 5 via `mov` do áudio + 1 via campo global — estende a 70); C153 (o `14d110` é o rewire do grafo e o roteador da máscara AIGS); C154 (o `14c1b0` é o "set node parameters" — slot 3 + slot 4, FaceTrack com aspect via slot 14, checagem de presets do pós-processo); C155 (o AIGS é o GreenScreen com passthrough por cópia — `11d9d0(+0x188, dst, 1.0, stream)`); C156 (a tabela JSON id → kind do `123c50`); C157 (os 7 wrappers NvVFX restantes: AllocateState, SetU32, SetString, SetImage, SetStateObjectHandleArray, Run, SetCudaStream); C158 (o `13ce60` é o sync cross-stream via eventos CUDA); C159 (o singleton `9d460` é o registro de plugin-event com dois sinks, nunca registrado pelo Core); C160 (o `04cbc0` é o acessor do path narrow do app e o `11e810` é o wrapper de `__stdio_common_vswprintf_s`); C161 (os helpers do grafo `14cad0` / `14dd90` / `160d20` / `128380` / `1209d0` / `13c9c0`); C162 (o +0x440 do blur é o flag "alpha-mask-aware"); C163 (o reconcile `126460` termina em 3 vias: `14b770` / `149230` / `146450`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 72:** P71a (o kind 12 "Transfer"/PFG — quem cria o nó e o que ele faz); P71b (o flag +0x108 do retention — quem o escreve e o que significa); P71c (os vetores +0x20/+0x38 do AIGS — quem os preenche; o construtor do AIGS); P71d (o slot 14 do FaceTrack — o aspect ratio por dentro); P71e (os helpers `1285a0`/`120220` do update-params ao vivo); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 436–450 (§5 do MAPEAMENTO) / 422–436 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (450 = 436 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA71.md`.

### 7.73 Rodada 72 (2026-12-05). Itens 437–451 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P71a — o kind 12 "Transfer"/PFG (RESOLVIDO: é um nó de cópia-ou-resize):** a fábrica `13bbc0` cria o nó por nome (`strcmp`): `"Transfer"` → malloc 0x2f0 B, vtable `NvMaxineTransfer` em `0x1802477a0`, com um **Resize embutido em +0x178** (vtable `0x180247488`, nome `"NvMaxine_NPP_RESIZE"`). O construtor do grafo de pós-processo `143190` cria **dois** Transfers (kinds 12 e 13) entre o GreenScreen e o Blur. O execute `162100` (slot 6): **dims iguais → cópia direta `11d9d0(src, dst, 1.0f, stream)`; dims diferentes → delega ao Resize embutido** (src/dst em Resize+0x50/+0x58 + slot 6 dele). O init `161f80` só inicializa o Resize embutido. O Transfer **não tem slot 11/12** (não recebe máscara) e **não tem mutex em +0x130**. As vtables de Transfer, Resize e AIGS foram lidas por inteiro dos bytes do DLL — os slots 9, 10 e 14 são compartilhados (o 14 genérico `129ce0` é um só store em +0x14). O Transfer não vem do JSON: é um nó de infraestrutura criado pelo construtor do grafo.
- **P71b — o flag +0x108 do retention (PARCIALMENTE RESOLVIDO: o do manager é um contador; o do retention continua sem escritor):** o `143190` escreve **`*(manager+0x108) = (nº de grafos criados) + 1`** (contador começa em 0 em `0x1801431d5`, store final em `0x180143c9a–0x180143c9d`). O retention+0x108 é lido pelo `123c50` e pelo `126460` (3×) e nunca escrito no `.text` rastreado; o `136910` (init GPU das output layers) só roda quando retention+0x108 == 0. Hipótese principal: zero-init na criação e fica 0 para sempre (o `123c50` sempre usa o caminho first-build). Residual para a 73: o construtor do NodeGraphRetention.
- **P71c — os vetores +0x20/+0x38 do AIGS (RESOLVIDO):** o construtor base `121610` = `NvMaxineNode::ctor` (21 call sites em 9 funções): +0x14 = 30.0f, **os vetores +0x20 (streams) e +0x38 (eventos) zerados**, src/dst/temp, descs +0x70/+0xb0, +0xf0 = 1.0f, lista circular em +0xf8, buffer 0x80 B em +0x108, +0x120 = 7, +0x128 = 8. O ctor do AIGS é inline na fábrica. **O +0x20 é preenchido pelo rewire `14d110`** (push inline da stream do nó anterior); **o +0x38 cresce lazy no `13ce60`** até igualar o +0x20. O timer tem ctor próprio `133b20` (4 slots), init GPU `135e30` e fill por quadro `134470`.
- **P71d — o slot 14 do FaceTrack (RESOLVIDO, com CORREÇÃO C164):** o `161920` guarda o valor em nó+0x14 e escolhe, por proximidade, um de 2 presets em `0x180249a30`: {30, 25, 20, 30, 0.2f, 0.08f} e {60, 50, 40, 60, 0.2f, 0.08f}, copiados para +0x7d0..+0x7e7. **C164: o valor NÃO é aspect ratio — é o FRAME RATE (fps_num/fps_den)** — corrige a R71 §5.1. Provas: chaves 30/60; default 30.0f de +0x14; presets que dobram com o fps; divisão de qwords inteiros no `14c1b0`; o w/h do formato em +0x08/+0x0c; a entrada 60 seria código morto com aspecto.
- **P71e — os helpers `1285a0`/`120220` do update-params ao vivo (RESOLVIDO):** o `1285a0` copia o struct 0x2c0 B e, se kind == 5 (ARF) com +0x2a8/+0x2ac zerados, preenche com (p4, p5) = (retention+0x11c, retention+0x120) — **retention+0x11c = largura, +0x120 = altura** (defaults 3840×2160). O `120220` é insert-or-find FNV-1a no mapa em retention+0x60 (nó de 0x2d0 B). O `129510` é o update-params ao vivo (cadeia: entrada 0x2c0 → mapa retido → `123c50` → `14c1b0`); único chamador: `130100`.
- **P71f — o lookup do kind 7 no `14d110` e o holder do app-dir (RESOLVIDO / residual menor):** **C165: o lookup do kind 7 NÃO é código morto** — corrige a R71 §9.4 (artefato do decompilador). Disassembly `0x18014db88–0x18014dc91`: Denoising → lookup kind 6 → `14cad0`; GazeRedirection → lookup kind 7 (hash `0x6d3572669b2cde42` em `0x18014dc2b`) → o mesmo `14cad0` — **o GazeRedirection ganha o temp desc a partir da spec do grafo kind 7, igual ao Denoising com kind 6**, só quando há FaceTrack. O `130a30()` é o getter do holder do app-dir; o qword +0 não tem escritor no `.text` do Core (residual menor).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C164 (o valor do slot 14 é o frame rate, não o aspect ratio — corrige a R71 §5.1); C165 (o lookup do kind 7 no `14d110` não é código morto — corrige a R71 §9.4).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 73:** P72a (o construtor do NodeGraphRetention — o escritor de +0x108/+0x188/+0x11c); P72b (a string "TransferRect" e os flags +0x2e8/+0x2ec do Transfer); P72c (os dois ints de chave no nó da lista do `129510` — ler o `121df0`); P72d (as 4 output layers do timer — `135e30`/`134470` e os compositores); P72e (o qword +0 do holder — menor); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 451–465 (§5 do MAPEAMENTO) / 437–451 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (465 = 451 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA72.md`.

### 7.74 Rodada 73 (2026-12-05). Itens 452–466 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P72a — o construtor do NodeGraphRetention (RESOLVIDO: a retenção é o LocalProcessor #1; o escritor de +0x108 é o `121d30`):** a sessão tem 0x928 B (fábrica `1150f0`, ctor `114da0`) e contém **dois** LocalProcessors de 0x260 B (ctor `1212c0`): o #1 em +0x3b8 (a retenção) e o #2 em +0x618 (o do BG). O ctor do LocalProcessor põe mapa B +0x60, mapa A +0xa0, +0x100 = 0, request struct +0x108 (0x80 B, +0x1c = 21, +0x20 = 0.5f), mapa retido +0x130, formato #2 +0x188, +0x1c8 = 1, mapa #4 +0x1d0 (residual). O `121d30` copia o request; **o +0x00 dele é 0 em todos os caminhos** — confirma a hipótese (a) da 72 (first-build sempre). **+0x11c/+0x120 = largura/altura de SAÍDA** do request. O formato +0x188 é montado pelo `122460` (ResolutionRetarget), que resolve o micro-residual da 71d (formato+0x18/+0x20 são u64 com extensão zero). O `12cd70` é a entry do retarget na sessão e o `12ec50` é o retarget do BG (com replay da still image em cache).
- **P72b — a string "TransferRect" e os flags +0x2e8/+0x2ec (RESOLVIDO, com CORREÇÃO C166):** **C166: "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto** — corrige a R72 §1.1/§9.2 (um `lea` em 0x18011db76, no wrapper lazy `11daa0` = `NvCVImage_TransferRect`, NULL → -11). Único call site: o adaptador `1153c0` = `NvCVImage::copyFrom`, cujo único chamador é o `160ed0` (execute com tag "NvMaxine_FACE_TRACK", recorte por aspect ratio). Os flags +0x2e8/+0x2ec são Resize+0x170/+0x174: **o Transfer põe {1, 0} e o resize dele é letterbox (preserva aspecto)**; ROIs customizadas são rejeitadas com -2. O único call site do Composite (`11d530`) é 0x18016e364, no compositor de fundo `16c6e0`.
- **P72c — os dois ints de chave no nó da lista do `129510` (RESOLVIDO):** o `121df0` insere nos dois mapas: mapa A (retention+0xa0, via `11ff60`) chaveado pelo **param_5 = effect ID**; mapa B (retention+0x60, via `120220`) chaveado pelo **param_4 = kind**. **No nó da lista, +0x10 = effect ID e +0x14 = kind.** Os três call sites: VSR (id 5 → kind 21), GreenScreen (id 3 → kind 0), vinheta (id 15 → kind 17). **Tensão: VSR id 5 → kind 21, mas o `123c50` mapeia id 5 → kind 6** — residual para a 74.
- **P72d — as 4 output layers do timer (RESOLVIDO):** o `135e30` (único call site 0x180126a8d) inicializa os descs GPU dos 4 slots (tipo 0 → formato 2 = NVCV_A, alfa; tipos 1–3 → formato 5 = NVCV_BGR; tupla `11d440` U8/interleaved/GPU/align 1 provada no disassembly; bitset `1<<tipo`; desc* de volta no nó +0x20; erros 1/2). O `134470` é o fill por quadro (bitset decide a aridade `155770`/`155db0`/`155a00`; primeira layer kind 2/7 ativa; fallback `11d9d0`/`1562f0`/`1560e0`; contador +0x1d4). **O reconcile pede só os tipos 0, 1 e 2:** kind 0 → tipo 0 (alfa); kinds {1,4,6,7,12,19} → tipo 1 (BGR) — **os olhos (kind 7) pedem layer tipo 1**, igual ao Denoising (kind 6); kinds {2,13} → tipo 2; vinheta (kind 17) → só preset {7,1,2,1,17}, sem layer; kind 22 → no-effect (LocalProcessor+0xe0 = 1, timer+0x1d8 = 1); demais kinds → "Effect not yet implemented". **O tipo 3 nunca é pedido** (slot reservado).
- **P72e — o qword +0 do holder (RESOLVIDO):** `DAT_1802ac400` qword +0 = `0xffffffff00000000`, resto 0; sem escritor no `.text` do Core — valor estático (CRT/init-once). Não trava nada.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C166 (a string "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto — corrige a R72 §1.1/§9.2).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 74:** residuais P72a (LocalProcessor+0x28..+0x4f; mapa #4 em +0x1d0; request struct #3 em sessão+0x310; output dims no caminho `12b5b0`; quem chama `12cd70`); tensão VSR kind 21 vs `123c50` id 5 → kind 6; identidade exata da classe do execute `160ed0`; tipo 3 nunca pedido e o flag +0xe0; os 5 ints do preset {7,1,2,1,kind} e o r12d=2; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 466–480 (§5 do MAPEAMENTO) / 452–466 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (480 = 466 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA73.md`.

### 7.75 Rodada 74 (2026-12-05). Itens 467–481 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P73a — os residuais P72a (RESOLVIDO):** LP+0x28..+0x4f é a segunda metade do mutex recursivo de 0x50 B (`1bace8`: tipo +0x00, vftable +0x08, SRWLock +0x10, owner −1 +0x48, count 0 +0x4c). O mapa #4 (LP+0x1d0) é kind → grafo (0x148 B), nós 0x20 B, header 0x40 B, insert-or-find `13d1a0` (FNV-1a); o único inserter conhecido é o `13fc00` (chave 1 = FaceTrack). O `13f850` é o linker do FaceTrack (lookup kind 1 nos dois mapas + slot 8 do nó do manager). O `121bd0` é o destrutor do LocalProcessor (revela LP+0xf0 polimórfico e LP+0xf8 de 0x170 B). O `133300` é o "Queue retarget" — o param_1 é a FILA (0x1e0 B), não o LP.
- **P73b — a tensão VSR (RESOLVIDO, com CORREÇÕES C167 e C168):** **C167: o case 5 do `123c50` é um `break` vazio** — 5→(nada), 6→6; não há tensão: o VSR (id 5) é pulado pelo tradutor e o kind 21 vem só do registro direto do `126460` via `121df0`. O `1209d0` tem 12 call sites no `123c50` em 10 cases (a R73 contou 10 — o nº de cases). **C168: o param_2 do `1285a0` é o EFFECT ID, não o kind** — o teste `== 5` é "id 5 = VSR"; o fill escreve as dims de saída do efeito VSR em +0x2a8/+0x2ac.
- **P73c — o tipo 3 e o flag +0xe0 (RESOLVIDO, com CORREÇÃO C169):** o `136910` é o init GPU do timer, idempotente, com três call sites. **C169: os dois sites no `126460` têm portões OPOSTOS em +0x108** (site 1 quando == 0, site 2 quando != 0). Tipo 3 = capacidade morta. O flag LP+0xe0 é posto pelo `126460` no ramo kind 22 e resetado pelo `123c50` — e **não tem leitor no Core**.
- **P73d — quem preenche request+0x14/+0x18 e quem chama `12cd70` (RESOLVIDO, com CORREÇÃO C170):** o `12b5b0` é o "BackgroundSourceSwap" (re-init e caminho principal; chamadores: os dois dentro do `12b070`). Cadeia ao vivo de um caller cada: `33830` → `7d800` → `115310` → `12cd70`. O `7d800` é a reconfiguração ao vivo / decisão de ResolutionRetarget e copia req+0x14/+0x18 para o efeito VSR (+0x2b0/+0x2b4). **Quem preenche +0x14/+0x18 é a camada do app (`33830`, via `72470` + campos do objeto)**; nos caminhos BG ficam 0. **C170: o +0x00 do request NÃO é sempre 0** — o `12b5b0` põe 1 no caminho BG (corrige a R73). O request struct #3 da sessão (+0x310) segue sem leitor/escritor no Core — residual aberto.
- **P73e — os 5 ints do preset e o r12d=2 (RESOLVIDO):** o `137460` é o consumidor dos presets (único call site 0x180126f03): [0] = kind da layer (2 = Blur, 7 = GazeRedirection), [1] = flag, [2] = formato (2 = NVCV_A), [3] = compType (1 = U8), [4] = kind do efeito (17 = vinheta). O r12d=2 é a constante 2 reutilizada para dois enums (tipo 2 da layer e formato NVCV_A). O bloco de pedidos de layer no `126460` foi decodificado por inteiro (loop sobre o mapa B, máscara 0x810d2, inserts via `1206f0`). O layout da entrada de layer (0x18 B: kind +0x00, desc* +0x08, flag byte +0x10, extra +0x14) foi confirmado pela aritmética do `134470`.
- **P73f — a identidade exata da classe do execute `160ed0` (RESOLVIDO):** **`160ed0` é o slot 6 (execute) da vtable de `NvMaxineFaceTrack` (0x180247708)** — exatamente uma referência no DLL, em `0x180247738`; RTTI `.?AVNvMaxineFaceTrack@@` (TypeDescriptor `0x1802b1960`). Vtable completa por slot (0=`13b680` dtor, 6=`160ed0`, 7=`160b40`, 8=`160a20` thunk→`160b40`, 14=`161920` frame rate).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C167 (case 5 do `123c50` é `break` vazio — 5→(nada), 6→6 — corrige a R71; contagem do `1209d0`: 12 calls em 10 cases — corrige a R73); C168 (param_2 do `1285a0` é o EFFECT ID, não o kind — corrige a R72 §P71e); C169 (dois sites do `136910` com portões opostos em +0x108 — corrige a R71/R72); C170 (+0x00 do request não é sempre 0 — o `12b5b0` põe 1 no caminho BG — corrige a R73).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 75:** request struct #3 da sessão em +0x310 (sem leitor/escritor no Core); identidade exata do struct param_3 do `121df0`; terceiro call site do `136910` em 0x180138891 (dentro do `137c10`); o getter `72470` e os campos do objeto do app no `33830`; outros inseridores do mapa #4 (só o `13fc00` no código rastreado); o segundo mapa do manager em +0xf8 (helper `13d470`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 481–495 (§5 do MAPEAMENTO) / 467–481 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (495 = 481 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA74.md`.

### 7.76 Rodada 75 (2026-12-05). Itens 482–496 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P74a — o request struct #3 da sessão em +0x310 (RESOLVIDO, com CORREÇÃO C171):** o +0x310 é o stash de rollback do BackgroundSourceSwap — o `12e750` (prepare) salva (`121d30(+0x310 ← +0x80)`) e o `12da10` (cancel) restaura (`121d30(+0x80 ← +0x310)`), junto com os bytes-sombra (+0x390..+0x3a0). **C171: a sessão tem TRÊS requests (+0x00, +0x80, +0x310)** — o ctor `114da0` inicializa os três com o mesmo layout de 0x80 B; o +0x00 é o ao vivo (`12cd70`/`12e2c0`), o +0x80 é o do BG (`12b5b0`/`12ec50`), o +0x310 é o stash; a R74 não tinha mapeado o +0x00. O `121d30` é a cópia do request e tem 8 callers. O prepare rejeita pull-mode offline (−40), processador sem init (0xffffe2ab) e swap pendente (0xffffe2aa); no save marca +0x27a = 1, geração++, status 1, log "BackgroundSourceSwap | prepared | generation=" (alcançado por tail-jump, sem `call` direto). O cancel restaura, re-aplica o BG (`12ec50`), reinicia a thread `16610` se era vídeo, status 4, log "BackgroundSourceSwap | cancelled and restored previous source | generation=..."; único caller: o thunk `115380`.
- **P74b — o struct param_3 do `121df0` (RESOLVIDO, com residual menor):** **{ptr A, ptr B, flag byte} (0x18 B)**, copiado verbatim para a entrada do spec (0x28 B = {nome, A, B, flag, kind}); VSR = {NULL, timer+0xb8, 0}; GreenScreen = {elem do vetor timer+0x138, elem do vetor, 1}; vinheta = {elem do vetor, o próprio timer, 0}. Consumidores: `146e30` (comparador — decide reuse vs rebuild; A por identidade, B por campos, flag por byte) e `142390` (builder do grafo de pós-processo; "Created ... post-process"; copia o triple para grafo+0xa8, kinds para grafo+0xc0). `125b70()` = getter do singleton do timer/compositor (16 call sites em 9 funcs). `134220` = limpeza do vetor timer+0x138. Residual menor: o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec.
- **P74c — o terceiro call site do `136910` no `137c10` (RESOLVIDO):** o `137c10` é o "Compositor retarget" — se o timer não está inicializado, chama o `136910` (lazy-init, site 3); se já está, realoca os 4 descs e loga "Compositor retargeted to \<w\>x\<h\>". Só roda no caminho principal (request+0x00 == 0), chamado só pelo `122460` ("ResolutionRetarget"), depois do Queue retarget e antes do rebind (`126460`).
- **P74d — o getter `72470` e os campos do objeto do app (RESOLVIDO):** cadeia `72470` → `1e0c70` → `1ee000` — refresh das câmeras ("[VIDSRC] Unable to refresh camera devices after resume"), critical section, `1e2850(out, obj+0x88)` preenche o struct de 0x50 B (w/h/fps em +0x00..+0x0c — os fallbacks do `33830`). O retorno do `72470` é ignorado. Mapa completo dos campos do objeto do app registrado (+0xa78 holder VIDSRC, +0x2668 processador ao vivo, +0x2f04/+0x2f08 w/h, +0x2f34/+0x2f38 out w/h, +0x3058/+0x305c fps, +0xf2e0 índice CUDA, +0xf576 deferred).
- **P74e — outros inseridores do mapa #4 e o segundo mapa do manager (RESOLVIDO):** **não há outro inserter do mapa #4** (exaustivo: o `13d1a0` tem só 3 call sites — `13fc00` → mapa #4 chave 1, `140670`/`141280` → mapa do manager +0xb8). **O segundo mapa (+0xf8) é um `std::map<int,int>` ordinal→kind** (RB tree, nó 0x28 B, key +0x1c, value +0x20; helper `13d470`; clear `13ff10`). O dispatcher `143190` (único caller: `126460`) cria as layers em ordem fixa — Denoising 6 → **GazeRedirection 7 (os olhos)** → FaceTrack 1 → GreenScreen 0 → 12 → 13 → Blur 2 → vinheta 17 (via `141280`) → 19 — com o contador como ordinal; manager+0x108 = a contagem.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C171 (a sessão tem TRÊS requests (+0x00, +0x80, +0x310); o +0x00 ao vivo não estava mapeado na R74 — corrige/completa a R74 §4.5).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 76:** o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec; o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app; o `1484b0` e o `147f70`; o `12e2c0` e o `125c70`; os nomes dos kinds 12/13/19 no dispatcher; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 496–510 (§5 do MAPEAMENTO) / 482–496 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (510 = 496 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA75.md`.

### 7.77 Rodada 76 (2026-12-05). Itens 497–508 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P75a — o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) (RESOLVIDO):** **os elementos são `NvCVImage*`** (o destrutor `11d780` é um trampolim lazy para `NvCVImage_Destroy`); **quem enche o vetor é o `134a90`** (só chamado pelo `126460`): fast-path se o cache em +0x150 bate, senão cria as novas via `11d600` e destrói as velhas via `11d780`; **A e B do GreenScreen e da vinheta apontam para imagens intermediárias `NvCVImage`**. **O dword alto (+0x24) é lixo de pilha não inicializado e morto** (o `121df0` escreve com `movsd` de 8 B; `146e30` e `142390` leem só o dword baixo).
- **P75b — o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app (RESOLVIDO, com CORREÇÃO C172):** **`1e2850` = copy-ctor de um struct de 0xc0 B** (vetor de formatos 0x68 B +0x10, `wstring` +0x30, **sub-objeto +0x50 com w/h/fps**, vetor +0x90, lista +0xa8). **C172: w/h/fps estão em +0x50/+0x54/+0x58/+0x5c, não em +0x00..+0x0c, e o struct tem 0xc0 B, não 0x50 B** (prova no disassembly do `33830`). **VIDSRC = `CameraSourceReader`** (RTTI). A classe exata do objeto do app continua sem identificação.
- **P75c — o `1484b0` e o `147f70` (RESOLVIDO):** **`1484b0` = reconcile do grafo por nome** (cria via `140410`, mantém, destrói via `143f00("Removed")`); **`147f70` = rebind do nó retido** (compara o desc, realoca se mudou, religa a cadeia +0x50/+0x58, loga "Rebound").
- **P75d — o `12e2c0` e o `125c70` (RESOLVIDO):** **`12e2c0` = init do caminho ao vivo** (valida w/h, `121d30` → sessão+0x00, `125c70(holder+0x3b8)`); **`125c70` = init do LP** (request → +0x108, timestamp por fps em +0x230, device id +0x170 < 0 → 0x2e). **O76-1: o ramo 0x13 do `12e2c0` é inalcançável** (o `125c70` só retorna 0 ou 0x2e).
- **P75e — os nomes dos kinds 12/13/19 no dispatcher (RESOLVIDO):** **12/13 = "Transfer"**, **19 = "NvMaxine_EFFECT_STUDIO_RELIGHTING"** (lidos do `.rdata`; RTTI confirma `NvMaxineTransfer`, `NvMaxineStudioRelighting`, `NvMaxineGazeWarp`).
- **Bônus — o mapa completo do timer/compositor:** ctor `133b20`, limpeza do stream `134290`, submit por quadro `134470`, transfer GPU→CPU `134a10`, loop ao vivo `12d360` ("FG Start Streaming"), init básico do LP `125f20`.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C172 (o struct de settings tem 0xc0 B, não 0x50 B; w/h/fps em +0x50..+0x5c — corrige a R75 §4.2).
- **Observações desta rodada:** O76-1 (o ramo 0x13 do `12e2c0` é inalcançável).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 77:** os campos restantes do struct de settings (+0x00..+0x08, +0x80, +0x88, +0x90, +0xa8) e o conteúdo da entrada 0x68 B; a classe exata do objeto do app via os 5 callers do `33830`; o `11d600`, o `11d440`/`11d6f0` e o `11d9d0`; o qword +0x00 dos slots do vetor timer+0x00 e o bitset em +0x18 (`137990`, `1376b0`); o `12d360` completo e o `125f20`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 511–522 (§5 do MAPEAMENTO) / 497–508 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (522 = 508 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA76.md`.

### 7.78 Rodada 77 (2026-12-05). Itens 509–522 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P76a — os campos restantes do struct de settings e o conteúdo da entrada 0x68 B (RESOLVIDO, com 3 resíduos menores):** **`1e3a10` = assign do struct de 0xc0 B** (+0x08 = o índice do dispositivo casado; **+0x88 = array CoTaskMem de `IMFActivate*`**; lista +0xa8 com head +0xa8 e size +0xb0). A entrada 0x68 B tem byte +0x00 (portão), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (chave do match)** e o vetor de formatos +0x50. O refresh `1ee480` enumera via Media Foundation, casa por symbolic link e por formato e aplica (`1eed00` + `1e3a10`); o finalize `1f0530` loga "Found matching device at index \<i\> with symbolic link: ...". Resíduos: os 3 dwords da entrada, o par +0x00/+0xb8, o dword +0x80, o vetor +0x90 e o vetor +0x18 de cada formato.
- **P76b — a classe exata do objeto do app via os 5 callers do `33830` (RESOLVIDO):** **o objeto é o contexto global único `DAT_1802b2f70` (~0xfc00 B), ctor `1f0a0` no load** (thunks `2e520`/`30e50`/`31180`; nenhum `new`/`malloc`). Prova: `NVMXNCLT_SetObject` e `NVMXNCLT_SetUint32` chamam o thunk e passam o global como `param_1` para `5b170`/`5d000`. Os 5 callers do `33830`: thunk `36d50` (status em +0xf560), `3e180` (deferred), `58030` (ApplyFrameGenOutputState), `5b170` (dispatcher Set, cases 4..0x57) e `5d000` (dispatcher Set-int, cases 2..100). API pública: os 38 exports `NVMXNCLT_*` e `NvAFXPLUGIN_*`.
- **P76c — o `11d600`, o `11d440`/`11d6f0` e o `11d9d0` (RESOLVIDO):** **trampolins lazy para a `NVCVImage.dll`** (`Create`/`Alloc`/`Dealloc`/`Transfer`; NULL → −11); família de 9 trampolins; o `11c6c0()` resolve o caminho (`NV_VIDEO_EFFECTS_PATH` ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`). **Desc `NvCVImage` (0x40 B): +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr.**
- **P76d — o qword +0x00 dos slots e o bitset em +0x18 (PARCIAL):** **bitset resolvido** (`vector<bool>` em +0x18, 4 bits zerados pelo ctor via `137990`); **`137460` = builder da transfer-list** e **`1376b0` = clear**; **`136910` = init GPU** e **`137c10` = retarget** ("Compositor retargeted to \<w\>x\<h\>"); **3º mutex do timer em +0x280**. **O77-1: `11d6f0` chamado duas vezes no mesmo desc.** **O escritor do slot +0x00 NÃO foi achado.**
- **P76e — o `12d360` completo e o `125f20` (RESOLVIDO):** **`12d360` ("FG Start Streaming") por quadro:** HPCtx, BG pull com catch-up ("BG pull stalled..."), `128420`, `134470`, `1389b0`, execute `125670` ou direto `134a10`, callback +0x128/+0x130; **0 call sites** (entry de thread). **`1286a0` ("Process Next frame"):** pop `1322e0`, grafo `144520`, latência em janela rolante com notificação evento 25. **`125f20` ("Basic initialization"):** device id, `215900`, stream `11dd90`, fila `131e40`, +0x100 = 1. **Bônus: `126460`** (rebind — fresh/incremental/resolution-retarget, "NodeGraphRetention | reconcile done | mode=...") e o **blob de 0xf3c B do node manager em +0x129**.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** nenhuma correção de rodada anterior. **Observações desta rodada:** O77-1 (o `11d6f0` duplo); O77-2 (o `calls_to.py` tinha um bug de zero à esquerda — corrigido; `33830` = 5 callers, `72470` = 1, `12d360` = 0, `1f0a0` = 5 call sites em 3 thunks).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 78:** o escritor do slot +0x00 (helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` + `134830`); o `1e9b40` e os 3 dwords da entrada 0x68 B; o `72470` e os campos settings +0x00/+0x80/+0x90/+0xb8; o `130a30`/`4cbc0` e o blob 0xf3c B do nodeMgr; o `144520` e o `1322e0`/`132280`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 523–536 (§5 do MAPEAMENTO) / 509–522 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (536 = 522 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA77.md`.

### 7.79 Rodada 78 (2026-12-05)

- **P77a — o escritor do slot +0x00 (RESOLVIDO: o `135e30`, o tipo de layer).** Os 5 helpers (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) não escrevem slots — só validam descs e chamam o `19f460` + um worker `156xxx`/`157xxx`. O `134470` completo (disassembly): bits 0/1/2 do bitset + descs dos slots 0/1/2 + transfer-list (kind 2/7, flag +0x10) → `1560e0`/`155a00`/`155db0`/`155770`/`1562f0`; sem entrada → fallback `11d9d0`; sucesso → `+0x1d4++` + `Transfer` GPU out → CPU out + sync; falha → " | NvCV_Status=" + `0x22`. O escritor é o `135e30(timer, spec)` (chamado pelo `126460`): por layer 0..3 garante o desc do slot (formato 2 para a layer 0, 5 para as 1..3), escreve `*(uint*)(slot + i*0x10) = layerType`, devolve o desc* no nó (+0x20) e liga o bit i no bitset; tipo > 3 → "NvMaxineLayerType must be less than 4" e 1; timer desligado → 2. Os 4 slots são os 4 layers do compositor (o slot 1 é o dos olhos — layer tipo 1, BGR, R73). Bônus: `1377c0` = clear do bitset (+0x1d8 = 0); `134220` = clear do vetor +0x138.
- **P77b — o `1e9b40`, os 3 dwords da entrada e os campos do settings (RESOLVIDO, com 2 resíduos menores).** `1e9b40` (builder por dispositivo, 2 passes no `1eb750`): `CoCreateInstance(CLSID_SystemDeviceEnum)` → enumerador de captura de vídeo → por moniker `BindToStorage` + "FriendlyName" (minúsculas, contra o mapa de não-suportados) + `GetDisplayName` (symbolic link) + `BindToObject` (só no passe DShow) + modos via o objeto do `1ff200` (`SourceReaderCallbackForDShowDevices`, 4º método virtual, vtable+0x18). Os 3 dwords da entrada: byte +0x00 = 1 se modos OK (0 = falha, com " (Unsupported)" no nome); byte +0x01 = 1 se o nome está no mapa; dword +0x04 = 2 se o filtro ligou no DShow (0 no passe MF); dword +0x08 = 0 sempre. Settings: +0x00 = contagem MF + contador do passe 2; +0xb8 = contador do passe 2; `+0x00 − +0xb8` = tamanho do array COM; +0x04++ por dispositivo com modos OK; +0x90 é um `vector<IMFActivate*>` (o `1eb750` dá `Release` em cada elemento antes do `MFEnumDeviceSources`). Resíduos: o dword +0x80 e o vetor +0x18 de cada formato. `72470(app)` = `1e0c70(*(app+0x58))` devolvendo `param_2`; `1e0c70(x)` = `1ee000(*x)` (refresh + cópia); `app+0x58` é o ponteiro do holder das settings; o `1e0c70` tem 6 callers em 5 funcs.
- **P77c — o `134830` e o `144520` (RESOLVIDO, com CORREÇÃO C178-1).** **C178-1 (corrige a R77 §5.3): o `125670` NÃO chama o `134830` — faz tail-jump (`jne 0x180144a90`, 0x18012567c) para o `144a90`.** O `134830` tem 1 caller só: o `144a90` (0x180144b5a). O `144a90`: holder NULL/vazio → `0xfffffffe`; `1478c0(nodeMgr, holder, outDesc)`; `*(holder+0xf0)` 0 → 0, != 1 → `0xffffffff`, == 1 → init lazy do timer e `134830`. O `134830`: portões (timer+0x1d0, stream e 3 descs com pixels, lista < 0x100 entradas), senão `0xffffffff`; lista vazia → `1562f0`, senão tail-jump para `155db0`. O `144520` (run do grafo): loop por `*(manager+0x108)`, lower_bound na RB tree (+0xf8, chave +0x1c), FNV-1a 64 dos bytes do nó (seed `0xcbf29ce484222325`), lookup na hash table (+0xd0) e `1478c0` por nó; falha → "Could not process node graphs..." + " ]" + `13f3f0`. O `144520` tem 2 call sites no `1286a0`.
- **P77d — o `130a30`/`4cbc0` e o blob 0xf3c B (RESOLVIDO).** `130a30()` = getter init-once do global `DAT_1802ac400` (estado OTA/SDK); `4cbc0(x) = x+8`; +0x00 = byte flag "OTA inicializado" (o `130aa0` o põe em 1 após o `130ad0` dar 0); +0x08 = buffer char com o caminho-base dos SDKs. O blob do node manager é o snapshot de 0xf3c B de `TLS+8` para `nodeMgr+0x129` (flag +0x128 = 1), feito pelo `126460`. Os 5 carregadores seguem o mesmo molde (caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; dir num global; `PathAppendW`; `LoadLibrary` via `11a650`; falha → "An error occured while loading \<dll\> . Error = ... Path = ..."): `NVCVImage.dll` (`11c6c0`), `NVVideoEffects.dll` (`11cb30`), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`), `nppidei64_12.dll` (fallback `_11`, `170fc0`), `nppig64_12.dll` (fallback `_11`, `171470`). O `122230` é a init OTA ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") — só leitura estática, nada executado.
- **P77e — o `1322e0` (pop da fila) e o `132280` (dreno) (RESOLVIDO).** `1322e0(queue, timeoutMs, out)`: lock +0x08, deadline por ticks→ns, espera na cond var +0x16; pacing por fps com espera limitada a 50 ms (log "Queue pop pacing wait clamped" 1 em 300); checa a geração ("Queue pop interrupted by queue reset during pacing"); pop circular (entradas 0x50 B, seq +0x40, log de fora de ordem); `Transfer` da imagem + sync; falha → "Copy camera image failed | NvCV_Status=..." (1 em 300) e `0x14`; vazia → 3 (sem espera) / 5 (timeout); sucesso → 0. `132280(queue)` (dreno): lock +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, unlock. Único caller de cada um: o `1286a0` (timeout 300 no pop).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C178-1 (o `125670` não chama o `134830` — tail-jump para o `144a90`; corrige a R77 §5.3); C178-2 (os args do `134830` são do call dentro do `144a90`; o `0xfffffffe` é do `144a90`); C178-3 (os slots são `{dword layerType +0x00, NvCVImage* +0x08}` — corrige o mapa do timer da R75/R76). **Observações desta rodada:** O78-1 (o lote Ghidra falhou com "NO FUNCTION" porque os endereços foram passados sem o prefixo `180`; corrigido); O78-2 (o `/tmp/bc_core_dis.txt` tinha sumido no restart — regenerado, 577.528 linhas, cópia persistente em `~/.cache/bc78/bc_core_dis.txt`); O78-3 (o `144a90` tem 0 callers diretos — só o `jne` do `125670`; o `calls_to.py` só casa `call`); O78-4 (REPARO: os itens da 77 — MAP 523–536 / PLANO 509–522 — não tinham sido escritos nos arquivos; escritos agora); O78-5 (o `11d6f0` duplo da O77-1 confirmado no decompile do `137880`); O78-6 (o `144520` tem 2 call sites no `1286a0`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 79:** o dword +0x80 do settings e quem preenche o vetor +0x90; o vetor +0x18 de cada formato e o método virtual do enumerador de modos (vtable de `SourceReaderCallbackForDShowDevices`); os workers de transferência `156xxx`/`157xxx` e os 3 bytes de flag do `1562f0`; o conteúdo do blob 0xf3c B além do caminho e o mapa de não-suportados do `1eb750`; os 2 call sites do `144520` no `1286a0` e o contador +0x154 da fila; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 537–551 (§5 do MAPEAMENTO) / 523–537 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (551 = 537 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA78.md`.

### 7.80 Rodada 79 (2026-12-05)

- **P78a — o dword +0x80 e o vetor +0x90 do settings (RESOLVIDO).** O `1e2aa0` (ctor do `CameraSourceReader`, 0x378 B) zera os dois: `*(reader+0x108) = 0` (settings+0x80) e o vetor +0x90 (begin/end/cap = 0). Nenhuma outra função escreve um valor funcional no +0x80 — o `1e3cb0` e o `1e4050` só o salvam e restauram através do assign (`1e3a10`); é um campo adesivo/reservado que sobrevive à re-enumeração, valendo 0 na prática. O vetor +0x90 é vestigial e fica vazio para sempre: o `1eb750` dá `Release` nos elementos (nenhum), o `205560` dá `free` no buffer (nulo), o copy-ctor `1e2850` e o assign `1e3a10` só o copiam vazio por `memmove` sem `AddRef`. O `1e8050` é o helper de crescimento do vetor (capacidade ×1,5, mínimo pedido) e o `205560` é o cleanup de status do reader (status 0 → copia o índice +0x08 e chama o callback; senão log "[VIDSRC] Status: " e `0xffffffd8`; depois destrói lista +0xa8, vetor +0x90, vetor +0x68, `wstring` +0x30 e vetor +0x10). O copy-ctor `1e2850` copia campo a campo, com o array COM +0x88 em cópia rasa sem `AddRef`.
- **P78b — o vetor +0x18 de cada formato e o método virtual do enumerador (RESOLVIDO).** A vtable de `SourceReaderCallbackForDShowDevices` despejada do arquivo: `0x1802630e8` (lado `ISampleGrabberCB`) e `0x180263118` (lado `SourceReaderBase`, o que o `1e9b40` usa via obj+1); o 4º método virtual (vtable+0x18) é o `203380`: monta o grafo DShow (filtro de captura + SampleGrabber + `SetOneShot(0)` + `SetBufferSamples(1)` + `SetCallback(this−1, 0)`) e despacha para o método 9 (`2000c0`, configurar) ou o método 10 (`201030`, enumerar os modos). O `201030` lê as caps via `IAMStreamConfig::GetStreamCaps`, aceita só 5 subtipos, calcula fps = `round(10^7 / AvgTimePerFrame)`, e gera os formatos a partir de 12 resoluções padrão (3840x2160 … 640x360) × 2 faixas de fps (perto de 30, entre 14 e 31; perto de 60, entre 49 e 61). O vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`. Os 5 subtipos aceitos são RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16) — nomes confirmados pelo `1fbc40` (tabela 0..0x37, de "Base" a "Other", com H264, MJPG, HEVC) e GUIDs confirmados pelo `1fb300`.
- **P78c — os workers 156xxx/157xxx e os 3 bytes de flag do 1562f0 (RESOLVIDO).** Os 9 workers são wrappers finos de lançamento de kernel, não os kernels: registram o próprio ponteiro de função num slot da tabela global em `0x1802c4d00` (`156d20` → `0x1802c4d48`, `156bb0` → `0x1802c4d50`, `1573d0` → `0x1802c4d38`, `157230` → `0x1802c4d40`, `157060` → `0x1802c4d08`, `156ea0` → `0x1802c4d10`, `157580` → `0x1802c4d00`, `157bf0` → `0x1802c4d30`, `1578d0` → `0x1802c4d28`), chamam o `19f390` (preparar) e, se der 0, o `19da70` (lançar, com o próprio worker como o kernel). Os 3 bytes de flag do `1562f0`: a variante `1578d0` os recebe como 3 args extras do kernel; os 2 call sites passam zeros, então a variante com flags ≠ 0 nunca foi observada (resíduo fino).
- **P78d — o blob além do caminho e o mapa de não-suportados (RESOLVIDO, com CORREÇÃO C179-1).** O `130ad0` (validação OTA, só leitura estática) zera os 0xf3c B do struct global, monta vetores com os nomes dos modelos ("NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"), escreve os campos em +0x10c, +0x418, +0x724, +0x828, +0xe40 e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. O mapa de não-suportados tem exatamente 4 nomes — "xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)", valor 1 — inseridos pelo ctor do reader (`1e2aa0`) via o insert `1e1d30`; o mapa vive em reader+0x00 (head + size, nó 0x48 B `{esq, pai, dir, cor/isnil, chave wstring +0x20, valor byte +0x40}`). **C179-1 (corrige a R78 §2.1 e §2.2): o `param_1` do `1eb750` é o READER, não o mapa** — os 3 callers passam o reader, e o mapa não é montado no `1eb750`, e sim no ctor. Bônus: a fábrica `1df640` (aloca 0x378 B, sem callback de dados → `0xffffffd8`), o init `1ee0f0` (callbacks + `1eb750` + streamer 0xe8 B + `2042b0`), a thread da janela `1e8850` (`1f0ce0`, handle reader+0x2e0, tid reader+0x2e8) e a WndProc `1e7420` (WM_DEVICECHANGE 0x219 → re-enumera + `1e3cb0`/`1e4050`; WM_POWERBROADCAST 0x218 → resume chama `1ee480`, suspend põe os flags; shutdown 0x16/1). O `1e3cb0` (conexão) e o `1e4050` (desconexão) salvam/restauram o +0x80, fazem o assign, o finalize e notificam o cliente (callback(0, índice) na adição, callback(1, índice) na perda); o `1ef000` compara os dois vetores de entradas 0x68 B.
- **P78e — o push da fila (`132ec0`) e os 2 call sites do `144520` (RESOLVIDO).** O `132ec0` (push/enqueue) fecha o par de contadores: +0x150 = quadros à espera de pop (o pop decrementa) e +0x154 = slots ocupados (o dreno decrementa); o push incrementa os dois, o drop do mais antigo decrementa os dois; cheio → descarta o mais antigo (flag 0, "Dropping frame: ...") ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); cada push faz `Transfer` BGRA→BGR (stream 0) e falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. O `131e40` (init da fila): capacidade, vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"). Os 2 call sites do `144520` no `1286a0`: site 1 (0x18012888b) = LP+0x108 == 1 (pós-processo ativo), o run roda sob o mutex do timer (+0x280); site 2 (0x1801288ac) = LP+0x108 != 1, o run roda sem o mutex, e o quadro foi antes guardado em timer+0x1a8 (o desc retido do fallback do `134470`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C179-1 (o `param_1` do `1eb750` é o READER, não o mapa; o mapa vive em reader+0x00 e é montado no ctor do reader, não no `1eb750` — corrige a R78 §2.1 e §2.2); C179-2 (o vetor +0x90 nunca é preenchido — ninguém o preenche; é vestigial — corrige a expectativa da R78 §9.2). **Observações desta rodada:** O79-1 (o `calls_to.py` espera o endereço SEM o prefixo `180` — passar `1801eb750` vira `0x1801801eb750` e retorna 0; uso certo: `python3 calls_to.py 1eb750`); O79-2 (a vtable foi despejada lendo os bytes do arquivo da DLL com Python — os endereços vieram do disassembly do `1ff200`); O79-3 (os nomes do mapa no ctor só se leem certo lembrando que os sufixos dos locais são offsets negativos — `local_80` está abaixo de `local_78`); O79-4 (o 5º código da tabela de subtipos é o imediato `local_e8 = 9`, não o dword em `0x180263c60`, que é a string "The "); O79-5 (o `1e4050` tem 5.977 B e o `201030` 1.087 linhas de decompile — os dois maiores até aqui).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 80:** o `19f390` e o `19da70` (o preparo e o lançador dos workers) e os valores das 3 flags do `1562f0`; o `11c000` (getOTAPaths) e o que ele escreve em cada offset do struct global; os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador de modos; o papel semântico do dword +0x80 fora do VIDSRC (dispatcher `5b170`/`5d000` e os setters do app); o `1f0ce0` (a thread da janela oculta) e o `1f0530` completo; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 552–566 (§5 do MAPEAMENTO) / 538–552 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (566 = 552 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA79.md`.

### 7.81 Rodada 80 (2026-12-05). Itens 553–562 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P79a — o `19f390`, o `19da70` e as 3 flags do `1562f0` (RESOLVIDO, com ESCLARECIMENTO C180).** **O `19f390` tira (pop) da fila TLS o registro de lançamento que o `19f460` empurra (push):** 7 qwords (grid 3, block 3, sharedMem, stream + 2 qwords que o `19f390` não lê); fila em TLS+0x9000 (`1b2660`, init preguiçoso `1b2440`); pop `1b24a0` (modo array ou lista encadeada; vazia → `0x34`); erro → `1b2650`. **O `19da70` É o `cuLaunchKernel` — provado de 3 formas:** (a) a string `"cudaLaunchKernel"` no ramo de trace; (b) o `19ed30` chama por ponteiro o slot `DAT_1802d94b0` com os 11 args exatos do `cuLaunchKernel` (CUfunction, gridX/Y/Z, blockX/Y/Z, sharedMemBytes, CUstream, kernelParams, extra=0), e o slot `DAT_1802d94f8` no ramo `param_7 != 0`; (c) o init `1a1c90` resolve **por nome** `"cuLaunchKernel"` (`0x180254348`) no slot `0x1802d94b0` e `"cuLaunchKernel_ptsz"` (`0x180254358`) no `0x1802d94f8` (tabela de nomes CUDA em `0x180254200`–`0x1802547f0`; slots em `.data`, sem delay-load, preenchidos em runtime, com stub `19ff30`). **Ordem exata dos args do `19da70`: (kernel, grid*, block*, kernelParams*, sharedMemBytes, stream)** — provada no disassembly do worker `157bf0` (0x180157d34), onde os slots de pilha do próprio worker servem de destino do pop (O80-7). O `1b00b0` resolve a função host em CUfunction e valida as dims (fora do limite → 9); o `19e3c0` é o `cudaPeekAtLastError`. **C180: o lançador é o `cuLaunchKernel` (driver API), não o `cudaLaunchKernel` (runtime)** — a string no trace é só o nome de trace. **As 3 flags do `1562f0` nunca passam de zero:** só 2 callers (`134470`, `134830`), ambos com zeros; o único caller do `1578d0` é o ramo `else` do próprio `1562f0` (0x1801564fb) — o caminho com flags ≠ 0 é código morto nesta build. O `1562f0` completo: portões (mesmas dims, +0x10 == 1, byte +0x16 == 3, bytes +0x17 == 0), grid = ceil(w/16)×ceil(h/16), bloco 16×16, flags==0 → `157bf0` senão `1578d0`, depois `19e3c0` (falha → `0xfffffb47`); portão falhou → `0xfffffff7`. **Os dois (`19f390`/`19da70`) têm 68 callers cada — as mesmas 68 funções.**
- **P79b — o `11c000` (getOTAPaths) e o que ele escreve em cada offset (RESOLVIDO).** **O `11c000` escreve no struct OTA (~0x78 B): +0x18 = deviceId, +0x20 = nome, +0x28 = cópia do vetor de entradas de modelo (0x28 B, dword 0x71), +0x40 = array (param_5), +0x50 = byte (param_6, 0 nos dois callers)**; guarda (deviceId >= 0, nome != NULL, vetor não vazio, param_5 != NULL, param_7 != NULL) senão `0xfffffffd`; param_7 nulo → "OTA Updates Helper: Error, out path list was NULL" + `0xfffffffd`; delega ao `11b760`. **O `11b760` é o resolvedor real:** evento nomeado `"Global\\OTA_Utility_Verify_%u"` (o %u é o dword em +0x70), handle empurrado no vetor +0x00, por modelo loga `"Validating ..."`, `"Start - OTAGetPath"`, chama o `NVSDK_NGX_OTA_UPDATES_GetPath` (resolvido uma vez por `GetProcAddress` do módulo do `11c270`, em cache em `DAT_1802c4018`; ausente → −8), loga `"End - OTAGetPath"` e `"Good"` no sucesso ou `"Error <código>"` + `SetEvent` na falha; no fim `SetEvent(*struct)` e 0. **O segundo caller do `11c000` é o `1089a0` — o lado áudio (NOVO):** 5 modelos (**"NVIDIA_MaxineThinClient"** com underscore, **"nvbcast_afx_bnr"**, **"nvbcast_afx_rec"**, **"nvbcast_afx_bnrrec"**, **"nvbcast_afx_stdvoice"**) + 5 nomes de exibição (**"NVIDIA MaxineThinClient Dependency DLLs"**, **"Audio Background Noise Removal Models"**, **"Audio Room Echo Cancellation Models"**, **"Audio Background noise removal + Room Echo Cancellation Models"**, **"Covert audio quality into studio voice"** [sic]) e um struct de saída com **5×0x104 B de caminhos + bool em +0x514**. Os dois callers passam param_6 = 0 e param_8 = 1.
- **P79c — os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable (RESOLVIDO).** **O `2071f0` (método 25):** flag 0 e `*(this+8) != 0` → casa o modo atual (`w == *(this+0x10)`, `h == *(this+0x14)`, e o par `*(this+0x18)/+0x1c` é 0 ou igual a w2/h2) e retorna 0; senão varre a tabela das 12 resoluções padrão em `DAT_180263e14` e retorna o índice (0..11) ou `0xffffffff`. No `201030` é chamado com flag 1 (sempre a busca). **O `00fec0` (método 27) é só `return 0`** — os métodos 19 e 27 apontam para ele, então a validação da fase 3 do `201030` sempre passa (validador desativado).
- **P79d — o papel semântico do dword +0x80 fora do VIDSRC (RESOLVIDO).** **A cadeia do lado do app, completa:** `36d70` → `71350` ("Initializing Core Video Source", chama a fábrica `1df640` com o config em `param_1+0x60` — só callbacks +0x08/+0x10 e +0x18/+0x1c) e `1e11c0` → `1eee40` (set-camera por nome: refresh `1ee480` + `204c40` sob o CS) → `204130` (acha o índice pelo symbolic link; não achou → "The given UUID is not found! Selecting the first device " e −1) → `2042f0` (o apply no streamer: índice em +0x3c, casa o formato, caso especial 1920x1080 = 0x780/0x438, byte +0x99 = 1). **Nenhuma dessas funções toca o settings+0x80** — e a varredura no disassembly confirma que os únicos stores em +0x108 de objeto heap no VIDSRC são o zero do ctor, as cópias e os save/restore (`1e3cb0` 0x1801e3d6a/0x1801e3dab, `1e4050` 0x1801e4e86/0x1801e4ec4). **É um campo reservado/adesivo, 0 nesta build, sem escritor no Core** — o mesmo padrão do flag +0x2f6b (C88) e do índice +0xf2e0 (C92).
- **P79e — o `1f0ce0`, o `1f0530` e a janela oculta (RESOLVIDO).** **O `1f0ce0` é só um invólucro:** chama o `1f0d60` e loga `"[VIDSRC] Exiting device change message window thread"`. **O `1f0d60` é o corpo:** `1e8a90()` cria a janela; sucesso → "Created device change message window - entering message loop" + loop `GetMessageW(&msg, *(reader+0x2f0), 0, 0)` (WM_CLOSE 0x10 → "Received window close message" + break; resto → `TranslateMessage`/`DispatchMessageW`); depois "Destroying device change message window" + `1e9230(reader)`. **O `1e8a90`:** classe **`"DeviceManager"`** (WndProc `1e7420`, `GetModuleHandleW(NULL)`), `CreateWindowExW` com o reader como lpParam, HWND em **reader+0x2f0**, reader em `GWLP_USERDATA` (−0x15), **dois** `RegisterDeviceNotificationW` com o mesmo `DEV_BROADCAST_DEVICEINTERFACE` (size 0x20, tipo 5, GUID **`{E5323777-F976-4F5B-9B55-B94699C46E44}` = KSCATEGORY_VIDEO_CAMERA**) → handles em **reader+0x2f8** (capture) e **reader+0x300** (video); falhas → "Failed to register window class. Error: ...", "Failed to create window. Error: ...", "Failed to register capture device notification. Error: ...", "Failed to register video device notification. Error: ..." + `0x80004005`. **O `1e9230` desfaz na ordem inversa** (unregister ×2, `DestroyWindow`, `UnregisterClassW`), sempre continuando após falha, com o mesmo `0x80004005`. **O `1f0530` completo:** varre o vetor de formatos (entradas 0x68 B) comparando o symbolic link (entrada+0x30) com o link atual (reader+0xb8); achou → log **"Found matching device at index \<i\> with symbolic link: \<link\>"** e **`*(reader+0x90) = i`** (settings+0x08); depois copy-ctor `1e2850` + `205560` (falha → "Failed to update camera status: \<código\>").
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C180** (o lançador é o `cuLaunchKernel` (driver API), não o `cudaLaunchKernel` (runtime API) — precisa a R79 §3; a string `"cudaLaunchKernel"` no trace é só o nome de trace). **Observações desta rodada:** O80-1 (o `19f390`/`19da70` têm 68 callers cada — as mesmas 68 funções; o molde push+pop+launch é universal); O80-2 (o `calls_to.py` reporta o caller do `1578d0` como "func 0x1801563a8" por causa do `.pdata`, mas o call site 0x1801564fb está dentro do `1562f0` — não há função separada `1563a8`); O80-3 (no `11b760`, o log `"Validating "` imprime o array em +0x40 e o struct do `OTAGetPath` recebe o array param_2 — o sentido exato dos dois arrays fica como resíduo); O80-4 (o byte +0x50 do struct OTA é escrito e nunca lido no `11b760` — byte adesivo, como o +0x80); O80-5 (o GUID do `1e8a90` é KSCATEGORY_VIDEO_CAMERA — as duas notificações usam a mesma classe); O80-6 (o registro de lançamento tem 7 qwords, mas o `19f390` só consome 5 — os bytes 40..55 não são lidos); O80-7 (no worker `157bf0`, os slots de pilha do próprio worker servem de destino do pop do `19f390`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 81:** o `1b2540`/`1b2440` (o push do registro de lançamento e os 2 qwords extras) e o `1b00b0`/`19f6f0`/`1af770` (a resolução do kernel: o slot `DAT_1802d9f38` e a checagem de ocupância); o r13 e o param_7 do `130ad0` (os 2 args de pilha do `11c000` no lado vídeo) e o byte +0x50 do struct OTA; o `1e11c0` (quem chama o `1eee40`) e o `36d70` (quem chama o `71350`); o `1e0c90`/`1e0c70` (o holder das settings) e o `2074a0` (a fábrica de source do `2042f0`); o `19f260` (o último erro CUDA) e o `1b2380`/`1b2650` (o contexto e o reporte de erro); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 567–576 (§5 do MAPEAMENTO) / 553–562 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (576 = 562 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA80.md`.

### 7.82 Rodada 81 (2026-12-05). Itens 563–572 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P80a — o `1b2540`/`1b2440` (o push e os 2 qwords extras) (RESOLVIDO).** **O registro de lançamento tem 7 qwords, e os bytes 40..55 são os ponteiros prev/next da lista duplamente encadeada:** o `1b0450` escreve dwords 0–2 = grid (X,Y,Z), dwords 3–5 = block (X,Y,Z), qword[3] = param_4 (sharedMem), qword[4] = param_5 (stream), qword[5] = 0, qword[6] = 0; o `1b2540` (push) usa o array inline de 2 registros (TLS+0x08..+0x77, contador em +0x78) enquanto a contagem é < 2, e a partir daí aloca nós de 0x38 B no heap próprio (`1b0c20`/`1b0b60`, heap `DAT_1802dae30` sob o CS `DAT_1802dae08`) e os encadeia — aí qword[5] (+0x28) vira o prev e qword[6] (+0x30) vira o next, o que o `1b24a0` confirma (devolve `out[6] = nó[6]` e zera o prev da nova cabeça). **A "fila" é uma pilha (LIFO)**, não uma fila: no modo array o pop tira o último índice, no modo lista tira a cabeça. **O `1b2440` (init preguiçoso, chamado só pelo `1b2660`):** +0x84 = −1, +0x80 = 0 (o slot de erro), +0x88 = 0x40, 64 qwords zerados em +0x90..+0x290, byte +0x290 = 1. Objeto TLS (base TLS+0x9000): +0x00 cabeça, +0x08..+0x77 array inline, +0x78 contador, +0x80 erro, +0x84 −1, +0x88 0x40, +0x90..+0x290 64 qwords, +0x290 inicializado. Callers: `1b2540` ← `19f460` só; `1b2440` ← `1b2660` só; `1b24a0` ← `19f390` só; `1b0450` 2 calls, os dois no `1b2540`; `1b2660` 22 calls em 19 funções.
- **P80b — o r13 e o param_7 do `130ad0`, e o byte +0x50 do struct OTA (RESOLVIDO, com CORREÇÕES C181 e C182).** **No `130ad0` (call 0x1801313ec): param_5 (rsp+0x20) = r13 = begin do vetor de display-names** (vetor em rsp+0x68: 3 iniciais {`"NVIDIA MaxineThinClient Dependency DLLs"`, `"Green Screen Models"`, `"Face Detection Models"`} + pushes Low Light, Face Gaze Warp, Studio lighting; r13 lido em 0x180131253) **e param_7 (rsp+0x30) = `[rbp−0x80]` = begin do vetor de out-paths** (vetor em rbp−0x80: {`param_1+0x08`, `+0x10c`, `+0x418`} + pushes `+0x724`, `+0x828`, `+0xe40`); param_6 = 0, param_8 = 1. **C181: o lado vídeo tem 6 modelos, não 7** (3 iniciais + 3 pushes, nos três vetores): `NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, **`nvbcast_ar_gw`** (o gaze warp — os olhos), `nvbcast_vfx_rl` (todos com dword 0x71). **C182: no `1089a0` (áudio) é a mesma ordem** — param_5 = array em rbp+0x118 (display-names), param_7 = array em rbp+0xf0 (os 5 buffers de out-path de 0x110 B em rbp+0x240/0x350/0x460/0x570/0x680) — a R80 §2.3 tinha os dois trocados. **O byte +0x50 do struct OTA é adesivo:** escrito (0) em `0x18011c149` e nunca lido em `11b760`/`11c000`/`130ad0`/`1089a0` — o mesmo padrão do dword +0x80 das settings, do flag +0x2f6b (C88) e do índice +0xf2e0 (C92).
- **P80c — o `"Validating"` do `11b760` e o layout do struct do `OTAGetPath` (RESOLVIDO).** **O log imprime o display-name:** `*(param_1[8] + i*8)` = array em +0x40 = param_5 (fecha o O80-3). **O struct do `NVSDK_NGX_OTA_UPDATES_GetPath` (0x30 B)**, montado em rbp+0x40 (0x18011ba98–0x18011bade), copiado por 3× `movups` para rbp+0x70 e passado por ponteiro: +0x00 dword versão = 2, +0x04 dword = 0x71 (o dword da entrada de modelo), +0x08 dword = deviceId, +0x0c gap, +0x10 qword = ponteiro do nome (`"NVIDIA MaxineThinClient"`), +0x18 dword = param_3×2 (= 2; r13d = param_3×2 em 0x18011b79e–0x18011b7a2), +0x1c gap, +0x20 qword = out-path (elemento i do param_7), +0x28 qword = nome do modelo (elemento i do vetor).
- **P80d — o `1b00b0` por dentro (RESOLVIDO, com CORREÇÃO C183).** **O `19f6f0` é o hash FNV-1a de 32 bits do ponteiro host** (seed `0x811c9dc5`, primo `0x01000193`), baldes encadeados, `*param_4` = hash cheio — 45 call sites em 30 funções. **Slots do driver, identificados pelo nome resolvido pelo `1a1c90`: `DAT_1802d9f38` = `cuKernelGetFunction`** (`0x180253708`), **`DAT_1802d9dd8` = `cuModuleGetFunction`** (`0x180253620`), `DAT_1802dac58` = `cuFuncGetName` (`0x180253f90`), `DAT_1802d9f20` = `cuLibraryGetModule` (`0x1802536f0`), `DAT_1802d9d48` = `cuCtxPushCurrent` (`0x1802560b8`), `DAT_1802d9d30` = `cuCtxPopCurrent` (`0x1802560a8`), `DAT_1802d9e90` = `cuLibraryLoadData` (`0x180253698`). **C183: o `2d9f38` é o `cuKernelGetFunction`, não o `cuModuleGetFunction`** (a R80 §1.6 dizia "provavelmente o `cuModuleGetFunction`"; a prova é a string e a aridade: 2 args no `1b00b0`, 3 args no `1af770`). **O `1af770` NÃO é checagem de ocupância — é init preguiçoso:** se +0x10 != 0 → 0; senão `1b0490` escolhe a entrada, `*(+0x28)` = handle, flag 0 → `19f380(erro em +0x18)`, senão `cuModuleGetFunction(+0x08, módulo, nome em +0x30)`; o erro 500 só é tolerado quando param_3 == 0 (o `1b00b0` passa 1); depois `1b0dc0` registra no mapa e `*(+0x10) = 1`. **A cadeia:** `1af6a0` (resolve kernel → CUfunction + `cuFuncGetName`; kernel 0 → `0x62`; único caller `19daf2`) → `1af860` (garante carregado: flag +0x50, handle +0x08, erro +0x18; `cuCtxPushCurrent`/`cuLibraryGetModule`/`cuCtxPopCurrent`) → `1b0490` (escolhe o primeiro dado-de-função usável da lista; erro → `19f380(*(nó+0x18))`) → `1b0dc0`/`1b1840` (insere no mapa, nó de 0x20 B, grow `1b2130`) → `1ae190` (call-once `1b2cf0`) → `1ae1f0` (**`cuLibraryLoadData`** com JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` e os dois arrays de símbolos globais montados da lista — byte +0x33 filtra, nó[3] = nomes, nó[0] = endereços — + libraryOptions {1 ou 2, 1, 1}). Struct de dados-da-função: +0x08 handle, +0x10 erro/inicializado, +0x14 once-flag, +0x18 erro, +0x28 CUfunction, +0x30 nome, +0x38/+0x48 elos, +0x50 carregado. **O `19f380` é identidade** (`return param_1`).
- **P80e — `1e11c0`/`36d70`, `1e0c90`/`1e0c70`, `2074a0`, `19f260`/`1b2380`/`1b2650` (RESOLVIDO).** **O `1e11c0` é o set-camera por nome do app:** copia a wstring via `00bd90` (cópia de `std::wstring`, `size*2+2` B), chama o `1eee40`, libera a entrada e retorna o status; único caller: o `71e70` (0x180071ffe). **O `71e70` é o orquestrador de streaming do app** (disassembly; fora do banco do Ghidra): `"Set Video Source Streaming State: "`, `"Requested to start video streaming"` → `1e0c70` + `6ff50` + `23b40` → `"Started video streaming"` ou `"Could not start video streaming. Err: "`, `00bd90` + `1e11c0` → `1e0c70` + `6ff50` + `23b40` + `1e13a0`, `"Requested to stop video streaming"` → `"Failed to stop video streaming -- skip setCameraIndex"`. **O `36d70` é o init do CRMAIN** (disassembly; `.pdata` 0x180036d70..0x1800377cf): `"Entering Maxine Core initialization"`, valida o driver (`"Graphic driver validation failed | error: "`), chama o `71350` em 0x180037467 e depois `72600`/`731f0`/`73930`, e guarda `"OTA validation failed for all available tensor-core GPUs."`; único caller: o `09820` (0x180009939). **O `1e0c90` é o holder lazy do objeto da fonte** (8 B, `DAT_1802dc248`, nasce 0; único caller `71350`). **O `1e0c70` é o snapshot das settings via `1ee000`** (refresh `1ee480` — falha != 0 e != −201 → `"[VIDSRC] Unable to refresh camera devices after resume. Error: "` — + cópia `1e2850` sob o CS em +0x2b0) e devolve o status; 6 calls em 5 funções (`701b0`, `71350`, `71580`, `71e70` ×2, `72470`). **O `2074a0` é a fábrica da source** (0x1a0 B, ctor `2074f0` = `CameraSourceReader`: vftable, +0x20 = 1, +0x30 = −100, +0x68 = 7, listas +0xd0/+0x190, mutexes +0xf0/+0x140), com **2 callers** (`2042f0` e `204cc0`). **O último erro CUDA vive no slot TLS+0x80:** o `1b2650` escreve (16 callers) e o `19f260` lê via `1b2490` (2 call sites, os dois no `19e3c0`); o `1b2380` é o getter do contexto via `1b11a0` (vtable +0x10 com retry `1b1270`/`1b1510`/`1aec40`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C181** (o lado vídeo do `getOTAPaths` tem 6 modelos, não 7 — precisa a R80 §2.3/§2.4 e §8 item 572); **C182** (os arrays param_5/param_7 do caller de áudio estavam trocados na R80 §2.3 — em ambos os callers, param_5 = display-names e param_7 = out-paths); **C183** (o slot `DAT_1802d9f38` é o `cuKernelGetFunction`, não o `cuModuleGetFunction` — precisa a R80 §1.6; o `cuModuleGetFunction` é o `DAT_1802d9dd8`). **Observações desta rodada:** O81-1 (o Ghidra com `-noanalysis` não tem `36d70` e `71e70` no banco — lidos no disassembly, limites confirmados pelo `.pdata`); O81-2 (o `1af770` não é ocupância, é init preguiçoso); O81-3 (o `19f380` é identidade); O81-4 (o `2074a0` tem um segundo caller, o `204cc0`); O81-5 (os helpers da pilha têm 1 caller cada: `1b2540` ← `19f460`, `1b2440` ← `1b2660`, `1b24a0` ← `19f390`; o `1b0450` tem 2 calls, os dois no `1b2540`); O81-6 (o `19f6f0` é o lookup universal da camada CUDA: 45 call sites em 30 funções); O81-7 (o `1b2660` tem 22 calls em 19 funções; o `1b2650` tem 16 em 16); O81-8 (a string `"OTA validation failed for all available tensor-core GPUs."` vive no init do CRMAIN, não no caminho de vídeo); O81-9 (a área de 64 qwords em TLS+0x90..+0x290 e o +0x84 = −1 não têm leitor conhecido); O81-10 (o enum exato das libraryOptions do `cuLibraryLoadData` fica como pendência fina); O81-11 (o retry do getter de contexto `1b1270`/`1b1510`/`1aec40` não foi decompilado).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 82:** o `1b2130` (o grow/rehash do mapa hash) e o `1b11a0` por dentro (`1b1270`/`1b1510`/`1aec40` — o retry do getter de contexto); o `204cc0` (o segundo caller do `2074a0`) e o `71e70` completo + o `1e13a0` (o stop do streaming); o `36d70` completo (`72600`/`731f0`/`73930` — os outros subsistemas do init) e o `09820` (quem chama o `36d70` — a entrada do app); a área de 64 qwords em TLS+0x90..+0x290 e o dword +0x84 = −1, e o enum exato das libraryOptions do `cuLibraryLoadData`; o `1ae190`/`1b2cf0` (o call-once) e o `1ee480` (o refresh de dispositivos) completo; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 577–586 (§5 do MAPEAMENTO) / 563–572 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (586 = 572 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA81.md`.

### 7.83 Rodada 82 (2026-12-05). Itens 573–582 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P81a — o `1b2130` (grow/rehash) e o `1b11a0` por dentro (RESOLVIDO).** **O `1b2130` escolhe o menor primo >= desejado na tabela `DAT_180256640`** (24 entradas: 0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161 — primos, razão ~1,5×), aloca os baldes zerados via `1b0ac0(8, n)` no heap próprio, rehasheia nó a nó (`hash % novoN`, hash em nó+0x18) e libera o array antigo; 5 callers (`1b1840`, `1b18dc`, `1b197d`, `1b1c8d`, `1b1e1d`). **O `1b2070` é o gêmeo**, idêntico exceto o hash em nó+0x10 (nós de 0x18 B contra 0x20 B); 4 calls em 3 funções (`1b0fe0`, `1b1120`, `1b1510` ×2). **O `1b11a0` (getter do contexto):** vtable+0x10; param_3 == 0 devolve o local mesmo com erro; senão `1b1270` → `1b1510` → `1aec40`. **O `1b1270`:** `cuCtxGetCurrent` + `1a1a60` (acha o registro do ctx); ctx 0 ou com registro → TLS + `1b23b0` (conta) + lê +0x84 (−1 → o loop de tentativa: `1b22b0`+`1b21f0` por dispositivo até um aceitar, != 46; `cuCtxSetCurrent(0)` antes se count > 1 e 46); ctx sem registro → `cuCtxGetApiVersion`, 709 → 49, versão < 3020 → 49. **O `1b1510`:** recria o contexto (`cuCtxGetCurrent`, `cuCtxGetDevice`, `1a1a10`, `1aeb60`, vtable+0x00) e o reinsere no mapa com FNV-1a inline + grow `1b2070`. **O `1aec40`:** valida e **descarrega** os dois mapas do ctx (`1b1dc0` poda o A, `1b1900` reconstrói o B; por entrada `1b05e0` valida e destrói, `1ae0b0` valida o módulo) e os zera. **O `1b2380` é thunk `jmp` para o `1b11a0`** (C184). **O `1a1a60`** acha o registro de um ctx no array (com tradução via vtable+0x10); **o `1a19f0`** lê o array global com checagem de limites (fora → 101); **o `1b21f0`** torna um dispositivo corrente (`cuCtxSetCurrent`, `1b1400`, restaura o ctx salvo); **o `1af940`** resolve chave→valor no mapa (ou o fallback).
- **P81b — o `204cc0` e o `71e70` completo + o `1e13a0` (RESOLVIDO, com CORREÇÃO C185).** **O `204cc0` é o select da fonte por índice ou UUID** (o `1eeee0` é o apply público por cima; único caller: o `1e1220`): índice fora do intervalo → `"The given UUID or index is not found!"` e −201; UUID não achado → índice 0; flag VSR com lista vazia → `"VSR resolution selected but resolution list is empty; cannot substitute native mode"`; cria via `2074a0` (nulo → −200), abre via vtable+8 e +0x10, troca o holder e loga `"======THE SELECTED VIDEO SOURCE====="` + `"NAME : <nome>"`; já com source → −40. **O `71e70` completo** (`SetVideoSourceStreamingState`, disassembly 0x180071e70..0x180072235): duas travas (`1bad18`/`1bad78`, app+8 e app+0x150), snapshot (`1e0c70`) + move-assign (`06ff50`, app+0x90) + destrutor (`023b40`); start via `1e13a0` → `1f0380` (vtable+0x40, com refresh e −100 → −201) e stop via `1e0bc0` → `1edf40` (vtable+0x50, sem refresh); flag +0x88; logs `"Set Video Source Streaming State: "`, `"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Stopped video streaming"` / `"Could not stop video streaming. Err: "`; os dois erros logam `"Failing to start streaming."` (copia-e-cola); 5 call sites em 3 funções (`27410`, `31780` ×3, `32750`). **C185: o `1e13a0` é o START, não o stop** (a R81 §5.3 dizia o contrário); a string `"Failed to stop video streaming -- skip setCameraIndex"` vive nos vizinhos `71580`/`71c00`, não no `71e70`. Os thunks `1e0bc0`/`1e13a0` são `mov (%rcx),%rcx; jmp` (por isso o `calls_to.py` achava 0 callers do `1edf40`).
- **P81c — o `36d70` completo e o `09820` (RESOLVIDO).** **O `09820`** (0x180009820..0x18000995b, fora do `.pdata`) loga `"[DLLENT] Entered Initialize MTC Core"`, valida obj != null (−41) e versão == 0x28 (40; senão −42) e chama o `36d70`. **O `36d70`** (disassembly; `.pdata` 0x180036d70..0x1800377cf): `"Entering Maxine Core initialization"`; valida o driver (`04a840`), `0524b0` == 0 → −7512, `SetPriorityClass(ABOVE_NORMAL)` (falha só logada), trava global+0xf108, já inicializado → `"Maxine Core already initialized. Returning success."`, pré-seleção da melhor GPU (`02d9a0`, falha → `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."`), copia 0x120 B de +0xf2e0 para +0xf400, lança 3 threads (+1 condicional), OTA via `03e480` (falha → `"OTA validation failed for all available tensor-core GPUs."`, acumula sem abortar), e os subsistemas em sequência acumulando o **último** erro em r15d: `71350` (vídeo), `72600` (Output Bridge — `"Succesfully created VCam Output Bridge"` [sic], 3840×2160), `731f0` (State Manager — 3 listeners, ids 1/2/3), `73930` (Media File IO — wrapper do `0ba830`), `333f0`; junta as threads, lê os erros em +0xf560/+0xf564, loga `"MTC Core initialized. Overall Status: "` + a duração, aloca 32 MiB via `1b3814` (global+0x2f10) e retorna r15d.
- **P81d — a área de 64 qwords e o enum das libraryOptions (RESOLVIDO, com CORREÇÃO C186).** **Os 64 qwords em TLS+0x90..+0x290 são um registro por ordinal de dispositivo** — espelho do array global em `1a1b40()+0x80`, lido via `1a19f0` (fora do intervalo → 101); +0x88 = a contagem (0x40 = ainda não enumerado); **+0x84 = o índice preferido, sempre −1** (só o `1b2440` escreve, em nenhum caminho encontrado — o `1b1270` sempre cai no loop de tentativa); +0x80 = último erro CUDA. O registro por dispositivo é {+0x00 ordinal, +0x08 CUcontext (`cuDevicePrimaryCtxRetain`), +0x10 ctx salvo, +0x18 inicializado, +0x20 CS} e o `1b1400` o inicializa/valida (201 → `cuDevicePrimaryCtxRelease` + recria; 46 → próximo). **Segunda leva de slots do driver** (tabela de nomes do `1a1c90`): `d9ba0` = `cuCtxSetCurrent`, `d9bc8` = `cuCtxGetCurrent`, `d9be0` = `cuCtxDetach`, `d9bf0` = `cuCtxGetApiVersion`, `d9c08` = `cuCtxGetDevice` (1 arg), `d9ab8` = `cuDevicePrimaryCtxRetain`, `d9ac8` = `cuDevicePrimaryCtxRelease` — cada um com versão mínima do driver (4000, 4000, 2000, 3020, 2000, 7000, 7000) e fallback no stub `0x18019ff30`. **C186: o enum `CUlibraryOption` é 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED`** (docs oficiais CUDA 13.5) — no `1ae1f0`: libOptions = {1, 0}, libValues = {1, &tabela de 4 qwords em funcData+0x18..+0x30}, numLibOptions = 1 ou 2 conforme o byte funcData+0x38 (a R81 §4.8 dizia "{1 ou 2, 1, 1}" — o "1 ou 2" era o numLibOptions).
- **P81e — o call-once `1ae190`/`1b2cf0` e o refresh `1ee480` (RESOLVIDO).** **O `1b2cf0` é spin-lock com `SwitchToThread`** (estado 0=nunca, 1=rodando, 2=pronto; falha do callback volta o estado para 0 — tenta de novo na próxima vez); o `1ae190` usa-o para o `1ae1f0` e devolve o erro guardado em +0x10. **O `1ee480` (refresh após o resume):** sob o CS do reader+0x2b0, +0x2da == 0 → 0, +0x2d9 != 0 → −204; log `"[VIDSRC] Discovering camera devices after system resume"`; re-enumera via `1eb750`; procura a UUID salva com flag != 0 e lista de resoluções não vazia (senão, o primeiro usável); reconstrói a lista do reader (`1e8750`/`1e25e0`), substitui as settings (`1eed00`/`1e3a10`), põe o índice em +0x14c, reabre via `1f0530` e notifica o callback +0x360 com (2, índice) ou (3, −1); sem dispositivo → −201. **O `1b0ac0` é o calloc com checagem de overflow** no heap próprio (HeapAlloc flag 9, sob o CS); **o `1af940`** resolve chave→valor no mapa; **o `1a1b40`** é o getter do global CUDA; **o `0bda60`** é só `return *param_1`.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C184** (o `1b11a0` tem 3 caminhos de entrada, não 2 — o `1b2380` chega por `jmp`, não por `call`; o mesmo vale para `1e0bc0`→`1edf40` e `1e13a0`→`1f0380` — precisa a R81 §5.8/§5.9 e §12); **C185** (o `1e13a0` é o START, não o stop — precisa a R81 §5.3, §9.3 e §8 item 583; a string `"Failed to stop video streaming -- skip setCameraIndex"` vive nos vizinhos `71580`/`71c00`); **C186** (as libraryOptions são {1, 0} com valores {1, &tabela} e numLibOptions 1 ou 2 — precisa a R81 §4.8 e §8 item 579); **C187** (o `1aec40` não é só validação — ele descarrega os dois mapas do ctx — precisa a R81 §5.9). **Observações desta rodada:** O82-1 (o `calls_to.py` só casa `call` — perde tail-jumps; 3 casos: `1b2380`→`1b11a0`, `1e0bc0`→`1edf40`, `1e13a0`→`1f0380`); O82-2 (o Ghidra com `-noanalysis` não tem `72600`/`731f0`/`73930`/`09820` no banco — lidos no disassembly; o `09820` também não está no `.pdata`); O82-3 (a tabela de primos tem 24 entradas — além de 102161 o grow lê além da tabela); O82-4 (o `1b2070` é o gêmeo do `1b2130`, hash em nó+0x10 vs +0x18; o `1b1900` tem uma cópia inline do grow); O82-5 (o FNV-1a aparece inline em 3 lugares: `1b1510`, `1b1900`, `19f6f0`); O82-6 (o `1b1270` usa os códigos CUDA 46, 49 e 201; versão mínima da API é 3020); O82-7 (o `71e70` tem 5 call sites em 3 funções; o `1e0bc0` tem 4 callers; o `1eeee0` tem 1 caller; o `1b23b0` e o `1a1a60` têm 1 caller cada); O82-8 (o `36d70` acumula o último erro e o erro do OTA não aborta); O82-9 (o `1b3814` é um alocador: 32 MiB no `36d70`, N quadros 4K no `72600`); O82-10 (`"Succesfully created VCam Output Bridge"` com erro de ortografia no binário); O82-11 (o `1edf40` não faz refresh, não checa −100 e não trava o CS — o `1f0380` faz os três); O82-12 (o `09820` valida a versão == 0x28 — obj nulo → −41, versão errada → −42).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 83:** os helpers do rebuild do contexto (`1a1a10`, `1aeb60`, `1afe30`, `1aebd0`) e os validadores por entrada (`1af060`/`1aee40`/`1af120`/`1af440`/`1af500`); os outros mapas — os 4 callers restantes do `1b2130` (`1b18dc`, `1b197d`, `1b1c8d`, `1b1e1d`) e os 2 do `1b2070` (`1b0fe0`, `1b1120`); o `04a840`, o `0524b0`, o `03e480`, o `0344c0` e o `333f0` no `36d70`; o `0ba830`, o `20b430`/`20b6d0`, o `1b3814` e o `1df1f8`/`1df1f2` + as 4 threads do init; os callers do `71e70` (`27410`, `31780`, `32750`), os vizinhos `71580`/`71c00` e o `1e1220`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 587–596 (§5 do MAPEAMENTO) / 573–582 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (596 = 582 + 14).

  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA82.md`.
### 7.84 Rodada 83 (2026-12-05). Itens 583–599 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P82a — os helpers do rebuild do contexto e os validadores por entrada (RESOLVIDO).** **O `1a1a10`** acha o registro de um dispositivo por ordinal no array (varredura linear; fora → 101; callers `19e9e0` e `1b1510`); **o `1aeb60`** zera o struct de contexto de 0xb0 B (`{+0x00 CUcontext, +0x08 registro, +0x10/+0x28/+0x40/+0x58/+0x70 mapas, +0x88 CS}`) e inicializa a CS; **o `1afe30`** insere uma chave no mapa do ctx em +0x40 (nó de 0x18 B, grow `1ae7d0`; callers `1b1510` e `1b1f50`); **o `1aebd0`** destrói o struct (`1a0760` ×6 + `DeleteCriticalSection`; callers `1b0fe0`, `1b1120` e os dois trechos do `1b1510`). **O `1af060`** cria o dado-da-função de 0x58 B e o insere via `1afbf0` no mapa em +0x70; **o `1aee40`** valida a lista em +0x50 (resolve via `1b0490`/`1af860`, cria o dado de 0x50 B, insere via `1afbf0`/`1afcb0`, carrega via `1af770`); **o `1af120`** valida a lista em +0x40 (resolve via o slot do driver `DAT_1802d9dd8`, cria o dado de 0x40 B, FNV-1a inline — o 4º lugar — grow `1b02d0`); **o `1af440`/`1af500`** removem uma entrada do mapa e liberam a lista encadeada + o nó (decrementam a contagem, grow `1b0390`). Por baixo: **o `1a0760`** destrói um mapa inteiro (11 calls em 4 funções); **o `1afbf0`/`1afcb0`** são os inserts de nós 0x20 B/0x18 B (grow `1b0390`/`1b02d0`); **o `1b07b0`** destrói os mapas de um contexto (`1b1c30` + `1b1dc0` + `1b05e0` + `1a0760`); **o `1af770`** carrega a função (`1b0490` + slot `d9dd8` + `1b0dc0`; 500 = "não achado, tudo bem"); **o `1af5c0`** copia um nome para um holder com refcount; **o `1b0dc0`** registra a função no mapa global via `1b1840`. **C190: as 3 tabelas de primos são idênticas** (`DAT_180256640`, `DAT_180256510`, `DAT_180253110` — os mesmos 24 valores) — há 5 grows (`1b2130`, `1b2070`, `1b0390`, `1b02d0`, `1ae7d0`) e 3 cópias da mesma tabela.
- **P82b — os outros mapas (RESOLVIDO).** **O `1b1840`** é o insert no mapa de nós 0x20 B (grow `1b2130`); **o `1b1900`/`1b197d`** reconstrói o mapa B (`1af940` + FNV-1a inline + cópia inline do grow); **o `1b1c30`/`1b1c8d`** poda o mapa B e **o `1b1dc0`/`1b1e1d`** poda o mapa A — gêmeos que só mudam o campo do nó que guarda o dado ([2] contra [1]); **o `1b0fe0`** destrói todos os contextos de um mapa (vtable+8, `1b07b0`, `1aebd0`, free, remove + grow `1b2070`; único caller `19fa43`) e **o `1b1120`** destrói um por chave (único caller `1b0e40` — o callback de registro do `1b1510`). **C192: os 5 call sites do `1b2130` vivem em 5 funções no `.pdata`** (`1b1840`, `1b18dc`, `1b197d`, `1b1c8d`, `1b1e1d`) — o Ghidra funde os pares adjacentes; o `1b1510` também é dividido no `.pdata` (3 trechos).
- **P82c — o `04a840`, o `0524b0`, o `03e480`, o `0344c0` e o `333f0` (RESOLVIDO).** **O `04a840`** exige o driver >= `0xdfad` (57261 = **572.61** — casa com a R22); abaixo → −54; falha ao ler → −54 (ou −11984 se o erro for −6). **O `0524b0`** é o "há GPU com tensor core?" (enumera via `19a380`, lê os atributos `0x20010`/`0x20050` via `19a450`/`19a790`; 1 se algum tiver o campo != 0 e o outro > `0x15f` (351); 0 → −7512). **O `03e480`** é a validação OTA por GPU (enumera candidatos via `106a80`, dedup, pré-selecionado primeiro; por GPU log `"Validating the Video OTA for GPU index = <N>"`, checa via `07e110`, atualiza via `02db00`, sucesso copia o bloco 0x120 B para +0xf2e0/+0xf400 e loga `"Selected GPU index = <N> after successful Video OTA validation."`; sem candidato → −7512; todos falham → −7513). **O `0344c0`** é o init da telemetria (`04a840` + `0524b0`; falha → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + descarta os eventos + −7512; já inicializada → 0; senão lança a thread via `_beginthreadex(016610, {global, 0347e0})`, handle +0xf708, id +0xf710). **O `333f0`** é o init do effect handler (`088820`, re-seleciona a GPU via `02d9a0` se o índice < 0, `092bc0`, config com callbacks `029610`/`03fdf0` e `07d180(+0x2668, config)`; falha → `"Failed to find any valid GPU for effect handler initialization."` e −7512).
- **P82d — o `0ba830`, o `20b430`/`20b6d0`, o `1b3814`, o `1df1f8`/`1df1f2` e as 4 threads do init (RESOLVIDO, com CORREÇÕES C188/C189).** **C188: o `1b3814` não é um alocador — é um thunk `jmp 1b2e48` (`operator new`, malloc em loop com `_callnewh`; 1.176 calls em 618 funções; o `1b3814` tem 45 calls em 31).** **C189: o `1df1f2` não é join/detach — é um thunk para o `terminate` do CRT** (`1df1f8` é o thunk para o `_beginthreadex`; imports `0x180229970`/`0x180229978` de `api-ms-win-crt-runtime-l1-1-0.dll`); os 5 `terminate()` no `36d70` são os ramos "impossível" do epílogo do join; o join normal é `1ba970` + `1ba978` com `1bb3ac(2)/(5)/(6)`. **As 4 threads:** `02b450` (a janela de notificação de mudança de adaptador — `RegisterClassA` + `CreateWindowExA` + `RegisterDeviceNotificationA` + loop `GetMessage` com WndProc `04aad0`); `036cd0` (copia as strings de +0xfc10/+0xfc18/+0xfc38 para +0xa30/+0xa38/+0xa58 e chama o `06cc30(+0x8b0)` — o erro vai para +0xf564); `0377d0` (o perf monitor: `173f40` + `175b90` com device id/subsystem id; depois `03de50` + `176f80`); `036d50` (chama o `033830(global, 0)` — o erro vai para +0xf560). **O `0ba830`** é o init do Media File IO (nulo → −41; aloca 0x130 B, init via `0bb5b0`, log `"NvMxnCltMediaFileIO_Initialize successful"`); **o `20b430`** é o Create OB Inst (flag +4 de `20acd0` == 0 → −3; senão `20a860`); **o `20b6d0`** é o Initialize OB Mgr (nulo → −41; flag +4 = 1). Extras: **o `72830`** (buffer null → −41 `"Blank frame pool not initialized"`; senão `72930`); **o `72930`** (contador atômico com teto 300, log `"Entered Push Video Frame To Output"` uma só vez, tamanho != pedido → `72830` + `"Data size is not valid, pushing blank frame"`, senão `20b800`); **o `72b40`** (thunk: holder null → −4; senão `jmp 20b960` — invalida o SHM, modo 2); **o `725f0`** (2 instruções: devolve `app+0x88`); **o `90dc0`** (thunk: `7e880(obj+0xbc48)`).
- **P82e — os callers do `71e70`, os vizinhos `71580`/`71c00` e o `1e1220` (RESOLVIDO).** **O `27410`** é o stop por cima (trava global+0x2ba8, `1e0bd0(global+0x2b48)` — o stop do local processor — depois `71e70(app+0xa78, 0, 0)`; erro do `1e0bd0` → `"Failed to stop local processor background stream | status="`). **O `31780`** é o handler da notificação do OB Sink (tipo 1: estado 1/2 → stop `27410` + `72830`, estado 3 → start `71e70(...,1)` se `725f0` == 0 + `37a90` se `90dc0`; tipo 2: 1 DLL carregada, 2 DLL descarregada, 3 streaming iniciado, 4 streaming parado, 5 ativado do inativo, 6 totalmente inativo → stop; 0 callers diretos — callback registrado). **O `32750`** é o callback de estado do dispositivo de vídeo (status 0..3 → log + evento genérico 3 via `03fc60`; status 4 = em uso → `72b40(+0xc18, 2)` invalida o SHM, log `"kDevStatusDevinUse: ..."`, `71e70` stop e evento 9; 0 callers diretos). **O `37a90`** é o `LoadFileForLocalProcessorBGstream` (para o local processor; `.mov` → vídeo, resto → imagem; `"Unsupported file type"` → −10006; arquivo não existe → −10005; vídeo → `1e0990`; imagem → `1df770`; sem caminho → −10001; dados inválidos → −40; sem sessão → −41). **O `1e0bd0`** (trava holder+1, vtable+0x38, `1df580(holder,1)`, 0 ou −204; 6 callers) e **o `1df580`** (destrói o holder: vtable+0x38, vtable+0x10, free do vetor +0x48, `04d920` do mutex, free se flag). **O `71580`** (Set Camera Device por UUID) e **o `71c00`** (Set Camera Index) têm o mesmo esqueleto, mas divergem na falha do stop: o `71580` loga `"Failed to stop video streaming -- skip setCameraIndex"` **e continua** (só bloqueia o `1e1220`); o `71c00` loga a mesma frase **e retorna o erro**; `*settings == -100` → `"Early return as UI requested to turn off camera streaming"`. **O `1e1220`** copia as settings e chama o `1eeee0` (único caller: o `71580`); **o `1e13b0`** é thunk para o `1f04d0` (sob o CS, `reader+0x36c = *app+0x7c` e `*(holder+0x8c) = *app+0x7c`); **o `1e11b0`** é thunk para o `1eedd0` (refresh + `2042f0`, índice em +0x14c; 0 callers por `call`). **O `03fc60`** envia o evento genérico (aceita 1–18 e 22–26, não 19–21; sem callback em +0xf6f8 → −26529; desconhecido → −26530; 14 calls em 9 funções).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C188** (o `1b3814` é um thunk para o `1b2e48` — precisa a R82 §3.3.1 e o O82-9); **C189** (o `1df1f2` é um thunk para o `terminate` — precisa a R82 §3.2.1); **C190** (as 3 tabelas de primos são idênticas — precisa a R82 §1.1 e §1.2); **C191** (o padrão thunk se repete — `1e13b0`→`1f04d0`, `1e11b0`→`1eedd0`, `72b40`→`20b960`, `90dc0`→`7e880`, `1b3814`→`1b2e48`, `1df1f8`→`_beginthreadex`, `1df1f2`→`terminate` — precisa a R82 §7/C184 e §2.5); **C192** (os 5 call sites do `1b2130` vivem em 5 funções no `.pdata` — o Ghidra funde os pares — precisa a R82 §1.1 e §12). **Observações desta rodada:** O83-1 (o driver mínimo é 572.61 — casa com a R22); O83-2 (o `0524b0` usa os atributos `0x20010`/`0x20050` e o limiar 351 — fica para a 84); O83-3 (o `03e480` tem −7512 sem candidato e −7513 todos falham); O83-4 (o `333f0` re-seleciona a GPU via `02d9a0` — a segunda chamada no init); O83-5 (o `71580` continua após a falha do stop e o `71c00` retorna o erro — a mesma string, dois comportamentos); O83-6 (o `37a90` é o carregador do fundo do local processor); O83-7 (o `72930` tem contador com teto 300 e loga uma só vez); O83-8 (o `31780`, o `32750` e o `71580` têm 0 callers diretos — callbacks/API); O83-9 (o `1b2e48` tem 1.176 calls em 618 funções); O83-10 (as threads 2 e 4 escrevem os slots assíncronos +0xf564 e +0xf560); O83-11 (o `03fc60` aceita 1–18 e 22–26, não 19–21); O83-12 (o `37a90` tem 5 códigos só para o fundo: −10006, −10005, −10001, −40, −41); O83-13 (o endereço `0x1800333f0` precisa do zero extra — `0x180333f0` é outro endereço; o `pdata.py` e o extrator falham em silêncio com o endereço errado).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 84:** o slot do driver `DAT_1802d9dd8` + o `1b1f50` e o segundo caller do `1b0490`; o `0524b0` por dentro (o limiar 351, os atributos `0x20010`/`0x20050`, os `19a380`/`19a450`/`19a790`); o `0bb5b0`, o `20a860`, o `033830`, o `03de50`/`173f40`/`175b90`/`176f80`, o `06cc30` e o `72d70`; o `20b960`, o `7e880`, o `1e0990`/`1df770`/`1e0ce0`, o `20b800` e o `1b2e84`; os `16c20`/`50790`, o `29d00`, o `3d9e0`, o `0408d0` e o `2042f0`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 597–613 (§5 do MAPEAMENTO) / 583–599 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (613 = 599 + 14).

### 7.85 Rodada 84 (2026-12-05). Itens 600–616 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P83a — o slot do driver `DAT_1802d9dd8`, o `1b1f50` e o segundo caller do `1b0490` (RESOLVIDO, com CORREÇÕES C194/C195/C196).** **O `1b1f50`** insere uma chave no mapa em +0x40 de todos os contextos (varre os baldes, por nó `1afe30(nó[1], chave)`; único caller: o `1ae570`, em 0x1801ae69b). **O segundo caller do `1b0490` é o `1afd80`** — o loader de símbolos GLOBAIS (`1b0490` + `cuModuleGetGlobal` via o slot `DAT_1802d9df8`, 4 args, erro 500 → 13, flag em +0x38; callers `1af9c0` e `1afac0`), **irmão do `1af770`** (loader de FUNÇÕES via `cuModuleGetFunction`, slot `DAT_1802d9dd8`). **Os getters por cima:** o `1af9c0` devolve o handle da função (`*(dado+8)`, load preguiçoso se o byte +0xc9 != 0; 0 callers por `call` — via ponteiro/vtable) e o `1afac0` devolve o tamanho do global (`bytes` do `cuModuleGetGlobal`, conferindo o device pointer — divergiu → 13; 0 callers por `call`). **C194: a R83 §1.7 errou o slot do `1af120` — é o `d9df8` (`cuModuleGetGlobal`), prova: call site 0x1801af1ca.** **C195: a pendência do slot `d9dd8` da R83 §9.1 estava vencida — já resolvido na R80 (P80d; nome em `0x180253620` = `"cuModuleGetFunction"`).** **C196: o `1af770` vs o `1afd80` são irmãos função vs global.**
- **P83b — o limiar 351 e os atributos `0x20010`/`0x20050` do `0524b0`, e os `19a380`/`19a450`/`19a790` (RESOLVIDO).** **Os `19a380`/`19a450`/`19a790` são thunks NvAPI por `QueryInterface`** (refcount `DAT_1802d5454`, guarda `19a220(0,0)`, resolução preguiçosa, hooks antes/depois, sem ponteiro → −3). **IDs: `0xe5ac921f` = `NvAPI_EnumPhysicalGPUs`, `0xd8265d24` = `NvAPI_GPU_GetArchInfo`, `0xafd1b02c` = `NvAPI_GPU_GetGPUInfo`.** **O loader `19a0c0`:** `QueryInterface(0xad298d3f)` = init privado, `QueryInterface(0x150e828)` = `NvAPI_Initialize`, hooks `0x33c7358c` (antes) e `0x593e8644` (depois) — **os 3 IDs privados do ThinClientExt agora confirmados no Core**; `nvapi_pepQueryInterface` se modo 1. **O guarda `19a220`:** flag por índice, `199fd0` no init, `Sleep(100)` ×10 → −1. **`0524b0` cravado no disassembly: `tensorCores` (offset 20 do `NV_GPU_INFO_V2`, 0x20050) != 0 E `architecture_id` (offset 4 do `NV_GPU_ARCH_INFO_V2`, 0x20010) >= 0x160 (352, Turing ou mais novo; Volta GV100 = 0x150 fica fora).** **Bônus: o `1063d0`** casa CUDA→NvAPI pelo par (PCI bus id attr 0x21, PCI device id attr 0x22) e preenche os dois structs (sem casar → −11984; falhas → −11985/−12001).
- **P83c — o `0bb5b0`, o `20a860`, o `033830`, o `03de50`/`173f40`/`175b90`/`176f80`, o `06cc30` e o `72d70` (RESOLVIDO).** **O `0bb5b0`** é o ctor do Media File IO (2 mutexes + 2× `0bb530`, flags +0x90/+0x128 = 1). **O `20a860`** é o Create OB Inst: limites **1 vídeo / 2 áudios**, violação → −601 (`−0x259`) com os logs `"Maximum one instance..."` / `"Maximum N instance(s)..."`. **O `033830`** (thread 4 do init): escolhe 3 callbacks em +0xfc00/+0xfbf0/+0xfbf8 (`31770`/`32a20`/`3ce40`/`3d0d0`), `local_198 = 37a90`, `*(+0x2ba0) = 2bf70`, chama `7d800(+0x2668, config, 03fdf0, flag)`; 5 callers. **Perf monitor:** o `03de50` registra 5 contadores (`"Video Frame Local"`, `"Audio Buffer Mic Local"`, `"Audio Buffer Speaker Local"`, `"Frame Ingest"`, `"Frame Output"`); o `173f40` é o singleton thread-safe (44 calls em 23 funções); o `175b90` é o Init (ETW tracer sessão `"maxine_profiling_session"`, GUID `{0x881737d3, 0x4a9fe6da, 0xb3269aa6, 0x5a85f454}` em +0x90; System Stats em +0x98; falha → −4); o `176f80` é o shutdown. **O `06cc30`** é o Core Audio IO init (`StopPipeline(0)`, `MapDispatchTable`, `EnumAudioEndpoints` Spk/Mic com retry em −407, `GetDefaultAudioEndpoint`, `RegisterEventCallback`/`RegisterTelemetryCallback`, `StartPipeline` ×2 a 48000 Hz / 1920 amostras, +0x129 = 1, buffer 0x1e00 B em +0xf8). **O `72d70`** é o "Update Single Shm Output Bridge Mode" (valida modo 1/w/h/FPS; mudou → escreve + `72830`; não mudou → log `"Frame geometry unchanged..."`; único caller `46db0`).
- **P83d — o `20b960`, o `7e880`, o `1e0990`/`1df770`/`1e0ce0`, o `20b800` e o `1b2e84` (RESOLVIDO).** **O `20b960`** é o Set Video Output SHM Data Validity (flag +4 == 0 → −3, senão `20af90`; só via `jmp` do `72b40`). **O `7e880`** é 2 instruções, devolve o byte em `obj+0x310` ("effect handler pronto?", via `jmp` do `90dc0`). **O `1e0990`** abre o vídeo do fundo (sem callback → −200; `1e0fb0` init; falha → −204). **O `1df770`** carrega a imagem via WIC (factory, `CreateDecoderFromFilename`/`LoadFromMemory`, `GetFrame`, `WICConvertBitmapSource`, EXIF `"/app1/ifd/{ushort=274}"` com flip rotator, `CopyPixels` w*4, callback com pixels). **O `1e0ce0`** lê o info do stream. **O `20b800`** é o OB Push Frame API (contador teto 300, log uma só vez, flag +4 == 0 → −3, senão `20add0`). **C193: o `1b2e84` é o `free` do CRT (4.312 calls em 1.286 funções)** — a R83 §9.5 o chamava de "helper de string".
- **P83e — os `16c20`/`50790`, o `29d00`, o `3d9e0`, o `0408d0` e o `2042f0` (RESOLVIDO).** **O `16c20` insert / o `50790` erase do `unordered_map<std::string, int>` de apps** (FNV-1a **64 bits**, seed `0xcbf29ce484222325`, primo `0x100000001b3`; nó 0x38 B `{next, hash, string +0x10, pid +0x30}`; cheio → `"unordered_map/set too long"`). **O `29d00`** reconstrói o vetor de apps em streaming (+0xf900) a partir da lista em +0xf8c8. **O `3d9e0`** enfileira o código de estado na fila +0xfb28 (cap 1000, cheia → descarta; `1baeb8(+0xfba8)` notifica; 41 calls em 20 funções + 1 jmp). **Hipótese O84-4:** código 3 = "lista de apps mudou", 2 = "streaming ativo" (não provado). **O `0408d0`** é a telemetria de carga alta (só eventos 0x11/0x12/0x19: nomes `HighLoadNotifGpuCompute/Memory Sustained/Immediate`, `HighLoadNotifVideoEffectLatency` se a string = `"video-effects-quality-drop-lowend-GPU"`, senão `HighLoadNotifAudioEffectLatency`). **O `2042f0`** escolhe a fonte de vídeo por índice (fallback fixo 1920×1080).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C193** (o `1b2e84` é o `free` do CRT — precisa a R83 §9.5); **C194** (o slot do `1af120` é o `d9df8`, `cuModuleGetGlobal` — precisa a R83 §1.7, §9.1 e a §4.83 do MAPEAMENTO / §7.84 do PLANO); **C195** (a pendência do slot `d9dd8` da R83 §9.1 estava vencida — resolvido na R80, P80d); **C196** (o `1af770` vs o `1afd80` são irmãos função vs global). **Observações desta rodada:** O84-1 (o `1b0490` tem 2 callers: `1af770` e `1afd80` — função vs global); O84-2 (os 3 IDs privados do ThinClientExt confirmados no Core: `0xad298d3f`, `0x150e828`, `0x33c7358c`/`0x593e8644`); O84-3 (o `0524b0` cravado: tensorCores != 0 E architecture_id >= 0x160); O84-4 (hipótese: código 3 = lista mudou, 2 = streaming ativo); O84-5 (o `1b2e84` é o `free` do CRT, não helper de string); O84-6 (os `1af9c0`/`1afac0` têm 0 callers por `call` — via ponteiro/vtable); O84-7 (a fila de estados +0xfb28 tem cap 1000 e descarta sem log quando cheia); O84-8 (o `20a860` tem os limites 1 vídeo / 2 áudios com o código −601); O84-9 (o ETW do perf monitor usa a sessão `"maxine_profiling_session"` com o GUID `{0x881737d3, 0x4a9fe6da, 0xb3269aa6, 0x5a85f454}`); O84-10 (o `06cc30` usa 48000 Hz / 1920 amostras e o buffer de 0x1e00 B em +0xf8); O84-11 (o `72d70` só republica quando a geometria muda); O84-12 (o `1df770` lê o EXIF `"/app1/ifd/{ushort=274}"` e usa o flip rotator); O84-13 (o `1b2e48` tem 1.176 calls em 618 funções; o `1b2e84` tem 4.312 calls em 1.286 funções); O84-14 (o `nextstart` do `all_calls.py` devolve `0x180001000` para endereços sem `.pdata` — usar janelas fixas no disassembly; o `fstart` funciona).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 85:** o `199fd0`, os `19a520`/`19a5f0`, os `104ce0`/`1049e0`/`104910` e os callers do `1063d0`; o consumidor da fila +0xfb28, o enum dos códigos do `3d9e0` (2 e 3) e o `1baeb8` por dentro; os `20bcf0`/`20a510`/`20bf20`, o `20af90`, o `20add0`, o `0bb530`, os `7d800`/`72470`/`20f90`/`20e70`/`2bf70`; o `1e0fb0`, os `1785b0`/`17b570`/`17cac0`/`17a5d0`/`17a130`/`17f110`/`176740`, os `06ad90`/`06f860`/`06b460`; o `041b30`, o `470c0` (18 calls do `16c20`), o byte +0xc9 do objeto CUDA (`1a1b40()` + `1a1be0`), o `1ae570` por dentro e quem chama `1af9c0`/`1afac0` via ponteiro/vtable; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 614–630 (§5 do MAPEAMENTO) / 600–616 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (630 = 616 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA84.md`.

### 7.86 Rodada 85 (2026-12-05). Itens 617–633 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P84a — o `199fd0`, os `19a520`/`19a5f0`, os `104ce0`/`1049e0`/`104910` e os callers do `1063d0` (RESOLVIDO, com CORREÇÃO C198).** **O `199fd0`** é o init de cada índice NvAPI (`LoadLibraryExW("nvapi64.dll" | "nvpowerapi.dll", 0x800)` + `19a0c0`; guarda o handle em `DAT_1802d5498[índice]`; `param_2` só 0/1, senão −3; LoadLibrary falhou → −2; único caller: o `19a220`, 0x18019a27e). **Os `19a520`/`19a5f0` são thunks NvAPI** com o mesmo desenho dos da R84 (`19a380`/`19a450`/`19a790`): `0x1be0b8e5` = `NvAPI_GPU_GetBusId` (slot `DAT_1802d5bb8`) e `0x2a0a350f` = `NvAPI_GPU_GetBusSlotId` (slot `DAT_1802d5bc0`); 1 caller cada, só o `1063d0` (0x180106695 / 0x18010671e). **C198: a R84 §2.4 errou ao chamar o `19a5f0` de "device id" — é o `GetBusSlotId` (705.312.015, tabela pública `docs.rs/nvapi-sys/0.1.3`; conferido: `GetBusId = 467_712_229`, `EnumPhysicalGPUs = 3_853_292_063`, `Initialize = 22_079_528`).** **Os `104ce0`/`1049e0`/`104910` são thunks CUDA de resolução preguiçosa** via `19d630` (`cuInit`/`cuDeviceGetCount`/`cuDeviceGetAttribute`, magic statics, sem ponteiro → 500); callers: `104ce0` 8 em 8, `1049e0` 3 em 3, `104910` 5 em 2 (`1063d0` ×2 com os attrs 0x21/0x22, `106df0` ×3). **Os callers do `1063d0` são 2 em 2: o `87d60`** (leitura de GPU com cache: `tensorCores` em +0xbddc != 0 E `arch` em +0xbdb8 >= 0x160, log `"Detected GPU arch : ... | Number of tensor cores : ..."`; falha → `"Unable to read GPU information for device <idx>"`) **e o `106a80`** (candidatos CUDA com tensor core para o OTA: lista via `106080`, filtra `tensorCores != 0 E arch > 0x15f`, ordena via `105bb0`, log `"Skipping OTA GPU candidate <idx> because GPU info query failed. Status = <st>"`).
- **P84b — o consumidor da fila +0xfb28, o enum dos códigos do `3d9e0` e o `1baeb8` por dentro (RESOLVIDO).** **O `32380`** é a thread de eventos de sessão (trava +0xfb50, espera em `1bafb8(+0xfba8)` enquanto a fila +0xfb28 está vazia e +0xfba0 == 0, tira um código, switch 0–5, na saída loga `"Session Event handler has exited!!"`; handle em +0xfb18). **O enum dos códigos do `3d9e0` (varredura dos 41 call sites, o `edx` imediato): 0 → `39240` (se +0xf9ba == 0; sem produtor direto); 1 → `39100` (se +0xf9b9 == 1; 3 produtores); 2 → `29f80` (se +0xf870 == 0; 13 produtores); 3 → `29dc0` (se +0xf870 == 1; 14 produtores); 4 → start da sessão de speaker (se +0xf9b8 == 0; log `"Spkr Session Start called"`, carimbo via `1b4e88`/`1b4e6c` em +0xf868, `2ba40`, registra `"Audio Buffer Speaker Local"` via `173a40`, +0xf9b8 = 1; 3 produtores); 5 → `45a50` (se +0xf9b8 == 1; 3 produtores).** **O85-3: a hipótese O84-4 agora é fato no mecanismo — 2 e 3 são os dois lados do flag +0xf870, e o `3d9e0(3)` sempre vem depois do `29d00`.** **O `1baeb8` é o notify virtual da condvar (slot +0x10: `mov rax,[rcx]; mov rax,[rax+0x10]; call [guard]; xor eax,eax; ret`) — 57 calls em 42 funções, não é só o notify da fila; os irmãos são o `1bae6c` (ctor), o `1bafb8` (wait, slot +0x00) e o `1bae5c` (destroy, slot +0x20, tail-jump); o `1bad78` usa o mesmo desenho no mutex (slot +0x18).** **O `46760`** para a sessão (+0xf718 = 1, join +0xf708, trava +0xfb50, +0xfba0 = 1, `_Cnd_broadcast(+0xfba8)`, join do consumidor +0xfb18, log `"Session handler thread terminated"`, depois `39100` se +0xf9c0, `29dc0` se +0xf870, `45a50` se +0xf9b8). **O `1f0a0` é o ctor do objeto global** (907 linhas: sentinelas DBL_MAX/−DBL_MAX em +0xfa68..+0xfae8, fila +0xfb28 zerada + nó via `operator new`, `1bace8(+0xfb50, 3)` init do mutex, +0xfba0 = 0, `1bae6c(+0xfba8)` ctor da condvar) **e o `24290` é o dtor** (299 linhas: desfaz tudo na ordem inversa, joins +0xf540/+0xf580, `1bae5c(+0xfba8)`, destrói o mutex +0xfb50, `22530(+0xfb28)` destrói a fila, `22180(+0xf8c0/+0xf880)` os mapas de apps, `1bae5c` também em +0xf590/+0xf168/+0x30f8 — quatro objetos-condição irmãos).
- **P84c — o `20bcf0`/`20a510`/`20bf20`, o `20af90`, o `20add0`, o `0bb530` e o `7d800`/`72470`/`20f90`/`20e70`/`2bf70` (RESOLVIDO).** **O `20bcf0` é a fábrica de bridges** ((1,2) = `NvMxnCltAudioFileOutputBridge` 0x1868 B via `20c7e0`; (1,1) = `NvMxnCltAudioVirtualDeviceOutputBridge` via `20ca00`; (2,2) = `NvMxnCltVideoFileOutputBridge` via `20cdb0`; (2,3) = `NvMxnCltVideoPreviewOutputBridge` via `20cfd0`; (2,1) = `NvMxnCltVideoVirtualDeviceOutputBridge` **0x1888 B** via `20bf40`; desconhecido → shared_ptr nulo; único caller: o `20a860`). **O `20a510` é o insert do mapa handle→instância** (FNV-1a 64, chave de 8 B, nó de 0x28 B, rehash via `0bcc00`; 3 callers: `20a860`, `20add0`, `20af90`). **O `20bf20` guarda o handle em +0x1848** (único caller: o `20a860`). **O `20af90` é a validade do SHM por dentro** (singleton +4 == 0 → −3; `20b1c0`; `__RTDynamicCast` para `NvMxnCltVideoVirtualDeviceOutputBridge` — não é → log `"SetVideoOutputShmDataValidity: handle is not a video virtual device output bridge"` e −40; é → `20c7c0`; único caller: o `20b960`). **O `20add0` é o push por dentro** (contador teto 300, log `"Entered OB Mgr Push Frame"` uma só vez; `param_3` nulo → −41; `20b1c0` + lookup; copia 0x1840 B do config; se `config[0]==param_3[0]` OU `config[1]==param_3[1]` → vtable+0x10, senão **−602**; único caller: o `20b800`). **O `0bb530` é o init do sub-objeto do Media File IO** (lista 0x28 B auto-ligada, `*+0 = 1.0f`; 2 calls no `0bb5b0`). **O `7d800` é o reconfigurador da sessão de vídeo ao vivo** (0x18007d800..0x18007e100, sem `.pdata`: trava +0x238, compara resolução/aspecto, +0x28b = 1, `76bc0` monta, reescreve os nós tipo 5, por nó `76000`, varre os tipos 2/5; se offline → `77c80` + log `"[OFEFCT] Live video processor reconfiguration deferred while offline resources are active | input=<w>x<h> effects=<n>"`; senão, se a geometria mudou → `76bc0` + `115310` + log `"ResolutionRetarget | attempt | status=<st> old=<w>x<h> new=<w>x<h>"`). **O `72470` é o thunk do snapshot** (`1e0c70(obj+0x58, arg)`, 9 instruções). **O `20f90` é o ctor do bloco de config** (+0x1c = 21, +0x20 = 0.5f, sub-objeto +0x28 com 1.0f, +0x68 = −1). **O `20e70` é a cópia do bloco de config** (9 ints + sub-objeto 0x2d0 B + `1a740`). **O `2bf70` é o callback do local processor** (guardado em +0x2ba0: se +0xf572 == 0 → `79e80(global+0x2668, args, flag=1, 0)`).
- **P84d — o `1e0fb0`, o `1785b0`/`17b570`/`17cac0`/`17a5d0`/`17a130`/`17f110`/`176740` e o `06ad90`/`06f860`/`06b460` (RESOLVIDO).** **O `1e0fb0` é o init do vídeo do fundo** (exige os dois ponteiros do struct, senão −200; copia 4 ints para +0x60..+0x6c e o qword para +0x70; monta o caminho via `1e300`/`51490`/`23630`; `1e0de0(obj, caminho, 1)` abre; ok → +0x78 = 1 e 0; único caller: o `1e0990`). **O `1785b0` é o ctor do ETW tracer** (0x198 B: GUID em +0x00, nome da sessão em +0x10, mutex +0x40, 3 listas com 1.0f, `EVENT_TRACE_PROPERTIES` de 0x878 B via `malloc` com size 0x878, +0x2c = 0x20000, +0x40 = 0x100, +0x3c = 5, +0x74 = 0x78, `EventRegister`; único caller: o `175b90`). **O `17a5d0` é o start do ETW** (já ativo → `"Tracing session already active..."` e −10009; `ControlTraceA` STOP (5 → sem privilégio); 0 ou 0x1069 → `StartTraceA`; `EnableTrace(1, 0, 5, tracer)`; +0x178 = 1, `"Trace provider enabled"`, 0; falhou → −10008; único caller: o `176f80`). **O `17a130` é o stop do ETW** (handle +0x30 == 0 → `"Tracing session not started."` e −41; senão +0x179 = 0 e `_beginthreadex(177900)` — a thread processadora — `"Tracing events processed"`, 0; único caller: o `176f80`). **O `17b570` é o ctor do System Stats** (0x2a8 B: nome `"unknown_process"`, mutex +0xa8, byte +0x2a2 = 1, 2 vetores de 5 ints; único caller: o `175b90`). **O `17cac0` é o init do System Stats** (`17d080` carrega o `nvml.dll` em +0x268; `nvmlInit` 0 ou 5; casa `pciDeviceId` E `pciSubSystemId` por GPU via `nvmlDeviceGetHandleByIndex`/`GetName`/`GetPciInfo_v3` e loga `"NVML GPU NAME = <nome> GPU UUID = <uuid> bus = ..."`; `PdhOpenQueryA`, `17c8a0` (contadores PDH), `GetSystemInfo` → +0x58 = `dwNumberOfProcessors`; falhas → −10013; único caller: o `175b90`). **O `17f110` é o start do System Stats** (+0x20 = 1, duas `_beginthreadex(16610)`: `{stats, 17d5b0}` em +0x28 e `{stats, 17d900}` em +0x220, `"System monitoring started"`; único caller: o `176f80`). **O `176740` registra um contador** (tracer = singleton+0x90; trava tracer+0x40; `1780e0(tracer+0x138, &vazio, nome)`; 5 calls, só o `03de50`). **O `06ad90` é o grow do vetor de endpoints** (0x404 B/entrada, capacidade ×1,5; callers `06cc30`, `06f860`); **o `06f860` é o resize** (encolhe → fim = início + n×0x404; cresce além da capacidade → `06ad90`; callers `06b670`, `06cc30`); **o `06b460` converte o device ID de wstring para UTF-8** (`wstring_convert<codecvt_utf8_utf16>`, `122c0`; 12 calls em 3: `06b250` ×2, `06b670` ×6, `06cc30` ×4).
- **P84e — o `041b30`, o `470c0`, o byte +0xc9 do objeto CUDA (`1a1b40()` + `1a1be0`), o `1ae570` por dentro e quem chama `1af9c0`/`1afac0` via ponteiro/vtable (RESOLVIDO, com CORREÇÃO C197).** **O `041b30` despacha a telemetria** (com sessão (+0xf700 != 0): trava +0xf7a8, objeto em +0xf7a0; nulo → 0; senão vtable+0x10 e **1**; sem sessão: monta o `std::function` com o lambda `64a2a16106597b2ba00a474b1ff5bd6c`, clona o evento e chama o `03db10`, **0**; 17 calls em 16 funções). **O `470c0` é a tabela de limiares do perf monitor** (18 calls do `16c20`, sem `.pdata`; chaves literais vistas: `"perf_monitor_stats_threshold_cpu_mem"` e `"threshold_avg"`; a lista completa fica para a 86). **O `1ae570` registra a chave nos dois mapas e propaga** (`EnterCriticalSection` + `AcquireSRWLockExclusive(obj+0x48)`; mapa A em +0x10, mapa B em +0x28, nó de 0x18 B `{0, chave, hash}` via `1b0c20`; se o estado +0x70 == 1 → `1b1f50(mapa de contextos +0x88, chave)`; erro → +0x74 = erro, +0x70 = 2; 0 calls por `call`, 1 `jmp` do `19f550`). **O `1a1b40()` é o getter do objeto CUDA singleton** (once-init `1b0d10`, devolve `DAT_1802d9208`; 47 calls em 42 funções; o byte +0xc9 é o portão do load preguiçoso do `1af9c0`/`1afac0`). **O `1a1be0` busca o registro por ponteiro** (varre os baldes e a cadeia em `nó[1]+0x40`; callers: `1af9c0` 0x1801afa64 e `1afac0` 0x1801afb90, só no erro). **C197: o rótulo `FUN_1801a08c0` do Ghidra como 2º argumento do `1b0d10` no `1a1b40` é falso** — em 0x1801a08c o byte real é `call *0x10(%rax)` (o meio da instrução); não há função em 0x1801a08c0. **Os ponteiros para `1af9c0`/`1afac0` não existem em lugar nenhum do DLL** (qword no arquivo inteiro = 0 ocorrências; grep no disassembly = só os rótulos; exports = 38 nomes, nenhum getter) — quem os chama monta o ponteiro em tempo de execução ou chama de outro módulo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C197** (o rótulo `FUN_1801a08c0` do Ghidra como 2º argumento do `1b0d10` no `1a1b40` é falso — o byte real em 0x1801a08c é `call *0x10(%rax)`); **C198** (o `19a5f0` é o `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015), não o "device id" da R84 §2.4). **Observações desta rodada:** O85-1 (o par do `1063d0` é assimétrico no nome: CUDA device id vs NvAPI bus slot id); O85-2 (o `106a80` é a seleção de candidatos para o OTA); O85-3 (a hipótese O84-4 agora é fato no mecanismo: 2 e 3 são os dois lados do flag +0xf870); O85-4 (+0xfba8/+0xf590/+0xf168/+0x30f8 são quatro objetos-condição irmãos; a fila, o mutex e a condvar nascem no ctor global e morrem no dtor global); O85-5 (o vídeo virtual é o único bridge com 0x1888 B, 0x20 B a mais); O85-6 (a validade do SHM só existe no vídeo virtual — o cast barra o resto com −40); O85-7 (o push exige os dois primeiros ints do config casarem com os do frame, senão −602, código novo); O85-8 (o config do `033830` nasce com 21 e 0.5f); O85-9 (o ctor do ETW guarda o `EVENT_TRACE_PROPERTIES` em +0x120 mas o start lê as props em +0x90 — conferir na 86); O85-10 (o stop do ETW lança a thread `177900` e devolve 0 na hora); O85-11 (o disassembly em `/tmp/bc_core_dis.txt` está dessincronizado perto de 0x18001bae3..0x18001bb02 e de 0x1801a08c — conferir os bytes no arquivo do DLL; bytes reais: `1baeb8` = `48 83 ec 28 48 8b 01 48 8b 40 10 ff 15 a7 ef 06 00 33 c0 48 83 c4 28 c3`, `1bae5c` = `48 8b 01 48 8b 40 20 48 ff 25 06 f0 06 00`); O85-12 (o `1f0a0` tem 907 linhas e o `24290` 299 — o ctor e o dtor do objeto global); O85-13 (o `1baeb8` tem 57 calls em 42 funções — é o notify geral do Core); O85-14 (o `7d800` loga `"[OFEFCT] Live video processor reconfiguration deferred while offline resources are active"` e `"ResolutionRetarget | attempt | status="`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 86:** a semântica da igualdade do `1063d0` (CUDA attr 0x22 vs NvAPI `GetBusSlotId`) e o `106df0`; o que fazem por dentro `29f80`/`29dc0`/`39240`/`39100`/`45a50` e o produtor do código 0 (os 5 sites com o imediato longe: `3059a`, `31ea3`, `61ef7`, `62557`, `62d4b`); os 5 ctors de bridge (`20c7e0`/`20ca00`/`20cdb0`/`20cfd0`/`20bf40`), o `20b1c0`/`20c7c0`, o `76bc0`/`76000`/`77c80`/`115310` e o `79e80`; o `1e0de0`, o `1780e0`, o `17c8a0`, o `17d080`, o `17d5b0`/`17d900`, o `177900` e os offsets das props do ETW; o callback do once-init do `1a1b40`, o `03db10`, as 18 chaves do `470c0` e a montagem do ponteiro para `1af9c0`/`1afac0`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 631–647 (§5 do MAPEAMENTO) / 617–633 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (647 = 633 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA85.md`.

### 7.87 Rodada 86 (2026-12-05). Itens 634–654 da §7.3; contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- **P85a — a semântica da igualdade do `1063d0` e o `106df0` por dentro (RESOLVIDO).** **O `1063d0`** casa (bus, slot) dos dois lados: `cuInit` → `cuDeviceGetCount` → `104910` com os attrs 0x21 (PCI bus ID) e 0x22 (PCI device ID); enumera via `19a380` (`NvAPI_EnumPhysicalGPUs`); por GPU, `19a520` (`GetBusId`) e `19a5f0` (`GetBusSlotId`); **casa se `(busId CUDA == busId NvAPI) E (deviceId CUDA == busSlotId NvAPI)`**; sem match → `*param_2 = 0x20010`, `19a450` (arch info), `*param_3 = 0x20050`, `19a790` (GPU info), retorna 0; sem match em nenhuma GPU → log `"No Nvidia GPU found."` e `0xffffd120` (−12000); erros `0xffffe250` (−7600) / `0xffffd11f` (−12001). **A semântica confirmada na documentação pública do CUDA (complemento): `CU_DEVICE_ATTRIBUTE_PCI_BUS_ID = 33`, `PCI_DEVICE_ID = 34` ("PCI device (also known as slot) identifier"), `MULTIPROCESSOR_COUNT = 16`, `COMPUTE_CAPABILITY_MAJOR = 75`, `MINOR = 76`.** **O `106df0(devIdx, out) → bool`:** `out[0] = devIdx`; `104910(out+3, 0x10)` = multiprocessor count; `out+1, 0x4b` = CC major; `out+2, 0x4c` = CC minor; retorna 1/0; único caller: o `106080` (0x180106365). Callers do `1063d0`: o `87d60` e o `106a80`.
- **P85b — os 5 callees da fila de sessão e o produtor do código 0 (RESOLVIDO).** **O `29f80`** é o start da sessão de câmera (`+0xf870 = 1`, carimbo QPC em +0xf878, `2ba40`, registra `"Video Frame Local"` (17), `"Frame Output"` (12), `"Frame Ingest"` (12); único caller: o `32380`, 0x1800324d8). **O `29dc0`** é o end da sessão de câmera (telemetria `3eac0` em segundos, trava +0xf968, só zera +0xf870 se +0xf8d0 == 0, `2b2e0`, `2ba40` se algum flag; callers: `32380` e `46760`). **O `39240`** é o start da sessão de mic (timer via `1ab70`, callback `LAB_1800395f0`, 200; carimbo +0xf858; log `"MicSessionStart, timer created"`; registra `"Audio Buffer Mic Local"` (22), +0xf9b9 = 1; único caller: o `32380`). **O `39100`** é o end da sessão de mic (telemetria `41480`, `2b2e0(1)`, `2ba40` se algum flag, +0xf9b9 = 0; callers: `32380` e `46760`). **O `45a50`** é o end da sessão de speaker (telemetria `43920`, `2b2e0`, `2ba40` se algum flag, +0xf9b8 = 0; callers: `32380` 0x18003267b e `46760`). **Os helpers `2ba40` (6 callers: os 5 + o `32380` em 0x180032593) e `2b2e0` (3 callers: só os 3 ends) ficam para a 87.** **O produtor do código 0 são os 3 setters do State Manager** (`0x180061990..0x180061feb`, `0x180061ff0..0x18006264b`, `0x180062650..0x180062eea`): o site do código 1 (`61b13`, `62173`, `62954`) enfileira 1 e DEPOIS põe `+0xf9ba = 1`; o site do código 0 (`61ef7`, `62557`, `62d4b`) limpa `+0xf9ba = 0` ANTES de enfileirar 0; ambos com os gates +0xf700 e +0xf850. **`+0xf9ba` é o supressor de start obsoleto** (o consumidor só chama o `39240` se for 0). O `31ea3` NÃO é produtor de 0 (enfileira 2, `mov $0x2,%edi` em 0x180031e99); o `30550` repassa 0 por tail-jmp do `29460` (jmp em 0x180029496) quando o código de entrada é 1 e +0xf573 == 0. O `3d9e0`: 41 calls em 20 funções.
- **P85c — os 5 ctors de bridge, o `20b1c0`/`20c7c0`, o `76bc0`/`76000`/`77c80`/`115310` e o `79e80` (RESOLVIDO, com CORREÇÃO C200).** **Os 5 ctors são só setters de vtable:** `20c7e0` AudioFile → `0x180265060`; `20ca00` AudioVirtual → `0x180265160`; `20cdb0` VideoFile → `0x1802652e0`; `20cfd0` VideoPreview → `0x1802653e0`; `20bf40` VideoVirtual → `0x180264ea8` + zera `+0x1858`/`+0x1860`/`+0x1868`/`+0x1870` (os 0x20 B do SHM). **Cada vtable tem 3 entradas** (dtor, Initialize, PushFrame): AudioFile `20c880`/`20c8c0`/`20c970`; AudioVirtual `20caa0`/`20cae0`/`20cbf0`; VideoFile `20ce50`/`20ce90`/`20cf40`; VideoPreview `20d070`/`20d0b0`/`20d160`; VideoVirtual `20bf70`/`20c050`/`20c5a0`. **O `20c8c0`** (Initialize do AudioFile) copia 0x1840 B do config via `20bf30` e põe `*(obj+0x1850) = 1` (o flag "inicializado"), senão −41. **O `20b1c0`** valida o handle por FNV-1a 64 (0 se está no mapa em `manager+8`, −4 se não; 3 callers: `20add0`, `20af90`, `20b619`). **O `20c7c0`** exige `+0x1850` e o SHM (`*(obj+0x1858)`), senão −3, e dá tail-jump para o `212c30`, que escreve o modo sob mutex em `shmObj+0x3184` (e `ptr+0x18c4` se `*(shmObj+0x3198) != 0`); também chamado direto pelo PushFrame do vídeo virtual `20c5a0` (0x18020c6fa). **O `76bc0`** é o copy-ctor do config (14 calls em 8 funções) e o `77c80` o copy-assign. **C200: o `76000` NÃO é "o apply do nó" — é um insert de `unordered_map`** (chave no primeiro int do nó, o tipo; nó de 0x2d0 B copiado; FNV-1a 64; rehash via `7cd70`/`4c9f0`; guarda `"unordered_map/set too long"`). **O `115310`** é o wrapper do retarget (`76bc0` → `12cd70` → `22260`; único caller: o `7d800`, 0x18007dca0); o `115300` é outro thunk (`rcx = *rcx; se (rcx) jmp 12b070; retorna 0`). **O `79e80`** é o portão do apply assíncrono (se `+0x28b == 0` e `*(int*)(obj+0x48) > 0` → `jmp 115300(obj+0x40,...)`, senão `0xffffe2ab` (−7509); callers: `2bf70` 0x18002bfc7 e `3d0d0` 0x18003d48e). **O `20b619`** é o "Destroy OB Inst" (log `"Entered Destroy OB Inst"`, valida via `20b1c0`, apaga via `20b2b0`, 0) e o `20b430` é o provável wrapper público CreateOutputBridge (chama o `20a860`). Vizinhos: o `79ea0` (log `"PushVideoFrameOffline: offline video processor not initialized; dropping frame"` e −4 se `*(obj+0x338)` é nulo) e o `79f80` ("ResumeLiveProcessors": log `"ResumeLiveProcessors: kicking async audio reload"`, trava +0x238, `+0x289 = 0`, `7ba20`, log `"...deferred live video effect update applied"` ou `"...failed | status="`).
- **P85d — o `1e0de0`, o `1780e0`, o `17c8a0`, o `17d080`, o `17d5b0`/`17d900`, o `177900` e os offsets das props do ETW (RESOLVIDO, com CORREÇÃO C201 e O85-9 RESOLVIDO).** **O `1e0de0`** abre o vídeo de fundo via Media Foundation: `16275` cria o objeto COM, vtable `+0x18` (path, 1, 0, &out, &out2), QueryInterface com o GUID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (**identificado: `IID_IMFMediaSource`**, `mfidl.idl`), vtable `+0x40`, `16269`, falha → `0x80004005` (E_FAIL), releases, se `obj+0x10`: vtable `+0xb8(obj, obj+8, obj+0xc, 0, 0)`, callback com `1df4c0` + `obj+0x68`, vtable `+0x60`, vtable `+0x20(obj, path, flag)`, vtable `+0xa0(obj, 30, 1)`; retorna 0 ou −200; único caller: o `1e0fb0`. **O `1780e0`** é o insert do mapa de contadores do ETW (`tracer+0x138`: FNV-1a 64, lookup `160a0`, nó de 0x30 B, cópia via `005a50`, rehash via `17b2f0`, guarda `"unordered_map/set too long"`; único caller: o `17a290`, 0x18017a2c9). **C201: o `176740` NÃO chama o `1780e0` direto — é um thunk de 6 instruções** (`tracer = *(singleton+0x90); nulo → ret; senão jmp 17a290`); o lock + insert + unlock vivem no `17a290`. **O `17c8a0`** lê o nome do processo (`GetCurrentProcess` + `1b4286`, apara `\/`, falhou → `"unknown_process"`; único caller: o `17cac0`). **O `17d080`** carrega o `nvml.dll` em duas tentativas (`GetSystemDirectoryA` + `"\nvml.dll"`, depois `ExpandEnvironmentStringsA("%ProgramW6432%\NVIDIA Corporation\NVSMI\")` + `"nvml.dll"`; ok → log `"Loading NVML dll from system directory successful."` e 0; falhou → `"Failed to load nvml dll from drive path"` e −10; ExpandEnvironmentStrings falhou → `"Unable to get path to nvml dll"` e −52; único caller: o `17cac0`). **O `17d5b0`** é a thread de CPU+bateria (0,5 s): `PdhAddCounter("\Processor(_Total)\% Processor Time")`, `GetSystemPowerStatus` → +0xf9..+0xfd, contador atômico de falhas com teto 10 (log `"Battery monitoring failed"` uma só vez), CPU % double em +0x18. **O `17d900`** é a thread de GPU: casa o nome via NvAPI (`19a6c0` vs `stats+0x10c`, log `"Found matching GPU: <nome>"`), lê o estado de energia (byte +0x24 do struct ver 0x20034): 1 = acordada (NVML: `nvmlDeviceGetDisplayActive`, `nvmlDeviceGetUtilizationRates`, `nvmlDeviceGetMaxClockInfo`, `nvmlDeviceGetClockInfo`, `nvmlDeviceGetPowerUsage`; util → +0x230, clocks → +0x240/+0x244, power → +0x238; log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`), 0 = GOLD sleep (log uma vez, zera os campos, dorme 2 s), 2 = GC6 deep sleep (idem), outro = `"GPU is in unknown state --new state defined by architecture"`; cada falha tem seu par de contadores atômicos com teto 10 (`0x1802c50b4`/`0x1802c50b8` GOLD, `0x1802c50bc`/`0x1802c50c0` GC6, `0x1802c50c4`/`0x1802c50c8` unknown, `0x1802c50cc`/`0x1802c50d0`, `0x1802c50d4`/`0x1802c50d8`, `0x1802c50e4`/`0x1802c50e8`). **O `177900`** é a thread de eventos ETW (`EVENT_TRACE_LOGFILE` de 0x1c0 B, `+0x4c = 0x10000100`, `+0x1d8 = 0x180177560` (EventRecordCallback), `OpenTraceW`/`ProcessTrace`/`CloseTrace`, logs `"OpenTrace failed with error: "` e `"ProcessTrace failed with error: "`). **O85-9 RESOLVIDO: o ponteiro das props do ETW fica em +0x90 nos dois lugares** (ctor `1785b0`: malloc `1df198(0x878)` → `obj+0x90`, `props+0x00 = 0x878`, `+0x2c = 0x20000`, `+0x40 = 0x100`, `+0x3c = 5`, `+0x74 = 0x78`; start `17a5d0`: `ControlTraceA`/`StartTraceA` com as props em +0x90). O "+0x120" da R85 era artefato de escala de unidade do decompilador.
- **P85e — o callback do once-init do `1a1b40`, o `03db10`, as 18 chaves do `470c0` e os ponteiros para `1af9c0`/`1afac0` (RESOLVIDO, com CORREÇÃO C199).** **C199: o callback do once-init em `0x1801a08c0` É uma função de verdade** — bytes lidos direto do DLL (`48 83 ec 28 e8 f7 03 01 00 b9 d0 00 00 00 e8 4d 03 01 00...` = `sub rsp,0x28; call 1b0cc0` (`lock incl DAT_1802dadc8`); `mov ecx,0xd0; call 1b0c20` (operator new(0xd0)); `call 19f890` (ctor do singleton CUDA, 0xd0 = 208 B); `lea rcx,0x1801ae950; mov [DAT_1802d9208],rax; jmp 1b31f4` (registro do destrutor via atexit); se o new falhou: `movq [DAT_1802d9208],0; jmp 1b31f4`). O `1a1b40` é `lea rdx,0x1801a08c0; lea rcx,0x1802d9210; call 1b0d10; mov rax,[0x1802d9208]; ret`; o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2, espera via IAT `0x180229478`). A C197 nasceu do disassembly dessincronizado. O ctor `19f890` não tem função no Ghidra (só disassembly) — R87. Função irmã em `1a1c50`: mesmo desenho, callback `19fec0`, flag `2dadc0`. **O `03db10`** é o guarda/enfileira do ring de telemetria (trava +0xf748; se `*(global+0xf798) != 0` → enfileira o `std::function` no ring +0xf720, slots de 0x40 B, cresce via `4ccb0`; senão invoca na hora (vtable +0x10) e destrói (vtable +0x20); callers: `041b30` 0x180041c2c e `5a640` 0x18005a741). **As 18 chaves do `470c0` estão TOTALMENTE resolvidas** (base + sufixo via `0bac0`, sem separador — `"...usagethreshold_min"`; valor em `nó+0x30` após cada `16c20`): cpu_usage 10/30/60, cpu_mem 800/1000/1200, gpu_usage 20/40/60, gpu_mem 600/800/1000, power_usage 30/60/100, power_state 2/4/6 (min/avg/max). Bases: `cpu_usage` `0x18022fab0` (38), `cpu_mem` `0x18022faf8` (36), `gpu_usage` `0x18022fb20` (38), `gpu_mem` `0x18022fb48` (36), `power_usage` `0x18022fb70` (40), `power_state` `0x18022fba0` (40); sufixos: `threshold_min` `0x18022faa0` (13), `threshold_avg` `0x18022fad8` (13), `threshold_max` `0x18022fae8` (13). A cauda do `470c0` após os 18 inserts (`"Failed to read config of "` em `0x18022fbd0`, `"ts_threshold"` em `0x18022fc00`) fica para a R87. **Os ponteiros para `1af9c0`/`1afac0` continuam sem referência estática** (qword no DLL inteiro = 0 para `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0`; o `1a08c0` só é alcançado pelo `lea` no `1a1b40`; o `19f890` só pelo `1a08c0` em 0x1801a08db).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C199** (o callback do once-init em `0x1801a08c0` É uma função de verdade — refuta a C197 da R85; bytes lidos direto do DLL); **C200** (o `76000` é um insert de `unordered_map`, não "o apply do nó" da R85 §3.7); **C201** (o `176740` é um thunk de 6 instruções para o `17a290`; o lock + insert `1780e0` + unlock vivem no `17a290` — precisa a R85 §4.5). **Observações desta rodada:** O86-1 (literais de endereço em Python têm que ter 9 dígitos hex — `0x1801a08c0`; um literal de 8 dígitos vale um endereço inválido e estragou o `dis_1a080.txt`); O86-2 (o `/tmp/bc_core_dis.txt` dessincroniza em regiões sem `.pdata` — nenhuma linha para `0x1801a0800..0x1801a08ff`; ler os bytes crus do DLL e decodificar com `objdump -D -b binary -m i386:x86-64 --adjust-vma`); O86-3 (o `1a1b40` tem uma função irmã em `1a1c50`, callback `19fec0`, flag `2dadc0`); O86-4 (o `20b619` é o "Destroy OB Inst" e o `20b430` é o provável wrapper CreateOutputBridge); O86-5 (o GUID do `1e0de0` é o `IID_IMFMediaSource` — o fundo de vídeo é Media Foundation); O86-6 (a struct de power do `17d900` é versão `0x20034`, ver 2, 52 B — compatível com `NV_GPU_DYNAMIC_PWR_INFO`); O86-7 (o `03db10` tem um segundo caller além do `041b30`: o `5a640`); O86-8 (o `+0xf9ba` é o supressor de start obsoleto do mic — o site do código 1 põe 1 **depois** de enfileirar, o site do código 0 limpa **antes**); O86-9 (lotes Ghidra da 86: a OK, b OK, c SEM FUNÇÃO, c2 OK, d SEM FUNÇÃO, d2 SEM FUNÇÃO, e SEM FUNÇÃO, f SEM FUNÇÃO — o Ghidra não tinha função nem no `1a1b40` nesta rodada; o disassembly é a autoridade).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 87:** o `2ba40`/`2b2e0`; o `20b619`/`20b430` e os Initialize/Push dos bridges; o `19f890`/`1b31f4`/`1ae950` e o `1a1c50`/`19fec0`; o `177560`, a cauda do `470c0`, o caminho NVML do `17d900` e o `1df4c0`/`12cd70`; o consumidor do ring `+0xf720` e o `79ea0`/`79f80`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 648–668 (§5 do MAPEAMENTO) / 634–654 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (668 = 654 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA86.md`.

- 2026-12-05 (87ª rodada): os cinco ângulos resolvidos. **P86a:** os helpers `2ba40`/`2b2e0` (liga/desliga do monitor de perf, flags `+0xf9e9`/`+0xf9e8`/`+0xf9d0`), o start/stop `45cb0`/`45e80` da thread de telemetria (start duplo → `terminate()`, stop de dentro → `abort(5)`), o `403a0` (evento de telemetria — nomes das métricas pendentes, R88) e o Begin/End offline `29620`/`2bbb0`. **P86b:** o `20b619` (Destroy OB Inst — CORREÇÃO C202: sem portão `singleton+4`, handle nulo → −41), o `20b430` (Create OB Inst API, portão `+4` → −3, único caller `72600`), o `20a860` por dentro (máximo 1 bridge de vídeo, 2 de áudio virtual), o `72600` (Create VCam Output Bridge, config 3840x2160), o `20b6d0` (Initialize OB Mgr API — liga o `+4`), os Initialize dos 5 bridges (o AudioVirtual exige pipeline 1 ou 2, senão −603; o VideoVirtual tem a tabela de 12 resoluções, sem match → −605) e os PushFrame (os de arquivo/preview são stubs; o AudioVirtual só valida o tipo, −604/−603; o VideoVirtual valida o SHM via `212130`, mede o fps a cada 150 quadros via `20c2d0`, reconfigura via `2139c0` e escreve via `213b80`). **P86c:** o ctor `19f890` do singleton CUDA (208 B, mutexes +0x48/+0x68, `+0xb8 = −1`), o `1b31f4` (wrapper do `atexit`, 32 calls + 95 jmps), o `1ae950` (destrutor, limpa 0x40 contextos CU) e a irmã `1a1c50` (getter com a máquina de estados `+0x70`: 0/1/2, erro em `+0x74`; o `1a1c90` é o loader preguiçoso `cuGetProcAddress_v2`). **P86d:** o `177560` é um thunk para o callback de verdade `179170` (FNV-1a 64 do provider, start = 1 / stop = 0), a cauda do `470c0` (lê o `global_config.json` e sobrescreve os limiares), o NVML campo a campo do `17d900` (util → +0x230, clocks → +0x240/+0x244, gpu_compute = (cur/max)*util clamp [0,100] → +0x238, power → +0x248, P-state → +0x250, memória → +0x258/+0x260, per-processo → +0x280/+0x288/+0x290/+0x298), o `1df4c0` (callback do leitor de vídeo) e o `12cd70` (o retarget de verdade, −7509 se dims zero) — com a CORREÇÃO C203 (o IAT é OpenTraceA, não OpenTraceW). **P86e:** o `79ea0`/`79f80`/`7ba20` (BackgroundSourceSwap com rollback) e o ring de telemetria +0xf720 SEM dreno dentro da DLL (o `22600` destrói as funções enfileiradas sem invocar; o `41b30` invoca o callback +0xf7a0 na hora quando há sessão ativa). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 669–690 (§5 do MAPEAMENTO) / 655–676 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA87.md`.
- 2026-12-05 (88ª rodada): os cinco ângulos resolvidos. **P87a:** o consumidor do ring é o dreno no `347e0` (InitTelemetry `344c0` com o portão TensorCore −7512, thread de eventos `32380`, upload do crash `41d10`, evento system info `44260`, entrega do consentimento `292e0`) e as métricas do `403a0` são posicionais (5 métricas, escalas 1.0, 1e-6, 1.0, 1.0, 1e-6). **P87b:** o `1a0230` libera os contextos CUDA em cache, o `19f950` trava a critical section `2dad98` (EnterCriticalSection), as IATs do `1adda0` são LoadLibraryExA/FreeLibrary, a tabela `0x180252fb0` é um blob em `.rdata`. **P87c:** o loop do meio do `12cd70` itera os 4 sub-objetos via `12a540` (o `1286a0` NÃO é chamado por ele — C204), o `20a860` impõe no máximo 1 bridge de vídeo e 2 de áudio virtual (−601), o log `"Failed to read config of global_config.json"` é `[CLDCFG]` linha 7227. **P87d:** a sequência COM do `1e0de0` confirmada (MFCreateSourceResolver → CreateObjectFromURL → QI IID_IMFMediaSource → CreatePresentationDescriptor), o struct de power ver 0x20034 é lido pela NvAPI ID `0x019185BE` (nome não confirmado — C208), e o quirk ×1000.0 explicado pelo `17bb80` (EWMA com decaimento 0.9, alerta de memória a cada 60 s). **P87e:** o `20b2b0` apaga do mapa por FNV-1a 64, o `20acd0` é o getter do singleton do OB manager (`0x1802dc2e0`), o `20bf30` é memcpy de 0x1840 B, o `2139c0` reconfigura o SHM e o `213b80` escreve o frame em slot round-robin. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 691–712 (§5 do MAPEAMENTO) / 677–698 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA88.md`.
- 2026-12-05 (89ª rodada): os cinco ângulos resolvidos (o P88a em parte — 3 de 4 IDs). **P88a:** `0xD8265D24` = `NvAPI_GPU_GetArchInfo` (confirmado na tabela pública, 3.626.392.868; struct `NV_GPU_ARCH_INFO_V2` 16 B, limiar 0x160 = TU100/Turing) e `0xAFD1B02C` = `NvAPI_GPU_GetGPUInfo` (unicidade estrutural: `NV_GPU_INFO_V2` 80 B, +0x14 = `tensorCores`; C209 — o ID é do wrapper `19a790`, não da cauda do `19a6c0`); `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs` (confirmado); o `0x019185BE` (power) continua sem nome; C212 corrige os decimais (`0xD8265D24` = 3.626.392.868, `0xAFD1B02C` = 2.949.754.924) e o endereço `1e6e0` = `0x18001e6e0`. **P88b:** +0x210 = 3 para GC6 e 0 para unknown (GOLD = 2, acordada = 1), logs das linhas 513/520/526/530, cadeia NVML (DisplayActive → UtilizationRates → MaxClockInfo, cache +0x240), alerta de compute tipo 17 com limpeza tipo 22 (template 82 chars, flag +0x2a1, logs 209/214) e alerta de memória tipo 18 (template 90 chars, log 198, sem limpeza nem flag — assimetria). **P88c:** NÃO existem nomes de métricas — o evento se chama literalmente `"undefined"` e o esquema é posicional definitivo; estrutura exata do `403a0` (5 structs, 5× `2c720`, mapeamento stats → 16 slots, slot 9 = string do int); C210 — os 16 slots são 16 `std::string`, não structs de métrica. **P88d:** a `1a0490` é um HMAC-SHA1 truncado para 16 bytes (S-box de 4 tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0`, HMAC ipad 0x36/opad 0x5c, helpers `19ffb0`/`1a0130`/`19ff40`); o único caller (`0x1801ae013`) é uma verificação de hash (XOR-fold, erro 103); bytes das tabelas não extraídos (material de chave). **P88e:** o `4a840` é o portão de versão do driver (mínimo 57261, falha → −54) — C211, NÃO TensorCore; o `524b0` é o portão TensorCore de verdade (arquitetura >= 0x160 E `tensorCores` != 0); `16269` = `MFRequireProtectedEnvironment`, `16275` = `MFCreateSourceResolver`, `1f16e0` = fábrica do `SourceReaderCallback`; `0ef0e0` = loader de verdade do SDK (`InitializeTelemetryStandalone_2`, linha 2131); `4bcd0` = fábrica do `std::function` do lambda; quem limpa +0xf700 é o `46760` (`ShutdownTelemetry`); amostrados 2 nomes de eventos (`CamAsl`, `CamAutoframe`). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 713–735 (§5 do MAPEAMENTO) / 699–721 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA89.md`.

- 2026-12-05 (90ª rodada): os quatro ângulos resolvidos (o P89a em parte — sem nome para o `0x019185BE`). **P89a:** 3 fontes públicas novas checadas sem nome — `nvapi_interface.h` (ramo `sdk`, 485 funções) contém `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed`, que descarta essa função; o `FunctionId.cs` do NvAPIWrapper (682 entradas) contém `NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957`, que descarta a identidade Coproc; busca web sem nome; crates.io retornou 0 bytes desta VM. Novo do executável: o wrapper `19a2b0` é uma chamada NvAPI com rastreio (pré-hook `0x33C7358C`, pós-hook `0x593E8644`); o init `19a0c0` resolve `NvAPI_Initialize = 0x150E828` mais uma variante de init de 1 argumento `0x0AD298D3F`. **P89b:** o `17d900` completo (GPU casada por nome, cadeia NVML DisplayActive → UtilizationRates → MaxClockInfo com cache +0x240 e log 555, compute = (atual/máx)×util com clamp [0,100.0], PowerUsage só se `+0x2a2`, P-state +0x250, MemoryInfo +0x258/+0x260, per-processo +0x280/+0x288/+0x290/+0x298, sleep 1 s, loop enquanto +0x20 != 0); o global `2da608` é o `cuGetExportTable` (versão 3000, stub `19ff30`); os 16 bytes em `252f90`/`252fa0`/`252fb0`/`253100` são CUuuids; a `1adf70` é a verificação HMAC (comparação direta de 16 bytes, 0 / 103 / 2 — C215); a `1a0130` é a atualização de estado S-box (tabela `252fc0`, 5× via thunk `19ffe0` — C214); o `4bcd0` não tem callers diretos (C218); o store em `1f999` É o flag `+0xf700` — o ctor `1f0a0` o zera (C217), fechando o ciclo de vida do flag; a `1a1c90` é o resolvedor gigante de CUDA (~100 funções, versões 3000/7000/10020/11070, Ghidra não descompila — C219); a `1adda0` é o init CUDA e a `1adb60` o release. **P89c:** os 18 nomes de eventos do `5a640` fechados — CamAsl, CamAutoframe, CamBkgblur (×2), CamBkgremoval, CamBkgreplace, **CamEyecontact** (`60650`, call `0x180060d35`, RVA `0x22bb68`), CamFrameGen, MicDenoise, MicEchocan, MicStudiovoice, CamRelighting, SpkrDenoise, SpkrEchocan, CamVSR, CamDenoise, CamVignette, CamVirtualdesklight; as 18 funções checam `+0xf700` e chamam `3d9e0(param_1, 3)` antes e `3d9e0(param_1, 2)` depois. **P89d:** o `0f1b00` é o wrapper de LoadLibrary que lança exceção C++; o `0f0cf0` resolve 20 exports do SDK de telemetria (linhas 2159–2224, `_2` só quando `+0x30` != 0; 21 no total com o `InitializeTelemetryStandalone_2`); o `0f1cd0` despacha o callback de subscribe (6 tipos: 0–2 string única, 3–5 vector<string>); o `42c00` é a conclusão de processamento de arquivo de mídia (4× `2c720`, escalas 1.0 / 2^-20, lambda `0a55d375` via `41b30`). Correções C213 (a escala "1e-6" é 2^-20), C216 (GOLD/GC6 zeram 9 campos, não 4), C220 (`0x180252fb0` é CUuuid). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 736–757 (§5 do MAPEAMENTO) / 722–743 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA90.md`.
- 2026-12-05 (91ª rodada): os três ângulos resolvidos (o P90c em parte — 2 de 4 IDs com nome). **P90a:** a lista completa do resolvedor `1a1c90` — 446 blocos, 361 nomes distintos, 445 slots públicos + 445 slots de saída (disjuntos), 33 versões (2000–12080, CUDA 2.0–12.8), 69 blocos com flags=2 (variante per-thread default stream); função `1a1c90`–`1adb5c` (0xBECC bytes, `.pdata`); bloco #1 é uma sonda de string vazia (versão 0, retorno 0x22 → erro em `1a8d18`); `cuGetExportTable` é o bloco #320 — confirma a R90; C223 (446 blocos, não ~100). **P90b:** a string em `0x180250108` é `'nvapi_pepQueryInterface'` (de `nvpowerapi.dll`, índice 1); o `19a0c0` recebe (HMODULE, índice, modo) — C224; o carregador é o `199fd0` (LoadLibraryExW via `11a7f0`, flags 0x800) com o dispatcher once-only `19a220` (espera até 10×100 ms); o ponteiro `[2d5480]` é escrito uma vez e NUNCA lido — o caminho PEP nunca é acionado de dentro da DLL; C221 (a lógica dos hooks é invertida — os dois resolvem → os dois são zerados); `19ffb0`/`19fff0`/`19ff40` são init/update/final da construção S-box própria, não do SHA1 (C222); o caller `19ff77` é o loop de padding dentro do próprio final `19ff40` (C225); o stub `19ff30` retorna 0x24; o `1df114` é um memset. **P90c:** `0x33C7358C` = `NvAPI_Diag_ReportCallStart` e `0x593E8644` = `NvAPI_Diag_ReportCallReturn` (SveSop/nvapi_standalone nvapi.c + OptiScaler fakenvapi.cpp; 20 repos carregam os nomes; renderdoc/dxmt os listam como unknown); o `0x019185BE` existe na tabela de dispatch do nvoc (R610.74, handler `0x1803DA280`, stub_flag 0) mas continua sem nome; o `0x0AD298D3F` não está nessa tabela (dxmt: unknown; listing do nvStreaming.exe: mesmo padrão, sem nome); LibreHardwareMonitor `NvApi.cs` (27 IDs) não tem nenhum dos 4. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 758–771 (§5 do MAPEAMENTO) / 744–757 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA91.md`.
- 2026-12-05 (92ª rodada): os três ângulos resolvidos (o P91b em parte — 7ª fonte pública esgotada, sem nome novo). **P91a:** o "caminho de erro" `1a8d18` é um segundo resolvedor completo — 445 `GetProcAddress` nos mesmos slots dos blocos #2–#446 (0 divergências), epílogo compartilhado em `1adb4a`; os dois portões na entrada (export NULL ou sonda == 0x22); o 0x22 é `CUDA_ERROR_STUB_LIBRARY` = 34 (cuda.bindings, docs.rs, Hackage); o mapa nome→export com 135 diferindo (sufixos `_v2` 65, `_ptsz` 47, `_ptds` 3, `_v2_ptds` 8, `_v2_ptsz` 10, `_v3` 1, `_v3_ptsz` 1; flags=2 → `_ptsz`/`_ptds`); C226 (o principal TEM `cuDeviceGet` — corrige a R60). **P91b:** o `nvapi_interface.h` do SDK open-source da NVIDIA (`NVIDIA/nvapi`, 558 linhas) não tem nenhum dos 4 IDs; busca por código com os mesmos totais da R91. **P91c:** os 17 wrappers `cuda*` do guarda `1a1c50` (nome + código de trace cada um) + o `1b0960`; o `1a1b40` (47 call sites em 42 funções), o `1b0d10` (once-init), o `1a1c50` (guarda +0x70/+0x74); o `1a1b70` gêmeo do `1a1be0` (listas +0x50/+0x40); o singleton com 4 tabelas hash e o find FNV-1a; C227 (o `1a0230` é o dreno das tabelas B e C); o byte +0xc9 é "lazy module loading" (`cuModuleGetLoadingMode` == 2 ou env var `CUDA_ENABLE_MODULE_LAZY_LOADING`); o `1adda0` (carrega o driver, versão, hash +0xbc), o `1adb60` (objeto driver + export tables) e o `1adf70` (validação export table + KDF → 0x67, confirma a R89); a cadeia de materialização (`1af9c0`/`1afac0`/`1afd80`/`1af770`/`1ae1f0`/`1ae9b0`/`1b0960`/`19f380`). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 772–785 (§5 do MAPEAMENTO) / 758–771 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA92.md`.
- 2026-12-05 (93ª rodada): os dois ângulos principais resolvidos (os dois de nomes, em parte — um GUID identificado com fonte nova). **P92a:** o objeto em `singleton+0x88` é o registro de kernels (0x80 bytes, `1b0e90`: `cuGetExportTable` duas vezes, GUID `c693336e-…` obrigatório e `263e8860-…` opcional, bool `+0x10` com versão > 12039 E método 3 da tabela 2 == 1, dois mapas hash, CS `+0x40`); o `1b0dc0` insere um kernel no mapa `+0x68` (só o `1af770` chama); o `1b0fa0` é o destrutor; o mapa genérico (nó 0x20, insert `1b1840`, clear `1a0760`, grow `1b2130` com a escada de 24 tamanhos em `0x256640`, alloc `1b0c20` no heap próprio `2dae30`); o `+0xb0` [CORRIGIDO NA R94 — C231: NÃO é write-only — o destrutor `19f9f0` o lê] (só o `lea` no `1adb60`, método 6, local > 0xd); C228 — o `+0x218` é `trace_enabled[0x86]`, não "o" flag: cada um dos 17 wrappers lê o seu slot, `offset = código × 4` (conferido nos 17); o `1b00b0` é o getter de kernel com checagem de capacidade e fallback via `1a1b70`. **P92b:** o hash da versão em `singleton+0xbc` é write-only no Core (escrito uma vez pelo `1adda0`, nunca lido; os 9 sites da R92 são outros structs); quem insere nas 4 tabelas — A+B pelo `1ae570` (com fan-out `1b1f50` e envenenamento do estado), C pelo `1a09d0` (portão registro==0 OU `1b1fe0()`==0), D pelo `1a07e0` (via `1adce0`, nó 0x30 com `+0x28 = 0x62`); apagadores A+B pelo `1a09d0`, D pelo `1a0920`; no registro, `1b1900` em massa, `1b1c30`/`1b1dc0` removem, `1b1f50` fan-out via `1afe30`. **P92c:** o GUID `0x256700` é o UUID de export table compartilhado por CUFFT e CUBLAS (fórum NVIDIA 2011; 2º qword idêntico, bytes 6–7 transpostos no post); o `0x256710` segue sem nome — 8ª fonte. **P92d:** 8ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (busca pela forma decimal [CORRIGIDO NA R94 — C229: o decimal correto é `26314174`, não `26463678`] sem ocorrência). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 786–800 (§5 do MAPEAMENTO) / 772–786 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA93.md`.
- **Abertos para a 94:** quem lê o bool `+0x10` do registro e o que o método 3 da tabela 2 faz; o que o método 6 da tabela `+0x98` escreve em `singleton+0xb0`; as portas de entrada `19f520`/`19f550`/`19f570`/`19f610`/`19f6c0` — são exports do DLL?; os nomes dos GUIDs restantes — só com fonte nova; os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 786–800 (§5 do MAPEAMENTO) / 772–786 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (800 = 786 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA93.md`.

### 7.88 Rodada 94 (2026-12-05). Itens 801–815 (§5 do MAPEAMENTO) / 787–801 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05 (94ª rodada): três dos cinco ângulos resolvidos. **P93a:** o bool `+0x10` do registro não tem leitor no Core (prova exaustiva: 20 referências ao global `2d9208`, 44 cargas de `+0x88`, todas as funções que recebem o registro); o método 3 da tabela 2 só é chamado no `1b0e90`; o método 2 tem um segundo caller, o `1a1a60` (resolutor de nomes, único caller `1b1270`, que tem o portão `cuCtxGetApiVersion` >= 3020). **P93b:** C231 — o `+0xb0` TEM leitor, o destrutor `19f9f0` (método 5 da tabela `+0x98` com 2 e 3, portões `+0x8`/`+0xc`); a cadeia de 6 portões do `1adb60`; o `1adda0` mapeado inteiro (LoadLibraryExA, versão, hash, portões de versão e de `cuIpcOpenMemHandle`, `cuInit`, tabelas `+0x90`/`+0x98`, lazy via `cuModuleGetLoadingMode` + env var); a validação `1adf70`/`1a0490` com a mensagem composta por inteiro (só o terceiro slot, 12082, é comparado); o objeto driver é 64 slots de entradas de 0x458 bytes (`19f7f0`/`19f970`); o guarda `19fec0` é a máquina de estados 0/1/2; o resolvedor `1a1c90` começa com a sonda de string vazia e troca a v2 pela v1 — inventário: 445 resoluções, 360 nomes, versões 2000–12080. **P93c:** as 5 portas não são exports (38 exports, nenhum na região CUDA) — são os `__cudaRegister*` internos; C230 — o `19f520` chama o `1ae4e0`, o `jmp 1ae570` é do `19f550`. **P93d:** 9ª fonte sem nome novo para os GUIDs. **P93e:** 9ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F`; C229 — o decimal correto de `0x019185BE` é 26.314.174, não 26.463.678. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 801–815 (§5 do MAPEAMENTO) / 787–801 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA94.md`.

- **Abertos para a 95:** a `1a0bcb` por inteiro (o caminho que preenche a entrada de dispositivo — método 2 da tabela `+0x90`, `cuDeviceGetName`/`cuDeviceTotalMem`); onde o objeto driver (`+0x80`) é liberado no teardown normal (o `19f970` no `19f9f0`); o que o struct de `+0xb0` contém além dos flags e o que a contagem > 13 conta — só com fonte nova (o corpo vive no driver); os nomes dos GUIDs restantes — só com fonte nova; os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 801–815 (§5 do MAPEAMENTO) / 787–801 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (815 = 801 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA94.md`.

### 7.89 Rodada 95 (2026-12-05). Itens 816–827 (§5 do MAPEAMENTO) / 802–813 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05 (95ª rodada): dois dos cinco ângulos resolvidos. **P94a:** a `1a0bcb` por inteiro — `1a0ba0` (o portão do `cuDeviceGetCount`) + `1a0bcb` (o loop que preenche a entrada de 0x458 bytes); a tabela completa de 111 atributos do driver extraída um a um (nomes pelo enum público `CUdevice_attribute`, teto 129 = `UNIFIED_FUNCTION_POINTERS`, CUDA 12.8); o LUID só quando `TCC_DRIVER` == 0; a validação lê `PCI_BUS_ID`/`PCI_DEVICE_ID`/`PCI_DOMAIN_ID` + UUID; o método 2 da tabela `+0x90` recebe `(entrada+0x08, device)`; o Ghidra não descompilou (disassembly é a autoridade). **P94b:** o destrutor `19f9f0` NÃO chama o `19f970` — inlinha o loop de 64 slots (slot 0) e libera o objeto driver com `1b0b60`; o `19f970` só tem um caller (`1adc9d`, falha do `1adb60`); C232 — o `cuDevicePrimaryCtxRelease` recebe o CUdevice int, não o qword; o guarda `1b0cd0` (heap lock) e o epílogo comum `19fd49`; o `1b0b40` é um no-op. **P94c:** sem fonte nova. **P94d:** 10ª fonte sem nome novo para os GUIDs. **P94e:** 10ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F`. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 816–827 (§5 do MAPEAMENTO) / 802–813 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA95.md`.

- **Abertos para a 96:** o `1b11a0` e o `1a19b0` (o que lê o registro quando `+0x70 == 1`, e o que o `1b11a0` faz com `+0x88`); o `19f6f0` (a busca no mapa usada nos drenos do destrutor) e o `1a19f0` (o que o `1b1270` usa para materializar no driver); o que o struct de `+0xb0` contém além dos flags e o que a contagem > 13 conta — só com fonte nova (pendência 1); os nomes dos GUIDs restantes — só com fonte nova (pendência 2); os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (pendência 3); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 816–827 (§5 do MAPEAMENTO) / 802–813 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (827 = 813 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA95.md`.

### 7.90 Rodada 96 (2026-12-05). Itens 828–840 (§5 do MAPEAMENTO) / 814–826 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05 (96ª rodada): o P95a resolvido por inteiro no executável. **A `1a19b0` por inteiro** — lê o `+0x70` e, se for 1, lê o `+0x88` (o gerenciador de contextos) e chama o `1b11a0` sem retry (único caller: `19dba7`, no `19da70`); **o `1b11a0` não toca em `+0x88` dentro dele** — os 3 callers o passam como `param_1`; **o `+0x70` é uma máquina de 3 estados** (0/1/2) posta em 1 só pelo `lock cmpxchg` do `19fec0` (driver + enumeração + validação HMAC com PCI + UUID + PID + TID); **o `1a1c50` é o portão único das 18 entradas CUDA** e faz tail-jump para o flush `1a0230` (SRWLock, fast path, mapa A destruído, mapa B carregado); **o `1ae9b0`/`1a0920`** — `funcData+0x08` é o handle da `CUlibrary` (`cuLibraryUnload`, slot `2d9ee8`); **o `19f6f0` aparece uma só vez no destrutor** (dreno 3, mapa C); **o `1b1270` materializa sempre o dispositivo 0**, nunca o preferido. **Correções:** C233 (o `.pdata` da `1a0bcb` termina em `1a1995`), C234 (o ctor zera o `+0x08`, não o `+0x10`), C235 (o epílogo do destrutor drena 4 mapas, não 3), C236 (o `1a0230` não é só "limpar 2 arrays"). **P95b/c/d:** sem fonte nova. **P95e:** verificação a mais — o método 2 recebe um campo zerado e o Core nunca lê o `+0x08` de volta. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 828–840 (§5 do MAPEAMENTO) / 814–826 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA96.md`.

- **Abertos para a 97:** o `1a1c90` (a tabela de nomes → slots do driver; o `2d9ee8` = `cuLibraryUnload` confirmado; os slots vizinhos) e o `1ae890` (o encolhe/rehash); o `1df1aa`/`1df180`/`1df186` e o ponteiro `2da608` (o que o `1adf70` carrega antes da validação; de onde vem o `*(fingerprint+0x20)`; o nome do hash); os valores do mapa B no destrutor (vazam ou são os mesmos ponteiros dos mapas A/C?); o que escreve o `global+0x78` e o que o `+0xc9` significa (e o campo do meio dos mapas); a identidade das 18 funções que chamam o `1a1c50`; o `19ead0`/`1aeac0` (o 4º caller da `1a19f0`); P95b/c/d/e, P3 — só com fonte nova; OTA — só com decisão do Tonny. Itens novos v0.4: 828–840 (§5 do MAPEAMENTO) / 814–826 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (840 = 826 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA96.md`.

### 7.91 Rodada 97 (2026-12-05). Itens 841–853 (§5 do MAPEAMENTO) / 827–839 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05 (97ª rodada): os três ângulos da 96 resolvidos no executável. **O `1a1c90` teve a tabela de nomes → slots extraída mecanicamente** (445 pares, 360 nomes — `cuLibraryUnload` v12000 no slot `2d9ee8`, lido só no `1ae9b0`); **o `1ae890` é o resize do mapa, gêmeo do `1b2130`** (o mesmo código, 24 primos idênticos nas 3 tabelas); **o `1df1aa`/`1df180`/`1df186` são thunks da IAT** (`_time64`/`calloc`/`free`); **o valor esperado da validação é o 3º identificador devolvido pelo driver** (código `0x2f32`), com o hash sendo um HMAC de S-box próprio, não SHA1; **o `global+0x78` é o HMODULE da `nvcuda.dll`**, **o `+0xc9` é o flag de lazy loading** (driver + variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING`), **o campo do meio dos mapas é padding**, e **o mapa B é um índice não-dono sobre os mesmos dados-da-função do mapa A** (a prova por endereço fica para a 98). **Correções:** C237 (o `calloc` é `(1, 0x30)`), C238 (as chamadas da validação levam 3 argumentos), C239 (a `1a1a60` não lê o `+0xc9`). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 841–853 (§5 do MAPEAMENTO) / 827–839 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA97.md`.

- **Abertos para a 98:** a prova por endereço do mapa B (o insert em `global+0x18`); o 4º argumento do `cuModuleGetGlobal` na `1afd80` e o layout do dado-da-função; a identidade das 18 funções que chamam o `1a1c50`; o `19ead0`/`1aeac0` (o 4º caller da `1a19f0`); o `+0xbc` do global (buscar leitores); P95b/c/d/e, P3 — só com fonte nova; OTA — só com decisão do Tonny. Itens novos v0.4: 841–853 (§5 do MAPEAMENTO) / 827–839 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (853 = 839 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA97.md`.

### 7.92 Rodada 98 (2026-12-05). Itens 854–869 (§5 do MAPEAMENTO) / 840–855 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05 (98ª rodada): os cinco ângulos da 97 trabalhados no executável. **O `cuModuleGetGlobal` tem 4 argumentos** (o 4º é o nome, em `funcData+0x18`), com o layout do dado-da-função cravado, e **a gêmea começa em `1afac0`** (não `1afad0`); **o slot `2d9dd8` é `cuModuleGetFunction`** (não `cuModuleGetGlobal_v2` — esse resolve no `2d9df8`, no passe 2); **as 18 funções que chamam o `1a1c50` são a API de runtime CUDA**, com o helper e o slot de cada uma (o `cudaGetErrorString` é uma busca na tabela, o `cudaLaunchKernel` usa dois slots, o `cudaMalloc` tem o caso tamanho 0); **o `19ead0` é o `cudaGetDeviceProperties_v2`** (copia 0x30c bytes) e **o `1aeac0` preenche 5 atributos do dispositivo**; **o `+0xbc` continua write-only no Core**; e **o mapa A fica em `+0x30`** (não `+0x00`) e **o rebuild vai do ctx para o gerenciador** (não o contrário) — a prova por endereço do mapa B continua pendente e vai para a 99. **Correções:** C240–C248 (a gêmea, o slot, o mapa A, a direção do rebuild, os 4 args, a `19ec60`, os helpers da cópia, o caller da `1a07e0` e a tabela da R97). **P95b/c/d/e, P3:** sem fonte nova. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 854–869 (§5 do MAPEAMENTO) / 840–855 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA98.md`.

- **Abertos para a 99:** a prova por endereço do mapa B (onde o rebuild escreve o nó do B; o que é o mapa em `global+0x00`); a ordem dos dois passes do `1a1c90` (qual valor fica no slot); o flag em `[rsp+0x100]` da `19ed30` (o que escolhe entre os dois `cuLaunchKernel`); o slot do `1b2c70` e o nome do atributo 87 do `1aeac0`; o `esi` da `1af7f6` e o `1a1be0` por inteiro; P95b/c/d/e, P3 — só com fonte nova; OTA — só com decisão do Tonny. Itens novos v0.4: 854–869 (§5 do MAPEAMENTO) / 840–855 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (869 = 855 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA98.md`.

### 7.93 Rodada 99 (2026-12-05/06). Itens 870–883 (§5 do MAPEAMENTO) / 856–869 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-05/06 (99ª rodada): os cinco ângulos da 98 resolvidos no executável. **A prova por endereço do mapa B** — o `1ae570` insere o MESMO ponteiro nos mapas `+0x00` e `+0x18`, e o fragmento `1a0b07` insere no mapa A só quando a chave está AUSENTE do B (A e B disjuntos por construção); **os dois passes do `1a1c90` são alternativas** (a sonda decide: NULL ou `0x22` → fase 2; senão fase 1 até o `ret`) — nenhum slot é escrito duas vezes (C250); **a contagem é 445 slots / 360 nomes na fase 1** (confirma a R94, corrige a R59 — C251) e 445 / 445 na fase 2; **o flag do `cuLaunchKernel` é o 7º arg de pilha e vale sempre 0** → sempre o slot `2d94b0` (v4000); **o `cuMemsetD8Async` cai sempre no slot `2daab0`** (v3020); **o atributo 87 é o `SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO`** e o 36 é `MEMORY_CLOCK_RATE` (não `TCC_DRIVER` — C249); **o `esi` do resolve-de-kernel é o flag "exigir o kernel"** (o lançamento exige, a validação perdoa o NOT_FOUND); e **o `1a1be0` é uma varredura plana por baldes** sobre o mapa `+0x00`. **Correções:** C249–C252. **P95b/c/d/e, P3:** sem fonte nova. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 870–883 (§5 do MAPEAMENTO) / 856–869 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA99.md`.

- **Abertos para a 100:** o nome do atributo 36 — confirmação final contra a tabela do enum da versão exata do CUDA; o significado do valor `0x22` (34) da sonda do `cuGetProcAddress`; o `1b1f50` por inteiro (a notificação do gerenciador — o que faz com o hash) e quem chama o `19f6c0` (a entrada do unregister); a proveniência exata da chave do `1a0b07` (`[rsp+0x48]` da `1a09d0`); P95b/c/d/e, P3 — só com fonte nova; OTA — só com decisão do Tonny. Itens novos v0.4: 870–883 (§5 do MAPEAMENTO) / 856–869 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (883 = 869 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA99.md`.

### 7.94 Rodada 100 (2026-12-06) — ÚLTIMA RODADA DO LOOP. Itens 884–895 (§5 do MAPEAMENTO) / 870–881 (§7.3 do PLANO); contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos)

- 2026-12-06 (100ª rodada — ÚLTIMA DO LOOP): os quatro ângulos da 99 resolvidos no executável. **O `1b1f50` por inteiro** — a notificação do gerenciador insere o ponteiro do dado-da-função no mapa `+0x40` de cada ctx registrado (e o 2º argumento é o ponteiro, não o hash — correção C253); **o gêmeo `1b1fe0`** faz o mesmo com o removedor e é o primeiro portão da `1a09d0`; **o `19f6c0` tem 5 callers**, um stub de unregister por módulo fatbin, cada um pareado com o seu stub de registro e agendado no `atexit` (CRT onexit) para rodar no descarregamento; **o atributo 36 é `MEMORY_CLOCK_RATE`** (confirmação final — valor invariante em todas as versões do `cuda.h`); **o `0x22` (34) da sonda é o `CUDA_ERROR_STUB_LIBRARY`** — o teste que distingue o driver real da biblioteca stub; e **a chave do `1a0b07` são os 8 bytes do ponteiro da entrada do módulo** (correção C254: é o spill do `rdx`, não um argumento de pilha do chamador). **Correções:** C253–C254. **P95b/c/d/e, P3:** sem fonte nova. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens p/ v0.4: 884–895 (§5 do MAPEAMENTO) / 870–881 (§7.3 do PLANO). Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA100.md`.

- **FECHAMENTO DO LOOP (2026-12-06): o loop de 100 rodadas TERMINOU nesta rodada.** Balanço: 100 relatórios de rodada + os três mestres (`BROADCAST_ANALISE.md`, `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`), tudo no GitHub (`tonnyrox/Nvidia_Broadcast_XingLing`, pastas `projeto-contato-visual/` e `inspecao-broadcast/`). Contagem final dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — a mesma desde a rodada 4. O que ficou pendente vive fora do executável (dentro do modelo/driver/OTA) ou no primeiro teste no PC do Tonny — listado item por item no §9 do relatório da rodada 100, com onde voltar. Não há ângulos abertos para uma rodada 101. Itens novos v0.4: 884–895 (§5 do MAPEAMENTO) / 870–881 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (895 = 881 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA100.md`.
