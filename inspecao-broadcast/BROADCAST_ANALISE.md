# Análise Individual — NVIDIA Broadcast (Eye Contact / Maxine)

**Arquivo individual do Broadcast. Tudo que for encontrado sobre o Broadcast vai
aqui — download, inspeção, pipeline, código-fonte, como é feito, pesos, trava RTX,
metodologia — para consultar direto, sem ficar preso só na memória e sem se perder.
Complemento do PLANO_MESTRE.md: este arquivo é só o Broadcast; o Plano Mestre
continua sendo o arquivo das regras, do objetivo e do fluxo geral.**

Atualizado em: 2026-12-04 04:00 -03 — mapeamento completo concluído
(MAPEAMENTO_COMPLETO.md). Inspeção profunda do executável feita: strings,
PE e cabeçalho do `app.asar` extraídos diretamente do programa.
**Segunda rodada concluída em 2026-12-04 (04:06–04:30 -03):** inventário PE
completo (32 arquivos), radare2 instalado, desmontagem direcionada com
`objdump` + caça de xrefs — ver §3.4 e
`inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`.
**Terceira rodada concluída em 2026-12-04 (04:51–09:00 -03, aprox.):**
Ghidra 12.2 instalado (com JDK 25), DIE 4.0.0, descompilação do Core e do
ThinClientExt (`isTensorCoreGPU`, escrita no hosts, portão RTX+driver),
extração completa do gateway MCP do `app.asar`, leitura do `.inf` do driver
de voz e dos 5 HDRs da luz virtual — ver §3.6 e
`inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`.

**Regra do Tonny para este arquivo (2026-12-04 03:54): a fonte principal é SEMPRE
o executável / programa baixado do NVIDIA Broadcast, não a internet. Inspecionar
a fundo o arquivo executável, focar no código que está dentro do programa e
extrair a informação diretamente dele. A internet só entra como complemento,
para tirar dúvidas. Toda informação tem que ser originada do programa real,
porque estamos criando o nosso a partir dele. Neste arquivo, separar claramente:
"extraído do executável" vs "complemento da internet".**

**Regra do Tonny (2026-12-04 04:56): este arquivo tem que ter TUDO do arquivo
em si, extração completa — não só os olhos. O foco na verificação é os olhos,
que é o nosso objetivo principal, mas se descobrir informação de outra área
dentro do arquivo (fundo, áudio, enquadramento, luz, etc.), cadastra e registra
também. Nada pode faltar.**

**Regra Mestre — Loop de 100 rodadas (2026-12-04 04:58, extremamente importante):
a inspeção funciona em rodadas, quase um loop infinito, até 100 rodadas. Cada
rodada testa de uma forma diferente, verifica, tenta, busca alternativa, sempre
mexendo no executável, sempre focado no executável e nos olhos, mas pegando
tudo que aparecer. Se tiver dúvida, pesquisa na internet sobre aquele assunto
e volta para a rodada e para o objetivo. Ao fim de cada rodada, documentar o
que foi feito e o que falta, para a próxima começar de onde parou. Rodadas:
1 = inspeção inicial, 2 = radare2/pefile/objdump, **3 = concluída (Ghidra +
alternativas — ver §3.6)**, 4 a 100 = próximas, cada uma com ângulo diferente.**

**Regra do caminho do nosso sistema (2026-12-04 06:13): NÃO recriar os arquivos
do Broadcast sem a trava nem burlar a checagem deles — mesmo se desse, não
adiantaria, porque o modelo não está no instalador e precisa de CUDA/Tensor
Cores que a RX 580 não tem. O caminho é criar o NOSSO próprio sistema, com a
mesma estrutura do Broadcast e sem trava, rodando no processador (CPU), sem
RTX e sem NPU. A engenharia reversa serve para copiar a estrutura/metodologia,
não o arquivo deles. Quando a base estiver 100% rastreada, aplicar tudo na
v0.4 do projeto Contato Visual.**

## 1. O que é o programa

- NVIDIA Broadcast, versão **2.3.0** (build 71988672), app gratuito para RTX.
- Página oficial: https://www.nvidia.com/pt-br/geforce/broadcasting/broadcast-app/
- Funções: Voz de estúdio, redução de ruído/eco, fundo virtual, luz virtual,
  **Eye Contact (contato visual)**, enquadramento automático, RTX Video Super
  Resolution, processador de arquivos, servidor MCP.
- Para nós, só interessa o **Eye Contact**. O resto é contexto.
- Requisitos oficiais: Windows 10/11 64-bit, GPU GeForce RTX 2060 / Quadro RTX 3000 /
  TITAN RTX / RTX Spark ou superior, 8 GB RAM, CPU i5 8600 / Ryzen 5 2600 ou superior,
  driver 572.61 ou superior, internet durante a instalação.

## 2. Download — o arquivo que foi baixado

- URL oficial: https://international.download.nvidia.com/Windows/broadcast/2.3.0/NVIDIA_Broadcast_v2.3.0.71988672.exe
- Arquivo local: `inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
- Tamanho exato: **198.199.864 bytes = 189,0 MiB (198,2 MB)**
  (Tonny lembrava 192–193 MB; o valor real é 189 MiB)
- SHA256: `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`
- Motivo do download no servidor: o upload só permite 100 MB, então o arquivo
  de ~198 MB não pôde ser enviado pelo Tonny.
- Nada foi instalado, executado ou extraído além de listagem por metadados.

## 3. Inspeção do instalador — o que tem dentro

Relatório completo: `inspecao-broadcast/INSPECAO_BROADCAST.md` (222 linhas).

- Tipo: auto-extrator **7-Zip SFX**. Casquinha PE32 de 32 bits (~1 MB) que extrai
  para `%temp%\NVIDIAMaxineClient` e roda `setup.exe`.
- Descompactado: **283 arquivos / 733.905.263 bytes (~700 MiB)**.
- Pastas principais:
  - `NvMaxineClient/ui/` — interface (Electron/Chromium)
  - `NvMaxineClient/nv/` — núcleo do Broadcast + comunicação
  - `NvMaxineModels/` — utilitários e manifesto de modelos
  - `NvMaxineVAD/` — driver de áudio virtual
  - `NvMaxineVirtualCamera/x64` e `/x86` — filtro de câmera virtual (32 e 64 bits)
- Organização: UI Electron separada do processamento
  (`NVIDIA Broadcast.exe` 201 MB + `app.asar` 104 MB na frente;
  `NvBroadcastCore.dll` de só 3 MB atrás), câmera virtual pequena e separada
  (~563 KB), OpenCV 4.10 empacotado inteiro (72 MB), configuração fora do código
  (`.bin`/JSONs de config).
- A NVIDIA shippa uma Skill para agentes dentro do instalador
  (`skills/nvidia-broadcast/SKILL.md`, 41.930 bytes, + `evals.json`, `BENCHMARK.md`)
  e um servidor MCP (`NvBroadcastMCP.exe`, 828 KB).

### 3.1 O achado principal — os modelos NÃO estão no instalador

- **Nenhum `.onnx`, `.trt`, `.engine`, `.pt` ou `.weights` no instalador.**
- Os modelos Maxine chegam por **OTA após a instalação**
  (manifesto `FeatureVersionList.txt` de 232 bytes +
  `NvBroadcastInstallerOTAUtility.exe` + `libcurl`/`libssl`),
  só após confirmação de RTX.
- Ou seja: **não existe "arquivo do Eye Contact" para copiar.**
  Não há código-fonte do modelo nem pesos dentro do arquivo baixado.
- Limite: nada foi rodado (Linux, sem RTX) e os modelos não estão no pacote
  — o processamento de IA depende de runtime baixado depois + Tensor Cores,
  que a RX 580 não tem. **Atualização 2026-12-04 04:00:** as DLLs pequenas e
  o `app.asar` JÁ foram inspecionados por dentro (strings, cabeçalho PE e
  cabeçalho JSON do asar) — ver §3.2 e §3.3. O que continua fechado: os
  modelos (só por OTA após RTX) e o conteúdo dos `.bin` cifrados.

### 3.2 Inspeção profunda do binário — extraído do executável (2026-12-04)

Ferramentas: `strings`, `pefile` (cabeçalho PE: imports/exports/seções),
listagem 7z. Detalhe completo em
`inspecao-broadcast/INSPECAO_BROADCAST_PROFUNDA.md` e em
`MAPEAMENTO_COMPLETO.md` §4.

**`NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes, x64):**
- Compilado **ter 2026-10-06 19:46:46** (rabin2 -I, 2ª rodada), GUID
  `62815B39099A4325A9F2D76832BBEC341`, canary + NX, PDB
  `NvBroadcastCore.pdb`. Inventário PE completo dos 32 arquivos do pacote
  em `~/.cache/bc2/pe_inventory.txt` (736 linhas) — ver §3.4.
- Seções PE: `.text` 2.258.944, `.rdata` 532.992, `.data` 28.672,
  `.nv_fatb` **259.072** (fat binary CUDA — kernels compilados embutidos),
  `.nvFatBi` 512, `.rsrc` 46.080.
- Contagens de strings (case-insensitive): CUDA **716**, TensorRT 3, Gaze 11,
  EyeContact 2, nvml 31, **onnx 0, cudnn 0**.
- Strings do Eye Contact: `CamEyecontact`, `enableEyecontact: Enable:`,
  `eye_contact`, classe `NvMaxineGazeWarp`, efeito `GazeRedirection`,
  `Face Gaze Warp Models`, `Error creating/loading/re-loading Gaze
  Redirection effect`, `Error setting CUDA graph for gazewarp`,
  `Error setting eye size sensitivity`, `Error setting output gaze
  direction`, `Error setting output gaze vector`,
  `NvAR_Parameter_Config_EyeSizeSensitivity`,
  `NvAR_Parameter_Output_GazeDirection`,
  `NvAR_Parameter_Output_OutputGazeVector`.
- Strings de GPU/validação: `GPU UUID = `, `CUDA device count = `,
  `CUDA device GPU name = `, `GPU Device ID = `, `GPU subSystemId = `,
  `best GPU major/minor = `, `tensorCores=`, `| Number of tensor cores : `,
  `Trying next tensor-core GPU if available.`, `using CUDA device `,
  `failed to destroy its CUDA context`, `pipeline is Nvidia Maxine`,
  `%ProgramW6432%\NVIDIA Corporation\NVSMI\`, `rolling avg raw GPU util`,
  `Best GPU preselection failed. Trying OTA validation fallback across
  tensor-core GPUs.`, `OTA validation failed for all available tensor-core
  GPUs.`, `No tensor-core GPU candidate available for OTA validation.`,
  `Video OTA validation failed for GPU index = `,
  `Video OTA validation passed but GPU info refresh failed for GPU index = `,
  `No Tensor core GPU found!`, `No Nvidia RTX GPU found in active mode.
  Device ID: `, `Model validation failed.`,
  `after successful Video OTA validation.`,
  `An error occurred while creating a TensorRT context`,
  `TensorRT enqueue failed`.
- Imports: `nvcuvid.dll` (decodificação por hardware), `nvEncodeAPI64.dll`
  (NVENC), `opencv_world4100.dll` (só 11 funções: `imread`, `flip`,
  `resize`, `cvtColor`, `putText`, `getTextSize`...), `libcurl.dll`,
  `MFPlat.dll`/`MFReadWrite.dll` (Media Foundation), `d3d11.dll`
  (`D3D11CreateDevice`), `pdh.dll` (contadores de desempenho — uso de GPU),
  `bcrypt.dll`, `dbghelp.dll`.
- Exports (38): `NVMXNCLT_*` — **Maxine Thin Client**
  (`NVMXNCLT_InitializeMaxineThinClientCore`, `Get/SetObject`,
  `Get/SetUint32/64`, `SetString`, `FreeMemory`);
  `NVAFXPLUGINAPI_*` (`StartPipeline`/`StopPipeline`,
  `MapDispatchTable`, `GetEffectEndpoint`, `EnumAudioEndpoints`,
  `TestDenoiserEffect`); `NvCVImage`; `NvOptimusEnablementCuda`.
- **O que isso prova:** o núcleo é um *thin client* que empurra os quadros
  para a GPU via CUDA/TensorRT/NVENC; o código de GPU já vem embutido
  (`.nv_fatb`); não há nada de ONNX/CPU no núcleo.

**`NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` (2.481.264 bytes):**
- CUDA 679 ocorrências nas strings, TensorRT 3, Gaze 11. Seção
  `.nv_fatb` de 67.584 bytes.
- Classes de efeito: `NvMaxineAIGS`, `NvMaxineBlur`, `NvMaxineDenoising`,
  `NvMaxineFaceDetect`, `NvMaxineFaceTrack`, `NvMaxineFrameGeneration`,
  **`NvMaxineGazeWarp`**, `NvMaxineResize`, `NvMaxineStudioRelighting`,
  `NvMaxineSuperResolution`, `NvMaxineTransfer`, `NvMaxineUpscaler`,
  `NvMaxineVignette`.
- Kernels CUDA de compositing: `compositeGPU_kernel`,
  `blendSingleLayerGPU_*`, `compositeOverZeroGPU_kernel`.
- Flags de linha de comando: `--filepath` (arquivo de versão de features
  p/ instalação offline), `--getfeaturecount`, `--install`, `--offline`,
  `--uninstall`, `--retries`.
- Exports: `NvAFX_CreateEffect`, `NvAFX_DestroyEffect`, `NvAFX_Load`,
  `NvAFX_Run`, `NvAFX_SetString`, `NvAFX_SetU32`,
  `NvCV_GetErrorStringFromCode` — o utilitário OTA é construído sobre o
  mesmo SDK Maxine (API NvAFX).

**`NvMaxineClient/nv/NvBroadcastMCP.exe` (828.016 bytes):**
- Ponte stdio → HTTP do gateway. Strings: *"Bridges an MCP client that
  speaks stdio to the NVIDIA Broadcast"*, *"NVIDIA Broadcast is not
  running. Start it and try again."*, *"No readable gateway config;
  NVIDIA Broadcast is not running."*
- Imports: `WINHTTP.dll` (WinHttpConnect/OpenRequest/SendRequest...),
  `WINTRUST.dll` (`WinVerifyTrust`), `CRYPT32.dll`. Sem exports.

**`NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` (563.312 bytes):**
- Classes `RTXVirtualCamera` / `RTXVirtualCameraStream`. Exports COM
  padrão: `DllCanUnloadNow`, `DllGetClassObject`, `DllMain`,
  `DllRegisterServer`, `DllUnregisterServer`. Sem verificação de GPU.
  Flip/rotação via WindowsCodecs (EXIF JPEG).

**`NvMaxineModels/NvMaxineModels.nvi` (18.811 bytes):**
- `<custom name="NvBroadcastSupportedGPUCheck" ... level="critical"/>`
- `<custom name="NvBroadcastMinDrvCheck" ... level="critical"/>`
- `<string name="SupportedDriverVersion" value="572.61"/>`
- Mensagem exata: *"NVIDIA Broadcast does not support your current GPU. An
  NVIDIA RTX-enabled GPU is required."*

**`NvMaxineClient/nv/MaxineThinClientExt.dll`:**
- Função `isTensorCoreGPU()` + driver ≥ 572.61. Mensagem: *"It's not a RTX
  system with a driver version greater than or equal to 572.61"*
  (relatório profundo).
- **2ª rodada (2026-12-04):** a DLL **não tem nenhum import de CUDA/NVML**
  — só KERNEL32, ADVAPI32, SHELL32, ole32, OLEAUT32, SHLWAPI e
  **SETUPAPI (25 funções)**. A checagem offline **enumera os dispositivos
  de vídeo pelo SetupDi e lê a versão do driver no registro** — não
  consulta a CUDA. A camada 2 da trava é, portanto, uma checagem de
  **dispositivo + registro**, não uma prova de capacidade de GPU. Ver §3.4
  e §6.
- **CORREÇÃO — 3ª rodada, run 4 do Ghidra (ver §3.6):** a conclusão acima
  está **superada**. O `isTensorCoreGPU()` (`FUN_10004ff0`) usa **NvAPI**
  resolvida dinamicamente por `nvapi_QueryInterface` (por isso não há
  import estático de NvAPI/CUDA/NVML): `NvAPI_EnumPhysicalGPUs`
  (0xe5ac921f) + `NvAPI_GPU_GetArchInfo` (0xd8265d24) +
  `NvAPI_GPU_GetGPUInfo` (0xafd1b02c) +
  `NvAPI_SYS_GetDriverAndBranchVersion` (0x2926aaad). A checagem é:
  `tensorCores` (offset 20 de `NV_GPU_INFO_V2`, versão 0x20050) != 0
  **E** arquitetura (offset 4 de `NV_GPU_ARCH_INFO_V2`, versão 0x20010)
  **> 0x15f (351)** = Turing (0x160) ou mais novo. Os imports SETUPAPI
  existem na DLL, mas servem a outras funções da extensão do instalador.
  Confirmado contra a tabela oficial pública `NVIDIA/nvapi`
  (`nvapi_interface.h` + `nvapi.h`, MIT).
- **2ª rodada:** o Core também valida na telemetria — *"Init telemetry
  graphic driver validation failed | Not Tensorcore GPU."*

**`NvMaxineClient/nv/psl.dll` (30.832 bytes):** só strings genéricas, nada
de Eye Contact.

### 3.3 `app.asar` — a interface (extraído do executável, 2026-12-04)

- Arquivo: `NvMaxineClient/ui/resources/app.asar`, **109.414.492 bytes**.
  Cabeçalho: 16 bytes iniciais + JSON de **4.724.563 bytes** (cada arquivo
  com hash SHA256 de integridade, blocos de 4.194.304 bytes). Lido sem
  extrair os 104 MB.
- **17.860 arquivos, 104.689.912 bytes:** `node_modules/` 17.800 arquivos
  (inclui `@modelcontextprotocol`), `build/` 59 arquivos (o app),
  `package.json` 1 arquivo.
- **A lógica do Eye Contact NÃO está na UI.** Nenhum arquivo com
  eye/gaze/rtx/gpu no nome (só ícones `edit-eye-dropper`). No bundle
  principal (`build/static/js/main.9a096b52.js`, 6.632.460 bytes),
  `eye_contact` aparece **1 vez** e `eyeContact` **1 vez** — só em tabela
  de strings de localização. `gaze`: 0 vezes.
- **Gateway MCP legível, sem nenhuma menção ao olho:**
  `build/electron/gateway/tools/effects.tools.js`,
  `services/effectService.js`, `constants.js`, `gatewayServer.js` — 0
  ocorrências de "eye". Os ids de efeito são dinâmicos: o gateway valida
  o `effectId` contra um catálogo que vem do app em execução.
- **Código Electron principal ofuscado:** `build/electron/main.js`
  (191.173 bytes) e `build/electron/nbx-gateway.js` (45.251 bytes) usam
  ofuscação por array de strings com rotação (`a23_0x...`). Não vale a
  pena tentar ler; a lógica de IA não está lá.

### 3.4 Segunda rodada — desmontagem direcionada (extraído do executável, 2026-12-04)

Detalhe completo: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`.
Ferramentas: `pefile` (inventário dos 32 PEs), `rabin2` (radare2 5.5.0,
**instalado via apt nesta rodada**), `objdump` (desmontagem direcionada),
script próprio de xrefs (LEA RIP-relativos no Core, referências absolutas
no ThinClientExt 32 bits). **Ghidra não instalado nesta rodada — decisão
registrada:** precisaria de OpenJDK (~200 MB) + download (~400 MB) + ≥ 2 GB
de RAM; a máquina tinha ~1 GB livre. **Atualização (rodada 3): essa decisão
foi revertida — o Ghidra 12.2 FOI instalado, com OpenJDK 25, em modo
headless com heap de 768 MB (ver §3.6).** FLOSS/capa não tentados (sem valor aqui:
as strings estão em claro). Metodologia de análise estática da internet
aplicada (identificação → strings ASCII+UTF-16 → imports/exports →
desmontagem → xrefs).

**Achados novos:**
- **Função de setup do GazeWarp (Core 0x180167c00):** constrói os nomes
  dos parâmetros como `std::string` e chama um setter genérico do SDK
  (call 0x180155670). Parâmetros ajustados: `NvAR_Parameter_Config_Landmarks_Size`
  ("Error setting number of landmark points" — o cliente escolhe 68 ou
  126 pontos), `NvAR_Parameter_Config_EyeSizeSensitivity`,
  `NvAR_Parameter_Config_EnableLookAway`, `UseCudaGraph`, e as saídas
  `NvAR_Parameter_Output_GazeDirection` /
  `NvAR_Parameter_Output_OutputGazeVector`. Região 0x180169400 é o caminho
  de **recarga** ("Error re-loading Gaze Redirection effect"). **Nenhuma
  checagem de faixa (2–6) do EyeSizeSensitivity no cliente** — a faixa é
  aplicada dentro do SDK/modelo.
- **Mecanismo de latência decodificado (Core 0x180128a00):** constantes
  **1000.0** (0x180232058) e **1.1** (0x180245be0); auxiliar 0x180122200
  retorna `campo[0x198]/campo[0x19c]` = fps. Limiar = **(1000/fps) × 1,1
  = 110% do orçamento de quadro** (a 30 fps: 33,33 ms → **36,67 ms**).
  Log: *"Sending high effect latency notification (VIDEO, event 25) |
  average frame latency = ... ms (frame budget ... ms + ... ms exceeds
  threshold ..."*. Cooldown: divisor 60.000.000.000 (`movabs
  $0xDF8475800`) comparado com 2 — coerente com relógio em nanossegundos
  e **~120 s entre avisos (inferência, unidade não provada)**. Evento
  com campos 0x25 (37) e 0x2f (47).
- **`specular` é do relighting, não do olho:** 1 ocorrência no Core
  (VA 0x18022cc78), em bloco de parâmetros de relighting (`specular=`,
  `, specular strength: `, `Error Setting Specular Strength`,
  `ProcessMediaFile: relight effect id=`). **Nenhuma string sobre reflexo
  no olho** nos 9 binários. **`DetectClosure` 0 vezes** em todos os
  binários e na Skill — o cliente nunca ajusta piscada/oclusão; fica no
  padrão do SDK/modelo.
- **`nvbcast_vfx_rl` identificado:** é **"Studio lighting models"**
  (relighting / luz virtual; efeito `virtual_key_light`, warmth 0–1 na
  Skill). Mas o manifesto continua sem ele — motivo DESCONHECIDO, com 3
  hipóteses (download sob demanda ao ligar a luz virtual; embutido no
  pacote base `nvbcast`; manifesto antigo v0.8.0).
- **URL de download dos modelos: negativo verificado** — nenhuma string
  `ota-downloads` nos 9 binários; a URL não está fixa no programa,
  provavelmente vem do servidor (API de config localizada).
- **`.bin` cifrados — só metadados:** `common_config.bin` 452 bytes,
  entropia 6,93; `global_config.bin` 24.576 bytes, entropia 7,12;
  compartilham os primeiros **13 bytes** do cabeçalho
  (`8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e 57`). Conteúdo DESCONHECIDO;
  não tentei decifrar.
- **Caminhos PDB** revelam o build: instalador em
  `C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\...`, ThinClientExt
  em `C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\...`, OTA
  utility em `C:\builds\maxine-clients\maxine-thin-client\...`,
  telemetria em `C:\dvs\p4\build\sw\gcomp\rel\src\NvTelemetry\...`,
  OpenCV em `C:\Users\siddherthab\Downloads\opencv-4.10.0\...`.
- **`NvTelemetry64.dll`** (8.169.072 bytes, 31 exports): cliente de
  telemetria completo (sockets, LDAP, certificados). O Core **não a
  importa diretamente** — carregamento provavelmente dinâmico (não
  provado).

### 3.5 Configs — lido diretamente do programa (2026-12-04)

- `super_config_helper.json`: **124 chaves**. Look-away:
  `video_override_server_lookaway_config`, `video_max_look_away_offset`,
  `video_min_look_away_interval`, `video_look_away_interval_range` →
  `video_client_config.json`. `default_value_eyecontact` →
  `defaults_config.json > defaults > MaxineEffects > CameraEffects >
  eyeContact > enabled`. `default_value_natural_gaze` → `eyeContact >
  value > checkbox` (checkbox "natural gaze"). Defaults de
  microfone/fundo/livePortrait/S2S, chaves `mai_*`/`liveportrait`/`s2s`,
  `auth_override.json` (auth_endpoint, token_endpoint, kas_endpoint,
  client_id, grant_type), chaves GUID ofuscadas em `global_config.json`.
  **O look-away é configurado no servidor** (`override_server_...`) — no
  nosso projeto ele é local.
- `telemetry_config.json`: logLevel 3, `activationUrl`
  `https://activation.gfe.nvidia.com`, destino "maxine",
  `workingDirectory` `<RoamingAppData>/nvidia-broadcast/telemetry/`,
  `logFilePath` `<ProgramData>/NVIDIA Corporation/NVIDIA Broadcast/logs/NvTelemetry.log`,
  productVersion 2.3.0.71988672.
- `common_config.bin` (452 bytes) e `global_config.bin` (24.576 bytes):
  **cifrados/ofuscados** — mesmos 16 bytes iniciais
  (`8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e 57 99 07`), resto de alta
  entropia, zero strings legíveis. **Conteúdo DESCONHECIDO; não tentei
  decifrar.**
- `FeatureVersionList.txt` (232 bytes): 9 pacotes v0.8.0 (ver §5).
- `effects.md` (Skill): `eye_contact` é **só liga/desliga, sem parâmetro
  de força** — único efeito de câmera sem ajuste.
- `file-processing.md`: entradas `.mp4`/`.m4a`/`.mp3`/`.wav`, 1–32 efeitos
  únicos, efeitos de speaker rejeitados, extensão de saída derivada da
  entrada, sem sobrescrever o input. **Não menciona `eye_contact`.**

### 3.6 Terceira rodada — Ghidra instalado e descompilação (extraído do executável, 2026-12-04)

Detalhe completo: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`.

**Ferramentas — o que funcionou e o que não funcionou:**
- **Ghidra 12.2 — FUNCIONOU.** Download oficial GitHub
  (`NationalSecurityAgency/ghidra`, release `Ghidra_12.2_build`,
  `ghidra_12.2_PUBLIC_20261016.zip`, 569.712.708 bytes), instalado em
  `~/.cache/bc3/ghidra/ghidra_12.2_PUBLIC/`. Exige **JDK 25+** (OpenJDK 21
  foi instalado primeiro e recusado: "unsupported java version"; OpenJDK 25
  25.0.5.1 funcionou). Modo headless (`analyzeHeadless`) com heap de 768 MB
  (`GHIDRA_HEADLESS_MAXMEM=768M`). Tropeços registrados: sem `JAVA_HOME` →
  "Unable to prompt user for JDK path, no TTY detected"; o script `Decompile`
  não existe mais no 12.2 (escrevi `DecompileAddrs.java` +
  `FindTensorCheck.java` próprios); caminho de projeto com `.` não é
  permitido; o diretório do projeto tem que existir antes; API mudou
  (`getDecompiledFunction()` no lugar de `getDecompile()`; `Data` em
  `ghidra.program.model.listing`). Runs 1–4 com exit 0 (run 4: 247 s,
  `decompiled_helpers.txt` 26.107 bytes, log com 0 ERROR); run 4
  descompilou os helpers do ThinClientExt e **resolveu o significado de
  0x20010/0x20050/351: é NvAPI, não SetupDi** (ver abaixo, "Run 4").
- **Detect It Easy (DIE) 4.0.0 — FUNCIONOU** (`.deb` do GitHub
  `horsicq/DIE-engine` release 4.0.0; `dpkg -i` + `apt-get install -f`).
  Inventário de compiladores: Core/MCP/OTA utility/BackendComm = MSVC
  19.29.30154 (VS2019 16.11); ThinClientExt e `setup.exe` = MSVC 19.44.35222
  (VS2022 17.14); `NvTelemetry64.dll` = MSVC 19.39.33523 LTCG (VS2022
  17.9.1); `opencv_world4100.dll` = MSVC 19.38.33140 [C], Direct3D 11,
  **Intel IPP**; UI `NVIDIA Broadcast.exe` = MSVC 16.00, Chromium WebView,
  SQLite 3 estático, **Squirrel 1.0.0-1.9.1** (auto-update do Electron);
  instalador SFX = **7-Zip (ovem) SFX**, VS2019 16.9-16.10, Authenticode
  [PKCS #7, after overlay]. Quase todos com Debug [CodeView, VC Feature,
  **POGO**]. O pacote mistura 3 toolchains; o ThinClientExt (checagem de
  GPU) é o componente mais novo.
- **FLOSS 3.2.0 (`flare-floss`) — NÃO funcionou aqui (timeout 600 s):**
  ficou preso em "analyzing program" (emulação vivisect) no
  `MaxineThinClientExt.dll`, morto pelo timeout (exit 124), sem nenhuma
  string decodificada. Armadilha: `pip install floss` instala um
  pacote-fantasma 0.1 — o verdadeiro é `flare-floss` (o mesmo vale para
  `capa` → `flare-capa`). Não vale repetir igual: as strings já estão em
  claro.
- **capa 10.0.0 (`flare-capa`) — instalado, mas sem regras, não rodou:**
  o pacote pip não inclui as regras ("default embedded rules not found!",
  exit 10). A tentativa de baixar o repositório de regras
  (`mandiant/capa-rules`) foi bloqueada por verificação de risco de execução
  — conteúdo não usado. Fica para a rodada 4 (release oficial com regras
  empacotadas ou Docker oficial).
- **Cutter / x64dbg / PE-bear / Binary Ninja Free / IDA Free — não testados**
  (GUI sem display neste servidor, ou exigem conta/licença). Não tentado ≠
  não funciona. Ângulo para a rodada 4 com outro ambiente.
- **Craft Anything — decisão mantida (não compilado):** sem toolchain Rust,
  build grande, pouca RAM.

**Descompilação do Core (Ghidra, runs 1–2):**
- **Setup do GazeWarp — função real `FUN_1801672a0` @ 0x1801672a0** (o
  endereço 0x180167c00 da rodada 2 é dentro dela). Ordem exata: (1)
  `NvAR_Parameter_Config_ModelDir` (diretório dos modelos, vindo por OTA)
  — erro "Error setting Model Dir" — **NOVO**; (2) criar efeito
  `GazeRedirection` — "Error creating Gaze Redirection effect"; (3)
  `NvAR_Parameter_Config_CUDAStream` — "Error setting CUDA stream"; (4)
  `NvAR_Parameter_Config_UseCudaGraph` = **0 (desligado explicitamente!)**
  — "Error setting CUDA graph for gazewarp:" — **NOVO**; (5)
  `Landmarks_Size` (campo 0x2b), `EyeSizeSensitivity` (campo 0x35),
  `EnableLookAway` (byte 0x1ad); (6) carregar efeito — "Error loading Gaze
  Redirection effect"; (7) saídas: `OutputGazeVector` (2 floats),
  **`OutputHeadTranslation` (3 floats) — NOVO: o cliente lê a translação
  da cabeça**, `OutputGazeDirection` (3 floats, 12 bytes, zero).
  Offsets do objeto: `param_1[0x2a]` = handle do efeito; `param_1[3]` =
  CUDA stream; `param_1[0x2c]` = vetor de olhar; `param_1[0x2f]` =
  translação da cabeça; `param_1[0x32..0x34]` = direção do olhar.
- **Função de latência — real `FUN_1801286a0` @ 0x1801286a0** (o endereço
  0x180128a00 da rodada 2 é dentro dela): loop "Process Next frame", fila
  com espera de 300, "The frame queue is empty" (1 em 100), "Queue manager
  is null", "Node manager is null", "Error running node graph"; medição por
  quadro "Video Frame Local"; **janela deslizante (ring buffer + soma
  acumulada)**; limiar = `(1000/fps) × 1,1`; evento nomeado
  **`video-effects-quality-drop-lowend-GPU`** (VA 0x180230250, 37 chars +
  null); callback código 0x19 = 25; **cooldown: `(agora - último) /
  60.000.000.000 > 1` — relógio em nanossegundos confirmado
  (QueryPerformanceCounter → ns) — portanto > 120 s entre avisos (agora
  confirmado, não mais inferido)**. Log exato: "Sending high effect latency
  notification (VIDEO, event 25) | average frame latency = X ms exceeds
  threshold Y ms (frame budget Z ms + 10%) | fps = W, window = N frames,
  frame = M". Contador de quadros em `param_1+0x1b8`. Retornos 0x22 (34) e
  0x10 (16) nos erros.

**Descompilação do ThinClientExt (Ghidra, run 3, exit 0, 229 s, 0 ERROR):**
- **`FUN_10004ff0` = `isTensorCoreGPU()`:** enumera dispositivos via
  `FUN_10077bc0`; para cada um lê a propriedade `0x20010`
  (`FUN_10077c80`) e `0x20050` (`FUN_10077d40`); retorna 1 se algum
  passa (`local_164 != 0` e valor `> 0x15f` = 351); -1 se o handle for
  nulo. Provado: sem imports estáticos de CUDA/NVML.
- **Run 4 do Ghidra — CONCLUÍDA (exit 0, 247 s, 0 ERROR): os 4 helpers
  são thunks de resolução por hash via `nvapi_QueryInterface` — o
  `isTensorCoreGPU()` usa NvAPI, não SetupDi (correção da rodada 2).**
  IDs confirmados na tabela oficial pública `NVIDIA/nvapi`
  (`nvapi_interface.h`, MIT, 1.114 linhas): `0xe5ac921f` =
  `NvAPI_EnumPhysicalGPUs`, `0xd8265d24` = `NvAPI_GPU_GetArchInfo`,
  `0xafd1b02c` = `NvAPI_GPU_GetGPUInfo`, `0x2926aaad` =
  `NvAPI_SYS_GetDriverAndBranchVersion`, `0x0150e828` =
  `NvAPI_Initialize`. Estruturas confirmadas no `nvapi.h` oficial:
  0x20010 = `NV_GPU_ARCH_INFO_V2` (16 bytes; **offset 4 =
  architecture_id**), 0x20050 = `NV_GPU_INFO_V2` (80 bytes; **offset 20
  = tensorCores**, offset 16 = rayTracingCores — este NÃO é consultado).
  Enum: TU100 = 0x160 — o limiar `> 0x15f` (351) é **Turing ou mais
  novo** (Volta GV100 = 0x150 fica abaixo, embora tenha Tensor Cores —
  por isso as duas condições). Lógica completa: `tensorCores != 0` **E**
  `architecture_id > 351` → retorna 1. Prova em assembly (objdump):
  `1000c390: call isTensorCoreGPU; 1000c395: mov %eax,%esi` (ESI =
  retorno, salvo em `local_78`) e tail-jmp `1000c454: jmp FUN_1000c46c`
  — o ESI do portão É o retorno de `isTensorCoreGPU()` (provado, não
  inferido). `FUN_1000c563` é o **epílogo de sucesso** do
  `CustomInstallPhase` (libera COM), **não** o gatilho do download OTA.
  `FUN_100081a0` = `RemoveDNSEntryFromHostFile` (copia hosts →
  `hosts_out` pulando os 3 marcadores, apaga o original, renomeia).
  **2º local de chamada** de `isTensorCoreGPU()`: 0x1000b6df (função sem
  nome — escreve 1 num out-param se retornar diferente de zero).
  **3 IDs NvAPI privados NÃO identificados** (não estão na tabela
  pública; dxvk-nvapi também os registra como "Unknown function ID"):
  `0xad298d3f` (init, chamado com arg 1), `0x33c7358c` e `0x593e8644`
  (hooks antes/depois de cada chamada NvAPI). Tentativa de brute-force
  de hash (crc32/fnv/djb2/sdbm/joaat/ror13, ~150 nomes) falhou — não são
  hashes de nome, são IDs NvAPI.
- **`FUN_10007b00` = `CMaxineThinClientExtSite::SetDNSEntryInHostFile`:**
  primeiro remove a entrada anterior (`FUN_100081a0()` — "Removed previous
  Maxine Client DNS entry" / "Failed to remove Maxine Client DNS entry...
  forcing new entry..."), depois abre `\System32\drivers\etc\hosts` e
  **acrescenta exatamente**:
  ```
  #NVIDIA Maxine Client host name mappings
  127.0.0.1 maxine-plugin-extensions.nvidia.com
  #End of NVIDIA Maxine Client mapping
  ```
  e regrava o arquivo (ofstream, com critical sections). Se a leitura
  falhar: "Unable to read host file". Retorna 1. **O instalador escreve
  `127.0.0.1 maxine-plugin-extensions.nvidia.com` no hosts do Windows**
  (removido na desinstalação). Caminho-fonte no binário:
  `C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\installer_ext\windows\MaxineThinClientExt\MaxineThinClientExt\MaxineThinClientExtSite.cpp`.
- **`FUN_1000c46c` = o portão RTX + driver:** chamado logo depois de
  `isTensorCoreGPU()` no `CustomInstallPhase` (`FUN_1000c160` — o retorno
  é guardado em `local_78`, logado "Return value of isTensorCoreGPU() =
  %d", depois `FUN_1000c46c()`; o ESI testado é esse retorno). Lê a versão
  do driver via `FUN_10077e00`. Portão: erro **OU** ESI != 1 (não é Tensor
  Core) **OU** versão **< 0xdfad** → lança "Error in installer extension."
  (linha 0x2ef = 751, código 0xe0e00000). Senão loga (nível 6): **"It's a
  RTX system with a driver version greater than or equal to 572.61. Driver
  version = "** + o número, e chama `FUN_1000c563()` (continuação — a
  confirmar na rodada 4). **Precisão nova: o limiar do driver é o inteiro
  57261 (0xdfad)** — "572.61" é só a forma de exibição.

**Outros achados da rodada 3 ([EXE]):**
- **HDRI da luz virtual — 5 arquivos distintos:** `NvMaxineClient/nv/vkl_*.hdr`,
  Radiance HDR 2048×1024, 8.388.673 bytes cada, md5 diferentes:
  cool_01 `2eb6c3aa3086485dfd66d3b5a4d9c46f`, cool_02
  `652eeef78e5ac92739d4e854abaaf970`, mid
  `ae200115bb6e4602a1f44636fb27cf4f`, warm_01
  `9c481e350f0a743b2f7bfe6973fa8bc4`, warm_02
  `f3056357539aa9616092ed414297a048`. São os 5 presets (cool 01/02, mid,
  warm 01/02) referenciados no BackendComm.node. Reforça que
  `nvbcast_vfx_rl` pode estar embutido no pacote base `nvbcast` ou ser
  baixado sob demanda.
- **Única URL nvidia.com no Core — e ela é só de telemetria:**
  `https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`
  aparece **1 vez**, em contexto de telemetria ("Entered Update Telemetry
  Endpoint" / "Retrieving telemetry endpoints" / "Error in telemetry
  endpoints curl call:"). Explica `"eventsUrl": "!localized"` do
  `telemetry_config.json`. Contagem: Core 1×; OTA utility 0×; ThinClientExt
  0×; NvTelemetry64 0×; BackendComm.node 0×. Outras URLs são só DigiCert
  (CRL/OCSP). **URL de download dos modelos: continua DESCONHECIDA, mas
  com fronteira precisa** — não está fixa em nenhum binário; vem do
  instalador (`.nvi`) ou da resposta da API de config localizada.
- **OTA utility sem URL nenhuma** (negativo verificado): 0 ocorrências de
  `ota.nvidia.com`/`ota-downloads.nvidia.com`/`gfe.nvidia.com` nas strings.
- **Instalador — 5 pacotes, dependências e fases (`.nvi`):**
  `MSVCRuntime2019` (oculto, `no-arp`), `NvModels` ("OTA Dependencies"),
  `NvVirtualCamera`, `NvMaxineClient`, `BroadcastVoice.Driver` v1.0.1.42
  (`hasDriver=true`, timestamp 2025-05-19 — componente mais novo). Cliente
  `requires NvModels` + `requires NvVirtualCamera`; na desinstalação remove
  `BroadcastVoice.Driver` e `NvBroadcastContainer`. Checagens críticas:
  `NvBroadcastInstallerArchCheck` (cliente) + `NvBroadcastMinDrvCheck` e
  `NvBroadcastSupportedGPUCheck` (em `NvMaxineModels.nvi`, `level="critical"`)
  — a trava de GPU vive no pacote de **modelos**, não no do cliente. Fases:
  `RunTimeConfig`, `SetInstallDirPermissions`, `runWarmBoot` (roda OTA
  utility na instalação, `onError="ignore"`), `LaunchApp`/`LaunchAppSilent`
  após fechar o instalador, kill via `taskkill.exe`. Modelos `.nvi`:
  `skipotadownload=true`, ação `InstallOTADependencies`,
  `sizeKB="1500000"` (~1,5 GB de orçamento declarado). Timestamps `.nvi`
  são do template (2022-08-22/23), exceto VAD (2025-05-19).
- **Driver de voz virtual — `.inf` lido por completo**
  (`NvMaxineVAD/nvrtxvad.inf`, 8.489 bytes, copyright 2025):
  `DriverVer = 08/06/2026, 1.1.0.1` — **diverge do `.nvi` (1.0.1.42)** (o
  `.inf` é mais novo que o metadado do instalador; anotado como
  divergência). Classe `MEDIA`, `ClassGUID
  {4d36e96c-e325-11ce-bfc1-08002be10318}`, `PnpLockdown=1`, catálogo
  `nvrtxvad.cat`. O dispositivo virtual se apresenta como **USB falso**:
  `USB\VID_0956&PID_9001` (VID 0956 = NVIDIA). `DeviceDesc "NVIDIA
  Broadcast"`, FriendlyName **"RTX-Audio Point"**, nomes KS `RTXWave13` /
  `RTXTopo13`. Interfaces `KSCATEGORY_AUDIO` + `RENDER` + `CAPTURE` +
  Topology — serve como microfone **e** alto-falante virtuais. Serviço
  kernel (`ServiceType=1`, `StartType=3` manual),
  `%10%\system32\drivers\nvrtxvad64v.sys`. Arquivos: `nvrtxvad64v.sys`
  (62.696), `nvrtxvad32v.sys` (54.504), `nvrtxaudcap64v.dll` (179.312),
  `nvrtxaudcap32v.dll` (156.272), `nvrtxvad.cat` (11.767).
- **Câmera virtual `.nvi`:** título "Camera (NVIDIA Broadcast)", instala
  em `%ProgramFiles%\NVIDIA Broadcast\NvVirtualCamera`, settings em
  `%CommonAppData%\NVIDIA\NVIDIAMaxineClient\Settings\NvMaxineVirtualCamera`,
  `StateTransitionMaxTime` 30000 ms, depende de MSVCRuntime2019 (depois) e
  NvModels (antes), mata `NVIDIA Broadcast UI.exe` na instalação.
- **Gateway MCP extraído do `app.asar`** (22 arquivos JS, gateway não
  ofuscado; `main.js`/`nbx-gateway.js` continuam ofuscados): **12
  ferramentas MCP** — 10 de agente (`get_broadcast_state`, `set_effects`,
  `describe_effects`, `submit_file_processing`, `get_file_processing_jobs`,
  `wait_for_processing_update`, `control_file_processing_jobs`,
  `list_devices`, `set_active_device`, `set_camera_resolution`) **+ 2 do
  Stream Deck** (`get_effect_status`, `toggle_effect`, `tier: STREAM_DECK`,
  não de agente). **O `NvBroadcastMCP.exe` não contém nenhum nome de
  ferramenta** nas strings — só ponte stdio→HTTP; os nomes vivem no gateway
  Electron. `streamDeck.tools.js`: integração Elgato Stream Deck
  (`GATEWAY_CLIENT_TYPE.StreamDeck`, `getEffectStatus(device)`,
  `hasSelectedDevice(device)`, `toggle(device, accessLevel)`, tipos
  `Camera`/`Mic`/`Spkr`). Enums em `constants.js`: `MCP_ERROR_REASON` (17:
  `LEGACY_SECURITY_REJECTION`, `UNSUPPORTED_VERSION`, `INVALID_PARAMS`,
  `INTERNAL_ERROR`, `PARSE_ERROR`, `REQUEST_CANCELLED`,
  `FILE_INVALID_INPUT`, `FILE_PATH_NOT_FOUND`, `FILE_EFFECT_UNSUPPORTED`,
  `FILE_JOB_NOT_FOUND`, `FILE_PROCESSOR_NOT_READY`, `RATE_LIMITED`,
  `TOO_MANY_INFLIGHT`, `DEVICE_NOT_SELECTED`, `PAYLOAD_TOO_LARGE`,
  `UNSUPPORTED_MEDIA_TYPE`, `UNKNOWN`); `MCP_WARNING_REASON`
  (`DEVICE_NOT_SELECTED`, `EFFECT_INCOMPATIBLE`, `EFFECT_SKIPPED`,
  `FRAME_RATE_FALLBACK`); `MCP_TELEMETRY_STATUS` (`SUCCESS`,
  `PARTIAL_SUCCESS`, `FAILED`, `CANCELLED`, `TIMEOUT`, `REJECTED`,
  `RATE_LIMITED`); `MCP_TRANSPORT` (`modern`, `legacy`, `legacy-stateless`);
  `GATEWAY_TELEMETRY_LIMITS` (ex.: `McpMetadataBytes` 1024,
  `RequestNameBytes` 96, `RequestParamsBytes` 4096, `ResponseDetailsBytes`
  8192, `TelemetryQueueEntries` 256, `ClientNameCharacters` 128);
  `GATEWAY_TELEMETRY_DETAIL_VERSION = 1`. **`/mcp-info`:** página HTML
  (`infoPage.js`, CSP estrita `default-src 'none'`, `frame-ancestors
  'none'`), mostra porta, versão do app e JSON de config MCP
  (`http://127.0.0.1:<port>/gateway`). Telemetria do gateway:
  `gateway/telemetry.js` (40.504 bytes) + `requestTelemetry.js`.
- **`NvBroadcastBackendComm.node` — esquema de metadados dos efeitos:**
  strings de exibição (incl. traduções: "Eye contact / Redirects your gaze
  toward the camera", "Natural Gaze", "Virtual key light / Relights you as
  if you had a virtual key light"); esquema por efeito (`effect_label`,
  `effect_canonical_label`, `effect_description`,
  `effect_guidance_message`, `effect_defaultInputValue`,
  `effect_defaultCheckboxState`, `effect_checkbox_text`, `group`,
  **`gpuRequirement` com `minimumGpuArchitecture` / `minimumGpuSeries` /
  `minimumTensorCores`** — cada efeito tem requisito mínimo de GPU, mas
  **os valores numéricos não estão no pacote** — só os nomes dos campos, 1
  ocorrência em todo o pacote, só no `.node`, 0 no JS do gateway; valores
  vêm do Core em tempo de execução). Carrega o Core dinamicamente
  (`NVMXNCLT_InitializeMaxineThinClientCore`, "Unable to get func pointer
  for initialization", "Maxine core dll is not loaded"). Efeitos do File
  Processor: `bgEffect`, `bgFilePath`, `autoFrame`, `zoomPercent`,
  `faceTracking`, `relight`, `hdriFilePath`, `verticalFov`,
  `specularStrength`, `qualityMode`, `outputWidth`, `outputHeight`,
  `frameGen`, `multiplier`, `studioVoiceMicProfile`, `bnrStrength`,
  `recStrength` — **`eyeContact` NÃO está na lista** (confirma o negativo
  da rodada 1). Parâmetros do relight: `selectedHDRIFile`, `useHDRIasBG`,
  `specular_strength`, `vertical_fov`, `rotationAngle`, `intensity`,
  `faceTracking`. Outros: `avatar_profile.dll` / "Loading avatar profile",
  `baked-avatar-image`, `isAIGeneratedImage`, `3dvcMagicMirror`,
  `NvMxnClt_SplitScreen`, `NvMxnClt_Passthrough` (modos de preview),
  `text_prompt`, `enable_secure_avatar_loading`, "572.61". Perfis Studio
  Voice no binário: 7 nomes (`default, bright, colored, flat, full, thin,
  warm`) — mas a Skill diz para só enviar os 4 do enum anunciado
  (`default`, `bright`, `full`, `warm`).
- **Skill/MCP — docs lidos por completo** (`skills/nvidia-broadcast/`, 15
  arquivos): SKILL.md (41.930 bytes, CC-BY-4.0 AND Apache-2.0, autor
  "NVIDIA Broadcast Team <broadcast-skills-dev@nvidia.com>", versão 1.0.0),
  `effects.md` (10 efeitos de câmera, 3 de microfone, 2 de alto-falante,
  com params exatos — `eye_contact` só liga/desliga; VSR: borda curta
  ≤2160, máx 4096/dimensão; frame gen multiplier 2|4, model
  performance|balanced|quality; incompatibilidades: background_replace vs
  background_blur, noise_removal vs studio_voice por ordem),
  `file-processing.md` (entradas `.mp4`/`.m4a`/`.mp3`/`.wav`, 1–32 efeitos,
  batch/cursor, status queued/in_progress/completed/failed/cancelled/
  mixed/paused_by_user, speaker rejeitado, `.mp3`+áudio → `.m4a`, sem
  sobrescrever input), `connection.md` (gateway
  `http://127.0.0.1:18100/gateway`, portas 18100–18109,
  `%APPDATA%/nvidia-broadcast/gateway.json` base64 `{port}`, sem
  credencial, **superfície não autenticada em loopback** — qualquer processo
  local tem o mesmo acesso; WSL NAT não alcança loopback, mirrored sim;
  `--launch-hidden`; erros -33102/-33103 rate limit), `installation.md`
  (só com consentimento explícito; metadados
  `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=$installed&cpuArchType=$arch`;
  instalador em `ota-downloads.nvidia.com` com SHA-512 + Authenticode
  `CN=NVIDIA Corporation,...`; checar tamanho antes de hash/assinatura;
  build 2.2.x não tem gateway; arquitetura lida do registro, não do
  processo), `troubleshooting.md` (tabela completa de sintomas),
  `mcp-tool-contract.md` (revisado 2026-08-14: 10 ferramentas extended-tier,
  shapes de dispositivos, códigos -32602/-32603/-33102/-33103/-33201,
  `restore_previous_live`), `BENCHMARK.md` (avaliação 2026-10-02, evaluator
  1.5.6, agentes Claude Code Opus 4.8 + Codex GPT-5.5, 22 tarefas, overall
  77,9%/74,1%, segurança 100%, correctness 29,1%→53,6% / 30,0%→49,1%),
  `evals.json`, `launch_broadcast.ps1` (Apache-2.0, copyright 2026,
  `Start-Process... NVIDIA Broadcast.exe --launch-hidden -WindowStyle
  Hidden`), `skill-card.md`, `skill.oms.sig`,
  `config/skillspector-baseline.yaml`.
- **`.bin` cifrados — só metadados** (regra: NÃO decifrar): por blocos de
  4 KB — `common_config.bin` 452 bytes, entropia 6,93, maior sequência
  imprimível 5; `global_config.bin` 24.576 bytes, entropia 7,02–7,09 em 6
  blocos, maior sequência 12. Compartilham os primeiros 13 bytes
  (`8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e`). Entropia uniforme ~7,0, sem
  magia conhecida (não PK/7z/ELF/PE). Conteúdo continua DESCONHECIDO por
  decisão.
- **Negativos verificados com bateria nova de palavras** (ASCII + UTF-16,
  `blink|glasses|reflect|iris|pupil|sclera|eyelid|wink`, nos 9 binários):
  Core 0, OTA utility 0, ThinClientExt só `RegQueryReflectionKey` (API de
  registro, irrelevante), MCP exe 0, BackendComm.node 0, UI exe só "blink"
  do Chromium (irrelevante), NvTelemetry64 só "reflection" do protobuf
  (irrelevante), câmera virtual 0, opencv só `BORDER_REFLECT` e "Iris"
  (termo de câmera no fonte do OpenCV). **Nenhum** tratamento de
  piscada/íris/reflexo/óculos existe no cliente.
- **Telemetria config** (`telemetry_config.json`, 463 bytes): logLevel 3,
  `eventsUrl` "!localized", `activationUrl`
  https://activation.gfe.nvidia.com, destino acl SYSTEM_WIDE nome "maxine",
  workingDirectory `<RoamingAppData>/nvidia-broadcast/telemetry/`,
  logFilePath `<ProgramData>/NVIDIA Corporation/NVIDIA Broadcast/logs/NvTelemetry.log`,
  productVersion 2.3.0.71988672.
- **`super_config_helper.json` — mapa completo de 124 chaves em 11
  arquivos:** prova a arquitetura **thin client → servidor Maxine por
  UDP**: áudio (`maxine_audio_uri`, `udp_host`,
  `jitter_buffer_latency_ms`, `input_audio_encoder_bitrate`; transporte
  `udp_in_opussrtp_udp_out_opussrtp_mic.json` — **Opus/SRTP por UDP**,
  `sample_rate_hz`); vídeo (`maxine_video_uri`, `encoder_bitrate`,
  `vbv_buffer_size`, `quality_vs_speed`, `output_corrupt_frames`);
  LivePortrait (`lp_mode`, `aux_img_encoder_bitrate`); MAI/S2S tradução
  fala-a-fala (`ptt_audio_config`: `feed_untranslated_audio_to_mic`,
  `feed_translated_audio_to_speaker`, `max_duration_seconds`,
  `inputlang`/`outputlang`/`voice`, `video_picture_in_picture_config`);
  Auth OAuth2 (`auth_endpoint`, `token_endpoint`, `kas_endpoint`,
  `client_id`, `response_type`, `scope`, `redirect_url` server+port1/2/3,
  `client_secret`, `grant_type`, `enable_authz`); Defaults
  (`eyeContact.enabled` + `eyeContact.value.checkbox` natural gaze,
  `backgroundblur.enabled`, `livePortrait.enabled` + `value.image`,
  mic/speaker bnr/rec, S2S); Global (40 chaves: GUIDs ofuscados
  `MaxineClientEffect`, flags `lp_show_*`, `av_stream_dump_config` com
  `dump_directory`, `auto_launch_on_reboot`). Look-away é config de
  **servidor** (`video_override_server_lookaway_config`,
  `video_max_look_away_offset`, `video_min_look_away_interval`,
  `video_look_away_interval_range`).

### 3.7 Quarta rodada — `CheckConstraint`, init NvAPI e os 2 desconhecidos restantes (extraído do executável, 2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` (452 linhas).

**[EXE] O 2º local de chamada de `isTensorCoreGPU()` (0x1000b6df) —
RESOLVIDO: `CMaxineThinClientExtSite::CheckConstraint`** (Ghidra run 5a,
`FUN_1000b520` @ 0x1000b520; string UTF-16 em VA 0x100edcd8; arquivo-fonte
`MaxineThinClientExtSite.cpp`, linhas 570–571, HRESULTs `0x80070057` /
`0x80004003`). É o avaliador genérico das checagens nomeadas do
instalador — **6 constraints**: `NvBroadcastMinDrvCheck` (driver >=
57261, senão falha; log "Failed to retrieve the driver version."),
`NvBroadcastSupportedGPUCheck` (`FUN_10013a00()` E `isTensorCoreGPU()`),
**`RTXVoiceRemovalCheck` (nome NOVO — só existe dentro de
`CheckConstraint`, em nenhum `.nvi` nem no `setup.exe`; passa quando
`FUN_100148d0` retorna 0, sentido provável: RTX Voice antigo não
instalado → nada a remover)**, `OemInfNbxInstallSupportCheck`,
`NvBroadcastOfflineGpuArchCheck` (out = **7** quando a arquitetura
offline é incompatível), `NvBroadcastInstallerArchCheck` (out = **7**).
Nome desconhecido → log "Constraint name is not understood." O `.nvi`
do pacote só pede `NvBroadcastSupportedGPUCheck`. As funções internas
(`FUN_100148d0`, `FUN_10013a00`, `FUN_10013a90`, `FUN_10013160`,
`FUN_10012a00`, `FUN_1005c000`) ficam para a rodada 5.

**[EXE] As duas cópias do `MaxineThinClientExt.dll` são o mesmo código:**
562 bytes diferentes, todos fora das seções de código (`.text`,
`.rdata`, `.data`, `.fptable`, `.rsrc`, `.reloc` = 0 diferentes) — só
checksum do cabeçalho PE e assinatura Authenticode. Nada a re-analisar.

**[EXE] Init NvAPI descompilado (Ghidra run 5a + objdump da DLL inteira,
311.798 linhas):** `FUN_10077970` carrega `nvapi.dll` (índice 0) ou
**`nvpowerapi.dll`** (índice 1, via `LoadLibraryEx` flag 0x800);
`FUN_10077a20` resolve `nvapi_QueryInterface` (índice 0) ou
`nvapi_pepQueryInterface` (índice 1, "pep" = private entry point),
resolve `0xad298d3f` e `NvAPI_Initialize` (0x150e828); modo 0 chama
`NvAPI_Initialize()`, modo 1 chama `0xad298d3f(1)`; resolve os hooks
`0x33c7358c`/`0x593e8644` e **só os mantém se AMBOS resolverem**
(objdump 0x10077afc–0x10077b04 — a descompilação do Ghidra tinha o
segundo teste invertido; corrigido pelo assembly). `FUN_10077b60` =
init preguiçoso (espera até 10× `Sleep(100)`). **4 thunks**
(0x10077bc0/0x10077c80/0x10077d40/0x10077e00) resolvem e cacheiam
`NvAPI_EnumPhysicalGPUs`, `NvAPI_GPU_GetArchInfo`,
`NvAPI_GPU_GetGPUInfo`, `NvAPI_SYS_GetDriverAndBranchVersion`
(`FUN_10077e00` = a que o `CheckConstraint` usa). **Hooks de tracing em
volta de TODA chamada NvAPI** (objdump 0x10077c20–0x10077c67):
pré-hook `hook1(funcId, &slot8bytes)`; chamada; pós-hook
`hook2(funcId, &slot, NvAPI_Status)`. **Código morto delimitado:** os 4
thunks passam sempre `(0, 0)`; nenhum outro chamador existe na DLL —
`nvpowerapi.dll`, `pepQueryInterface` e `0xad298d3f(1)` nunca rodam
neste build (biblioteca genérica compartilhada). Conteúdo do slot de 8
bytes: DESCONHECIDO (só observável rodando).

**[EXE] IDs NvAPI NÃO são deriváveis do nome:** 17 variantes de hash
(crc32, fnv1a, fnv1, djb2, djb2a, sdbm, java31, joaat, ror13 + NUL /
sem prefixo / minúsculas) contra 5 pares confirmados — **0 acertos**.
Os IDs são constantes arbitrárias da NVIDIA. Brute-force por nome é
beco sem saída. Os 3 IDs ficam sem nome, com o papel delimitado acima.

**[EXE] `.rsrc` do instalador e do `setup.exe` (pefile):** `setup.exe`
manifesto 2.025 bytes (`requireAdministrator`, Common-Controls 6.0,
`dpiAwareness = system`, `supportedOS` Win10/11 — GUIDs completos
pendentes), 16 ícones, 30 tabelas de strings em 30 idiomas (inclui
pt-BR 1046); instalador SFX manifesto 392 bytes (só
`requireAdministrator`).

**[EXE] `NvBroadcastContainer`:** referenciado no `.nvi` (linha 51,
desinstalação) e no ThinClientExt (`Session`, `MessageBus`, `Watchdog`,
`LocalSystem`), mas **não existe no pacote** (283 arquivos). Resto de
arquitetura antiga, baixa prioridade.

**[EXE] Telemetria do gateway MCP (leitura completa de
`gateway/telemetry.js`, 40.504 bytes):** fila 256 eventos (descarta e
conta `dropped` quando cheia), lotes de 32, `setImmediate(flush)`; por
evento: nome da ferramenta, status, código de erro, `retryable`, efeitos
(`effectId` até 128 chars, `enabled`, `parameterCount`, `parameters`);
só números/booleanos vão com valor; strings só se no `enum` (até 64
chars); **caminhos de arquivo/imagem NUNCA vão com valor** (só
`backgroundSourceProvided` + extensão). Payload exato de rede continua
DESCONHECIDO.

**[EXE] Divergência VAD confirmada:** `.inf` `DriverVer = 08/06/2026,
1.1.0.1` vs `.nvi` `1.0.1.42`.

**[NET] DESCONHECIDO nº 5 (reflexo) — RESOLVIDO (negativo documentado):**
nenhum parâmetro de reflexo no AR SDK nem no NIM (tabelas completas);
blog NVIDIA (2023): "eyeglasses" é fator latente **do sujeito**,
"environmental lighting, shadows" são fatores **não do sujeito** — os
óculos são preservados ao regenerar o patch, sem passo de remover e
recolocar reflexo. StoryCut (NIM oficial): "Clear glasses are fine.
Strong reflections, or sunglasses that hide the eyes, reduce the
effect." + ao piscar/fechar, o quadro original é mantido.

**[NET] DESCONHECIDO nº 6 (oclusão) — PARCIALMENTE RESOLVIDO:** não há
limiar numérico — é a flag **`DetectClosure`**, padrão **On** no AR SDK
(latest, Tabela 3-7) e padrão **0** no NIM 1.0.0 (divergência registrada).
O cliente nunca ajusta → vale o padrão do SDK: **ligada no Broadcast**.
Número interno (se existir) continua no modelo por OTA. Tabela completa
do NIM 1.0.0 (faixas e padrões, todos batendo com o binário):
`temporal` (padrão `0xffffffff`), `eye_size_sensitivity` 2–6 padrão 3,
`enable_lookaway` 0/1 padrão 0, `lookaway_max_offset` 1–10 padrão 5,
`lookaway_interval_min` 1–600 padrão 100,
`lookaway_interval_range` 1–600 padrão 250, olhar pitch/yaw low 20 /
high 30, cabeça pitch low 15 / high 25, cabeça yaw low 25 / high 30.
Semântica exata: abaixo do Low redireciona sempre; entre Low e High
transição **linear** até o olhar estimado; acima do High não redireciona.
**Parâmetros novos do AR SDK latest que o cliente não usa:**
`MultiPerson` (0/1, padrão 0 — até 8 faces), `GazeRedirect`
(estimation-only com 0), `EyeSizeSensitivity` faixa **2–5** (diverge do
NIM 2–6), `UseCudaGraph` padrão False (recomendado só no Windows on Arm
/ RTX Spark — explica o cliente desligar), `ModelCacheDir` /
`ModelCacheMode` (só Windows on Arm), landmarks `Mode` 0 Performance /
1 Quality, saídas `Pose` (quaternion, OpenGL), `LandmarksConfidence`,
`BoundingBoxesConfidence`.

**[FALHOU no ThinClientExt / FUNCIONOU no MCP.exe] capa com regras
oficiais:** zip `capa-rules` v10.0.0 baixou (1.057 regras), mas a
execução travou no ThinClientExt — timeout 300 s, EXIT=124, 0 linhas de
saída (mesma classe de falha do FLOSS: pesado demais para esta VM).
**No `NvBroadcastMCP.exe` (828 KB) FUNCIONOU: EXIT=0, 213 s, 97 linhas**
— WinHTTP + named pipe, RC4/XOR/Base64, hash FNV (10×), anti-análise
(detecção de ferramentas/processos de análise), 46× link dinâmico
(GetProcAddress), inspeção de PE. Detalhe em
`INSPECAO_BROADCAST_RODADA4.md` §3.13. Tentativa no ThinClientExt com
subconjunto de regras fica para a rodada 5.

**[EXE] Runs 6 e 7 do Ghidra no Core — CONCLUÍDAS (reforço do Tonny
06:01: análise linha por linha).** Run 6 (`FindGazeWarp.java`, EXIT=0,
290 s): 3 strings com xrefs em 8 funções — `"Face Gaze Warp Models"` @
0x180246b88 ← `FUN_180130ad0`; `"GazeRedirection"` @ 0x180247938 ← 7
funções (`FUN_180144d80`, `FUN_180143190`, `FUN_18014d110`,
`FUN_1801672a0` [setup, rodada 3], `FUN_18013bbc0`, `FUN_180166f00`,
`FUN_180168a60`); RTTI `.?AVNvMaxineGazeWarp@@` @ 0x1802b19e8 — **não
há outra ocorrência em claro de `NvMaxineGazeWarp` no Core**. Run 7
(`-noanalysis`, EXIT=0, 23 s, 0 ERROR): as 7 funções descompiladas
(3.267 linhas, `decompiled_r4_core_gazewarp.txt`). Análise linha por
linha em `INSPECAO_BROADCAST_RODADA4.md` §3.11 — resumo:
- `FUN_180130ad0` = `NvMaxineLocalProcessor::getOTAPaths`: mapa de 5
  pacotes OTA pedidos por nome (`nvbcast_vfx_gs` → "Green Screen
  Models", `nvbcast_ar_fd` → "Face Detection Models", `nvbcast_vfx_lld`
  → "Low Light Webcam Denoise Models", `nvbcast_ar_gw` → "Face Gaze
  Warp Models" → campo +0x724, `nvbcast_vfx_rl` → "Studio lighting
  models" → campo +0x828). **Manifesto `FeatureVersionList.txt` lido
  (9 pacotes v0.8.0): `nvbcast_vfx_rl` NÃO está nele — mas o Core pede
  o pacote por nome.** O porquê exato continua sem prova direta; o
  manifesto local lista só os pacotes do "NvModels".
- `FUN_18013bbc0` = fábrica de efeitos por nome (12 nomes; cada wrapper
  com mutex próprio em +0x26 e vftable própria).
- `FUN_180166f00` = criação preguiçosa do GazeWarp
  (`FUN_180154e10("GazeRedirection")`; erro "Error creating Gaze
  Redirection effect").
- `FUN_180168a60` = **Run por quadro do GazeWarp**: handle +0x150,
  origem +0x50, destino +0x58; seta `Input_Image`/`Output_Image`
  (flag 0x40), `Input_Width`/`Input_Height` (da struct da imagem);
  mutex global com `WaitForSingleObject(mutex, 5000)`; se a flag suja
  (+0x1ac) está ligada, seta `EyeSizeSensitivity` (+0x1a8) e
  **recarrega o efeito** (`FUN_180155140`) — **mudar a sensibilidade
  não é ao vivo, exige reload**; Run = `FUN_1801551f0`; erros com a tag
  [GazeRedirection] ("Error setting srcImg/dstImg/width/height",
  "Error setting eye size sensitivity", "Error re-loading Gaze
  Redirection effect", "An error occured while running the effect"
  [sic]).
- `FUN_180144d80` = roteador de parâmetro por nome de efeito (vtable
  +0x10; desconhecido → -12). `FUN_18014d110` = executor do pipeline
  por quadro (percorre os efeitos habilitados; "AIGS mask is invalid";
  ordem: resize → face track → green screen/denoise → gaze → relight
  → blur). `FUN_180143190` = montador da cadeia de efeitos — **RESOLVIDO
  na rodada 5** (ver §3.8): tipo → efeito (6 Denoising, 7
  GazeRedirection, 1 Face Track, 0 GreenScreen, 0xc/0xd Transfer, 2
  Blur, 0x11 Vignette, 0x13 Relighting).
**[EXE] Imports do Core (pefile): 0 imports NvAR.** A rodada 4 concluiu
"SDK linkado estaticamente" — **CORRIGIDO na rodada 5: o SDK é carregado
dinamicamente de `nvARPose.dll`** (ver §3.8). Fora: nvcuvid (decode),
nvEncodeAPI64 (NVENC), OpenCV só 11 funções
(imread/flip/resize/putText/cvtColor), pdh (contadores de CPU), libcurl
(HTTP), Media Foundation (captura/arquivo), wevtapi (event log), dbghelp
(símbolos/stack), d3d11, bcrypt (RNG), WIC. CUDA/TensorRT/NvAPI por
`LoadLibrary`/`GetProcAddress` (dinâmico — por isso não há imports
`cuda*`). Detalhe em `INSPECAO_BROADCAST_RODADA4.md` §3.11–3.12.

### 3.8 Quinta rodada — `CheckConstraint` fechado, thunks NvAR identificados, atalhos CPU (extraído do executável, 2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA5.md`.

**[EXE] As 6 constraints FECHADAS** (Ghidra run 5b, ThinR4, EXIT=0, 6
funções, 1.418 linhas): `FUN_100148d0` = `IsRTXVoiceAppInstalled`
(retorna 1 se o RTX Voice está instalado; a constraint passa quando
retorna 0 — nada a remover); `FUN_10013a00` lê a flag
`NVSupportRTXBroadcast`; `FUN_10013a90` lê a flag
`SupportNBXInstallPackage`; `FUN_10013160` =
`IsOfflineGpuArchitectureMatch` (mapeia `turing` → 0x160, `ampere` →
0x170, `ada` → 0x190, `blackwell` → 0x1b0; verifica se o id está na
lista do instalador offline); `FUN_10012a00` =
`IsInstallerArchitectureMatch` (`"x64"` casa com máquina x86,
`"arm64"` com ARM64, via `IsWow64Process2`); `FUN_1005c000` busca um
pacote pelo nome no manifesto (`PackageUtil.cpp`). **Código 7 =
"arquitetura de GPU incompatível"**, distinto de 0 (falha) e 1
(passou).

**[EXE] CORREÇÃO — o AR SDK é carregado dinamicamente, não linkado
estaticamente.** Os 5 thunks descompilados (Ghidra run 8, Core, EXIT=0,
19 funções) resolvem a função NvAR por `GetProcAddress` na primeira
chamada (cache global, init thread-safe; falta → retorna -11):
`FUN_180155420` = **`NvAR_SetObject`**, `FUN_1801554f0` =
**`NvAR_SetS32`** (largura/altura), `FUN_180155670` =
**`NvAR_SetU32`** (EyeSizeSensitivity), `FUN_180155140` =
**`NvAR_Load`**, `FUN_1801551f0` = **`NvAR_Run`**. O carregador
(`FUN_180154740`, run 10) lê o diretório dos modelos (OTA), ou a
variável `NV_AR_SDK_PATH` (`"USE_APP_PATH"` = diretório do app), ou o
padrão `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`; depois
`SetDllDirectoryW` + carrega **`nvARPose.dll`** (log `"nvAR LL done"`).
A API NvAR é pública e documentada; o segredo é o modelo dentro da
DLL/pacote OTA.

**[EXE] `FUN_180143190` — RESOLVIDO: montador da cadeia de efeitos.**
Ghidra + radare2 `pdf` (849 linhas) + `r2 psz` nos ponteiros: monta a
lista ordenada de efeitos chamando `FUN_180140670`, com os códigos de
tipo → efeito: 6 `Denoising`, 7 `GazeRedirection`, 1
`NvMaxine_FACE_TRACK`, 0 `GreenScreen`, 0xc/0xd `Transfer`, 2
`NvMaxine_NPP_BLUR`, 0x11 `NvMaxine_EFFECT_VIGNETTE` (por
`FUN_180141280`), 0x13 `NvMaxine_EFFECT_STUDIO_RELIGHTING`. Ordem de
montagem: Denoising → GazeRedirection → Face Track → GreenScreen →
Transfer → Transfer → Blur → Vignette → Relighting. **O gaze é montado
logo depois do denoise e ANTES do fundo, da luz e do blur.** Único
chamador: `FUN_180126460` (o (re)construtor da cadeia, que monta o mapa
tipo→nó e chama o montador quando o tamanho da cadeia é 0).

**[EXE] Cadeia do quadro fechada:** `FUN_18013ce60` = preparação por
quadro — sincronização CUDA (cria evento CUDA, copia o slot,
`cudaStreamWaitEvent`) antes de cada Run. Os 3 chamadores de
`FUN_18014d110` são 3 variantes de "processar um quadro" (2, 5 e 3
argumentos; identidade de cada uma não provada — fica para a rodada 6).
Inventário NvAR completo: só o Core e o OTAUtility têm
`NvAR_Parameter_*` (15 parâmetros; o cliente **não ajusta**
`DetectClosure`, limiares de olhar/cabeça, `MultiPerson`,
`GazeRedirect`, `ModelCacheDir` — valem os padrões do SDK).

**[NET] ATALHO — DirectML na RX 580 (a testar no PC do Tonny).** Docs
do ONNX Runtime: o DirectML EP "requer um dispositivo com DirectX 12",
com "AMD GCN 1st Gen (Radeon HD 7000 series) and above" — a **RX 580
(Polaris, GCN 4ª geração, DX12 FL 12_0) se qualifica**. O EP atual usa
DirectML 1.15.2 e suporta até opset 20; o `warp.onnx` é opset 17 e suas
operações (Conv, Relu, Tanh, Resize, Concat, Add, Mul, Div, Clip, Pad,
Transpose, Reshape, Slice, Shape, Cast, Abs, Exp, AveragePool) **não
incluem `GridSample` nem `DeformConv`** (as duas que o DirectML não
suporta). O pacote `onnxruntime-directml` 1.24.4 tem wheel
`cp312-win_amd64` (PyPI) — instala no Python 3.12 do Windows sem CUDA.
Ressalvas: DirectML está em "sustained engineering"; algumas ops podem
cair para a CPU; o ganho real só existe medindo no PC dele. **v0.4:
tentar `DmlExecutionProvider` com fallback para CPU no `warp.onnx`.**
ECC-Net (Intel, arXiv 1906.05378) prova que fluxo+brilho roda em tempo
real na CPU — mas os pesos não são públicos (patente US 11,699,217).
Não existe modelo público pronto com a qualidade do Broadcast para
baixar; o caminho é treinar o nosso com os dados dele.

### 3.9 Sexta rodada — os 3 modos de reconcile, capa encerrado, caminho da instalação e o pensamento do programador (extraído do executável, 2026-12-04)

- **[EXE] As 3 variantes de "processar um quadro" — RESOLVIDO (correção
  da hipótese da rodada 5):** `FUN_180146450`, `FUN_180149230` e
  `FUN_18014b770` NÃO são ao vivo/arquivo/outro modo de processar
  quadro. São os **3 modos de reconcile do grafo de nós**, cada um
  terminando no executor `FUN_18014d110(param_1)`, todos chamados SÓ
  por `FUN_180126460` (r2 `axt`, 3 call sites vizinhos
  0x180127ec7/0x180127ec0/0x180127ea2) — o orquestrador
  "NodeGraphRetention | reconcile", nome vindo do próprio log:
  `"NodeGraphRetention | reconcile done | mode=" + ("fresh"|
  "incremental"|"resolution-retarget") + " requestedPresets=...
  missingPresets=... effectMapSize=... vsrEnabled=...
  postProcessInit=... postProcessDeactivate=... fgxEnabled=..."`.
  Despacho: `local_14c3 != 0` → resolution-retarget; senão
  `local_ff8 == 0` (sem grafo anterior) → fresh; senão → incremental.
  `FUN_180146450` = **fresh** (inicializa o Node Manager — "Failed to
  initialize Node Manager..."; inicializa TODOS os grafos via
  `FUN_1801453e0` — "Could not initialize node graphs"; inicializa o
  grafo de pós-processamento — "Could not initialize post-processing
  node graph"; depois o executor). `FUN_180149230` = **incremental**
  (reconfigura o Node Manager — "Failed to reconfigure Node
  Manager..."; inicializa só os nós NOVAMENTE CRIADOS por busca
  FNV-1a no mapa atual — "Could not initialize newly created node
  graphs"; pós-processamento só se a flag `param_5`; depois o
  executor). `FUN_18014b770` = **resolution-retarget** (trava o mutex
  do gerenciador no início, destrava no fim; "Failed to retarget Node
  Manager..."; redireciona cada grafo via `FUN_180149c80` — "Could not
  retarget node graph buffers"; redireciona os buffers do
  pós-processamento — "Could not retarget post-processing node graph
  buffers"; depois o executor). As três alocam o mesmo buffer de ~1 MB
  no stack (`auStack_f423d [999685]`, `[999669]` na terceira — 16 bytes
  de diferença, só alinhamento).
- **[EXE] `FUN_180144300` e `FUN_180144cd0` — RESOLVIDOS (run 9,
  análise linha por linha nesta rodada):** ambas são operações de mapa
  do (re)construtor da cadeia, com o mesmo hash FNV-1a-64 (base
  `0xcbf29ce484222325`, primo `0x100000001b3`) sobre os 4 bytes da
  chave, bucket = hash & máscara. `FUN_180144300` = destruir os nós
  obsoletos do grafo antigo (coleta os códigos de tipo encontrados no
  novo mapa num vetor, chama `FUN_180144000` por código, retorna o
  primeiro erro não zero; o chamador registra "Failed to destroy stale
  node graph with error " se falhar). `FUN_180144cd0` = busca no mapa
  ("o tipo já existe?", retorna booleano). Sequência completa do
  (re)construtor, fechada: montar mapa (`FUN_180121df0`) → montar a
  cadeia (`FUN_180143190`) → destruir os nós obsoletos
  (`FUN_180144300` → `FUN_180144000` por nó) → para cada nó da nova
  lista, se o tipo falta (`FUN_180144cd0` = false), registrar o nó
  (`FUN_180120490`) → destruir o mapa (`FUN_1801217c0`).
- **[EXE] Run 11 do Ghidra (EXIT=0, 0 ERROR, 624 linhas):**
  `FUN_180144000(param_1, code)` = destruir UM nó por código de tipo
  (busca FNV-1a; log via `FUN_1801472c0("Destroying",...,
  "retained-graph",...)`; destrói o objeto com `FUN_180143cc0`; libera
  a memória; apaga do unordered_map, decrementa a contagem em
  `param_1+200`, desvincula da lista intrusiva, apaga as entradas
  correspondentes do segundo mapa em `param_1+0xf8` — uma árvore, byte
  de cor em `+0x19`; código ausente → retorna 0).
  `FUN_180120490` = inserção no unordered_map (operator[]/emplace),
  NÃO é a criação do nó em si — refinamento: quando o tipo falta, o
  reconciliador só REGISTRA o tipo no mapa; a criação acontece no
  insert do montador (`FUN_180140670`) ou no init (`FUN_1801453e0`).
  `FUN_18014c1b0(param_1, param_2, param_3)` = aplicar presets ao Node
  Manager — o primeiro passo comum dos 3 modos: para cada preset,
  busca FNV-1a no mapa atual; se o nó é `NvMaxine_FACE_TRACK` e
  `*(param_2+0x20) != 0`, calcula
  `local_f8[0] = (float)(*(param_2+0x18) / *(param_2+0x20))` —
  **a taxa de quadros (fps)** — **[correção da rodada 12: os dois
  qwords do ctx são fps num/den (pedido+0x0c/+0x10), não
  largura/altura — ver §10.31]** — e chama a vtable `+0x70`; depois as
  vtables `+0x18`/`+0x20` aplicam o parâmetro. Pós-processamento:
  contagem divergente → log "Post-process parameter preset count
  mismatch" (61 caracteres) e retorno -1; nó nulo → **-12** (mesmo
  código do roteador de parâmetro para "desconhecido", rodada 4).
- **[EXE] capa com backend `pefile` no ThinClientExt — ENCERRADO:**
  tentativa direta FALHOU em 8 s (EXIT=1): `NotImplementedError:
  PefileFeatureExtract can only be used to extract file features`
  (`pefile.py:215`, em `get_functions()`; traceback completo em
  `~/.cache/bc6/capa_thin_pefile_debug.err`). Causa raiz: o backend
  `pefile` do capa 10.0.0 só implementa features de arquivo; a análise
  completa sempre chama `get_functions()`, então qualquer regra com
  escopo de função quebra a execução — limitação por desenho desta
  versão, não do binário. Solução que FUNCIONOU (EXIT=0, 3 s): script
  próprio (`capa_pefile_fileonly.py`) usando a API do capa
  (`capa.rules.get_rules` + `PefileFeatureExtractor` +
  `find_file_capabilities`, só escopo de arquivo): **1.397 regras
  carregadas, 7.946 features de arquivo extraídas, 3 regras de escopo
  de arquivo casaram:** `contains PDB path`
  (`C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\
  installer_ext\windows\MaxineThinClientExt\Build\Extensions\Out\
  MaxineThinClientExt\Win32\Release\MaxineThinClientExt.pdb`, offset
  0xfb6ec); `implement COM DLL` (exporta `DllCanUnloadNow`,
  `DllGetClassObject`, `DllRegisterServer`); `reference analysis tools
  strings` (import `IsDebuggerPresent` 0x100dc254 + `OutputDebugStringW`
  e a classe `.?AVDebugOutputLogManager@Logging@Nvidia@@` — anti-debug
  leve). Conclusão: capa no ThinClientExt está fechado — `vivisect`
  não termina nesta VM (2 timeouts) e `pefile` só cobre escopo de
  arquivo; a cobertura de nível de função já é dada pelo Ghidra/radare2
  nas rodadas 3–6.
- **[EXE] Manifesto do `setup.exe` + `NvBroadcastContainer` —
  RESOLVIDOS:** manifesto XML (2.022 bytes, offset 0xcc78b, salvo em
  `~/.cache/bc6/setup_manifest.xml`): Common-Controls 6.0.0.0 (x86),
  `requireAdministrator`, `uiAccess="false"`, `dpiAwareness="system"`,
  5 GUIDs `supportedOS`: `{e2011457-1546-43c5-a5fe-008deee3d3f0}`
  (Vista), `{35138b9a-5d96-4fbd-8e2d-a2440225f93a}` (Win 7),
  `{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}` (Win 8),
  `{1f676c76-80e1-4239-95bb-83d0f6d0da78}` (Win 8.1),
  `{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}` (**Win 10/11** — o mesmo
  GUID cobre os dois). O manifesto declara Vista→Win 11; o requisito
  real Win 10 vem do `setup.cfg` (`<os min="10.0" level="critical">`),
  não do manifesto. Nem o SFX nem o ThinClientExt têm `supportedOS`.
  `NvBroadcastContainer` — resolvido como entrada legada de
  desinstalação: `grep -a` em todo o pacote (283 arquivos) acha a
  string num ÚNICO lugar — `NvMaxineClient.nvi`, linha 51:
  `<package type="uninstalls" package="NvBroadcastContainer"/>`. Não
  existe em nenhum binário ("container" no ThinClientExt são genéricos
  — `PackageContainer`, "cannot compare iterators of different
  containers" — e no Core são FFmpeg/media-container). É o nome do
  pacote antigo (arquitetura de contêiner anterior) que o instalador
  2.3.0 **remove na desinstalação** — não é componente atual, sem
  binário, sem código. Item fechado.
- **[EXE] OTA utility offline — NÃO executado; só o que seria preciso:**
  flags provadas por strings em `NvBroadcastInstallerOTAUtility.exe`
  (em `NvMaxineModels/`, 2.481.264 bytes), sem rodar: `--filepath
  <path>` ("path to the feature version file for offline install");
  `--getfeaturecount` ("number of features downloaded by the OTA
  utility"); `--offline` ("add entries for features offline");
  `--retries=<count>` / `--r` ("number of retries in case of failure");
  `--wmb` (usado pela fase `runWarmBoot` do `.nvi` do cliente,
  `onError="ignore"`); `--uninstall` (usado na desinstalação de
  modelos); logs de resultado `"Adding offline config entries failed"`
  / `"Adding offline config entries success"`; o utilitário lê
  `..\..\..\installer\bin\OTA\Production\FeatureVersionList.txt`
  (caminho relativo embutido). O que seria preciso para o teste offline
  (decisão do Tonny): rodar o utilitário isolado, sem rede, só com
  `--getfeaturecount` / `--offline --filepath <FeatureVersionList.txt
  local>` e observar o que ele escreve (entradas de config offline)
  sem baixar nada. Risco: mesmo com `--offline` ele pode tentar a
  rede; o teste precisaria de rede bloqueada e cópia do ambiente.
  **Pendente da decisão dele.**
- **[EXE] O caminho completo da instalação, passo a passo (reforço do
  Tonny, 2026-12-04 06:32):** Passo 0 — SFX (198.199.864 bytes),
  config 7-Zip SFX verbatim: `Delete="%temp%\NVIDIAMaxineClient"`,
  `InstallPath="%temp%\NVIDIAMaxineClient"`, `OverwriteMode="0"`,
  `RunProgram=".\setup.exe"`, `SelfDelete="0"`, `GUIMode="0"`,
  `Progress="yes"` — apaga e recria `%temp%\NVIDIAMaxineClient`,
  extrai os 283 arquivos, roda `setup.exe`, não se auto-apaga.
  Passo 1 — `setup.exe` + NVI2 (`setup.cfg`, instalador mínimo
  2.1002.64.316): constraints pré-instalação (PACKAGES, REQUIRED,
  FILES, INSTALL/MSI/WUINSTALL, PNP, REBOOT, DUPLICATES, `diskSpace2`
  retry preInstall, `DependentAppsConstraint` com aviso para fechar
  Teams/ms-teams/slack/obs64/obs32/twitchstudioagent/xsplit.core/atMgr/
  discord/skype/chrome/zoom/msedge/firefox, `CheckSelfRunConstraint`
  retry para fechar "NVIDIA Broadcast.exe, NVIDIA Broadcast UI.exe"
  preInstall); sub-pacotes `NVIDIABroadcast` (crítico;
  `CheckIfNotADowngrade` + `<os min="10.0" level="critical">` — **o
  requisito Win 10 vive aqui**; dependência `after
  BroadcastVoice.Driver`), `BroadcastVoice.Driver` (oculto),
  `NvMaxineDependencies` (oculto), `NvVirtualCamera` (demand, oculto);
  pacotes de desenvolvimento CUDA (`cublas`, `cudart`, `nvcc`,
  `nvrtc`, `npp`, `cusolver` etc.) explicitamente **desselecionados** —
  o instalador do Broadcast não traz o CUDA toolkit. Passo 2 —
  checagens de GPU/driver (a trava, no meio do caminho):
  `NvMaxineClient.nvi` → constraint custom
  `NvBroadcastInstallerArchCheck` (crítica;
  `InstallerArchitecture` = `"x64"`); `NvMaxineModels.nvi` (pacote
  "NvModels", "OTA Dependencies", v0.9.0.5, disposition demand,
  oculto; depende de `MSVCRuntime2019`) → constraints custom
  `NvBroadcastMinDrvCheck` (crítica; driver ≥ **572.61**,
  `SupportedDriverVersion` = `"572.61"`) e
  `NvBroadcastSupportedGPUCheck` (crítica; "An NVIDIA RTX-enabled GPU
  is required."). **Os dois nomes de checagem do mapeamento vivem
  AQUI — no pacote de modelos, não no pacote do cliente.** Por dentro
  do binário (rodadas 3–5): `isTensorCoreGPU()` (NvAPI: Tensor Cores +
  arquitetura > 351) → portão `FUN_1000c46c` (driver ≥ inteiro 57261)
  → `CheckConstraint` (6 constraints, código 7 = arquitetura
  incompatível). Passo 2b — a extensão que roda as checagens (COM, não
  exports): `MaxineThinClientExt.dll` tem só 5 exports, todos COM
  (`DllCanUnloadNow`, `DllGetClassObject`, `DllInstall`,
  `DllRegisterServer`, `DllUnregisterServer`); todo o resto são métodos
  da classe `CMaxineThinClientExtSite` (strings UTF-16, 37 métodos):
  ciclo de vida (`Analyze`, `AfterInstallSelection`,
  `CalculateProgressIndex`, `HandleCmdParams`, `ProcessOptionFlags`,
  `GetOptionValue`, `GetInstallerPropertyValue`,
  `GetPackagePropertyValue`, `SetTransientPackageProperty`); checagens
  (`CheckConstraint`, `GetNVDisplayDevices`,
  `IsInstallerArchitectureMatch`, `IsOfflineGpuArchitectureMatch`,
  `IsRTXVoiceAppInstalled`, `IsMaxineAppSelectedForInstall`,
  `IsNewMaxineVoiceDriverInstallNeeded`, `IsInfFlagSet`,
  `DecideSkipMaxineVoiceDriver`); instalação (`CustomInstallPhase`,
  `CustomUninstallPhase`, `InstallOTADependencies`,
  `ProcessOTAFeatureDownload`, `ProcessOTAFeatureVerification`,
  `GetOTAPhaseDisplayProperties`, `CreateFeatureVerificationEvents`);
  mudanças no sistema (`SetDNSEntryInHostFile`,
  `RemoveDNSEntryFromHostFile`, `SetInstallDirPermissions`,
  `SetFolderPermissions`, `SetRunTimeConfig`, `UpdateConfig`,
  `UpdateConfigFromJSON`, `UpdateConfigs`,
  `RemoveDependenciesForUninstall`, `RemoveRequireDependency`,
  `CloseHandles`, `SetInternetConnectivityCheckFailMessage`); e
  `Global\OTA_Utility_Install_%d_%d` (mutex/evento nomeado do utilitário
  OTA). As ações `.nvi` (`SetInstallDirPermissions`, `RunTimeConfig`,
  `InstallOTADependencies`) são chamadas por COM através dessa classe
  — por isso não aparecem como exports. Passo 3 — matar o app antigo e
  limpar: fases do `NvMaxineClient.nvi` em ordem de arquivo:
  `createAppSettingsRegistry` (`HKCU\Software\NVIDIA Corporation\
  NVIDIA Broadcast\Settings`), `createEulaRejected/AcceptedRegistryFlag`
  (`IsEulaAccepted` 0/1 REG_DWORD por `Global:EulaAccepted`),
  `checkIfNvMaxineClientIsStillRunning` (define
  `ForceKillNvMaxineClient`), `killNvMaxineClientV` (`taskkill.exe /f
  /t /im "NVIDIA Broadcast.exe"`), `deleteDeprecatedFiles` (apaga
  `NVIDIAMaxineClient_electron.exe` — resto da UI antiga).
  **Fases comentadas (código morto no `.nvi`):**
  `checkIfNvMaxineClientIsRunning` + `shutdownNvMaxineClient` (o app
  com `-shutdown`, desligamento gracioso) e o kill de
  `NvMaxineClientBinaryOLDName` — substituídos pelo `taskkill`. O
  pacote da câmera virtual faz o mesmo para a UI
  (`shutdownNvBroadcastV`, `killNvBroadcast`, `killNvBroadcastCore`).
  Passo 4 — copiar os arquivos (o que vai para onde): destino principal
  `${{NvidiaProgramFiles}}\NVIDIA Broadcast` (`InstallLocation`).
  `copyFiles`: EULA.txt/pdf + `buildinfo.txt` ("71988672").
  `copyNvUIFiles`: `NVIDIA Broadcast.exe` (Electron, 201 MB),
  `NvBroadcastCore.dll`, `vk_swiftshader.dll`, `libGLESv2.dll`,
  `libEGL.dll`, `ffmpeg.dll`, `d3dcompiler_47.dll`, `resources.pak`,
  `chrome_*.pak`, `icudtl.dat`, `v8_context_snapshot.bin`,
  `snapshot_blob.bin`, 60 `locales\*.pak` (incl. `pt-BR.pak`),
  `resources\app.asar` (104 MB), `NvBroadcastBackendComm.node`.
  `copyLicenses`: `ThirdPartyLicenses.txt` + `THIRD_PARTY_LICENSES.md`.
  `copyNvidiaBroadcastSkill`: a Skill completa (`skills\
  nvidia-broadcast\SKILL.md`, `BENCHMARK.md`, `skill-card.md`,
  `skill.oms.sig`, `references\*.md`, `evals\evals.json`,
  `scripts\launch_broadcast.ps1`). `copyNvCoreFiles`:
  `libcrypto-3-x64`, `libcurl`, `NvBroadcastMCP.exe`, `psl`,
  `libssl-3-x64`, `opencv_world4100.dll` (compartilhada),
  `NvTelemetry64.dll`. `copyNvStreamerConfigFiles` (filtro
  `EnableConfigEncryption` ON): cria `%ProgramData%\NVIDIA
  Corporation\NVIDIA Broadcast\config` e copia **`common_config.bin`
  + `global_config.bin`** (cifradas — por decisão, não decifrar; se o
  filtro estivesse off, seriam `defaults_config.json` +
  `global_config.json`). `deleteLegacyGatewayAccessConfigFile`: apaga
  `config\gateway_access.json`. `copyNvTelemetryConfigFile`:
  `telemetry_config.json`. `copyNvImageFiles`: `%ProgramData%\...\
  assets\sample-background.png`, os 5 HDRs `vkl_*`,
  `maxine-camera-output-unavailable.png`. `createlogfolder` +
  `createTempDataFolder`: `...\logs` e `...\temp`. O pacote `NvModels`
  copia `NvBroadcastInstallerOTAUtility.exe` + `opencv_world4100.dll`
  (compartilhada) para o mesmo `InstallLocation`. Drivers:
  `NvMaxineVirtualCamera.nvi` (`copyCameraFiles` + `copyX86Files` +
  `registerFilterDLLs`) e `NvMaxineVAD.nvi` (`copyFileX86`/
  `copyFileX64`; `nvrtxvad.inf`, Class MEDIA, DriverVer 08/06/2026
  1.1.0.1, `nvrtxvad.cat`, `.sys` 32/64 + DLLs de captura). Passo 5 —
  registro, atalhos e permissões: `creatingInstallLocationRegistries`:
  `HKLM\<NvidiaSoftwareKey>\Global\NvBroadcast` com
  `RBXInstallLocation` e `RBXAppPath`. `addNvAppLaunchHostKey` (em
  `installClose`): `HKLM\...\Uninstall\{B2FE1952-0186-46C3-BAEC-
  A80AA35AC5B8}_NVIDIABroadcast` → `ProductHostExeCmd` = caminho do
  app. `createDesktopShortcut` (salvo `skipDesktopShortcut`) e
  `createStartMenuShortcut` (grupo "NVIDIA Corporation"). Ações custom
  da extensão: `SetInstallDirPermissions` e `RunTimeConfig`
  (`onError="ignore"`). Passo 6 — OTA (onde os modelos entram):
  `runWarmBoot`: `NvBroadcastInstallerOTAUtility.exe --wmb`
  (`onError="ignore"`). `AutoLaunchAppAfterReboot` /
  `NoAutoLaunchAppAfterReboot`: o app com
  `--configure-auto-launch-on-reboot true|false` (`noelevate`).
  `LaunchApp` / `LaunchAppSilent` (em `installClose`; silencioso com
  `-minimized`; nenhum roda se `RebootRequired` ou
  `skipStartAfterInstall`). A fase `installOTADependencies` do pacote
  `NvModels` chama a ação `InstallOTADependencies` da extensão, com
  `OTAUtilityPath` = caminho do utilitário e `DisplayText` =
  "Downloading required components" — **é essa fase que baixa os 9
  pacotes do `FeatureVersionList.txt` (todos v0.8.0): `nvbcast`,
  `nvbcast_vfx_gs_v0_8`, `nvbcast_ar_fd_v0_8`, `nvbcast_afx_bnr_v0_8`,
  `nvbcast_afx_rec_v0_8`, `nvbcast_afx_bnrrec_v0_8`,
  `nvbcast_vfx_lld_v0_8`, `nvbcast_ar_gw_v0_8` (o do olhar!) e
  `nvbcast_afx_stdvoice_v0_8` — sem `nvbcast_vfx_rl`**. Propriedade do
  pacote: `skipotadownload` = **true** (o comportamento exato em
  runtime dessa flag não é provado pelo `.nvi` — ver §4 da rodada 6).
  Na desinstalação, `uninstallOTADependencies` roda o utilitário com
  `--uninstall`. **Onde os modelos ficam:** o `getOTAPaths` do Core
  (rodada 4) lê o diretório de modelos (OTA), e é de lá que o carregador
  (`FUN_180154740`) carrega o `nvARPose.dll` — ou seja, o modelo do
  olhar chega por OTA para o diretório de modelos e o SDK é carregado
  de lá. Passo 7 — desinstalação (o caminho de volta, também no
  `.nvi`): `shutdownNvMaxineClientV` (app `--cleanup`),
  `killNvMaxineClient` (taskkill), `deleteProgramDataDirs` (config,
  assets, temp), `deleteDir` (InstallLocation/locales, resources,
  skills), `deleteUserAppDataDir` (`%APPDATA%\nvidia-broadcast`),
  `clearOtherRegistryData` (apaga toda a árvore HKCU do app).
  Dependências de desinstalação: `uninstalls NvBroadcastContainer`
  (o pacote antigo — ver §3.9 acima) e `uninstalls
  BroadcastVoice.Driver` (ao desinstalar). **Limite honesto:** a ordem
  interna com que o NVI2 chama `CustomInstallPhase` em relação às
  fases do `.nvi` não está escrita em nenhum `.nvi` — está na lógica
  do `NVI2.dll`, não descompilada nesta rodada. O que os arquivos
  provam é ONDE a extensão entra (constraints + 2 custom actions +
  `InstallOTADependencies`) e O QUE cada checagem faz (binário,
  rodadas 3–5). A ordem exata NVI2↔extensão fica para a rodada 7
  (descompilar os pontos de chamada do `NVI2.dll`, se valer a pena).
- **[EXE] Novos itens para a v0.4 (desta rodada):** logs por falha no
  estilo do reconcile ("Failed to initialize / reconfigure / retarget
  Node Manager...", "Could not initialize newly created node graphs",
  "Could not retarget node graph buffers", "Post-process parameter
  preset count mismatch") no nosso log em arquivo; registrar que o
  Face Track recebe a taxa de quadros (fps) — **[correção da rodada
  12: antes registrado como proporção largura/altura — ver §10.31]**;
  o desenho "destruir o obsoleto + adicionar só o que falta" já existe
  no nosso projeto (só recarregar quando a sensibilidade muda) — manter
  e documentar como equivalente ao da NVIDIA.
- **Novos DESCONHECIDOS desta rodada:** efeito exato de
  `skipotadownload` = true (só se prova descompilando
  `InstallOTADependencies` / `ProcessOTAFeatureDownload` ou testando);
  ordem exata NVI2↔`CustomInstallPhase`; `FUN_180143cc0` e
  `FUN_1801453e0` ainda não descompilados linha por linha;
  `FUN_18014d110` (executor) ainda não analisado linha por linha;
  `nvbcast_vfx_rl` fora do manifesto — com dado novo: pacote
  `NvModels` é v0.9.0.5 e o `FeatureVersionList.txt` é v0.8.0
  (diferença de versão entre pacote e lista).

## 4. Pipeline do Eye Contact — 10 passos

Detalhes completos: `PIPELINE_BROADCAST.md` (562 linhas, com fontes citadas).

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
   15°/25° e yaw 25°/30°, piscada via `DetectClosure`,
   `EyeSizeSensitivity` 2–6 (padrão 3).
9. Blending do patch de volta com transformação inversa.
10. Saída pela câmera virtual própria do Broadcast → Zoom/Meet/Teams/OBS.

Fontes públicas: blog técnico NVIDIA Maxine Eye Contact (2023-01-12),
docs Maxine NIM + AR SDK, DeepWarp (arXiv:1607.07215), ECC-Net Intel (2019).

### 4.1 Como o nosso pipeline se compara

- Recorte: NVIDIA 256×64 único, normalizado pela pose. Nós: dois recortes
  96×64 por olho, alinhados pelos cantos. Trocar para 256×64 agora quebraria
  o `warp.onnx`; o ganho real é normalizar o recorte pela pose.
- Modelo: NVIDIA **regenera** os olhos; nós **deslocamos** os pixels
  (fluxo + brilho, como o ECC-Net). Por isso o nosso não inventa detalhes,
  mas deforma quando o olhar é muito grande.
- Controles: nosso perfil "normal" é mais estreito no lateral (5°/12° vs
  20°/30° da NVIDIA) — provavelmente desligamos cedo demais.

## 5. Pesos — são oferecidos? (resolvido em 2026-12-04)

**Extraído do executável:**
- **Os pesos NÃO estão no instalador v2.3.0.** Verificado no programa: 0
  arquivos `.onnx`/`.trt`/`.engine`/`.pt`/`.weights` entre os 283 arquivos.
- Eles chegam por OTA, após confirmação de RTX. Manifesto
  `FeatureVersionList.txt` (232 bytes): **9 pacotes, todos v0.8.0**:
  `nvbcast`, `nvbcast_vfx_gs_v0_8`, `nvbcast_ar_fd_v0_8`,
  `nvbcast_afx_bnr_v0_8`, `nvbcast_afx_rec_v0_8`,
  `nvbcast_afx_bnrrec_v0_8`, `nvbcast_vfx_lld_v0_8`,
  **`nvbcast_ar_gw_v0_8`** (o pacote do Eye Contact — "gaze warp"),
  `nvbcast_afx_stdvoice_v0_8`.
  Detalhe: os binários listam um **10º pacote, `nvbcast_vfx_rl`, que NÃO
  está no manifesto** — **2ª rodada (2026-12-04): identificado como
  "Studio lighting models" (relighting / luz virtual)**. O motivo da
  ausência no manifesto continua DESCONHECIDO (3 hipóteses em §3.4).
- Canal OTA (Skill oficial dentro do instalador): metadados em
  `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=$installed&cpuArchType=$arch`
  (aarch64 ou x86_64); instalador em `ota-downloads.nvidia.com` com SHA-512
  + assinatura Authenticode `CN=NVIDIA Corporation,...`.

**Complemento da internet — onde são oferecidos publicamente:**
- **NGC / NIM v1.5.1 (Linux):** `nvcr.io/nim/nvidia/maxine-eye-contact:1.5.1`.
  Modelos baixados do NGC na **primeira execução** do container, perfis por
  *compute capability*, `backend:trt`. **Conta NGC + chave de API
  obrigatórias.**
- **AR SDK:** feature `nvargazeredirection`. O SDK Core **não inclui os
  modelos** — um script busca no NGC.
- **Formato: TensorRT, não ONNX.** Não há versão ONNX pública.
- **Tamanho dos pesos: DESCONHECIDO.**

**Licença (complemento da internet — docs NVIDIA):**
- NVIDIA Software License Agreement + Community Model License (limitada,
  revogável). Produção exige NIM + AI Enterprise, salvo exceção RTX —
  **não verificado se o Eye Contact está na lista da exceção**.
- **Alerta:** a definição de *Derivative Model* cobre **destilação a
  partir de pesos ou saídas da Maxine**. Treinar do zero com dados próprios
  não é coberto — é o nosso caminho.
- **NÃO baixar nem reutilizar pesos proprietários sem licença clara. NÃO
  baixar modelos por OTA.**

## 6. Trava RTX — técnica ou intencional? (resolvido em 2026-12-04)

**Resposta: as duas.** Dependência técnica real **+** verificação
intencional. Tudo provado por strings extraídas do próprio programa.

**Verificação intencional — 5 camadas (extraído do executável):**
1. **Instalador** (`NvMaxineModels.nvi`): `NvBroadcastSupportedGPUCheck` +
   `NvBroadcastMinDrvCheck`, `level="critical"`, driver 572.61, mensagem
   *"NVIDIA Broadcast does not support your current GPU. An NVIDIA
   RTX-enabled GPU is required."*
2. **Checagem offline** (`MaxineThinClientExt.dll`): função
   `isTensorCoreGPU()` + driver ≥ 572.61 — *"It's not a RTX system with a
   driver version greater than or equal to 572.61"*. **2ª rodada:** a DLL
   não importa CUDA/NVML — a checagem enumera dispositivos pelo SetupDi
   e lê o driver no registro (checagem de dispositivo + registro, não
   prova de Tensor Cores). A telemetria também valida
   (*"Init telemetry graphic driver validation failed | Not Tensorcore
   GPU."*). **3ª rodada (Ghidra, descompilação):** `isTensorCoreGPU()` é a
   função real `FUN_10004ff0` — enumera os dispositivos, lê as propriedades
   `0x20010` e `0x20050` de cada um e retorna 1 se algum passa (valor
   `> 0x15f` = 351); o significado exato dessas propriedades foi
   **resolvido na run 4 do Ghidra (ver correção abaixo)**. O portão é a
   função `FUN_1000c46c`, chamada
   logo depois no `CustomInstallPhase`: se o retorno de `isTensorCoreGPU()`
   != 1 **OU** a versão do driver **< 0xdfad** → lança "Error in installer
   extension." (linha 751) e a instalação trava. **Precisão nova: o limiar
   do driver é o inteiro 57261 (0xdfad)** — "572.61" é só a forma de
   exibição. Se passa, loga *"It's a RTX system with a driver version
   greater than or equal to 572.61. Driver version = "* + o número.
   **Bônus (3ª rodada): o instalador escreve `127.0.0.1
   maxine-plugin-extensions.nvidia.com` no arquivo hosts do Windows**
   (função `CMaxineThinClientExtSite::SetDNSEntryInHostFile`, com os
   comentários `#NVIDIA Maxine Client host name mappings` e `#End of
   NVIDIA Maxine Client mapping`; removido na desinstalação).
   **CORREÇÃO — 3ª rodada, run 4 do Ghidra (CONCLUÍDA):** a conclusão da
   2ª rodada ("SetupDi/registro") está **superada**. O `isTensorCoreGPU()`
   usa **NvAPI** resolvida dinamicamente por `nvapi_QueryInterface`
   (strings `nvapi_QueryInterface` em VA 0x100e08c4 e
   `nvapi_pepQueryInterface` em 0x100e08dc; `GetProcAddress` em IAT
   0x100dc070): `NvAPI_EnumPhysicalGPUs` (0xe5ac921f) +
   `NvAPI_GPU_GetArchInfo` (0xd8265d24) + `NvAPI_GPU_GetGPUInfo`
   (0xafd1b02c) + `NvAPI_SYS_GetDriverAndBranchVersion` (0x2926aaad) —
   IDs confirmados na tabela oficial pública `NVIDIA/nvapi`
   (`nvapi_interface.h`, MIT). **Lógica decodificada completa:**
   `NV_GPU_INFO_V2.tensorCores` (offset 20, versão 0x20050) != 0 **E**
   `NV_GPU_ARCH_INFO_V2.architecture_id` (offset 4, versão 0x20010) **>
   0x15f (351)** = Turing (0x160) ou mais novo. O campo
   `rayTracingCores` (offset 16) **não** é consultado. Prova em assembly:
   `1000c390: call isTensorCoreGPU; mov %eax,%esi` + tail-jmp p/
   `FUN_1000c46c` — o ESI do portão É o retorno de `isTensorCoreGPU()`.
   `FUN_1000c563` é o epílogo de sucesso, **não** o gatilho OTA. 2º local
   de chamada: 0x1000b6df. **3 IDs NvAPI privados sem identificação:**
   0xad298d3f, 0x33c7358c, 0x593e8644 (não estão na tabela pública;
   dxvk-nvapi também os registra como "Unknown function ID").
3. **Validação OTA por GPU** (`NvBroadcastCore.dll`): *"Best GPU
   preselection failed. Trying OTA validation fallback across tensor-core
   GPUs."* / *"OTA validation failed for all available tensor-core GPUs."*
4. **Download condicionado** (OTA utility): *"Downloading models for GPU
   index = "*, *"No Tensor core GPU found!"*.
5. **Em execução** (`NvBroadcastCore.dll`): *"No Nvidia RTX GPU found in
   active mode. Device ID: "*.

**Critério da trava: Tensor Cores + driver ≥ 572.61.** Detalhe: "GeForce"
aparece **0 vezes** em todos os binários; nenhuma lista de GPUs suportadas
foi encontrada no pacote — pode estar só no servidor OTA ou nos `.bin`
cifrados.

**Dependência técnica real (extraído do executável):** CUDA 716× no Core
(679× na OTA utility), TensorRT 3×, seção `.nv_fatb` (kernels CUDA
embutidos, 259 KB no Core), erros *"An error occurred while creating a
TensorRT context"* e *"TensorRT enqueue failed"*, imports `nvcuvid.dll`,
`nvEncodeAPI64.dll` (NVENC), `d3d11.dll`, `onnx` **0×**, `cudnn` **0×**.
O núcleo é um *thin client* (exports `NVMXNCLT_*`) que empurra os quadros
para a GPU. **Não existe modo CPU documentado** (complemento da internet:
docs NIM — CUDA 12.8.1, TensorRT 10.9.0.34).

**O que seria preciso trocar para rodar na CPU (e o que se perde):**
TensorRT→ONNX Runtime, CUDA→CPU, modelo generativo→warp/Geometric.
Perde-se velocidade (< 5 ms → warp p90 72–76 ms no nosso teste; Geometric
3–10 ms) e a regeneração de detalhes (o warp deforma em ângulo grande).
Detalhe em `MAPEAMENTO_COMPLETO.md` §2.3.

## 7. O que era DESCONHECIDO e foi resolvido (2026-12-04)

Do PIPELINE_BROADCAST.md, 8 itens. Detalhe completo em
`MAPEAMENTO_COMPLETO.md` §1.

| # | Item | Resultado |
|---|---|---|
| 1 | Código-fonte | **Resolvido (negativo verificado):** não existe como código aberto; só samples que chamam o SDK (`github.com/NVIDIA-Maxine/AR-SDK-Samples`). |
| 2 | Pesos | **Parcialmente resolvido:** não estão no instalador (verificado no programa); oferecidos via NGC/NIM v1.5.1 e AR SDK, formato TensorRT, conta NGC + chave obrigatórias. Tamanho DESCONHECIDO. |
| 3 | Arquitetura exata | **Parcial:** blog só conceitual; STED-gaze é o análogo público (DenseNet, 128×128, gargalo 2×2, perdas λR=200 λF=20 λPL=5 λEC=2 λD=2, GAN PatchGAN, GazeCapture; código 404). **14ª rodada — AVANÇOU:** arquitetura conceitual completa confirmada em 2 fontes públicas (NIM Overview + blog): encoder-decoder desembaraçado, fatores latentes (luz/sombra/balanço de branco/matiz/desfoque; pele/forma do rosto e dos olhos/óculos/olhar; pose), estado Ri por ângulos de rotação, decoder regenera o patch 256×64; treino ~4M imagens, 25% sintéticas; 2 variantes (Key68/Key126). Camada por camada continua DESCONHECIDA — vive no `.trtpkg`. Nome interno confirmado no binário: `NvMaxineGazeWarp` / `GazeRedirection`. **15ª rodada — AVANÇOU até o teto do executável (parcial-final):** Run do cliente lido por inteiro — por quadro só imagem+largura+altura, nenhuma suavização no cliente; interface do sample público completa (19 parâmetros, 10 saídas); fórmulas públicas quaternion→matriz e média de quaternions (MIT); limiar de confiança média dos landmarks 0,15. Não há mais onde procurar no executável. |
| 4 | Como normaliza pela pose | **Parcial:** receita Sugano/Zhang pública (M = S·R, referência ponto médio do olho; ETH-XGaze 960 px/600 mm/224×224; STED 500 mm/600 mm/128×128). **14ª rodada — AVANÇOU no caminho:** blog + NIM confirmam que a pose 6DOF normaliza o rosto → recorte 256×64 → rede, E que a pose é alimentada na rede como entrada. **Prova negativa no cliente:** 0 ocorrências de `normali`/`frontal`/`quaternion` no Core — o cliente não normaliza; o recorte normalizado é feito DENTRO do modelo. Matemática exata (matriz/ponto de referência/escala) continua DESCONHECIDA. **15ª rodada — gap exato em 5 itens (parcial-final):** ponto de referência, escala, matriz a partir do quaternion, ordem (normalizar o rosto e depois recortar, ou o contrário), índices de landmark da caixa 256×64. O cliente só lê `HeadPose`/`OutputHeadTranslation` como saída; a fórmula pública quaternion→matriz do sample (MIT) é só para desenho, não a do modelo. |
| 5 | Como trata reflexo | **RESOLVIDO (negativo documentado, 4ª rodada):** não há tratamento dedicado de reflexo no cliente nem parâmetro no SDK/NIM (tabelas completas lidas). Blog NVIDIA (2023): "eyeglasses" é um fator latente do sujeito que o modelo preserva ao regenerar o patch — não há passo de remover/recolocar reflexo. StoryCut (NIM oficial): "Clear glasses are fine. Strong reflections, or sunglasses that hide the eyes, reduce the effect." + ao piscar/fechar, o quadro original é mantido. O mecanismo interno em nível de pixel continua dentro do modelo por OTA. **3ª rodada:** bateria nova (`blink|glasses|reflect|iris|pupil|sclera|eyelid|wink`, ASCII + UTF-16) = **0 no cliente** — prova negativa. |
| 6 | Limiar de confiança p/ oclusão | **PARCIALMENTE RESOLVIDO (4ª rodada):** não existe limiar numérico como parâmetro — o controle é a flag **`DetectClosure`**, padrão **On** no AR SDK (latest, Tabela 3-7) e padrão **0** no NIM 1.0.0 (divergência registrada). O cliente do Broadcast nunca ajusta → vale o padrão do SDK: **detecção de fechamento/oclusão LIGADA**. O número interno (se existir) vive no modelo por OTA. **2ª rodada:** `DetectClosure` 0 ocorrências nos binários e na Skill. **3ª rodada:** mesma bateria nova = 0. Tabela completa do NIM 1.0.0 (faixas/padrões) e semântica exata (transição linear Low→High) registradas no §3.7. **14ª rodada — AVANÇOU na semântica:** NIM 1.1.0 documenta que com `detect_closure` DESLIGADO a estimativa do olhar continua durante a oclusão (modo só-estimativa); ligado, piscada/oclusão travam a redireção. Divergência de padrão confirmada nas docs 1.1.0 (AR SDK On vs NIM 0). **Prova negativa reforçada no cliente:** 0 ocorrências de `closure`/`occlu`/`blink`/`confiden` no Core — nenhum limiar de oclusão no cliente. Tabela completa AR SDK 1.1.0 (Tabela 3-7) + NIM 1.1.0 registrada no §10.33. **15ª rodada — 3ª prova negativa e teto do instalador:** 0 ocorrências relevantes nos 9 binários principais (só ruído de C++); loader do `nvARPose.dll` decodificado (ModelDir → `NV_AR_SDK_PATH` → `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`) — o número interno só existe no `.trtpkg`. O número público que existe é outro: **0,15** de confiança média dos landmarks (sample `GazeRedirectionApp`) — portão de "tem rosto", não de olho fechado. |
| 7 | Eye Contact no File Processor 2.3.0 | **Resolvido (negativo verificado):** não é nomeado nas release notes nem no `file-processing.md` da Skill. Irrelevante para o Tonny (exige RTX). **3ª rodada, reforçado:** `eyeContact` ausente da lista de efeitos do File Processor no `BackendComm.node`. **15ª rodada, reforçado:** `FUN_1800d5120` é o run do pipeline offline (`[MDFLIO]`, arquivo → arquivo) com os mesmos nós/efeitos — sem recurso próprio de olhos. |
| 8 | Latência/qualidade no PC do Tonny | **Parcialmente resolvido (2ª rodada):** mecanismo e fórmula exatos do Broadcast conhecidos do binário — aviso quando a latência média passa de **110% do orçamento de quadro** (36,67 ms a 30 fps), evento 25, cooldown ~120 s (inferido). **3ª rodada (Ghidra):** função real `FUN_1801286a0` descompilada — janela deslizante (ring buffer + soma acumulada), evento nomeado `video-effects-quality-drop-lowend-GPU`, callback 0x19 = 25, **cooldown > 120 s confirmado** (relógio em nanossegundos, `(agora - último) / 60.000.000.000 > 1`). **13ª rodada — CORREÇÃO: o cooldown é 60 s, não ">120 s"** (o divisor é 60.000.000.000 ns = 60 s; a leitura da 3ª rodada errou a unidade). A latência real no PC dele continua DESCONHECIDA — só o teste dele responde. |

**Contagem (4ª rodada): 3 resolvidos (1, 5 e 7), 5 parcialmente (2, 3, 4,
6 e 8), 0 desconhecidos** — pela primeira vez nenhum dos 8 originais
está totalmente desconhecido. Ressalva: "parcial" não é "100%
rastreado" — o que falta nos 5 parciais continua dentro do modelo por
OTA (pesos, arquitetura exata, número interno de oclusão, normalização
exata pela pose) ou só existe no PC do Tonny com RTX (latência). A base
do executável está completa no nível do que o programa expõe.

**Novos DESCONHECIDOS encontrados na inspeção profunda:**
- Conteúdo dos `.bin` cifrados (`common_config.bin`, `global_config.bin`) —
  não tentei decifrar (regra: não quebrar proteção). **2ª rodada:** só
  metadados novos — entropia 6,93/7,12, primeiros 13 bytes do cabeçalho em
  comum. **3ª rodada:** metadados completos por bloco de 4 KB
  (entropia 6,93 / 7,02–7,09, maior sequência imprimível 5 / 12 caracteres).
- Por que `nvbcast_vfx_rl` está nos binários mas não no manifesto OTA.
  **2ª rodada: parcialmente resolvido** — é "Studio lighting models"
  (relighting); a ausência no manifesto continua desconhecida, com 3
  hipóteses (§3.4). **3ª rodada: mais perto** — os 5 HDRs da luz virtual
  vêm no pacote base (§3.6), o que reforça a hipótese de embutido no
  `nvbcast` ou download sob demanda. **4ª rodada (runs 6/7): mais perto
  ainda** — o Core pede o pacote por nome no `getOTAPaths`
  (`FUN_180130ad0`: `nvbcast_vfx_rl` → "Studio lighting models" → campo
  +0x828); o manifesto `FeatureVersionList.txt` (9 pacotes, lido por
  completo) NÃO o lista. O porquê exato continua sem prova direta (só o
  servidor OTA diria); hipótese mais forte: o manifesto local lista só
  os pacotes do "NvModels" e o `vfx_rl` resolve no servidor ou para os
  arquivos locais.
- URL exata de download dos modelos (só aparece
  `localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`).
  **2ª rodada: negativo verificado** — nenhuma string `ota-downloads` nos
  9 binários; a URL não está fixa no programa, provavelmente vem do
  servidor. **3ª rodada: fronteira precisa** — a única URL nvidia.com no
  Core é de telemetria; a URL de download não está em nenhum binário (OTA
  utility também tem 0 ocorrências).
- Se existe lista de GPUs suportadas fora do pacote (não há no instalador).
  **3ª rodada:** o esquema `minimumGpuArchitecture` /
  `minimumGpuSeries` / `minimumTensorCores` existe por efeito (só no
  `BackendComm.node`), mas os **valores numéricos não estão no pacote** —
  vêm do Core em tempo de execução. Valores de `minimumTensorCores`:
  DESCONHECIDO (novo).
- O que significam as propriedades `0x20010` / `0x20050` e o limiar 351 no
  `isTensorCoreGPU()` — **RESOLVIDO na 3ª rodada, run 4 do Ghidra:**
  0x20010 = `NV_GPU_ARCH_INFO_V2` (arquitetura, offset 4), 0x20050 =
  `NV_GPU_INFO_V2` (`tensorCores`, offset 20), limiar 351 = Turing
  (0x160) ou mais novo. A checagem usa **NvAPI** (não SetupDi — correção
  da conclusão da 2ª rodada). E o que `FUN_1000c563()` faz depois do
  portão — **RESOLVIDO na run 4:** é o epílogo de sucesso do
  `CustomInstallPhase`, **não** o gatilho do download OTA.
- 3 IDs NvAPI privados sem identificação (novo, run 4 da 3ª rodada):
  `0xad298d3f`, `0x33c7358c`, `0x593e8644` — não estão na tabela pública
  `nvapi_interface.h`; dxvk-nvapi também os registra como "Unknown
  function ID". **4ª rodada — papel delimitado, nomes seguem privados:**
  `0xad298d3f` = inicializador alternativo (arg 1) só no caminho morto
  (nenhum chamador usa modo 1); `0x33c7358c`/`0x593e8644` = hooks
  pré/pós-chamada (tracing) em volta de TODA chamada NvAPI —
  `hook1(funcId, &slot8bytes)`, `hook2(funcId, &slot, status)`; só são
  mantidos se ambos resolverem (objdump-verificado). **IDs NvAPI não são
  deriváveis do nome** (17 variantes de hash, 0 acertos) — brute-force
  por nome é beco sem saída.
- Nome da função que chama `isTensorCoreGPU()` em 0x1000b6df (2º local de
  chamada, run 4 da 3ª rodada). **RESOLVIDO na 4ª rodada:
  `CMaxineThinClientExtSite::CheckConstraint`** — avaliador genérico com
  6 constraints, incluindo a nova `RTXVoiceRemovalCheck`. **5ª rodada:
  as 6 funções internas descompiladas e o sentido do código 7 fechado**
  ("arquitetura de GPU incompatível"); `FUN_100148d0` =
  `IsRTXVoiceAppInstalled` (retorna 1 se instalado; a constraint passa
  quando retorna 0 — confirmado).
- `NvBroadcastContainer` (novo, 4ª rodada): referenciado no `.nvi` e no
  ThinClientExt, mas não existe no pacote — resto de arquitetura antiga,
  baixa prioridade. DESCONHECIDO.
- Conteúdo do slot de 8 bytes dos hooks NvAPI (novo, 4ª rodada):
  DESCONHECIDO — só observável rodando (sem RTX não dá).

## 8. Metodologia usada para inspecionar

- Craft Anything (storytold/craft-anything, Apache-2.0, ~48 mil estrelas):
  Study → Build → Check → Ready, modos Clean room / Deep, 320 ferramentas,
  evidência com confiança/cobertura/limitações, "checked, not guessed".
- Decisão registrada: NÃO clonar/compilar o `craft-anything-cli` aqui
  (sem toolchain Rust, build grande, pouca RAM livre — travaria o trabalho).
  Usar o checklist dele com ferramentas simples (file, strings, PE, listagem 7z).
- Ferramentas clássicas: Ghidra / radare2 / Rizin + Cutter, quando necessário,
  para análise estrutural.

## 9. Regras — o que pode e o que não pode

- Pode: baixar só do site oficial, inspecionar por metadados, pesquisar fontes
  públicas, aprender o pipeline e aplicar as IDEIAS ao nosso projeto.
- Não pode: extrair, copiar, reutilizar ou reconstruir o modelo proprietário
  Maxine, quebrar licença ou proteção, burlar verificação de GPU, baixar
  modelos por OTA, instalar/rodar o Broadcast aqui.
- Tudo que for encontrado vai para ESTE arquivo, com fonte e data, para
  consultar direto — sem ficar preso só na memória.

## 10. O programa parte por parte — o que é, como funciona, com que dados

Cada parte com a origem marcada: **[EXE]** = extraído do executável,
**[NET]** = complemento da internet, **DESCONHECIDO** = sem fonte.

### 10.1 Captura
- **[EXE]** O núcleo importa `MFPlat.dll`/`MFReadWrite.dll` (Media
  Foundation do Windows) e `d3d11.dll` (`D3D11CreateDevice`) — captura e
  apresentação por Direct3D/Media Foundation. `nvcuvid.dll` (decodificação
  por hardware) e `nvEncodeAPI64.dll` (NVENC) para vídeo.
- **[NET]** Até 1920×1080 @ 30 fps (docs NIM / blog). Formato interno de
  imagem: `NvCVImage` com `PixelFormat`/`ComponentType` (exports do Core).
- **DESCONHECIDO:** resolução exata de captura do Eye Contact em cada modo
  (não está no instalador; a rede chega por OTA).

### 10.2 Detecção do rosto
- **[EXE]** Classe `NvMaxineFaceDetect` e `NvMaxineFaceTrack` (OTA utility).
  Feature `nvbcast_ar_fd_v0_8` no manifesto OTA.
- **[NET]** 1 rosto, o maior, depois rastreado (blog técnico).
- **DESCONHECIDO:** modelo/detector exato (não está no instalador).

### 10.3 Landmarks
- **[NET]** 68 ou 126 pontos 2D, cada um com confiança (docs Maxine).
- **[EXE, 3ª rodada]** O cliente escolhe o número: parâmetro
  `NvAR_Parameter_Config_Landmarks_Size` (campo 0x2b da struct do efeito),
  ajustado no setup do GazeWarp (`FUN_1801672a0`) — 68 ou 126.
- **DESCONHECIDO:** qual dos dois o Broadcast 2.3.0 usa de fato; o modelo
  de landmarks não está no instalador.

### 10.4 Pose da cabeça
- **[NET]** 6DOF (quaternion + translação), usada para normalizar o rosto
  (blog técnico).
- **DESCONHECIDO:** como é calculada exatamente (não está no instalador).

### 10.5 Recorte (eye patch)
- **[NET]** Um recorte único de **256×64 px com os dois olhos**, do quadro
  normalizado pela pose (blog técnico).
- **[EXE]** Indireto: o efeito se chama `GazeRedirection`, classe
  `NvMaxineGazeWarp`, pacote OTA `nvbcast_ar_gw_v0_8` ("gaze warp").
- **DESCONHECIDO:** a posição exata do recorte em pixels e a fórmula de
  normalização (não estão no instalador).

### 10.6 Rede (o modelo)
- **[EXE]** Nome interno: `GazeRedirection` / `NvMaxineGazeWarp` / `Face
  Gaze Warp Models`. Parâmetros do SDK: `NvAR_Parameter_Config_EyeSizeSensitivity`,
  `NvAR_Parameter_Output_GazeDirection`,
  `NvAR_Parameter_Output_OutputGazeVector`. "Error setting CUDA graph for
  gazewarp" — usa CUDA graph. Formato: TensorRT (erros *"TensorRT context"*,
  *"TensorRT enqueue failed"*; `onnx` 0× nas strings).
- **[EXE, 2ª rodada]** A função de setup (Core 0x180167c00) ajusta os
  parâmetros **por nome (string)** via setter genérico do SDK, nesta ordem:
  `NvAR_Parameter_Config_Landmarks_Size` (número de pontos de landmarks —
  68 ou 126), `NvAR_Parameter_Config_EyeSizeSensitivity`,
  `NvAR_Parameter_Config_EnableLookAway`, `UseCudaGraph`, e as saídas de
  vetor de olhar. Região 0x180169400 é o caminho de recarga do efeito.
  Nenhuma checagem de faixa (2–6) do EyeSizeSensitivity no cliente.
- **[EXE, 3ª rodada]** Função real descompilada com o Ghidra:
  `FUN_1801672a0` @ 0x1801672a0. Ordem exata completa: (1)
  `NvAR_Parameter_Config_ModelDir` (diretório dos modelos, vindo por OTA)
  — **primeiro passo, novo**; (2) criar `GazeRedirection`; (3)
  `NvAR_Parameter_Config_CUDAStream`; (4) `NvAR_Parameter_Config_UseCudaGraph`
  = **0 (CUDA graphs desligados explicitamente no cliente)** — novo; (5)
  `Landmarks_Size`, `EyeSizeSensitivity`, `EnableLookAway`; (6) carregar o
  efeito; (7) saídas `OutputGazeVector` (2 floats),
  **`OutputHeadTranslation` (3 floats) — novo: o cliente lê a translação
  da cabeça**, `OutputGazeDirection` (3 floats, 12 bytes, zero). Erro
  próprio para cada passo ("Error setting Model Dir", "Error creating Gaze
  Redirection effect", "Error setting CUDA stream", "Error setting CUDA
  graph for gazewarp:", "Error setting number of landmark points", "Error
  setting eye size sensitivity", "Error setting look away", "Error loading
  Gaze Redirection effect", "Error setting output gaze vector", "Error
  setting output head translation", "Error setting output gaze direction").
- **[EXE, 4ª rodada] Run por quadro descompilado (Ghidra,
  `FUN_180168a60` @ 0x180168a60, 811 linhas):** handle +0x150, origem
  +0x50, destino +0x58; seta `NvAR_Parameter_Input_Image` /
  `Output_Image` (flag 0x40), `Input_Width` / `Input_Height` (da struct
  da imagem); mutex global com `WaitForSingleObject(mutex, 5000)`; se a
  flag suja (+0x1ac) está ligada, seta `EyeSizeSensitivity` (+0x1a8) e
  **recarrega o efeito** — mudar a sensibilidade não é ao vivo; Run =
  `FUN_1801551f0`; erros com a tag [GazeRedirection] e o erro de
  digitação "occured" no binário. **Fábrica de efeitos**
  (`FUN_18013bbc0` @ 0x18013bbc0, 279 linhas): cria o wrapper pelo nome
  (12 nomes; mutex próprio +0x26, vftable própria). **Criação preguiçosa**
  (`FUN_180166f00` @ 0x180166f00): só cria o efeito na primeira vez
  (`FUN_180154e10("GazeRedirection")`). **Roteador de parâmetro**
  (`FUN_180144d80` @ 0x180144d80): por nome de efeito, chama o método
  virtual +0x10; desconhecido → -12. **Executor do pipeline**
  (`FUN_18014d110` @ 0x18014d110, 557 linhas): percorre os efeitos
  habilitados por quadro (resize → face track → green screen/denoise →
  gaze → relight → blur; "AIGS mask is invalid"). **Mapa OTA**
  (`FUN_180130ad0` @ 0x180130ad0, 641 linhas): 5 pacotes pedidos por
  nome, `nvbcast_ar_gw` → "Face Gaze Warp Models" (+0x724),
  `nvbcast_vfx_rl` → "Studio lighting models" (+0x828).
  `FUN_180143190` — **RESOLVIDO na rodada 5: montador da cadeia de
  efeitos** (tipo → efeito; gaze logo depois do denoise, antes do fundo
  e da luz). **Thunks NvAR identificados na rodada 5 (GetProcAddress):
  `NvAR_SetObject` / `NvAR_SetS32` / `NvAR_SetU32` / `NvAR_Load` /
  `NvAR_Run`, carregados de `nvARPose.dll` (OTA) — SDK dinâmico, NÃO
  estático (correção da rodada 4).** Detalhe em
  `INSPECAO_BROADCAST_RODADA4.md` §3.11–3.12 e `INSPECAO_BROADCAST_RODADA5.md` §3.2–3.7.
- **[NET]** Encoder-decoder desembaraçado que **regenera o patch inteiro**.
  Treino: ~4 milhões de imagens, 25% sintéticas. Latência < 5 ms com
  TensorRT. Análogo público: STED-gaze (ver §7 item 3).
- **DESCONHECIDO:** arquitetura exata, camadas, tamanho dos pesos.

### 10.7 Controles
- **[EXE]** `eye_contact` é **só liga/desliga, sem parâmetro de força**
  (`effects.md` da Skill). `EyeSizeSensitivity` 2–6 (padrão 3) — parâmetro
  do SDK (strings do Core). Look-away é config de **servidor**
  (`video_override_server_lookaway_config`, `video_max_look_away_offset`,
  `video_min_look_away_interval`, `video_look_away_interval_range`).
  Checkbox "natural gaze" (`default_value_natural_gaze` →
  `eyeContact > value > checkbox`).
- **[EXE, 2ª rodada] Latência medida pelo próprio programa:** o Broadcast
  mede a latência média dos quadros e avisa (evento 25) quando ela passa
  de **110% do orçamento de quadro** — constantes 1000.0 e 1.1 no binário
  (a 30 fps: 36,67 ms), com cooldown de ~120 s entre avisos (inferido).
  Ver §3.4. **Modelo para o nosso projeto:** nosso v0.3.1 já troca
  sozinho para Geometric quando lento — vale um aviso equivalente de
  "latência alta" no mesmo limiar.
- **[EXE, 3ª rodada] Latência confirmada por descompilação (Ghidra,
  `FUN_1801286a0` @ 0x1801286a0):** janela deslizante (ring buffer + soma
  acumulada), média = soma / tamanho da janela; evento nomeado
  `video-effects-quality-drop-lowend-GPU`; callback código 0x19 = 25;
  **cooldown > 120 s confirmado** (relógio em nanossegundos:
  `(agora - último) / 60.000.000.000 > 1`). Log exato: "Sending high effect
  latency notification (VIDEO, event 25) | average frame latency = X ms
  exceeds threshold Y ms (frame budget Z ms + 10%) | fps = W, window = N
  frames, frame = M".
- **[NET]** Cone ~20°, olhar 20°/30° (low/high), cabeça pitch 15°/25° e
  yaw 25°/30°, com **transição linear entre Low e High** (abaixo do Low
  redireciona sempre; acima do High não redireciona). Piscada/oclusão
  via `DetectClosure` — **4ª rodada:** flag, padrão **On** no AR SDK
  (padrão 0 no NIM 1.0.0); o cliente nunca ajusta → ligada no Broadcast.
  `EyeSizeSensitivity` 2–6 padrão 3 no NIM; **2–5 no AR SDK latest**
  (divergência entre docs). Parâmetros novos do AR SDK latest que o
  cliente não usa: `MultiPerson` (até 8 faces), `GazeRedirect`
  (estimation-only), `UseCudaGraph` (só Windows on Arm / RTX Spark),
  `ModelCacheDir`/`ModelCacheMode` (só Windows on Arm), landmarks `Mode`
  0 Performance / 1 Quality.
- **Resolvido na 4ª rodada:** como o reflexo é tratado (não há tratamento
  dedicado — óculos = fator latente; reflexo forte degrada o efeito) e
  o controle de oclusão (flag `DetectClosure`, ligada por padrão).

### 10.8 Blending
- **[EXE]** Kernels CUDA de compositing embutidos na OTA utility:
  `compositeGPU_kernel`, `blendSingleLayerGPU_*`,
  `compositeOverZeroGPU_kernel`, `compositeOverConstantGPU_kernel`.
  OpenCV só com 11 funções (`imread`, `flip`, `resize`, `cvtColor`,
  `putText`...) — o blending pesado é CUDA, não OpenCV.
- **DESCONHECIDO:** a fórmula exata de blending do patch de volta
  (transformação inversa) — não está no instalador.

### 10.9 Saída
- **[EXE]** Saída pela câmera virtual própria (filtro DirectShow, §10.10).
  Strings: `degree rotation but no effects are applied; leaving frames as
  stored` (quando nenhum efeito está ativo, o quadro passa intacto).
- **[NET]** A câmera virtual aparece no Zoom/Meet/Teams/OBS como webcam.

### 10.10 Câmera virtual
- **[EXE]** `NvVirtualCameraFilter_x64.dll` (563.312 bytes) e versão x86
  (449.136 bytes). Classes `RTXVirtualCamera` / `RTXVirtualCameraStream`.
  Exports COM padrão (`DllGetClassObject`, `DllRegisterServer`...).
  **Sem verificação de GPU.** Flip/rotação via WindowsCodecs (EXIF JPEG).
- **[EXE, 3ª rodada]** Imagem placeholder
  `maxine-camera-output-unavailable.png` (1.554.279 bytes) em
  `NvMaxineClient/nv/`. Instalador (`.nvi`): título "Camera (NVIDIA
  Broadcast)", instala em `%ProgramFiles%\NVIDIA Broadcast\NvVirtualCamera`,
  settings em `%CommonAppData%\NVIDIA\NVIDIAMaxineClient\Settings\NvMaxineVirtualCamera`,
  `StateTransitionMaxTime` 30000 ms, depende de MSVCRuntime2019 (depois) e
  NvModels (antes), mata `NVIDIA Broadcast UI.exe` na instalação.
- Peça pequena e separada — desenho que copiamos com o OBS Virtual Camera.

### 10.11 UI
- **[EXE]** Electron/React: `NVIDIA Broadcast.exe` 201 MB +
  `app.asar` 104 MB (17.860 arquivos; `build/` 59 arquivos é o app;
  resto é `node_modules/`). Bundle principal
  `build/static/js/main.9a096b52.js` (6.632.460 bytes) cita `eye_contact`
  **1 vez** (tabela de localização). Gateway MCP legível, 0 menções ao
  olho — ids de efeito dinâmicos. `main.js` e `nbx-gateway.js` ofuscados
  (array de strings com rotação).
- **Conclusão:** a UI só liga/desliga o efeito por id; a inteligência não
  está na UI.

### 10.12 Instalador
- **[EXE]** 7-Zip SFX (casquinha PE32 ~1 MB), extrai para
  `%temp%\NVIDIAMaxineClient` e roda `setup.exe`. 283 arquivos /
  733.905.263 bytes. Checagens críticas no `.nvi` (§6). OpenCV 4.10
  inteiro (72 MB). Config fora do código (`.bin`/JSONs).
- **[EXE, 3ª rodada]** 5 pacotes: `MSVCRuntime2019` (oculto, `no-arp`),
  `NvModels` ("OTA Dependencies"), `NvVirtualCamera`, `NvMaxineClient`,
  `BroadcastVoice.Driver` v1.0.1.42 (`hasDriver=true`, timestamp 2025-05-19
  — componente mais novo). Cliente `requires NvModels` + `requires
  NvVirtualCamera`; na desinstalação remove `BroadcastVoice.Driver` e
  `NvBroadcastContainer`. Fases: `RunTimeConfig`, `SetInstallDirPermissions`,
  `runWarmBoot` (roda o OTA utility na instalação, `onError="ignore"`),
  `LaunchApp`/`LaunchAppSilent` após fechar o instalador, kill via
  `taskkill.exe`. Modelos `.nvi`: `skipotadownload=true`, ação
  `InstallOTADependencies`, `sizeKB="1500000"` (~1,5 GB de orçamento
  declarado). Timestamps `.nvi` são do template (2022-08-22/23), exceto
  VAD (2025-05-19). **O instalador escreve `127.0.0.1
  maxine-plugin-extensions.nvidia.com` no hosts do Windows** (ver §3.6 e
  §6, camada 2).
- SHA256 do exe: `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`.

### 10.13 OTA
- **[EXE]** Manifesto `FeatureVersionList.txt` (9 pacotes v0.8.0, incl.
  `nvbcast_ar_gw_v0_8`). Utilitário `NvBroadcastInstallerOTAUtility.exe`
  (flags `--install/--offline/--uninstall/--retries/--filepath/--getfeaturecount`).
  Download condicionado à GPU (*"Downloading models for GPU index = "*).
  Metadados: `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=$installed&cpuArchType=$arch`;
  downloads em `ota-downloads.nvidia.com` (SHA-512 + Authenticode).
  Telemetria: `https://activation.gfe.nvidia.com`.
- **DESCONHECIDO:** URL exata de download dos modelos; por que
  `nvbcast_vfx_rl` está nos binários mas não no manifesto.

### 10.14 Skill / MCP
- **[EXE]** Skill oficial dentro do instalador
  (`skills/nvidia-broadcast/SKILL.md`, 41.930 bytes, CC-BY-4.0 AND
  Apache-2.0, autor "NVIDIA Broadcast Team
  <broadcast-skills-dev@nvidia.com>", versão 1.0.0, + `evals.json`,
  `BENCHMARK.md`, docs `effects.md`, `file-processing.md`,
  `installation.md`, `troubleshooting.md`, `mcp-tool-contract.md`,
  `skill-card.md`, `skill.oms.sig`, `launch_broadcast.ps1`,
  `config/skillspector-baseline.yaml`).
  `NvBroadcastMCP.exe` (828 KB) — ponte stdio → HTTP. Gateway em
  `http://127.0.0.1:<porta>/gateway`, portas 18100–18109 (padrão 18100),
  config `%APPDATA%\nvidia-broadcast\gateway.json` (base64),
  endpoint `/mcp-info`, `gateway-user-config.json`, verificação de
  assinatura do bridge. **Só existe na 2.3.x.**
- Ferramentas MCP (contrato da Skill, 10 de agente): `get_broadcast_state`,
  `set_effects`, `describe_effects`, `submit_file_processing`,
  `get_file_processing_jobs`, `wait_for_processing_update`,
  `control_file_processing_jobs`, `list_devices`, `set_active_device`,
  `set_camera_resolution`.
- **[EXE, 3ª rodada] 12 ferramentas no gateway extraído do `app.asar` —
  as 10 de agente + 2 do Stream Deck** (`get_effect_status`,
  `toggle_effect`, `tier: STREAM_DECK`, não de agente — é por isso que o
  contrato da Skill lista só 10). **O `NvBroadcastMCP.exe` não contém
  nenhum nome de ferramenta** nas strings — só ponte stdio→HTTP; os nomes
  vivem no gateway Electron. Enums (`constants.js`): `MCP_ERROR_REASON`
  (17: `LEGACY_SECURITY_REJECTION`, `UNSUPPORTED_VERSION`,
  `INVALID_PARAMS`, `INTERNAL_ERROR`, `PARSE_ERROR`,
  `REQUEST_CANCELLED`, `FILE_INVALID_INPUT`, `FILE_PATH_NOT_FOUND`,
  `FILE_EFFECT_UNSUPPORTED`, `FILE_JOB_NOT_FOUND`,
  `FILE_PROCESSOR_NOT_READY`, `RATE_LIMITED`, `TOO_MANY_INFLIGHT`,
  `DEVICE_NOT_SELECTED`, `PAYLOAD_TOO_LARGE`, `UNSUPPORTED_MEDIA_TYPE`,
  `UNKNOWN`); `MCP_WARNING_REASON` (`DEVICE_NOT_SELECTED`,
  `EFFECT_INCOMPATIBLE`, `EFFECT_SKIPPED`, `FRAME_RATE_FALLBACK`);
  `MCP_TELEMETRY_STATUS` (`SUCCESS`, `PARTIAL_SUCCESS`, `FAILED`,
  `CANCELLED`, `TIMEOUT`, `REJECTED`, `RATE_LIMITED`); `MCP_TRANSPORT`
  (`modern`, `legacy`, `legacy-stateless`); `GATEWAY_TELEMETRY_LIMITS`
  (`McpMetadataBytes` 1024, `RequestNameBytes` 96, `RequestParamsBytes`
  4096, `ResponseDetailsBytes` 8192, `TelemetryQueueEntries` 256,
  `ClientNameCharacters` 128); `GATEWAY_TELEMETRY_DETAIL_VERSION = 1`.
  **`/mcp-info`:** página HTML (`infoPage.js`, CSP estrita
  `default-src 'none'`, `frame-ancestors 'none'`), mostra porta, versão do
  app e o JSON de config MCP. Telemetria do gateway:
  `gateway/telemetry.js` (40.504 bytes) + `requestTelemetry.js`.
- Erros: `-33102`/`-33103` (rate limit), `-33201`
  (`device_not_selected`), `requiresUserInput` com `frameRateOptions`.
- **[EXE, 3ª rodada] Skill — docs lidos por completo (15 arquivos):**
  `effects.md` (10 efeitos de câmera, 3 de microfone, 2 de alto-falante;
  `eye_contact` só liga/desliga; VSR borda curta ≤2160, máx 4096/dimensão;
  frame gen multiplier 2|4, model performance|balanced|quality;
  incompatibilidades: background_replace vs background_blur, noise_removal
  vs studio_voice por ordem); `file-processing.md` (1–32 efeitos,
  batch/cursor, status queued/in_progress/completed/failed/cancelled/
  mixed/paused_by_user, speaker rejeitado, `.mp3`+áudio → `.m4a`, sem
  sobrescrever input); `connection.md` (gateway sem credencial —
  **superfície não autenticada em loopback**, qualquer processo local tem
  o mesmo acesso; WSL NAT não alcança loopback, mirrored sim;
  `--launch-hidden`; erros -33102/-33103); `installation.md` (só com
  consentimento explícito; metadados
  `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=$installed&cpuArchType=$arch`;
  instalador em `ota-downloads.nvidia.com` com SHA-512 + Authenticode;
  build 2.2.x não tem gateway; arquitetura lida do registro, não do
  processo); `troubleshooting.md`; `mcp-tool-contract.md` (revisado
  2026-08-14: 10 ferramentas extended-tier, códigos -32602/-32603/
  -33102/-33103/-33201, `restore_previous_live`); `BENCHMARK.md`
  (avaliação 2026-10-02, evaluator 1.5.6, Claude Code Opus 4.8 + Codex
  GPT-5.5, 22 tarefas, overall 77,9%/74,1%, segurança 100%, correctness
  29,1%→53,6% / 30,0%→49,1%); `evals.json`;
  `launch_broadcast.ps1` (Apache-2.0, copyright 2026,
  `Start-Process... NVIDIA Broadcast.exe --launch-hidden -WindowStyle
  Hidden`).

### 10.15 Fundo virtual
- **[EXE]** Efeitos (Skill `effects.md`): `background_blur` (desfoque),
  `background_replace` (trocar por imagem), `background_remove` (remover).
  Incompatibilidade: `background_replace` vs `background_blur` não podem
  ficar juntos. Feature OTA `nvbcast_vfx_gs_v0_8` (segmentação de fundo).
  Classes no OTA utility: `NvMaxineBlur`, `NvMaxineTransfer`.
- **[EXE, 3ª rodada]** No `BackendComm.node`: descritores `bgEffect`,
  `bgFilePath` (File Processor). No `super_config_helper.json`:
  `backgroundblur.enabled` nos defaults.
- **DESCONHECIDO:** modelo de segmentação exato (não está no instalador).

### 10.16 Áudio / voz
- **[EXE]** Efeitos de microfone (Skill): `noise_removal` (redução de
  ruído), `room_echo_removal` (eco), `studio_voice` (voz de estúdio, perfis
  `default`/`bright`/`full`/`warm` no enum anunciado — mas o binário lista
  7 nomes: `default, bright, colored, flat, full, thin, warm`). Efeitos de
  alto-falante: `speaker_noise_removal`, `speaker_echo_removal`.
  Incompatibilidade por ordem: `noise_removal` vs `studio_voice`.
  Features OTA: `nvbcast_afx_bnr_v0_8`, `nvbcast_afx_rec_v0_8`,
  `nvbcast_afx_bnrrec_v0_8`, `nvbcast_afx_stdvoice_v0_8`.
  Classes: `NvMaxineDenoising`.
- **[EXE, 3ª rodada] Driver de voz virtual (`NvMaxineVAD`):** `.inf`
  completo — `DriverVer = 08/06/2026, 1.1.0.1` (diverge do `.nvi`
  1.0.1.42), classe `MEDIA`, `ClassGUID
  {4d36e96c-e325-11ce-bfc1-08002be10318}`, `PnpLockdown=1`. O dispositivo se
  apresenta como **USB falso** `USB\VID_0956&PID_9001`, FriendlyName
  **"RTX-Audio Point"**, nomes KS `RTXWave13` / `RTXTopo13`, interfaces
  `KSCATEGORY_AUDIO` + `RENDER` + `CAPTURE` + Topology — microfone **e**
  alto-falante virtuais. Serviço kernel manual,
  `%10%\system32\drivers\nvrtxvad64v.sys`. Arquivos: `nvrtxvad64v.sys`
  (62.696), `nvrtxvad32v.sys` (54.504), `nvrtxaudcap64v.dll` (179.312),
  `nvrtxaudcap32v.dll` (156.272), `nvrtxvad.cat` (11.767). O driver só
  instala se o pacote do app for selecionado e a versão instalada for
  menor que a selecionada (strings do ThinClientExt: "As Maxine appliation
  package is skipped..." — typo original "appliation").
- **[EXE, 3ª rodada]** Arquitetura de áudio: thin client → servidor Maxine
  por UDP, **Opus/SRTP** (`udp_in_opussrtp_udp_out_opussrtp_mic.json`,
  `sample_rate_hz`, `jitter_buffer_latency_ms`,
  `input_audio_encoder_bitrate`). File Processor: `bnrStrength`,
  `recStrength`, `studioVoiceMicProfile`.
- **DESCONHECIDO:** modelos de áudio exatos (não estão no instalador).

### 10.17 Enquadramento (auto frame)
- **[EXE]** Efeito `auto_frame` (Skill `effects.md`): enquadramento
  automático com `zoomPercent` e `faceTracking`. Classes:
  `NvMaxineFaceDetect`, `NvMaxineFaceTrack`. Feature OTA
  `nvbcast_ar_fd_v0_8`.
- **[EXE, 3ª rodada]** File Processor: `autoFrame`, `zoomPercent`,
  `faceTracking`. No `super_config_helper.json`: chaves de vídeo
  (`encoder_bitrate`, `vbv_buffer_size`, `quality_vs_speed`,
  `output_corrupt_frames`).
- **DESCONHECIDO:** limites de zoom e suavização exatos (não estão no
  instalador).

### 10.18 Luz virtual (relighting)
- **[EXE]** Efeito `virtual_key_light` (Skill): "Relights you as if you
  had a virtual key light". Feature OTA `nvbcast_vfx_lld_v0_8` + pacote
  `nvbcast_vfx_rl` ("Studio lighting models", nos binários mas fora do
  manifesto — motivo DESCONHECIDO, 3 hipóteses em §3.4). Classe:
  `NvMaxineStudioRelighting`. Parâmetros: `selectedHDRIFile`,
  `useHDRIasBG`, `specular_strength`, `vertical_fov`, `rotationAngle`,
  `intensity`, `faceTracking`. `specular` no Core é daqui (1 ocorrência),
  não do olho.
- **[EXE, 3ª rodada] 5 arquivos HDRI no instalador:**
  `NvMaxineClient/nv/vkl_cool_01.hdr`, `vkl_cool_02.hdr`, `vkl_mid.hdr`,
  `vkl_warm_01.hdr`, `vkl_warm_02.hdr` — Radiance HDR 2048×1024,
  8.388.673 bytes cada, md5 diferentes (cool_01
  `2eb6c3aa3086485dfd66d3b5a4d9c46f`, cool_02
  `652eeef78e5ac92739d4e854abaaf970`, mid
  `ae200115bb6e4602a1f44636fb27cf4f`, warm_01
  `9c481e350f0a743b2f7bfe6973fa8bc4`, warm_02
  `f3056357539aa9616092ed414297a048`). São os 5 presets de luz.
  File Processor: `relight`, `hdriFilePath`, `verticalFov`,
  `specularStrength`.
- **DESCONHECIDO:** por que `nvbcast_vfx_rl` falta no manifesto; modelo de
  relighting exato.

### 10.19 Processamento de arquivos (File Processor)
- **[EXE]** Processa vídeo/áudio gravado com os mesmos efeitos (sem câmera
  ao vivo). Entradas `.mp4`/`.m4a`/`.mp3`/`.wav`, 1–32 efeitos únicos,
  efeitos de speaker rejeitados, extensão de saída derivada da entrada,
  sem sobrescrever o input. Status: queued/in_progress/completed/failed/
  cancelled/mixed/paused_by_user. `.mp3`+áudio → `.m4a`.
- **[EXE, 3ª rodada]** Efeitos do File Processor (descritores no
  `BackendComm.node`): `bgEffect`, `bgFilePath`, `autoFrame`,
  `zoomPercent`, `faceTracking`, `relight`, `hdriFilePath`, `verticalFov`,
  `specularStrength`, `qualityMode`, `outputWidth`, `outputHeight`,
  `frameGen`, `multiplier`, `studioVoiceMicProfile`, `bnrStrength`,
  `recStrength` — **`eyeContact` NÃO está na lista** (Eye Contact não
  existe no File Processor 2.3.0 — §7 item 7, resolvido).
- **DESCONHECIDO:** limites de duração/tamanho de arquivo (não estão no
  instalador).

### 10.20 Telemetria
- **[EXE]** `NvTelemetry64.dll` (8.169.072 bytes, 31 exports): cliente de
  telemetria completo (sockets, LDAP, certificados). O Core **não a importa
  diretamente** — carregamento provavelmente dinâmico (não provado).
  `telemetry_config.json` (463 bytes): logLevel 3, `eventsUrl`
  "!localized", `activationUrl` https://activation.gfe.nvidia.com,
  destino acl SYSTEM_WIDE nome "maxine", workingDirectory
  `<RoamingAppData>/nvidia-broadcast/telemetry/`, logFilePath
  `<ProgramData>/NVIDIA Corporation/NVIDIA Broadcast/logs/NvTelemetry.log`,
  productVersion 2.3.0.71988672.
- **[EXE, 3ª rodada]** A única URL nvidia.com no Core é de telemetria:
  `https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`
  (1 ocorrência; contexto: "Entered Update Telemetry Endpoint" /
  "Retrieving telemetry endpoints" / "Error in telemetry endpoints curl
  call:") — explica `"eventsUrl": "!localized"`. O Core também valida o
  driver na telemetria ("Init telemetry graphic driver validation failed |
  Not Tensorcore GPU."). Telemetria do gateway MCP: `gateway/telemetry.js`
  (40.504 bytes) + `requestTelemetry.js`, com limites
  (`McpMetadataBytes` 1024, `RequestNameBytes` 96, `RequestParamsBytes`
  4096, `ResponseDetailsBytes` 8192, `TelemetryQueueEntries` 256,
  `ClientNameCharacters` 128) e `GATEWAY_TELEMETRY_DETAIL_VERSION = 1`.
- **DESCONHECIDO:** o que exatamente é enviado por evento (o conteúdo dos
  payloads não está no instalador).

### 10.21 Dispositivos, resolução e áreas novas (Stream Deck, S2S, LivePortrait)
- **[EXE]** Ferramentas MCP de dispositivos: `list_devices`,
  `set_active_device`, `set_camera_resolution`. Config do gateway:
  `%APPDATA%/nvidia-broadcast/gateway.json` (base64 `{port}`).
- **[EXE, 3ª rodada] Stream Deck:** 2 ferramentas MCP (`get_effect_status`,
  `toggle_effect`, `tier: STREAM_DECK`), integração Elgato
  (`GATEWAY_CLIENT_TYPE.StreamDeck`, `getEffectStatus(device)`,
  `hasSelectedDevice(device)`, `toggle(device, accessLevel)`, tipos
  `Camera`/`Mic`/`Spkr`).
- **[EXE, 3ª rodada] S2S (tradução fala-a-fala):** `mai_client_config_mic.json`
  e `audio_interpreter_client_config_mic.json` — `ptt_audio_config`
  (`feed_untranslated_audio_to_mic`, `feed_translated_audio_to_speaker`,
  `max_duration_seconds`), `inputlang`/`outputlang`/`voice`,
  `video_picture_in_picture_config`.
- **[EXE, 3ª rodada] LivePortrait:** `liveportrait_client_config.json`
  (`lp_mode`, `aux_img_encoder_bitrate`); defaults
  `livePortrait.enabled` + `value.image`; flags `lp_show_*`
  (filebrowser, camera_snaps, prebaked_avatar, videoframe_select,
  webcam_frame_select_option); `avatar_profile.dll` / "Loading avatar
  profile", `baked-avatar-image`, `isAIGeneratedImage`, `3dvcMagicMirror`.
- **[EXE, 3ª rodada] Vídeo (RTX Video):** VSR (borda curta ≤2160, máx
  4096/dimensão), frame generation (multiplier 2|4, model
  performance|balanced|quality). Classes: `NvMaxineSuperResolution`,
  `NvMaxineFrameGeneration`, `NvMaxineUpscaler`, `NvMaxineVignette`,
  `NvMaxineResize`, `NvMaxineAIGS`, `NvMaxineTransfer`.
- **[EXE, 3ª rodada] Auth OAuth2** (`auth_override.json`):
  `auth_endpoint`, `token_endpoint`, `kas_endpoint`, `client_id`,
  `response_type`, `scope`, `redirect_url` (server + port1/2/3),
  `client_secret`, `grant_type`, `enable_authz`.
- **[EXE, 3ª rodada] Modos de preview:** `NvMxnClt_SplitScreen`,
  `NvMxnClt_Passthrough`. Outros: `text_prompt`,
  `enable_secure_avatar_loading`, `av_stream_dump_config` (dump de streams
  para depuração: `enabled`, `dump_directory`), `auto_launch_on_reboot`.
- **DESCONHECIDO:** comportamento em execução de S2S/LivePortrait/VSR
  (não dá para rodar sem RTX).

### 10.22 O pensamento do programador — o núcleo da instalação [EXE]

Reforço do Tonny (2026-12-04 06:34): registrar o pensamento de quem
programou — é a base da base. Ele colocou um bloqueio sim/não na
instalação (tem placa? sim → instala, não → trava), e depois da
checagem vem o caminho e a ordem — quais programas ele checa, em que
ordem, o que instala primeiro, o que gera depois. Se entender o
caminho, entende a tecnologia, porque entende o pensamento de quem
programou. Tudo abaixo é extraído dos arquivos (`.nvi`, `setup.cfg`,
binário descompilado nas rodadas 3–6) — não é palpite. O caminho
completo, passo a passo, está no §3.9 desta seção e em
`inspecao-broadcast/INSPECAO_BROADCAST_RODADA6.md` §3.7–§3.8.

**1. O padrão mental: tudo é um portão sim/não, com mensagem própria.**
O programador não escreveu "se der errado, pare". Ele escreveu uma
árvore de decisões em que **cada portão tem um nome, uma pergunta
sim/não, um nível (error / critical / wait / retry / warn) e um texto
de erro próprio, traduzido em mais de 30 idiomas.** Exemplos literais:
`NvBroadcastMinDrvCheck` → "NVIDIA Broadcast requires an NVIDIA
display driver version 572.61 or later. Please install the driver and
try again." (critical); `NvBroadcastSupportedGPUCheck` → "NVIDIA
Broadcast does not support your current GPU. An NVIDIA RTX-enabled GPU
is required." (critical); `NvBroadcastInstallerArchCheck` → "This
installer is not compatible with your system's architecture."
(critical); `CheckIfNotADowngrade` → "NotAnUpgradeMessage" (critical);
`os min="10.0"` → "MinWin10OSRequiredMessage" (critical); `diskSpace2`
→ retry (não trava de primeira: tenta de novo);
`DependentAppsConstraint` → warn (só avisa para fechar Teams, OBS,
Zoom etc. — não bloqueia); `CheckSelfRunConstraint` → retry (fecha o
app e tenta de novo). Ou seja: **o instalador falha cedo, falha com um
motivo exato e traduzido, e distingue o que é erro fatal do que é aviso
ou nova tentativa.** É o mesmo estilo dentro do Core: cada passo do
setup do GazeWarp tem seu próprio log de erro ("Error setting Model
Dir", "Error creating Gaze Redirection effect", "Error setting CUDA
stream"...), e o reconcile tem 3 modos nomeados com um log que diz o
modo (`fresh` / `incremental` / `resolution-retarget`).

**2. A ordem dos portões (o caminho da decisão).** A trava da placa
NÃO é o primeiro portão — é um portão no meio do caminho:
1. **Ambiente** (`setup.cfg`, antes de qualquer arquivo): tem pacote?
   Falta pacote obrigatório? Falta arquivo? Outro instalador rodando?
   Precisa reiniciar? Pacote corrompido? Tem espaço em disco? Tem app
   dependente aberto? O próprio app está rodando?
2. **Sistema operacional e arquitetura:** Win 10 ou mais
   (`<os min="10.0">`, critical) e não é downgrade
   (`CheckIfNotADowngrade`); `NvBroadcastInstallerArchCheck`
   (`InstallerArchitecture` = `"x64"`, critical).
3. **Driver e GPU** (pacote `NvModels`, constraints custom, critical):
   `NvBroadcastMinDrvCheck` (driver ≥ 572.61) e
   `NvBroadcastSupportedGPUCheck` (RTX). Por dentro, no binário:
   `isTensorCoreGPU()` (NvAPI: Tensor Cores **E** arquitetura > 351)
   → portão `FUN_1000c46c` (driver ≥ inteiro 57261; se erro **OU**
   não-Tensor-Core **OU** driver menor → log + exceção "Error in
   installer extension.", código 0xe0e00000, linha 751 do `.cpp`;
   senão log "It's a RTX system with a driver version greater than or
   equal to 572.61" → epílogo `FUN_1000c563`) → `CheckConstraint`
   (6 constraints por nome, out 1 = passou, 7 = arquitetura
   incompatível). **O pensamento aqui: o portão é duplo — primeiro a
   pergunta "é Tensor Core?" (hardware), depois "o driver é novo o
   bastante?" (software) — e só as duas juntas deixam passar.**
4. **Pacote específico:** `IsOfflineGpuArchitectureMatch` (o id da
   arquitetura está na lista do instalador offline? turing 0x160,
   ampere 0x170, ada 0x190, blackwell 0x1b0) e
   `IsInstallerArchitectureMatch` ("x64" ↔ x86, "arm64" ↔ ARM64).
5. **Migração:** `IsRTXVoiceAppInstalled` — se o RTX Voice antigo está
   instalado, a constraint **passa quando retorna 0** (nada a remover);
   se está instalado, ele é removido automaticamente. **O pensamento:
   o instalador novo absorve o produto antigo — não deixa dois
   programas fazendo a mesma coisa.**
6. **Só então: instalar** (fases do §3.9, na ordem do arquivo).

**3. Depois do portão: o que instala primeiro, o que gera depois.**
A ordem das fases no `.nvi` é o pensamento de "preparar → colocar →
configurar → ligar": **preparar** (registro de settings + flag do EULA
→ matar o app antigo com `taskkill` → apagar o arquivo da UI antiga)
→ **colocar, primeiro o maior/mais independente** (UI Electron + Core
+ `app.asar` → licenças → Skill → DLLs do núcleo → **configs
cifradas** `.bin` → imagens/HDRs → pastas de log e temp) →
**configurar** (registro `RBXInstallLocation`/`RBXAppPath`/
`ProductHostExeCmd` → atalhos → permissões → runtime config) →
**ligar** (`runWarmBoot`, OTA utility `--wmb` → auto-launch no reboot
→ lançar o app, ou minimizado no silencioso). **Gerar (o que um passo
cria para o próximo):** o SFX gera `%temp%\NVIDIAMaxineClient` → o
setup gera `InstallLocation` + `%ProgramData%\...\config|assets|logs|
temp` + registro + atalhos + a entrada no `hosts` (`127.0.0.1
maxine-plugin-extensions.nvidia.com`, feita pela extensão) → o OTA
gera o diretório de modelos → o app, ao rodar, gera logs, temp e dados
do usuário (`%APPDATA%\nvidia-broadcast`). **O pensamento: cada etapa
deixa o artefato que a próxima etapa precisa — nada é gerado "depois"
sem motivo.** O `hosts` é a prova mais clara: o programador faz o nome
`maxine-plugin-extensions.nvidia.com` apontar para o próprio PC
(127.0.0.1) porque o "servidor" Maxine é local — o thin client fala
com o servidor por UDP na própria máquina.

**4. O mesmo pensamento, em runtime (o programa instalado pensa igual
ao instalador).** O Core repete o padrão portão→caminho: setup do
GazeWarp (ModelDir → criar efeito → CUDAStream → UseCudaGraph=0 →
Landmarks → EyeSizeSensitivity → EnableLookAway → carregar → saídas;
cada passo com seu erro próprio); reconcile do grafo (cadeia vazia? →
`fresh`; tem grafo anterior? → `incremental`; mudou a resolução? →
`resolution-retarget`; depois, destruir o obsoleto e adicionar só o
que falta); latência (média > 110% do orçamento → evento 25 →
cooldown > 120 s); oclusão (não é um número, é uma flag
`DetectClosure`, On). **Conclusão do pensamento:** o programador do
Broadcast pensa em **portões nomeados, modos nomeados e logs por
falha** — em instalação e em runtime. Entender essa grade é entender a
tecnologia: para o NOSSO sistema, o equivalente é o que já fazemos (só
recarregar o modelo quando a sensibilidade muda; trocar para Geometric
quando lento) — e o que falta copiar é o desenho de log por falha de
cada modo e de cada passo, que o nosso `contato_visual.py` ainda não
tem (item novo da v0.4).

**5. As chaves de escape que o programador deixou.** `skipotadownload`
= **true** no pacote `NvModels` — existe uma chave para pular o
download OTA (instalador offline); o efeito exato em runtime não é
provado pelo `.nvi`. As fases comentadas no `.nvi` (desligamento
gracioso com `-shutdown` e o kill do binário antigo) mostram a
evolução: o desligamento gracioso foi substituído pelo `taskkill` — o
programador trocou "pedir para fechar" por "forçar o fechamento".

**Atualização da rodada 7 (corrigida pela run 14b):** o ramo
`InstallOTADependencies` **constrói** o objeto da propriedade
`skipotadownload` (`FUN_10030bf0` = construtor `CNVBoolProp`), checa a
placa (`isTensorCoreGPU()`), aplica o portão (`FUN_1000c46c`) e só então
o epílogo chama `InstallOTADependencies` — **incondicionalmente** (não
há `if (skipotadownload)` em `FUN_1000c160`, `FUN_1000c563` nem
`FUN_10011b40`). A afirmação anterior desta atualização ("com o padrão
`true`, o instalador pula o download") foi retirada: onde o valor do
bool é lido e como ele muda o comportamento continua DESCONHECIDO
(rodada 8). Ver §10.24.

### 10.23 Ordem NVI2 ↔ CustomInstallPhase [EXE] (rodada 7)

`CustomInstallPhase` = `FUN_1000c160` (`CMaxineThinClientExtSite`, vtable
slot 12 do objeto COM). É um **despachante por nome de ação**: compara a
string da ação com `FUN_10018d30` e chama, nesta ordem:
`SetInstallDirPermissions` → `FUN_100055c0`;
`RunTimeConfig` → `FUN_10007680` + `FUN_10009720`;
`SetDNSEntryInHostFile` → `FUN_10007b00`;
`InstallOTADependencies` → ramo OTA (§10.24);
outro nome → `FUN_10033010` + retorna 1.

Quem chama: `CInstallationCheckingBase::PerformExtensionsCallbackAction`
(`FUN_100f1840`, NVI2.dll, arquivo-fonte
`C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\sw\rel\gpu_drv\installer_core\installer_core_vs2017\NVI2\InstallationStepper.cpp`),
invocado por `fcn.100f07a0` (corredor genérico, 3 call sites),
`CInstallationInstallChecking.virtual_60` e
`CInstallationPreinstallCheck.virtual_48` — ou seja, o callback roda tanto
no pre-install check quanto no install check. O NVI2 não tem o literal
`"CustomInstallPhase"`: a chamada é por vtable. Site nulo → log
`"PerformExtensionsCallbackAction: skipping null extension site for ...
(extension not loaded)"` e segue; sem a interface →
`"Phase is not implemented in extensions"` /
`"Extension does not implement required interface"`.
Carregamento: `"Loading Extension DLL"` → `"Loaded Extension DLL"` →
`"Got class factory CLSID_UseNVExtensionSite"` →
`"Got interface IID_INVExtensionSite"` (GUID não extraído — rodada 8).

Ordem completa da instalação (14 passos, `.nvi` + código): SFX →
`setup.cfg` → constraints do pacote NvModels (`NvBroadcastMinDrvCheck`,
`NvBroadcastSupportedGPUCheck`) → constraint do cliente
(`NvBroadcastInstallerArchCheck`) → fases `copy*`/`create*` → checar/matar
o app antigo → `installDirPermissions` → `RunTimeConfig` →
`SetDNSEntryInHostFile` (hosts 127.0.0.1) → `copyOfflineInstallerFiles`
(copia o utilitário OTA) → `installOTADependencies` (portão da placa aqui,
passo 11 de 14) → `runWarmBoot` (`--wmb`) → auto-launch na reboot →
`LaunchApp`/`LaunchAppSilent`.

### 10.24 skipotadownload e o download OTA [EXE] (rodada 7)

`NvMaxineModels.nvi` linha 17: `<bool name="skipotadownload" value="true"/>`
(padrão do pacote). Ordem exata no ramo `InstallOTADependencies` de
`FUN_1000c160`: obter objetos do instalador (4 chamadas vtable) →
`FUN_10030bf0(..., "skipotadownload")` (**constrói o objeto da
propriedade booleana `CNVBoolProp` — correção da 1ª escrita, que o
chamava de "leitor"; ver run 14b**) →
`isTensorCoreGPU()` (log `"Return value of isTensorCoreGPU() = %d"`) →
`FUN_1000c46c()` (portão: driver < 57261 ou sem Tensor Cores → exceção
`0xe0e00000` `"Error in installer extension."`, aborta ANTES de baixar) →
epílogo `FUN_1000c563` → `FUN_10011b40` = `InstallOTADependencies`
(call site 0x1000c5c4).

**Correção da run 14b (Ghidra, 1.211 linhas, EXIT=0, 0 ERROR): o epílogo
`FUN_1000c563` chama `InstallOTADependencies` INCONDICIONALMENTE — não
há `if (skipotadownload)` em `FUN_1000c160`, `FUN_1000c563` nem
`FUN_10011b40`.** A afirmação anterior ("com `true` o instalador pula o
OTA") era uma inferência, NÃO provada — fica retirada. Provado: padrão
`true` no `.nvi`; objeto da propriedade construído no ramo OTA; portão
antes do download. **Onde o valor do bool é lido e como ele muda o
comportamento continua DESCONHECIDO** (candidatos: `FUN_1000e6c0`/
`FUN_1000ec20`, avaliação de condição do motor NVI2, ou o utilitário OTA
via a lista de features). Próximo ângulo da rodada 8.

`InstallOTADependencies` (`FUN_10011b40`): `FUN_1000e6c0` **lê as
propriedades de progresso** (`ProgressTitleFull`, `ProgressIndex`,
`ProgressCount`, via `FUN_100154a0`/`FUN_10015580`); logs de progresso
(`"Setting initial progress bar properties for OTA phase"`,
`"Current text displayed on the progress bar:"`,
`"Current progressIndex of the progress bar:"`,
`"Current maximum progress count of the progress bar:"`,
`"OTA Utility path:"`, `"Text to be displayed during OTA Utility
execution:"`); `FUN_1000ec20` **roda o utilitário OTA com
`--getfeaturecount`, timeout de 10.000 ms** (`FUN_10069e30`), e devolve
o nº de features (DWORD); se != 0, monta a linha de comando com
`FUN_1002fd90` (**helper de concatenação de `CAutoString` — correção:
não é o lançador; o lançador é `FUN_10069e30`**) e lança o utilitário
como processo separado; `FUN_100118b0` **escreve as propriedades de
progresso** (`ProgressTitleFull`, `ProgressIndex`, `ProgressCount`,
via `FUN_100156f0`/`FUN_10015850`).

`ProcessOTAFeatureDownload` (`FUN_1000f170`) e
`ProcessOTAFeatureVerification` (`FUN_10010e50` → `FUN_10011027`):
loop por índice de feature com **eventos nomeados do Windows**;
0 features → `"Nothing to download, returning early"`; download cria
`"Creating OTA Utility's download progress events for feature:<i>"` e
espera em `FUN_1000f3d8()` — **descompilado linha por linha na run
14b: `WaitForMultipleObjects(0x16 = 22 handles, INFINITE)` — 21 eventos
de progresso + handle do processo; por feature, 21 eventos (0..20) =
0%..100% em passos de 5%; evento 20 = 100% → próxima feature
(`"Download progress event for 100% download of a feature signalled,
moving to the next feature"`); processo saiu → `"OTA Utility process
exited"`; progresso nunca volta (`"Progress should only increase,
skipping download progress update"`); tudo pronto → `"All the features
are downloaded"`; espera falhou → `"The events wait failed, moving to
the next feature"` (pula e segue)**; verificação usa
`WaitForMultipleObjects(2, INFINITE)`: processo saiu →
`"OTA Utility process exited"`; evento da feature →
`"OTA Utility's feature verification event signalled for
featureIndex:<i>"`; espera falhou → `"The events wait failed, moving to
the next feature"` (pula e segue).

OTA offline (só registro, sem executar — aguarda decisão do Tonny):
flags do utilitário `--install/--uninstall/--offline/--filepath/--retries/
--getfeaturecount/--wmb`; arquivo de versão
`..\..\..\installer\bin\OTA\Production\FeatureVersionList.txt`;
erros: `"Adding offline config entries failed"`,
`"Install failed for GPU index = "`, `"Profile update error"`,
`"Error in get CUDA device attribute (Multiprocessor count). Error = "`,
`"Failed to execute nvngx_update.exe"`.

### 10.25 Ciclo de vida do nó e o executor [EXE] (rodada 7)

**Init** `FUN_1801453e0(manager, grafo)`: grafo nulo → -12. Ramo
pós-processo (`grafo == *(manager+0xb0)`): `FUN_1801444e0` limpa as
ligações; contagem ≠ nº de nós → -1 +
`"Post-process graph binding count does not match node count"`; nó
inválido → -6 + `"Post-process graph binding is invalid while
initializing"`; por nó `+0x11=1`, `+0x13=0`, `+0x50=saída anterior`,
`+0x58=entrada seguinte`; mutex + roteador `FUN_180144d80` (3 args);
erro → `"Failed to initialize node <nome>"`. Ramo principal: buffer
temporário via `FUN_18011d6f0` + `FUN_18011d440` (falha →
`"Error initializing node graph temporary buffer"`); encadeia
`+0x50/+0x58` (último recebe `grafo[0x14]`); mutex + roteador (3 args — **C80, rodada 55**).
Buffer de pilha de 999.557 bytes.

**Retarget** `FUN_180149c80`: nulo → -12; cauda inválida → -6. Compara
dimensões guardadas com o descritor de cauda; mudou ou flag `+0x28` →
atualiza, `local_1c8=1`, log `"Retargeted"` (tag `"retained-graph"`).
Ramo pós-processo: reset por vtable `+0x48` →
`"Could not reset post-process node state while retargeting"`; se
retargetou: `+0x50` pergunta, log `"Initializing post-process node after
output retarget"`, destroy `+0x28` / recreate `+8` / roteador →
`"Could not destroy/recreate/reinitialize post-process node while
retargeting"`. Ramo principal: realoca o buffer
(`"Error reallocating node graph temporary buffer during resolution
retarget"`); por nó: reset `+0x48` →
`"Could not reset resolution-owned node state while retargeting"`;
se sensível à resolução: log `"Reinitializing resolution-sensitive node
after output retarget | preset="`, destroy/recreate/roteador com as
mensagens `"Could not destroy/recreate/reinitialize resolution-sensitive
node while retargeting"`. Epílogo: zera o flag `+0x28`.

**Executor** `FUN_18014d110`: NÃO executa os efeitos — monta e valida a
corrente. A: presets por `FUN_18013c9c0`. B: acha o resize
(`"NvMaxine_NPP_RESIZE"`). C: ordena os 7 tipos —
Denoising(6) → Transfer(0xc) → **GazeRedirection(7)** → FaceTrack(1) →
StudioRelighting(0x13) → GreenScreen(0) → Blur(2) — o olhar fica em 3º,
depois do denoise e antes do fundo e da luz. D: encadeia par a par;
GreenScreen/Blur sem máscara AIGS válida → log `"AIGS mask is invalid"`
(3 ocorrências, linhas 0x692/0x69f/0x6ac); vtable `+0x58` (set input),
`+0x60` (enable); Gaze seguido de Relighting/FaceTrack →
`resize+0x60 = FUN_180160d20(FaceTrack)`, `resize+0x12 = 1`.

Lição para a v0.4: a ordem denoise → olhar → fundo → luz é o padrão a
copiar; "máscara inválida → log e não executa" é o padrão do nosso guarda
de oclusão; o flag `+0x13 = 1` (nó pronto) equivale ao "rosto segurado".

**Atualização da rodada 7 (run 13c):** os 8 helpers do ciclo de vida
foram descompilados — **o "buffer temporário do grafo" é um `NvCVImage`**
(imagem CUDA do SDK de efeitos de vídeo): `FUN_18011d440` carrega
`NvCVImage_Alloc` por `GetProcAddress` (retorna -11 se o ponteiro é
nulo) e `FUN_18011d6f0` carrega `NvCVImage_Dealloc`; a DLL vem de
`FUN_18011c650()` (nome não é string plana no Core; a DLL não está no
pacote). `FUN_180143cc0` destrói o objeto do nó (sinaliza via
`FUN_18019e4f0`, mutex, destroy `+0x28` por nó, zera `*grafo`);
`FUN_1801444e0` sincroniza o vetor de ligações do pós-processo com o nº
de nós; `FUN_18014cad0` realoca o `NvCVImage` de encadeamento (falha →
`"Error initializing node graph temporary destination buffer"`, 58
caracteres); `FUN_18013c9c0` reseta o nó; `FUN_18013ca00` libera os
recursos do nó; `FUN_18019e4f0` sincroniza a stream CUDA com rastreio
(`"cudaStreamSynchronize"`, evento 0x83) quando o profiling está ligado.
**Correção:** a fase A do executor reseta os nós (`FUN_18013c9c0`) —
não aplica presets.

### 10.27 Oitava rodada — skipotadownload, GUIDs, PerformExtensionsCallbackAction, roteador e carregadores [EXE] (rodada 8)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA8.md`
(728 linhas, Ghidra runs 15–20).

**skipotadownload — RESOLVIDO (é escrito, nunca lido).** A string tem
1 xref no pacote inteiro (o construtor em `FUN_1000c160`, 0x1000c376);
o NVI2.dll e o utilitário OTA não a têm; `NvMaxineModels.nvi` tem 0
`condition` — nenhuma fase a referencia. O objeto `CNVBoolProp` é
construído na pilha (12 bytes) e nunca lido depois. **Correção da
rodada 7:** o construtor (`FUN_10030bf0` → `FUN_10030ad0`, run 15)
**BUSCA** o valor atual no mapa de propriedades (vtable+0x30 do mapa,
com `&this+4` como out-param; erro → throw em `NVProp.h:427`;
falha de alocação → `atlcomcli.h:820`, `0x8007000e`) — não registra a
propriedade. O mapa vem da chamada vtable+0x48 de `*param_3`
(`local_9c` é out-param, não 0 — correção da leitura da run 12). O
valor morre na pilha sem uso. Propriedade morta (write-only).

**GUIDs — RESOLVIDOS.** `IID_INVExtensionSite =
{7DE104B3-F612-43D5-99F6-89E4888AC024}` (4 provas: o `push 0x1043b2d0`
como `riid` no `CreateInstance` do `InternalLoad`; as 3 ocorrências
no ThinClientExt; a cadeia RTTI; o mapa COM da extensão).
`CLSID_UseNVExtensionSite = {F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}`
(`FUN_100ce720(this+0x40, 0x1043dcc0, &factory)` no `InternalLoad`,
antes do log "Got class factory"; o mesmo GUID nas 2 cópias do
ThinClientExt, offset 0xdd090). **Correção:** o CLSID NÃO está na
tabela de 11 GUIDs (0x1043b280–0x1043b320) — está em 0x1043dcc0.
A guarda CFG é um stub vazio (`call [0x1042e5ec]` → 0x10002900 =
`ret 0`). O objeto da extensão implementa 3 interfaces (mapa COM em
`.rdata`): IID_INVExtensionSite (offset 0x10), IID_IDispatch
(0x10, dual) e uma 3ª `{3D3F02A4-A8CA-47A2-A372-DD864925B31C}`
(offset 0x30, sem nome no binário — rodada 9). IIDs das 3 fases:
Analyze `{BFEADCB6-1870-476F-9ACC-FAFE6A6D7E3F}`, Initialization
`{AE9EA50B-0609-4727-B5DC-8592B8701F4C}`, after constraints check
`{910B15FF-BC47-4123-8A55-4FDE858E787F}`.

**`PerformExtensionsCallbackAction` (`FUN_100f1840`, run 16) —
RESOLVIDO linha por linha:** loop pela lista de sites (nulo → log
"skipping null extension site ... (extension not loaded)"); vtable+0x1c
devolve o `CNVExtension*` (erro → throw 0x365; nulo → 0xe0e00000,
0x366); `__RTDynamicCast` para `INVExtension*`; BSTRs; vtable+0x50 =
`CustomInstallPhase` (slot 20 da interface; slot 12 na classe
concreta — rodada 7); erro → throw 0x369; log "Call … to perform …";
`FUN_100f1bee()` libera o site. **Corredor `FUN_100f07a0`:** fases
**initialization → Analyze → (constraints) → after constraints
check**, com 3 callbacks (`FUN_100f1380`, `FUN_100f1520`,
`FUN_100f5a00`, run 18): os dois primeiros pedem uma interface por
IID e chamam vtable+0xc (ou logam "No … work to be done in the
extension" e retornam 0); o terceiro é uma cadeia de 3 saltos
(vtable+0x1c → vtable+0x1c → vtable+0x2c → vtable+0xc), com throws
0x80070057 (linha 1347) e 0xe0e00000 (linhas 1357/1361). Helpers:
`FUN_100061a0` = `CStringT::SetString` (marca a fase atual);
`FUN_10005ac0` = gerenciador de strings ATL; `FUN_100067e0` = cópia
de CString; `FUN_102efc40` = `GetModuleFileNameW` (caminho da DLL);
`FUN_102efb90` = "caminho da DLL da extensão" (string guardada ou
caminho do módulo); `FUN_10006770` = Release do site. **Ordem do
`InternalLoad`:** caminho → "Loading Extension DLL" → carrega →
"Loaded Extension DLL" → `FUN_100ce720(CLSID)` → "Got class factory"
→ `CreateInstance(NULL, IID, &site)` → "Got interface".

**Roteador `FUN_180144d80` (run 17) — RESOLVIDO:** o 3º argumento é
um contexto opaco repassado ao vtable+0x10 do nó (o roteador não o
lê; no pós-processo é `*graph`, no principal é `*grafo` (**C80, rodada 55: o `144d80` sempre recebe 3 args**). Nó nulo →
-12. Despacho por nome (8 tipos): FaceTrack/FaceBoxDetection →
GreenScreen → GazeRedirection → Denoising → StudioRelighting →
Vignette → VideoSuperRes → genérico. **Presets em offsets fixos do
grafo:** FaceTrack/Vignette +0x539, GreenScreen +0x22d,
GazeRedirection/VideoSuperRes +0x949, Denoising +0x845,
StudioRelighting +0xf61. Relighting recebe 2 roteações (máscara
GreenScreen + próprio) — confirma o executor (run 7).

**Carregadores do Core (runs 17/19/20) — RESOLVIDOS:**
`FUN_18019f290` = `cuStreamSynchronize_ptsz` + log de erro
(`FUN_1801b2280`, sem args, checa via `FUN_1801a1b40`/`FUN_1801b11a0`
— rodada 9). `FUN_18011c650`/`FUN_18011c6c0` = loader do
`NVCVImage.dll`: app → `NV_VIDEO_EFFECTS_PATH` / `USE_APP_PATH` →
`%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\` →
`SetDllDirectoryW` → `PathAppendW("\NVCVImage.dll")` → carrega; erro
→ `"[OFEFCT] An error occured while loading NVCVImage dll . Error =
<cód>. Path = <caminho>"`. `FUN_180154f60` =
`NvAR_CudaStreamDestroy` preguiçoso (via `FUN_180154740`, o loader do
AR SDK), -11 se ausente. **`FUN_18011a650` = carregador seguro de
DLL:** caminho tem que ser absoluto, arquivo tem que existir e não
ser diretório, sonda de leitura com `CreateFileW`, **verificação de
assinatura** (`FUN_18011a920`/`FUN_180118110` — rodada 9; o
NvCVImage carrega com verificação ligada), `LoadLibraryExW` com os
flags de busca limpos (`& 0xffffe8f7`).

**Incidentes:** run 17 falhou 2 vezes — disco cheio (`/tmp` é tmpfs
de 512 MB) e caminho com `.` recusado pelo Ghidra (`.cache`).
**Lição:** projetos Ghidra em `~/workspace/ghidra_proj_r<N>/`
(nem `/tmp`, nem `.cache`). **Correção de leitura:** o alvo do
carregador é `FUN_18011a650`, não `0x1801a650` (um dígito a menos na
leitura do r2) — por isso o Ghidra dizia "NO FUNCTION" e o r2 lia
0xFF na região errada.

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** Novos itens p/ v0.4 (§5 do relatório da rodada):
padrão "validar antes de carregar + erro com o caminho", padrão
"variável de ambiente → diretório padrão", padrão "contexto opaco
repassado" do roteador.

### 10.28 Nona rodada — a vtable do `NvMaxineGazeWarp`, a fábrica do nó, a verificação de assinatura e a 3ª interface [EXE] (rodada 9)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA9.md`
(Ghidra runs 21, 22b, CoreR9b).

**Ângulo 1 — a vtable do `NvMaxineGazeWarp` inteira — RESOLVIDO.**
A vtable está em **0x1802478c0** (`.rdata`, file offset 0x2464c0) —
provado pelo disassembly do despachante (`lea rax, [0x1802478c0]`
+ `mov [rbx], rax` no ramo GazeRedirection). 15 slots:

| Slot | Endereço | Papel |
|---|---|---|
| 0 | 0x18013b790 | Destrutor: repõe a vtable, chama o slot 5, destrói a string +0x160, libera o preset +0x130, chama o destrutor base `FUN_18013b2d0`; se arg2&1, `free(0x1b0)` |
| 1 | 0x180166f00 | Criar efeito: se handle +0x150==0, `FUN_180154e10("GazeRedirection")`; erro → `"Error creating Gaze Redirection effect"` |
| 2 | **0x1801672a0** | **Configurar (o método do roteador)** — ver abaixo |
| 3 | 0x18013cd00 | Aplicar configurações: lê `arg2+0x3c` (EyeSizeSensitivity): -1→3, <2→2, >6→6; grava em +0x1a8; copia byte `arg2+0x40` → +0x1ad; +0x1ac=1 (sujo), +0x10=0 |
| 4 | 0x18013caa0 | Ler configurações: +0x1a8 → `arg2+0x3c`; retorna 0 |
| 5 | 0x180167230 | Liberar efeito: se handle!=0, `FUN_180155000(handle)`; zera +0x150; copia +0x178→+0x180 e +0x160→+0x168; zera +0x190/+0x198/+0x1a0 |
| 6 | 0x180168a60 | Run por quadro: se handle==0 → `"Effect handle is nullptr"`; recebe só `this` |
| 7–8, 11–12 | 0x18000fec0 | stub — retorna 0 |
| 9 | 0x180128680 | Liberar a imagem do nó: `FUN_18011d6f0(nó+0x70)` — resolve `NvCVImage_Dealloc` com preguiça (via loader `FUN_18011c650`) e chama com a imagem em +0x70; retorna 0 |
| 10 | 0x180031770 | Retorna 1 sempre (constante "verdadeiro") |
| 13 | 0x18000ff20 | stub vazio |
| 14 | 0x180129ce0 | Gravar campo: `*(nó+0x14) = *param_2`; retorna 0 |

**O slot 2 — `FUN_1801672a0(this, ctx, preset)` — RESOLVIDO, o
2º argumento é o CUDA stream.** Ordem exata: (1) copia o preset
para o nó+0x130; (2) se o handle é nulo, cria o efeito (slot 1);
(3) se o flag +0x140 != 0, aplica `ModelDir` com a string do nó
(`FUN_1801555b0`) — **o ModelDir É a string do preset que o
roteador passa** (correção da rodada 3); (4) guarda o `ctx` em
nó+0x18 e passa como `NvAR_Parameter_Config_CUDAStream` —
**o "contexto opaco" do roteador é o CUstream**, o 1º qword do
contexto de reconciliação; o `144d80` sempre recebe esse stream como 3º arg (**C80, rodada 55**); (5) `UseCudaGraph`=0 → `Landmarks_Size`=68 →
`EyeSizeSensitivity`=3 → `EnableLookAway` (byte +0x1ad) →
`NvAR_Load` → saídas `OutputGazeVector` (2), `OutputHeadTranslation`
(3), `GazeDirection` (12 bytes). Cada falha tem sua mensagem
(`"Error setting CUDA graph for gazewarp:"`, `"Error setting eye
size sensitivity"`, `"Error setting look away"`, `"Error setting
output gaze vector/head translation/gaze direction"`). **Aberto:**
quem liga o flag +0x140 (nenhum escritor nas funções
descompiladas; candidato `FUN_180169400`, reload — rodada 10).

**A fábrica do nó — `FUN_180142050` + `FUN_18013bbc0` (run 21).**
`FUN_180142050` é um wrapper: camada de saída inválida →
`"Invalid output layer used for node creation"`; senão chama
`FUN_180141e80` (fábrica de fato — run CoreR9b: aloca um contexto
de 0x148 bytes, inicializa com `FUN_18013ed00`, percorre a lista
chamando `FUN_180140410` por elemento; em caso de erro destrói os
nós já criados via destrutor com delete, loga via `FUN_18013c630`
e retorna o erro; em caso de sucesso guarda a config em +0xa0 e
copia os campos para +0x128/+0x130/+0x138 — "constrói tudo ou
desfaz tudo").
`FUN_18013bbc0` cria o nó por `strcmp` do nome — 12 tipos em ordem
fixa: GreenScreen (0x1f0), `NvMaxine_FACE_TRACK` (0x858),
`Upscale` prefixo (0x288), `NvMaxine_NPP_RESIZE` (0x178),
Transfer (0x2f0, com `NvMaxineResize` embutido), `NvMaxine_NPP_BLUR`
(0x480), Denoising (0x220), **`GazeRedirection` (0x1b0, 432 bytes)**,
`NvMaxine_EFFECT_VIGNETTE` (0x358), VideoSuperRes (0x220),
VideoFrameGeneration (0x2d8), `NvMaxine_EFFECT_STUDIO_RELIGHTING`
(0x358). Nome desconhecido → nulo. O construtor do GazeRedirection
grava os padrões: **+0x158 = 68 (Landmarks_Size), +0x1a8 = 3
(EyeSizeSensitivity)** — os números da documentação estão no
construtor, não vêm de config externa.

**Verificação de assinatura — `FUN_18011a920` / `FUN_180118110`
(run 21) — RESOLVIDO.** `FUN_18011a920`: carrega `crypt32.dll`
com preguiça e resolve 9 funções; `CryptQueryObject` +
`CryptMsgGetParam` + `CertFindCertificateInStore`; marca
`*param_2` se o emissor começa com `"NVIDIA "`; checa os OIDs
1.2.840.113549.1.9.6 e 1.3.6.1.4.1.311.3.3.1 com tolerância de
timestamp de +2 s; checa se o **CryptSvc** está rodando (se não
estiver, confia sem verificar); por fim `WinVerifyTrust` com o
GUID `WINTRUST_ACTION_GENERIC_VERIFY_V2`
`{00AAC56B-CD44-11D0-8CC2-00C04FC295EE}`, com fallback em
0x800b010a via `CertGetIssuerCertificateFromStore`.
`FUN_180118110` (quando a assinatura falha): loga `"*** WARNING -
PE SIGNATURE VERIFICATION FAILED !!!"` com o caminho e o código —
e tem um **override por registro**: procura um valor com o nome do
GUID `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}` em HKLM
`SOFTWARE\NVIDIA Corporation\Global` (ou
`SYSTEM\ControlSet001\Services\nvlddmkm`), nas duas visões WOW64;
se existir e for != 0, loga `"*** Signature override detected..."`
e **retorna 1 — a DLL é carregada mesmo sem assinatura válida**.

**`FUN_100ce720` (run 22b, NVI2) — RESOLVIDO linha por linha.**
Correção de atribuição: o endereço existe nos dois binários, mas a
função é do **NVI2.dll** (no Thin é só o rabo de outra função).
É o `DllManager::GetClassObject`: `EnterCriticalSection(this+4)`,
chama `(*this)[0x20]`, chama o ponteiro em `this+0x2c` =
`DllGetClassObject(rclsid, IID_IClassFactory, ppv)`, com o GUID em
0x1043b080 provado byte a byte como
`IID_IClassFactory = {00000001-0000-0000-C000-000000000046}`; erro
→ throw via `FUN_100069d0`.

**3ª interface `{3D3F02A4-A8CA-47A2-A372-DD864925B31C}` — papel
resolvido, nome continua sem nome.** O motor NVI2 a pede por
`QueryInterface` dentro de `CNVCustomPhase::InvokePhase`
(`FUN_1011ea80`, `NVCustomPhase.cpp`, 1.710 bytes) — o trecho em
0x1011ed40–0x1011ed56 confirmado por objdump. A função valida os
args (nulo → throw 0x80004003; tipo != 1 e != 2 → throw
0xe0e00000), loga `"Executing custom phase"` com a ação, e o
caminho de build revela o ambiente deles:
`C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\sw\rel\gpu_drv\installer_core\installer_core_vs2017\NVI2\NVCustomPhase.cpp`.
Busca na internet pelo GUID exato não devolveu nada útil — é uma
interface privada da NVIDIA.

**`FUN_1801a1b40` / `FUN_1801b11a0` (run 21) — RESOLVIDOS.**
`FUN_1801a1b40` é o singleton preguiçoso do contexto do driver
CUDA. `FUN_1801b11a0` chama o **mesmo slot vtable+0x10** de outro
objeto — o slot 2 ("configurar/obter") é um padrão de interface
repetido no código; com flag 0 devolve o valor, com flag 1 tenta
recriar (`FUN_1801b1270`, `FUN_18019f950`/`FUN_1801b1510`,
`FUN_18019feb0`) e valida com `FUN_1801aec40`.

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** Novos itens p/ v0.4: padrão "criar → configurar
→ rodar → liberar" com flag de reaplicar ModelDir; guardar o
contexto de execução no nó (lá o CUDA stream; aqui threads/modo);
clamp 2–6 com padrão 3 no setter (prova de código); validar o
`warp.onnx` antes de carregar com erro com caminho; um erro, uma
mensagem.

### 10.29 Décima rodada — preset é string (não flag), fps só no FaceTrack [registrado como aspect ratio — corrigido na rodada 12, ver §10.31], slot 10 é "sensível à resolução", testador de build, pinning de chaves e os 10 GUIDs [EXE] (rodada 10)

**Nó+0x140 — RESOLVIDO, com correção: é o size da string do
preset.** +0x130 é uma `std::string` MSVC (buffer +0x130, size
+0x140, capacity +0x148). O construtor zera os 3 campos
(capacity=15, buf[0]=0) e o destrutor (slot 0) libera o buffer se
capacity >= 0x10 e zera size/capacity. Quem "escreve" +0x140 é a
cópia do preset dentro do próprio slot 2 (`FUN_1801672a0`); o
teste `param_1[0x28]==0` significa "preset vazio" — vazio pula o
ModelDir, não vazio aplica o ModelDir com a string. **Correção da
rodada 2:** 0x180169400 NÃO é função de recarga — o `.pdata`
prova que está dentro do Run (`FUN_180168a60`, slot 6); é o
trecho que, se o byte sujo +0x1ac != 0, reaplica
`EyeSizeSensitivity` e chama `NvAR_Load`, depois zera +0x1ac.
**+0x14 — RESOLVIDO: é um float, a taxa de quadros (fps),
aplicada SÓ aos nós FaceTrack. [Correção da rodada 12: antes
registrado como proporção largura/altura — os dois qwords do ctx
(+0x18/+0x20) são fps num/den, não largura/altura; ver §10.31.]** `FUN_18014c1b0`
(aplicar presets) chama `FUN_18013cad0(nó,
"NvMaxine_FACE_TRACK")` por nó; só o FaceTrack recebe o slot 14
com a razão `[ctx+0x18]/[ctx+0x20]`; todos recebem os slots 3 e 4.
Os outros `+0x14` do binário são de structs diferentes (chave de
hash-map FNV-1a; descritor de imagem com campos nomeados
`cached_type:` / `new_gpu_mem:` etc.). **Slot 10 — RESOLVIDO (o
papel; o nome exato não está no binário): predicado "nó sensível
à resolução".** Chamado pela vtable (`*0x50`) só nos reconciles
incremental (`FUN_180149230`) e retarget (`FUN_18014b770`),
gated pelo byte 0x40(%rsp); o retorno decide a
(re)inicialização do nó. Logs: `"Initializing post-process node
after output retarget"` e `"Reinitializing resolution-sensitive
node after output retarget | preset="`. Para o GazeWarp retorna 1
sempre — sempre reinicializado após retarget. Os "chamadores
diretos" de `FUN_180031770` em 0x1801b2f14–0x1801b31b5 são
helpers de inicialização estática/CRT (o linker fundiu os
`mov eax,1; ret` — ICF), não chamadores do slot 10. **Setters
vizinhos do slot 3:** 0x18013cd00 é uma fileira de setters
minúsculos (EyeSizeSensitivity; triplo de floats +0x314/+0x318/
+0x31c; byte +0x190; byte +0x440; `xchg` +0x260) — 0x18013cdd0 é
o slot 12 da vtable `NvMaxine_NPP_BLUR` e 0x18013cde0 o slot 12
de `NvMaxine_EFFECT_STUDIO_RELIGHTING`.

**`FUN_180117dd0(build)` — "o Windows tem build >= X?" —
RESOLVIDO (run 24).** Primeiro `VerifyVersionInfoW` com
`VerSetConditionMask(0, VER_BUILDNUMBER, VER_GREATER_EQUAL)`; se
mentir (sem manifesto), fallback lê
`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\CurrentBuildNumber`
via Advapi32 carregado por `GetProcAddress` (`RegOpenKeyExW` /
`RegCloseKey`), exige tipo REG_SZ e converte a string decimal
dígito a dígito (`*10+d`), com cache global. Limiares nos 8 call
sites: 6000 (Vista), 9200 (Win8), 14212, 17130. **O que cada um
destrava (run 25):** 6000 → caminho SetupAPI em `FUN_18011a0d0`
(abaixo disso, erro 0x78); 9200 → sem checagem do CryptSvc no
verificador e 6ª chave fixada só abaixo de 9200; 14212 → carga
verificada de DLLs `nv*` (`FUN_18011a7f0` / `FUN_1801191d0` via
`FUN_18011a0d0`); 17130 → chave do override no driver
(`SYSTEM\ControlSet001\Services\nvlddmkm`, senão
`SOFTWARE\NVIDIA Corporation\Global`), driver via
`nvldumdx.dll` (`FUN_180119820`) e caminho rápido de localização
(`FUN_18011a0d0`).
**`FUN_180118110` (override) — completo (run 25).** Registra o
aviso de falha com nome e erro em hex; monta o GUID
`{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}`, converte com
`StringFromGUID2` (Ole32), abre a chave (tentando acessos
`{0x100, 0x200, 0}`) e **enumera todos os valores com
`RegEnumValueW`** comparando cada nome com a string do GUID; se
achar um valor com esse nome e dado DWORD != 0 → flag global = 1,
`"*** Signature override detected..."` e **retorna 1 (carrega
mesmo sem assinatura)**. **`FUN_180116900` — signingTime —
RESOLVIDO (run 24):** procura o OID `1.2.840.113549.1.9.5`
(signingTime) nos atributos autenticados e o decodifica com
`CryptDecodeObjectEx` (0x10001). **`FUN_1801169c0` — pinning de
chaves — RESOLVIDO (run 24):** 6 tabelas de 270 bytes na pilha,
cada uma um DER `SEQUENCE { INTEGER módulo 2048 bits, INTEGER
65537 }` — chaves públicas RSA fixas da NVIDIA; aceita o buffer
se for `memcmp`-idêntico a uma das 5 chaves (ou à 6ª, só no
Windows pré-8). **Os 10 GUIDs do NVI2 — RESOLVIDOS (o papel de
cada um; os nomes das interfaces continuam sem prova).** Cada
GUID é o IID de uma interface COM de uma classe de ação/fase do
instalador; cada entrada de mapa é `{pIID, pBase={5484B80A-784B-
47E8-B6E8-F0A013C8EFC8}, flags=0x20001}` e tem 3 thunks em
`.text`; seguindo as 2 vtables até o COL/RTTI: `CNVMsiPhase`
(`{6E9CBF32-...}`), `CNVFirewallPhase` (`{06BA1977-...}`),
`CNVAssemblyActionPair` (`{84A97748-...}`),
`CNVGlobalAssemblyCachePhase` (`{0549BEBF-...}`),
`CNVFileActionSizeInfo` (`{F50BEE9D-...}`), `CNVExtension`
(`{7DE104B3-...}` = `IID_INVExtensionSite`), `CNVServiceAction`
(`{BCEE04CF-...}`), `CNVShortcutAction` (`{16C293A6-...}`),
`CNVFileAction` (`{12C8CB56-...}`), `CNVRegistryAction`
(`{04FA5836-...}`), `CNVStandardPropertyAction`
(`{CFDE84A5-...}`). Internet não conhece nenhum deles (prova
negativa). **Ferramentas:** radare2 5.5.0 instalado no fim da
rodada (`/usr/bin/r2`, não usado — o trabalho foi
objdump/Python/Ghidra); Ghidra runs 24–25 (projeto
`ghidra_proj_r10/ghidra_proj24`); lição: reutilizar projeto com
`-process NvBroadcastCore.dll` (o `-import` falha com
"conflicting program file").

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** Novos itens p/ v0.4: fallback em camadas
(DirectML → CPU, como o verificador: API → registro, rápido →
SetupAPI); guardar o caminho do modelo como string com flag
"sujo" que reaplica no próximo quadro; fps entregue ao
FaceTrack (não a todos os nós) — [correção da rodada 12: antes
registrado como aspect ratio — ver §10.31]; recalcular o recorte quando a
resolução da webcam mudar (nó sensível à resolução).

### 10.30 Décima primeira rodada — verificador 100% interpretado, localizadores D3DKMT/SetupAPI, escritor do fps [registrado como aspect ratio — corrigido na rodada 12, ver §10.31] e nomes das interfaces [EXE] (rodada 11)

Relatório completo em
`inspecao-broadcast/INSPECAO_BROADCAST_RODADA11.md`. Ghidra run 26
(projeto reutilizado `ghidra_proj_r10/ghidra_proj24`, EXIT=0, análise
341 s) descompilou os 6 localizadores; run 26b falhou (projeto
`CoreR11b` não existia — em `-process` o projeto tem que existir
antes) e foi refeita como run 26c com o projeto existente `CoreR10`
(8 funções, `~/.cache/bc11/decompiled_r11_ctx.txt`).

**Verificador `FUN_18011a920` — agora 100% interpretado.** Os dois
buracos que faltavam foram fechados na run 26:

- `FUN_180117ab0(caminho)` — decide se o CryptSvc é checado no
  pré-Win8: `VerifyVersionInfoW` (major ≥ 6, minor ≥ 1, build 0 —
  na prática **Win7+**); se o SO for mais velho que Win7 → retorna
  true direto (CryptSvc sempre checado). Se Win7+: compara o
  caminho completo do arquivo (prefixo) com os 3 diretórios de
  sistema via `SHGetFolderPathW` — CSIDL `0x24` (Windows), `0x26`
  (System32), `0x2a` (Program Files). DLL num desses diretórios →
  true; fora → false (e o pré-Win8 pula direto para o
  `WinVerifyTrust`).
- `FUN_1801185b0(dados, tamanho, flag)` — parser DER/ASN.1 recursivo
  escrito à mão: varre TLVs (tag + comprimento, inclusive longo);
  se `param_3 == 0`, procura o OID tag `0x06`, comprimento 11,
  bytes `2b 06 01 04 01 82 37 03 03 01` = **1.3.6.1.4.1.311.3.3.1**
  (carimbo de tempo da Microsoft) e chama a si mesmo com
  `param_3 = 1`; se `param_3 != 0` e a tag é `0x18` (UTCTime), lê
  até 14 dígitos `yyyymmddhhmmss`, aceita fração `.fff` e `Z`
  final, retorna o decimal `yyyymmddhhmmss`.

**Localizadores de diretório (ângulo 1):**

- `FUN_1801164f0` — diretório do driver NVIDIA: carrega `gdi32.dll`
  e resolve `D3DKMTEnumAdapters2` + `D3DKMTQueryAdapterInfo`;
  enumera adaptadores (entrada de 20 bytes, 1º dword = hAdapter),
  filtra por vendor ID `0x10de` (NVIDIA) e hAdapter != 0
  **[correção da rodada 12: não é "índice != 0", é o handle do
  adaptador]**; primeira consulta tipo `0x1f` (31) =
  `KMTQAITYPE_PHYSICALADAPTERDEVICEIDS` (buffer 0x1c = 28 bytes =
  `sizeof(D3DKMT_QUERY_DEVICE_IDS)` exato; VendorID em +4), segunda
  consulta tipo `0x30` (48) = `KMTQAITYPE_QUERYREGISTRY`, buffer
  `0x432` bytes, só prossegue se `*(int*)(buf+0x21c) == 0` (papel
  exato do campo +0x21c não confirmado, só a condição); copia a
  descrição em `buf+0x220` e normaliza o prefixo
  `\SystemRoot\system32\` (21 wchar) para o System32 real via
  `FUN_18011a540`. **[Correção da rodada 12: a rodada 11 havia
  identificado os tipos como `DRIVERCAPS_EXT` (31) e
  `KMD_DRIVER_VERSION` (48) por contagem ingênua da página Learn —
  o enum pula o valor 14; valores explícitos no header do kernel
  Linux (port verbatim do `d3dkmthk.h`) provam 31 =
  `PHYSICALADAPTERDEVICEIDS` e 48 = `QUERYREGISTRY`; e o
  `DRIVERCAPS_EXT` tem só 4 bytes, incompatível com o buffer de 28
  bytes — ver §10.31.]**
- `FUN_18011a540` — `GetSystemDirectoryW` (duas chamadas: tamanho,
  depois preenchimento; falha → NULL).

**SetupAPI e registro (ângulo 2):**

- `FUN_1801161a0` — "há placa NVIDIA de vídeo presente?": carrega
  `Setupapi.dll` (5 funções); `SetupDiGetClassDevsW(0, 0, 0, 6)`
  (`DIGCF_PRESENT | DIGCF_ALLCLASSES`); enumera com
  `SetupDiEnumDeviceInfo` (`SP_DEVINFO_DATA.cbSize = 0x20`) e
  procura na propriedade 2 (`SPDRP_HARDWAREID`, lista multi-sz) as
  substrings `PCI\VEN_10DE&CC_0300` (VGA) e
  `PCI\VEN_10DE&CC_0302` (3D), confirmadas em UTF-16 em
  `DAT_1802ac3c8`. Não é o `isTensorCoreGPU()` (NvAPI, rodada 3) —
  aqui o critério é só presença PCI NVIDIA classe 0300/0302.
- `FUN_180118800` — wrapper de `RegQueryValueExW` (duas chamadas:
  tamanho, depois valor; aloca tamanho+2 para `REG_SZ`/`REG_EXPAND_SZ`
  ou +4 para `REG_MULTI_SZ`); chamado em `FUN_180117dd0` com
  `L"CurrentBuildNumber"` (testador de build do Windows).

**Quem escreve grafo+0x1a0/+0x1a8 — o escritor do fps [registrado
como "aspect ratio" — corrigido na rodada 12, ver §10.31]
(ângulo 4, parcial):** `FUN_180122460` (retarget de resolução) é o
único escritor como número:
`*(ulonglong *)(param_1+0x1a0) = (ulonglong)*(uint *)(param_1+0x114)`,
`*(ulonglong *)(param_1+0x1a8) = (ulonglong)*(uint *)(param_1+0x118)`.
Ele rejeita dimensões inválidas (`param_2+4/+8 == 0` →
`"Resolution retarget rejected invalid dimensions "`, retorno
`0x14`); pula se o grafo não está inicializado
(`"Resolution retarget skipped because local processor is not fully
initialized; old=... new=..."`, retorno 2); copia o pedido
(0x28 bytes) para grafo+0x108 via `FUN_180121d30` (largura
+0x10c, altura +0x110, origem +0x114/+0x118); e fotografa a
resolução nova: `+0x190=+0x10c`, `+0x194=+0x110`,
`+0x198=+0x114` (u32), `+0x19c=+0x118` (u32), `+0x1a0=(u64)+0x114`,
`+0x1a8=(u64)+0x118`; `+0x188=0`, `+0x18c=3`, `+0x1b4=+0x175`.
**O par é guardado duas vezes (32 bits e 64 bits)** — a versão 64
bits vai para o ctx (`local_10d8` em `FUN_180126460`) e é dividida
como double em `FUN_18014c1b0` para o fps do FaceTrack
**[correção da rodada 12: não é aspect ratio — os uints do pedido
+0x0c/+0x10 são fps num/den, resolvido na rodada 12 (§10.31);
`FUN_180122200` devolve o fps como double em grafo+0x230]**.
Os 3 call sites (`0x18012bb32`, `0x18012ce91`, `0x18012ed2d`), nos
três o pedido vem de `FUN_180076bc0` — identificados por função na
rodada 12: `FUN_18012b5b0` (BackgroundSourceSwap),
`FUN_18012cd70` (entrada do retarget de resolução),
`FUN_18012ec50` (rebind da troca de fundo). Descartados como escritores:
`FUN_18001f0a0`/`FUN_180021060` (moves de `std::string` de OUTRO
objeto — configuração com strings em +0x180/+0x198/+0x200) e
`FUN_180137c10` (retarget do **compositor**, `"Compositor
retargeted to <largura>x<altura>"`, realoca pós-processo da CPU em
+0x38/+0x78/+0xb8/+0xf8; o `+0x1a8=0` dele é do compositor).
Achados laterais da run 26c: `FUN_1801377c0` (limpar bitset),
`FUN_180126390` (wrapper de init do grafo — `"Node graph
initialization failed with status "`), `FUN_180128fb0`
(`EffectCombinationUpdate`, `"Previous node manager state cache
not cleared - destroying now"`), `FUN_180136910` (alocação GPU do
pós-processo).

**Nomes das interfaces do NVI2 (ângulo 5 — 8 resolvidos, 3
parciais):** tabela de tipos do `nvi2.tlb` (dword após o nome ==
offset do typeinfo da entrada do GUID) + RTTI do `NVI2.dll`
(scanner corrigido `rtti_nvi2e.py` v3: registro de 28 bytes
`[pTypeDescriptor][offset][0][-1][0][64][pClassDescriptor]`,
validação `base0 == própria classe`; **correção de bug do v2:** o
campo de atributos do `ClassHierarchyDescriptor` (cd+4) não tem
que ser 0 — é 5 para `CNVMsiPhase` — exigir 0 rejeitava todas as
hierarquias verdadeiras; 2.286 registros válidos). Confirmados por
offset exato: `INVFirewallPhase` `{06BA1977-F5EE-4E51-AE44-CA6531D60E70}`,
`INVAssemblyActionPair` `{84A97748-13F3-4BB5-A20F-31709B134F25}`,
`INVGlobalAssemblyCachePhase` `{0549BEBF-6F41-421F-B1F9-E73A4C954F4E}`,
`INVFileActionSizeInfo` `{F50BEE9D-BD7C-4506-9103-B0E3C992ECB4}`,
`INVServiceAction2` `{BCEE04CF-2855-45F1-AAE5-21292B4DF4A6}`,
`INVShortcutAction2` `{16C293A6-9840-461E-8504-7FDFE9BE702C}`,
`INVFileAction5` `{12C8CB56-214A-46E8-9A32-0A30348B7EA1}`,
`INVRegistryAction2` `{04FA5836-C180-4B66-8948-385FFC867A3C}`.
Parciais (diferença sistemática de `0x64` = 1 registro de typeinfo;
tabela de nomes aponta o nome base, RTTI confirma a família, mas a
classe também implementa a variante numerada): `INVMsiPhase`
`{6E9CBF32-000A-4435-96AE-2DD6918F95A6}` (0x2f44 vs 0x2fa8;
implementa `INVMsiPhase2`/`INVMsiPhase`/`INVMsiPhaseDispatch`),
`INVExtension` `{7DE104B3-F612-43D5-99F6-89E4888AC024}` (0x1edc vs
0x1f40; implementa `INVExtension3` via
`IInModDispatchImpl<INVExtension3, IID_INVExtensionSite>`),
`INVStandardPropertyAction` `{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}`
(0x4010 vs 0x3fac). Mapa em `.data`: entradas de 28 bytes
`[0, 0, pIID, pBaseGUID, 0x20001, 0, 0]` — o `pBaseGUID` é o MESMO
nas 11 e aponta para `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}`
(`0x1043b180`), a interface base comum (qual é, ainda não
identificado).
**[Resolvido na rodada 12 — ver §10.31: o GUID base é
`LIBID_NVI2Lib` (o GUID da própria biblioteca de tipos, não um
IID); `IID_INVExtension` = `{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}`
e `IID_INVExtensionSite` = `{7DE104B3-...}` resolvidos;
`IID_INVMsiPhase` = `{F98034A5-FF73-4C28-AB9C-EE71E5C0339F}` e
`IID_INVStandardPropertyAction` =
`{2F673647-C3E1-4588-BD37-02224217F6DE}` resolvidos; os GUIDs da
tabela `{6E9CBF32}` (provável `IID_INVMsiPhase2`, não provado) e
`{CFDE84A5}` (NÃO é o StdProp — variante irmã, não provada)
continuam parciais; o enigma `0x64` resolvido — nome e GUID
pertenciam a interfaces ADJACENTES diferentes.]**

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** A rodada 11 fechou buracos do caminho de
instalação e do grafo; os 8 não mudam (vivem no modelo OTA ou no
PC com RTX).

### 10.31 Décima segunda rodada — pedido de retarget fechado (é fps, não largura/altura), GUID base = LIBID_NVI2Lib, D3DKMT corrigido [EXE] (rodada 12)

Relatório completo em
`inspecao-broadcast/INSPECAO_BROADCAST_RODADA12.md`. Ghidra run 27
(projeto reutilizado `ghidra_proj_r10/ghidra_proj24`, EXIT=0,
`~/.cache/bc12/decompiled_r12.txt`, 1.250 linhas, 6 funções).

**Pedido de retarget — RESOLVIDO.** `FUN_180076bc0` é o construtor
de cópia do pedido (struct de 0x80 bytes): recebe (destino, origem),
copia os campos, aloca a lista interna (`FUN_1801b2e48(0x2d0)`) e
devolve o destino — por isso os 3 call sites do retarget usam o
RETORNO dele como 2º argumento de `FUN_180122460`.
`FUN_180121d30` é a cópia-atribuição do mesmo struct (reusa a cabeça
de lista em vez de alocar de novo); o campo +0x24 NÃO é copiado por
nenhuma das duas. Layout: +0x00 dword (=1), +0x04 largura, +0x08
altura, **+0x0c num fps, +0x10 den fps**, +0x14/+0x18/+0x1c/+0x20
(desconhecido), +0x24 (não copiado), +0x28, +0x30 lista, +0x40
vetor, +0x58/+0x60, +0x68, +0x6c byte, +0x6d byte, +0x70/+0x78.
**CORREÇÃO da rodada 11: +0x0c/+0x10 são fps num/den, NÃO
largura/altura de processamento** — os dois construtores usam o
padrão (30, 1); `FUN_18012b5b0` usa o fps do objeto de mídia
(+0x288/+0x28c) quando é vídeo com fps conhecido, senão (30, 1)
com sobrescrita de objeto+0xc/+0x10. Consequência:
`FUN_180122200` devolve `(double)+0x198 / (double)+0x19c` (0.0 se
zero) — **grafo+0x230 = fps em double** — e o slot 14 do FaceTrack
em `FUN_18014c1b0` recebe o **fps (float)**, não o aspect ratio.
Os 3 call sites identificados por função: `FUN_18012b5b0`
(BackgroundSourceSwap — copia o pedido guardado `param_1+0x80`,
sobrescreve largura/altura/fps, falha → log `"BackgroundSourceSwap |
background producer retarget failed | ..."` e `0xffffe2b1`; o 2º
argumento da chamada em `0x18012bb23` não aparece no decompilado,
mas o desassembly confirma `rdx = rsp+0xf0` = a cópia do pedido
guardado), `FUN_18012cd70` (entrada do retarget de resolução —
rejeita dimensões 0, trava 4 mutexes, chama o retarget, rebind do
fundo via `FUN_18012ec50` se `+0x278 != 0`, espelha
`param_2+0x6c→+0x102`, `+0x70→+0x128`, `+0x78→+0x130`, log
`"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`),
`FUN_18012ec50` (rebind da troca de fundo — retorna 0 se
`+0x718 == 0`; sem dimensões usa o cache `+0x8fc`/`+0x8f8`; se
`+0x3a8 == 0` reproduz a imagem parada em cache, log `"BG
replacement retarget replayed cached still image | size=<w>x<h>"`).
Pensamento do programador: o pedido nunca é montado do zero — é
sempre uma CÓPIA do pedido guardado, com só largura, altura e fps
sobrescritos; resolução e tempo viajam no mesmo struct.

**GUIDs — base RESOLVIDA; Extension RESOLVIDA nos dois; MsiPhase /
StdProp com base RESOLVIDA e GUID da tabela parcial.** Parser da
tabela de nomes do `nvi2.tlb` construído e verificado (768 entradas;
A = offset do typeinfo definidor; B não é offset). Tabela de GUIDs
do `.tlb`: base `0x7ba4`, passo `0x18`, 150 registros. **GUID base
`{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` = `LIBID_NVI2Lib`** (GUID da
própria biblioteca de tipos, não IID) — 3 provas: 1º registro da
tabela com `ti = 0xfffffffe`; pBaseGUID comum nas 63 entradas do
mapa `.data`; RTTI referencia `LIBID_NVI2Lib` nas bases
`IDispatchImpl`. Mapa `.data`: 63 entradas de 28 bytes em raw
`0x5a3f18..0x5a45fc`; pIIDs cobrem os 64 GUIDs da DLL exceto DLL[3]
(o LIBID) e DLL[29] `{CFDE84A5}` (StdProp — não exposto por nenhuma
classe). `IID_INVExtension` = `{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}`
(ti `0x1edc`); `IID_INVExtensionSite` =
`{7DE104B3-F612-43D5-99F6-89E4888AC024}` (ti `0x1f40` + no mapa
`.data`); `IID_INVMsiPhase` = `{F98034A5-FF73-4C28-AB9C-EE71E5C0339F}`
(ti `0x2f44`); `IID_INVStandardPropertyAction` =
`{2F673647-C3E1-4588-BD37-02224217F6DE}` (ti `0x4010`). GUIDs da
tabela ainda parciais: `{6E9CBF32}` (ti `0x2fa8`, só `ppProductCode`;
provável `IID_INVMsiPhase2`, não provado — `INVMsiPhase2` tem
A=`0xffffffff`, B=`0x3ed0`, que não é início de typeinfo) e
`{CFDE84A5}` (ti `0x3fac`, só `ppNewKeyName`; **NÃO é o
StdProp** — variante irmã, não provada). Bônus: `IID_INVExtension2`
= `{83CD21A3-47B2-473B-8F7D-FDD0E86C8478}`, `IID_INVActionPhase` =
`{81D172E2-1412-452C-9DC2-285BD1084CA2}`, `IID_INVStandardAction` =
`{2AC5377C-168B-4E52-8060-F77485ABCBDA}`. **Enigma `0x64` da rodada
11 RESOLVIDO:** nome e GUID pertenciam a interfaces ADJACENTES
diferentes (nome base vs. interface exposta/numerada), não erro do
scanner.

**D3DKMT — tipos CORRIGIDOS; campo +0x21c continua PARCIAL.**
`FUN_1801164f0` relida com registradores conferidos:
`D3DKMTEnumAdapters2` 2 vezes (contagem, depois buffer contagem×
0x14); entrada de 20 bytes, 1º dword = hAdapter (exigido != 0 —
**correção: não é "índice != 0"**). Consulta 1: tipo `0x1f` (31) =
`KMTQAITYPE_PHYSICALADAPTERDEVICEIDS` (header do kernel Linux,
valor explícito 31 — a contagem ingênua da Learn errava em 1
depois do 13 porque o enum pula o 14); buffer 0x1c = 28 bytes =
`sizeof(D3DKMT_QUERY_DEVICE_IDS)` exato (`PhysicalAdapterIndex`
+0, deixado em 0, + `D3DKMT_DEVICE_IDS` 6×u32: VendorID +4,
DeviceID +8, SubVendorID +0xc, SubSystemID +0x10, RevisionID
+0x14, BusType +0x18); teste VendorID == `0x10de`. Consulta 2:
tipo `0x30` (48) = `KMTQAITYPE_QUERYREGISTRY`; buffer 0x432;
1º dword = 2 (seletor de entrada); `*(buf+0x21c) == 0`; string
WCHAR em +0x220 (265 WCHARs) = caminho do driver. Prova extra:
`D3DKMT_DRIVERCAPS_EXT` tem só 4 bytes (página Learn) —
incompatível com o buffer de 28 bytes. **Não identificado:** o
significado do seletor = 2 e o papel exato de +0x21c (hipótese
mais forte: status de saída que tem que ser 0, não provado); o
layout de `D3DKMT_ADAPTERREGISTRYINFO` não está em nenhuma fonte
pública alcançável (Learn só lista o nome; kernel não define a
struct; crate windows não expõe). Próxima tentativa: o
`d3dkmthk.h` atual do WDK.

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** A rodada 12 não tocou nos 8; fechou buracos do
caminho de instalação e do grafo e corrigiu 3 conclusões da rodada
11. **Novo item para a v0.4:** o FaceTrack do Broadcast recebe o
fps, não a proporção — no nosso projeto, o equivalente é registrar
que o slot de "proporção" do FaceTrack carrega na verdade a taxa de
quadros; e o pedido de retarget (resolução + fps juntos) é o modelo
a copiar: guardar a última resolução válida e só sobrescrever
largura/altura/fps a cada retarget.

### 10.32 Décima terceira rodada — .tlb re-parseado (correções), executor de quadros, reconcile com 3 modos nomeados, slot 14 com fps, D3DKMT empírico [EXE] (rodada 13)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA13.md`.

**CORREÇÃO DE BASE: o parse do `.tlb` da rodada 12 estava desalinhado.**
A tabela de nomes era lida de 0xcd04 em vez do início real do segmento
0x9f00, e o TypeInfo de offset 0 em vez da base 0x5f4; só 150 registros
GUID tinham sido lidos. O parse antigo estava deslocado +8 bytes: os
nomes saíam certos, mas o campo "A" era na verdade o hreftype da
próxima entrada. Formato correto (crate `msft-typelib` 0.2.0, docs.rs):
cabeçalho 0x54 bytes, diretório de segmentos 15×16 bytes após a tabela
de offsets; `TypeInfoBase` 0x64 bytes (+0x00 typekind, +0x04 memoffset,
+0x2C guid_offset, +0x34 name_offset, +0x4C cimpltypes, +0x4E cb_size_vft,
+0x54 datatype1); entrada de nome = cabeçalho de 12 bytes `[hreftype]
[next_hash][namelen u8][flags u8][hashcode u16]` + nome com padding a 4
(bytes de padding 0x57 'W'); GUID = 24 bytes `[GUID][hreftype]
[next_hash]`; RefRecord = 16 bytes. Parse correto de `nvi2.tlb`
(168.480 bytes): nrtypeinfos = **300**, varflags 0x41 (SYS_WIN32),
versão 1.2, 1186 nomes, 275 GUIDs (273 hreftypes distintos — a única
"colisão" é hreftype −1 compartilhado pelos 3 GUIDs stdole
{DE77BA63/64/65-517C-11D1-A2DA-0000F8773CE9}). Tipos: 140 Dispatch, 59
Coclass, 40 Interface, 30 Alias, 29 Enum, 1 Record, 1 Union. Toda
interface tem cimpl=1 (só IDispatch herdado) e size=4; as funções no
.tlb são só os métodos próprios (INVExtension 8 + 7 IDispatch = 15
slots de vtable, batendo com a rodada 9).

**As 7 tis "sem nome" — TODAS RESOLVIDAS (Dispatch):** 0x17d4 =
**INVManifestFile4** (1 func: CopyWithOverwrite, memid 30); 0x1838 =
**INVOptionHandler** (2: Option 1, InvokeHandler 2); 0x1900 =
**INVPackageDependency2** (2: Affinity 100 get+put); 0x1c20 =
**INVGlobalConfig2** (1: FindSubPackageConfigFiles 101); 0x1a2c =
**INVKeyValuePair** (7: Item 0, IsTransient 1, Key 2, Monitor 3,
Unmonitor 4); 0x1af4 = **INVList** (14: Item 0, _newEnum −4, Count 1,
ToArray 2, RemoveHead 3, RemoveTail 4, PeekHead 5, PeekTail 6, AddHead 7,
AddTail 8, RemoveAt 9, InsertAt 10, RemoveAll 11); 0x19c8 =
**INVPropertyMap** (11: Item 0, _newEnum −4, IsTransient 1, At 2, Keys 3,
Values 4, Pairs 5, Monitor 6, Unmonitor 7). GUIDs: INVManifestFile4
{55388A72-940C-47A5-ADCC-721B82250F18}, INVOptionHandler
{7580A5D0-2F14-4E43-9DFC-087237A093B7}, INVPackageDependency2
{0A294377-7442-4175-916D-4BE223CD98A5}, INVGlobalConfig2
{655C47FB-B86A-457B-BF83-53B3492C7CCA}, INVKeyValuePair
{8296EE4B-9841-4798-9739-61CAC1CD25AE}, INVList
{16ACD08B-AFC1-4DDE-8FD5-6C5B38B29076}, INVPropertyMap
{CBCC28B0-0207-4A6C-A8FB-67197F22CFA1}. Todas estão no mapa `.data`.

**{6E9CBF32} = INVMsiPhase2 — CONFIRMADO** (ti 0x2fa8, Dispatch, 2
funcs = uma propriedade `Type`, memid 200, get+put). A leitura da
rodada 12 ("único membro ppProductCode") era artefato do parse
desalinhado. INVMsiPhase = MsiFile (101), Properties (102), ProductCode
(103). **Nenhuma coclasse implementa INVMsiPhase2** — exposta só pelo
mapa `.data` (DLL[19], mapa[57]).

**ti 0x3fac = INVStandardPropertyAction — RESOLVIDO** (Dispatch, 4 funcs
= 2 propriedades: `Name` memid 101 get+put, `value` memid 102 get+put).
NÃO é interface de registro: `KeyName`/`ValueName`/`ValueType`/`value`
são de INVRegistryAction (ti 0x3ee4, 8 funcs, 4 propriedades) e
`NewKeyName` de INVRegistryAction2 (ti 0x3f48). A hipótese da rodada 12
("interface de ação de chave de registro") está refutada. GUID
{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}, DLL[29].

**CORREÇÃO: INVExtension3 NÃO é DLL[11].** INVExtension3 = ti 0x283c,
GUID {C49172EF-B760-4255-A159-2280D5F82F23}, Dispatch, 1 func =
propriedade `Module` (memid 9). **DLL[11]
{21433093-63FF-4527-8AB0-033BBB5B8795} = INVPropertyValue** (ti 0x28a0,
Dispatch, 6 funcs: Item 0, IsTransient 1, ChangeItem 2, Monitor 3,
Unmonitor 4). INVExtension2 = ti 0x27d8 {83CD21A3-47B2-473B-8F7D-
FDD0E86C8478} (igual à rodada 12); INVExtension = ti 0x1edc
{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}; INVExtensionSite = ti 0x1f40
{7DE104B3-F612-43D5-99F6-89E4888AC024}.

**DLL[0..63] mapeado.** DLL[0] {7453EDC0-13EE-40A1-8FF-747E4B0B6C4B},
DLL[1] {F8327083-FC47-4560-A264-EFEB1E988A10}, DLL[2]
{A7500C0D-5CD5-48FD-B07B-5FD952298479} — **NÃO estão na tabela GUID do
.tlb** (275 entradas conferidas); estão no mapa `.data` (mapa[19,17,18])
— IIDs expostos para QueryInterface mas declarados só no C++ da DLL,
não no IDL. Identidade ainda desconhecida (candidato: a 3ª interface da
rodada 9). DLL[3] = LIBID_NVI2Lib. DLL[4..63] todos com nome (ex.:
DLL[8] INVInstaller19, DLL[9] INVInstallManager, DLL[19] INVMsiPhase2,
DLL[24] INVExtensionSite, DLL[29] INVStandardPropertyAction, DLL[40]
INVConstraint4, DLL[52] INVStandardPhaseDispatch2, DLL[63]
INVProxyMethod).

**Mapa `.data` da NVI2.dll — 64 slots, não 63** (NVI2.dll é PE32, base
0x10000000; mapa VA 0x105a5d18; raw 0x5a3f18..0x5a4618; entradas de 28
bytes `[d0, d1, pIID, pBase, f5, d6, d7]`): grupo A mapa[0..31] (32) +
terminador mapa[32] = `[0,0,0xffffffff,0,0,0,0]` + grupo B mapa[33..63]
(31). A rodada 12 parou em 63 e perdeu a última: mapa[63] = DLL[29]
INVStandardPropertyAction — **todos os 64 GUIDs da DLL estão cobertos**
(63 como pIID + LIBID como pBase). Depois do mapa: 8 bytes zero, depois
dados do registrador ATL (`VCRegStringValue`, `VCRegNode`,
`VCXmlBuilder`, …). Toda entrada: pBase = LIBID, f5 = 0x20001,
d0=d1=d6=d7=0 — **exceto mapa[33] (INVRejectTest, primeiro do grupo B):
d0=3, d1=15** (significado desconhecido; não é a contagem do grupo B
— 31 entradas; nem a contagem de coclasses — INVRejectTest é
implementado por 10 coclasses NVRejectTest*). **O mapa VA 0x105a5d18
tem ZERO referências de código** (busca de bytes no arquivo inteiro);
DLL[0,1,2] também só aparecem no mapa. O mapa é alcançado
indiretamente (objeto de módulo ATL / class factory), coerente com o
`InternalQueryInterface` do ATL. A LIBID é copiada para um global do
módulo ATL no init da DLL (0x10001080: `movups 0x1043b180,%xmm0` em
0x100010ed → `movups %xmm0,0x105e97ec`) — confirma o papel de pBase
(o IDispatchImpl carrega o typelib pela LIBID do módulo).

**59 coclasses NV* → interfaces resolvidas** (cadeias RefTable).
Padrão do programador: **toda coclasse de fase implementa os mesmos 4
ajudantes — INVConditionCheckHelper (0x2d50), INVValidationPhase
(0x445c), INVCloseInstallActionPhase (0x2b5c), INVActionText (0x5a3c) —
mais a sua interface de fase.** Exemplos: NVMsiPhase = INVMsiPhase + 4
ajudantes (NÃO INVMsiPhase2); NVPackage = INVPackage + INVPackage2..10
(cimpl=10 — INVPackage11..15 existem no .tlb mas nenhuma coclasse as
implementa); NVCustomPhase = INVCustomPhase + ajudantes +
INVConditionCheckHelper; NVInstallManager = INVInstallManager +
INVInstallerTest; 10 NVRejectTest* = só INVRejectTest;
NVStandardPropertyAction = só INVStandardPropertyAction.

**FUN_1801286a0 = "Process Next frame" — RESOLVIDO** (Ghidra run CoreR13,
`decompiled_r13.txt` linhas 1–366). Tira um quadro da fila
(`FUN_1801322e0`, fila em +0x50, timeout 300; fila nula → "Queue manager
is null in Process Next frame", 0x22; fila vazia → "The frame queue is
empty.", só a cada 100 vezes); roda o grafo (`FUN_180144520`, node
manager em +0x58; nulo → "Node manager is null in Process Next frame";
falha → "Error running node graph", 0x10); mede a latência
(QueryPerformanceCounter/Frequency; amostra via `FUN_180173e40`,
"Video Frame Local"); média móvel no ring buffer em +0x218 (contagem
+0x230, soma +0x238, contador +0x1b8); limiar = (DAT_180232058 / fps) ×
1,1 (constante em 0x180245be0); dispara o evento 25
("video-effects-quality-drop-lowend-GPU") quando média > limiar **E**
mais de **60 s** desde a última notificação (+0x248), via callback em
+0x240 `(0x19, 0, &evento, 0x30)`, com o log "Sending high effect
latency notification (VIDEO, event 25) | average frame latency = X ms
exceeds threshold Y ms (frame budget Z ms + 10%) | fps = F, window = N
frames, frame = M". **CORREÇÃO da rodada 3: o cooldown é 60 s, não
">120 s".** No fim copia o bloco de 48 bytes +0x188..0x1b7 para a saída
(descritor de 80 bytes), incrementa +0x1b8, sincroniza o stream CUDA se
+0x1c0 != 0.

**FUN_180122200 — exatamente 2 call sites** (0x180122670 no retarget
FUN_180122460; 0x180128a14 em FUN_1801286a0). Retorna o fps como double
(num/den de +0x198/+0x19c). **CORREÇÃO da rodada 12: não escreve
grafo+0x230.**

**FUN_180122370 — 4 call sites** (BackgroundSourceSwap ×2, FUN_18012caa0,
FUN_18012ec50). Se +0x50 == 0 retorna 0x22, senão `FUN_180132ec0()`. No
BackgroundSourceSwap é o **portão de enfileirar o primeiro quadro**
((grafo+0x618, &struct80, 1); falha → "BackgroundSourceSwap | first
frame queue failed | generation=<grafo+0x2a8> status=<eax>").

**FUN_1801286a0 — 7 call sites:** BackgroundSourceSwap; FUN_18012d180;
FUN_18012d360 (×2 — uma com grafo+0x3b8, outra com +0x618); FUN_18012df60;
FUN_18012e750; FUN_18012ec50. Seis passam grafo+0x618, uma passa
grafo+0x3b8 (segundo sub-objeto processador). As 4 funções do meio
(0x18012d180, 0x18012d360, 0x18012df60, 0x18012e750) seguem sem nome.

**FUN_18014c1b0 = reconcile por hash FNV-1a — RESOLVIDO, 4 call sites,**
todos (node_manager, &bloco48, hash_owner=grafo+0x60): FUN_180129510
(atualizar parâmetros — "Setting effect parameters for N effects"),
FUN_180146450 (init total), FUN_180149230 (reconfigurar), FUN_18014b770
(retarget). Para cada nó no bucket do node manager que casa com
nome+config do bloco: se o nome é "NvMaxine_FACE_TRACK" e fps den != 0
→ chama o **slot 14 da vtable (0x70) com o fps float =
(double)bloco+0x18 / (double)bloco+0x20**; depois os slots 0x18 e 0x20
(configurar/aplicar). Segunda fase sobre a lista em param_1+0xb0
(pós-processamento): contagem de presets divergente → log "Post process
parameter preset co..." e retorno −1; senão, por id u32 (pulando 0x16),
busca no hash de param_3 e chama slots 0x18/0x20.

**Slot 14 do FaceTrack — RESOLVIDO o que faz com o fps:** recebe o fps
como float e o **guarda no nó em +0x14** (implementação do slot 14,
rodada 9). O fps depois é usado pelo Run (slot 6). A nota de plano da
rodada 12 estava mal associada: FUN_18014c1b0 **não é** o slot 14 — é a
função de reconcile que **chama** o slot 14. Correção de leitura: o
Ghidra mostrou o 1º argumento de FUN_18014c1b0 como "local_58" em
FUN_180146450/FUN_180149230; o disassembly prova rcx = param_1 (node
manager), rdx = &bloco48, r8 = 3º argumento.

**Orquestrador FUN_180126460 (0x180126460..0x180128380) — RESOLVIDO:**
despacha os 3 modos de remontar o grafo (rodada 6) com (node_manager =
grafo+0x58, &bloco48 de grafo+0x188, hash_owner = grafo+0x60): flag != 0
→ **FUN_18014b770 = retarget** ("Failed to retarget Node Manager",
"Could not retarget node graph buffers", `FUN_180149c80` por grafo);
senão, se a lista em 0x400(%rbp) != NULL → **FUN_180149230 =
reconfigurar/incremental** ("Failed to reconfigure Node Manager",
"Could not initialize newly created [node graph]", só os grafos novos);
senão → **FUN_180146450 = init total** ("Failed to initialize Node
Manager", "Could not initialize node graphs", `FUN_1801453e0` por grafo
da lista em +0xc0 + pós-processamento em +0xb0 + `FUN_18014d110`).
Pensamento do programador: todo reconcile começa por FUN_18014c1b0
(reaplicar os parâmetros aos nós existentes, com o fps para o
FaceTrack) e só depois decide o modo. Um portão, três caminhos.

**Campos do pedido (ângulo 2):** bloco ativo de 48 bytes (grafo+0x188):
+0x00=0, +0x04=3, +0x08 largura, +0x0c altura, +0x10 fps num u32, +0x14
fps den u32, +0x18 fps num u64, +0x20 fps den u64, +0x28 ?, +0x2c byte
(de grafo+0x175). Pedido guardado (grafo+0x108, 0x80 bytes): +0x00 dword
(=1; 0 impede o retarget do compositor), +0x04 largura, +0x08 altura,
+0x0c fps num, +0x10 fps den, +0x14/+0x18 comparados no retarget (e
contra largura/altura em bVar5 — hipótese: segundo par largura/altura,
p.ex. resolução de origem; NÃO confirmado), +0x1c/+0x20 ?, +0x24 NÃO
copiado por nenhum copiador, +0x28 ?, +0x30 cabeça de lista, +0x40
vetor, +0x58/+0x60 ?, +0x68 ?, +0x6c/+0x6d bytes, +0x70/+0x78 ?.
**Quem lê grafo+0x230:** Process Next frame lê o +0x230 **do sub-objeto
que recebe** (grafo+0x848 ou grafo+0x5e8); o +0x230 **do grafo em si** é
escrito pelo retarget (fps×5) mas nenhum leitor foi encontrado — nenhum
call site passa o grafo em si.

**D3DKMT_ADAPTERREGISTRYINFO — layout empírico (ângulo 3, parcial).**
Imports confirmados pelas strings em VA: `gdi32.dll` (UTF-16 em
0x1802438a0), `D3DKMTEnumAdapters2` (0x1802438b8),
`D3DKMTQueryAdapterInfo` (0x1802438d0), prefixo L"\SystemRoot\system32\"
(UTF-16, 21 WCHARs, 0x1802438e8). Consulta 1: Type=31, buffer 28 bytes
(LocalAlloc LMEM_ZEROINIT) = `D3DKMT_QUERY_DEVICE_IDS`
(PhysicalAdapterIndex +0, VendorID +4 == 0x10de). Consulta 2: Type=48,
buffer 0x432 bytes; buffer[0]=2 (seletor de entrada); buffer+0x21c tem
que ser 0 (status de saída — **provado agora**: `cmp %ebx,0x21c(%rax);
jne` caminho de falha); string WCHAR em +0x220 (máx. 265 WCHARs) =
caminho do driver em forma NT. Depois: copia o caminho para o buffer de
saída; se começa com "\SystemRoot\system32\" → remonta como
`GetSystemDirectoryW()` + ("\" se preciso) + (caminho+21 WCHARs).
**Propósito: localizar o arquivo do driver no disco para o verificador
de assinatura (rodadas 10/11).** O que diz o WDK atual (Learn, lido
2026-12-04): a ordem do enum dá 30=PHYSICALADAPTERDEVICEIDS,
31=DRIVERCAPS_EXT, 47=QUERYREGISTRY, 48=KMD_DRIVER_VERSION;
`D3DKMT_ADAPTERREGISTRYINFO` = 4×WCHAR[MAX_PATH] (2080 bytes); a nota de
QUERYREGISTRY diz que o private data é a struct "where the last field
is actually variable-sized by the caller". **DIVERGÊNCIA honesta (+1):**
o código usa 31 e 48 — exatamente +1 em relação à ordem atual do Learn
nos dois casos. As identidades são provadas pela **forma dos buffers**,
então Type 31 = PHYSICALADAPTERDEVICEIDS e Type 48 = QUERYREGISTRY **no
header com que este binário foi construído**; a lista atual do Learn
está deslocada em 1. A struct de 4 strings (0x820) **não bate** com o
layout observado (0x432); os bytes do meio +0x04..0x21b nunca são lidos
por este código — significado desconhecido a partir deste binário.
**Faltam os nomes dos campos no `d3dkmthk.h` real.**

**CORREÇÃO (14ª rodada, ver §10.33): a "divergência +1" acima NÃO
existe.** Dois headers reais (UAPI do Linux + winapi-rs 0.3.7, do
Win10 SDK) confirmam que o enum é 30=`PHYSICALADAPTERCOUNT`,
31=`PHYSICALADAPTERDEVICEIDS`, 47=`GET_DEVICE_VIDPN_OWNERSHIP_INFO`,
48=`QUERYREGISTRY`, 49=`KMD_DRIVER_VERSION` — o binário (31 e 48)
está certo pelo header real; a leitura do Learn na rodada 12 é que
omitira `PHYSICALADAPTERCOUNT`=30. O struct `D3DKMT_QUERYREGISTRY`
não existe em header público alcançável; o layout empírico
(+0x00=2, +0x21c=0, +0x220 caminho WCHAR) continua valendo, com os
nomes dos campos do meio como inferência.

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais, 0
desconhecidos).** A rodada 13 não tocou nos 8; fechou GUIDs, executor,
reconcile, slot 14 e o layout empírico do D3DKMT, e corrigiu 4 conclusões
(cooldown 60 s, FUN_180122200 não escreve +0x230, FUN_18014c1b0 não é o
slot 14, INVExtension3 não é DLL[11]). **Novo item para a v0.4:** o
aviso de latência alta usa cooldown de **60 s** entre avisos (não
120 s); e o padrão "reconcile sempre reaplica os parâmetros antes de
decidir o modo" (init total / só os novos / retarget de buffers) é o
modelo a copiar para recarregar o nosso grafo.

### 10.33 Décima quarta rodada — fila, orquestrador, loops FG/BG, D3DKMT fechado, parciais 2/3/4 [EXE]+[NET] (rodada 14)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA14.md`.

**Run Ghidra CoreR14:** projeto `~/workspace/ghidra_proj_r14/ghidra_proj29`,
script `DecompileAddrsR4` (reutilizado da rodada 13),
`~/.cache/bc14/decompiled_r14.txt` (2.146 linhas), exit=0 (~325 s).
1ª tentativa FALHOU (exit=1 em 21 s): `analyzeHeadless` exige que o
diretório do projeto exista — lição da rodada 3 reaplicada
(`mkdir -p "$P/ghidra_proj29"`).

**FUN_180132ec0 = `QueueManager::Push` [EXE].** Assinatura
`(fila, descritor80, esperar)`. Ring buffer: capacidade +0x00, mutex
+0x08, base do buffer +0x130, leitura +0x148, escrita +0x14c,
contagens +0x150/+0x154, slot 0x50 = 80 bytes (descritor do quadro).
Cheia + `esperar==0`: **descarta o quadro mais antigo**, log
`"Dropping frame: "`. Cheia + `esperar!=0`: **espera até 300 ms**
(300.000.000 ns, mesma conversão ns de `QueryPerformanceCounter` do
`Process Next frame`); se expirar, log
`"Localprocessing frame push timeout occurred."` e retorna 5. Cada
push faz transferência **BGRA→BGR** (NvCV); falha loga
`"QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status="`
e retorna 0x14 (20). Sucesso: contagens++, escrita = (escrita+1) %
capacidade, notifica a condition variable. Retornos: 0 ok, 5 timeout,
0x14 falha de transferência. `FUN_180122370` (rodada 13) é o portão:
fila em sub+0x50 == 0 → 0x22; senão Push com `esperar=1` — o
**primeiro quadro espera, não descarta**.

**FUN_180126460 = orquestrador `NodeGraphRetention`, inteiro [EXE].**
`(grafo, retarget?)`. Mede tempo com `QueryPerformanceCounter` (log
`elapsedMs`). Se pedido+0x00 == 0, atualiza o compositor com o bloco
ativo (`FUN_180136910`/`FUN_1801377c0`). `FUN_180123c50` converte os
parâmetros de efeito (falha → `"Failed to convert effect parameters
while initializing node graph, status="`). Se o node manager (+0x58)
é nulo, aloca 0x1068 bytes e constrói (`FUN_18013ee20`);
`FUN_180143190` monta a cadeia de efeitos (falha → `"Node graph
creation failed with error "` + destrói o manager). **Despacho
confirmado no decompilado:** `param_2==0` e manager era nulo →
**`FUN_180146450` (fresh)**; `param_2==0` e manager existia →
**`FUN_180149230` (incremental)**; `param_2!=0` →
**`FUN_18014b770` (retarget)** — os 3 com
`(manager, &bloco48, grafo+0x60)`. Depois: `FUN_18013f850` aplica o
estado interno em cache (falha → `"Failed to apply cached internal
state with status "` + destrói o manager) e loga
`"NodeGraphRetention | reconcile done | mode=fresh|incremental|
resolution-retarget requestedPresets=… missingPresets=…
effectMapSize=… vsrEnabled=… postProcessInit=… postProcessDeactivate=…
fgxEnabled=… fgxMultiplier=… elapsedMs=…"`. O ramo `else` (VSR) cuida
do grafo de pós-processamento (`"VSR post-process output size |
requested="`, `"Post-processing node graph creation failed with error "`,
`"Failed to destroy stale node graph with error "`).
**Pensamento do programador:** um portão, três caminhos — e tudo é
logado com o modo e os contadores. O reconcile SEMPRE reaplica os
parâmetros nos nós existentes antes de decidir o modo
(`FUN_18014c1b0` dentro de cada modo, rodada 13).

**FUN_18012d180 = `BG Start Streaming` (loop do fundo) [EXE].** Log
`"Failed to set HPCtx in BG Start Streaming"`. Loop enquanto +0x278
(streaming) != 0 e +0x27a (parar) == 0. A cada volta monta o descritor
de 48 bytes com resolução/fps de grafo+0x84..+0x90 (`+0x00=0, +0x04=3`,
`local_c8 = 0x300000000`), trava o mutex +0x1d8, chama `Process Next
frame` no **sub-objeto +0x618 (BG)**, destrava; se retorna 0 e +0x3a8
== 0, encerra. É a thread que alimenta o grafo do fundo ao vivo.

**FUN_18012d360 = `FG Start Streaming` (loop da frente) [EXE].** Log
`"Failed to set HPCtx in FG Start Streaming"`. Loop
`do…while (*(grafo+0x100) != 0)` (flag FG). A cada quadro FG:
descritor de grafo+0x04..+0x10, trava mutex +0x138, `Process Next
frame` no **sub-objeto +0x3b8 (FG)**. Depois o **catch-up do BG**: se
+0x904, +0x278 e +0x3a8 ligados, calcula o alvo
`lVar6 = (918 × 908 × fps_den) / (910 × fps_num)` e chama `Process
Next frame` no **+0x618 (BG)** com descritor zerado até
`*(grafo+0x920)` (`current_bg_idx_pull_`) alcançar o alvo; a cada
sucesso +0x920++; 100 falhas seguidas → log `"BG pull stalled:
current_bg_idx_pull_=X target=Y last_status=Z; abandoning catch-up
for this FG frame"`. Depois pós-processamento (`FUN_180125670`,
`"post-process-execute"` / `FUN_180134a10`, `"post-process-transfer"`)
e entrega do quadro pronto pelo callback em +0x128
`(buffer, largura×altura×4, timestamp)`; se falhar, callback com
`(0, 0, status)`. Callback por quadro em +0x130 se +0x6d != 0.
**O grafo tem DOIS processadores:** FG em +0x3b8 e BG em +0x618, cada
um com sua fila (+0x50), manager (+0x58), ring (+0x218), janela
(+0x230), soma (+0x238) e contador (+0x1b8); o loop FG puxa o BG para
não deixar o fundo atrasar.

**FUN_18012df60 = `BG Stop Streaming` (parada do fundo) [EXE].** Se
+0x27a estava ligado, escreve o status em +0x2b0: byte=4, código
**0xffffe2af (−7505)**, geração de +0x2a8, byte de +0x27b, e acorda a
condition +0x2c8. Zera +0x27a/+0x27b/+0x280/+0x288, copia +0x290→
+0x298. Se `FUN_180128450(+0x618)` diz que há quadro pendente, roda
`Process Next frame` uma última vez no +0x618 (dreno). Zera +0x278 e
+0x279. Dá join na thread BG (handle +0x118, id +0x120; aborta se for
a própria thread). Se +0x718: `FUN_180122eb0(+0x618)` (limpa a fila
BG). Se +0x880: `FUN_18011d780()` e zera. Depois percorre a lista de
entradas de 0x2c0 bytes (a mesma de `BackgroundSourceSwap`) e, na
entrada tipo 2, copia +0x2a0/+0x2a4 para grafo+0x8c/+0x90 **e**
+0x908/+0x910 (numerador/denominador do catch-up BG/FG), zera
+0x918, põe +0x920 = −1 e liga +0x279. **É aqui que a resolução do
fundo nasce: da entrada tipo 2 da lista de fontes.**

**FUN_18012e750 = `BackgroundSourceSwap` — prepare [EXE].** Retornos:
0xffffffd7 (−41) se param_3 == 0; 0xffffffd8 (−40) se não há entrada
tipo 2 ou processador é `"offline pull-mode"`; 0xffffe2ab (−7509) se
`"structural reconcile required | reason=processor-idle"` (FG não
streaming/inicializado ou BG não inicializado, com
`foregroundStreaming/foregroundInitialized/backgroundInitialized/
media=image|video`); 0xffffe2aa (−7510) se `"another swap is
pending"`; 0 ok. No sucesso: copia o pedido (`FUN_180121d30`
grafo+0x310 ← grafo+0x80), copia flags (+0x390=+0x3a8, +0x391=+0x278,
+0x392=+0x279) e razão (+0x398=+0x908, +0x3a0=+0x910), põe +0x27b =
mídia-é-vídeo, copia 4 ints da entrada (+0xa6..+0xa9 → +0x280..+0x28c),
`FUN_180077b30(+0x290, lista)`, zera +0x27c/+0x279, liga +0x27a=1
(troca pendente), **incrementa a geração em +0x2a8** (0 vira 1),
escreve o status (+0x2b0=1, +0x2b4=0xffffe2aa, +0x2b8=geração,
+0x2c0=+0x27b), acorda +0x2c8, drena um quadro no +0x618, dá join na
thread BG, escreve `*param_3 = geração` e loga
`"BackgroundSourceSwap | prepared | generation=N media=image|video"`.
Família de erros 0xffffe2xx: −7503 (retarget), −7505 (stop), −7509
(reconcile), −7510 (swap pendente). O executor da troca (que enfileira
o primeiro quadro via `FUN_180122370`) é `FUN_18012b5b0` — não
descompilado nesta rodada.

**FUN_18014d110 = executor (revisado linha por linha, run 7) [EXE].**
Valida os nós da lista +0xc0; acha o nó resize
(`"NvMaxine_NPP_RESIZE"`); monta a tabela ordenada de estágios
**(id, nome)**: {6 Denoising}, {12 Transfer}, {7 GazeRedirection}, {1
NvMaxine_FACE_TRACK}, {19 STUDIO_RELIGHTING}, {0 GreenScreen}, {2
NvMaxine_NPP_BLUR} — cada id é buscado no mapa +0xd0 pelo **hash
FNV-1a** dos 4 bytes do id (base 0xcbf29ce484222325, primo
0x100000001b3), casa por nome e entra na lista de execução; flags
FaceTrack presente / Relighting presente. Depois **amarra a cadeia**:
saída do nó anterior (+0x58) vira entrada do próximo (+0x50),
+0x13 = 1 (amarrado); casos especiais: se há resize e o nó é
GreenScreen, sem FaceTrack a máscara vem do buffer de entrada e
resize+0x11 = 0, com FaceTrack resize+0x11 = 1; Denoising/Gaze com
FaceTrack presente passam por `FUN_18014cad0`; **máscara AIGS**: Blur
e Relighting recebem a máscara do GreenScreen via slot +0x58 e
habilitam via slot +0x60 (=1); se a máscara é nula, loga **"AIGS
mask is invalid"** e continua. Erro → `FUN_18013f3f0` + retorno do
código.

**FUN_1801453e0 = init de um grafo (revisado linha por linha, run 8)
[EXE].** `(node_manager, descritor_do_grafo)`; só roda se o descritor
é o grafo de pós-processamento (`param_2 == manager+0xb0`). Para cada
amarração (entradas de 0x18 bytes): nó+0x11 = 1, +0x13 = 0, +0x50 =
saída anterior, +0x58 = próxima entrada; nó ainda não inicializado →
trava o mutex global DAT_1802c4990, chama o **roteador
FUN_180144d80(manager, nó, *descritor)**; falha → nó+0x50 = nó+0x58
= 0 e log `"Failed to initialize node <nome>"`. Logs: `"Post process
graph binding is in..."` / `"Post process graph binding count..."`.
Erro de contagem → −1. Segunda volta (vetor simples de nós): último
nó → saída = descritor+0x14; demais → saída = descritor+4; roteador
com 3 args (**C80, rodada 55**). Erros: −6 / −12 (−0xc).

**FUN_180149c80 = retarget de um grafo (revisado linha por linha, run
8) [EXE].** `(node_manager, descritor)`. Nulo → −12; saída nula → −6.
Compara as dimensões guardadas (descritor+0x25..0x27) com o alvo
(descritor+0x14); se mudou, loga `"Retargeted" … "retained-graph"` e
atualiza as dimensões. Por nó de pós-processo: slot +0x48 = reset do
estado (falha → `"Could not reset post-process node state while
retargeting"`); se as dimensões mudaram, slot +0x50 = retarget dos
buffers; se falhar, log `"Initializing post-process node after output
retarget"` e **destrói (slot +0x28) e recria (slot +0x08)** o nó —
falhas → `"Could not destroy/recreate post-process node while
retargeting"`.

**Ângulo 2 — quem lê/escreve grafo+0x230 e grafo+0x848: PARCIAL, com
correção de método [EXE].** A varredura por offset sozinho mistura
objetos diferentes. +0x848 aparece em vários structs grandes que NÃO
são o grafo: em `FUN_180161990`, +0x848 é um **nível discreto 0/1/2/3**
calculado de um float por limiares (constantes em 0x180249a60/64/68),
com floats em +0x84c/+0x850 — um quantizador de nível, não contador;
em `FUN_1800cc710`, o padrão `(0x840−1) & 0x848` indexando elementos
de 8 bytes é um **índice de ring buffer** (base +0x838, tamanho
+0x840, índice +0x848, restantes +0x850) — incompatível com o layout
vetor-do-`Process Next frame`. Cada função precisa da prova de que o
registrador-base é o grafo. Sem essa prova, o acesso NÃO conta.
**Provado para o grafo:** o campo existe e é a **janela da média
móvel do processador BG**: grafo+0x830 = início do vetor (+0x218 do
sub-objeto), +0x838 = fim (+0x220), +0x840 = capacidade (+0x228),
**+0x848 = tamanho da janela (+0x230)**, +0x850 = soma (+0x238).
`Process Next frame` (re-verificado no `bc13/decompiled_r13.txt`,
linhas 193–206) lê +0x230 como contagem/limite (`!= 0`), soma a
latência do quadro em +0x238 (double) e calcula `(fim−início)/8` =
nº de amostras; o contador de quadros +0x1b8 é incrementado no fim
(+1 por quadro). **Escritores do +0x230 do grafo em si (janela):** o
retarget escreve fps×5 (5 s de quadros: 150 a 30 fps) e redimensiona
o vetor em +0x218. **Escritores do +0x848 (janela do BG):** os
construtores `FUN_180020aa0` (escreve **15** — janela padrão de 15
quadros = 0,5 s a 30 fps) e `FUN_180076840` (escreve 0), ambos
chamados de `FUN_18001f0a0` (área do construtor de cópia/moção do
grafo); `FUN_180021060` **copia 16 bytes em +0x230** (janela + soma)
de um objeto para outro (`movups`). **Leitor do +0x848 com base
provada:** `FUN_180160ed0` — `%rbx` = 1º argumento
(`mov %rcx,%rbx`), lê +0x50 (fila) e +0x58 (node manager), os mesmos
offsets que `Process Next frame` usa no sub-objeto; 4 leituras de
+0x848 (incl. bytes +0x848..+0x84b). **Não resolvido (fica para a
rodada 15):** as funções de entrada de thread `FUN_1800cc710` /
`FUN_1800cac10` (escolhidas por flag +0x154 em `FUN_1800d5120`, que
cria a thread com `call 0x1801df1f8`) — o argumento passado à thread
ainda não foi provado ser o grafo, e o padrão de índice de ring em
+0x838..+0x850 contradiz o layout vetor. Idem `FUN_180139a30` /
`FUN_18013d790` (escrevem +0x848; base com o mesmo fingerprint de
objeto grande, sem prova) e `FUN_1800774e0` (destrutor; escreve
+0x848). Próximo passo: descompilar `FUN_180160ed0` por inteiro +
provar o argumento da thread em `FUN_1800d5120`. Varredura salva em
`~/.cache/bc14/offsets2.txt` (63 acessos); script
`~/.cache/bc14/scan_offsets2.py`.

**Ângulo 3 — d3dkmthk.h real: enum CONFIRMADO, divergência "+1"
REFUTADA [EXE]+[NET].** Fontes: (a) patch do kernel Linux (spinics,
"[RFC PATCH 1/4] gpu: dxgkrnl: core code") que traz
`include/uapi/misc/d3dkmthk.h` com 1.945 linhas — o próprio autor diz
que o header foi "portado do header do Windows de uma vez" e que é
interface binária que "não pode ser mudada, porque tem que ser
binariamente compatível com o modelo de gráficos do Windows"; (b)
crate winapi-rs 0.3.7, arquivo `src/km/d3dkmthk.rs` (espelho Chromium,
blob 9ac551cee7d95e8078e91ea15679d0096681507c) — portado à mão a partir
do Windows 10 SDK. Os dois concordam exatamente:
`KMTQAITYPE_PHYSICALADAPTERCOUNT = 30`,
`PHYSICALADAPTERDEVICEIDS = 31`, `DRIVERCAPS_EXT = 32`,
`GET_DEVICE_VIDPN_OWNERSHIP_INFO = 47`, `QUERYREGISTRY = 48`,
`KMD_DRIVER_VERSION = 49`, `ADAPTERREGISTRYINFO = 8`,
`ADAPTERREGISTRYINFO_RENDER = 54` (o enum pula o valor 14:
DRIVERVERSION=13, ADAPTERTYPE=15). **CORREÇÃO da rodada 13:** NÃO há
divergência "+1" entre o binário e o header real. O Type 31 usado
pelo Core é `PHYSICALADAPTERDEVICEIDS` e o Type 48 é
`QUERYREGISTRY`, exatamente como o header manda. O que estava errado
era a leitura da página Learn na rodada 12: ela omitia o enumerador
`PHYSICALADAPTERCOUNT = 30`, e isso deslocou todos os valores
seguintes em −1 naquela leitura (30/47 em vez de 31/48). **Query 1
(Type 31) — fechada:** buffer de 28 bytes =
`D3DKMT_QUERY_DEVICE_IDS`, VendorID em +4 == 0x10de. **Query 2
(Type 48) — layout empírico completo, nomes dos campos INFERIDOS
(não provados por header):** buffer de 0x432 bytes; +0x00 = 2
(seletor de entrada); +0x21c tem que ser 0 (status de saída); string
WCHAR em +0x220 com no máximo 265 WCHARs (0x220 + 0x212 = 0x432
exato) = caminho do driver em forma NT. Reconstrução aritmética:
+0x00 QueryType (2 = pedido do caminho da imagem do driver), +0x04
QueryFlags, +0x08 ValueName[260] (520 bytes → 0x210),
+0x210/+0x214/+0x218 três UINTs, +0x21c Status, +0x220 OutputString.
O struct `D3DKMT_QUERYREGISTRY` **não existe em nenhum header
público alcançável** — não está no port UAPI (só o valor do enum),
não está no winapi-rs 0.3.7 (só o enum), não está no ReactOS, não
está documentado no Learn (a página `D3DKMT_ADAPTERREGISTRYINFO`
descreve outra coisa: 4×WCHAR[MAX_PATH], 0x820 bytes — incompatível
com o buffer 0x432 observado; são structs diferentes:
`ADAPTERREGISTRYINFO` é o tipo 8, `QUERYREGISTRY` é o tipo 48). Os
bytes +0x04..+0x21b nunca são lidos por este código — o nome de cada
campo do meio segue desconhecido a partir deste binário. **Ângulo 3
= FECHADO no que o binário + headers reais provam; o resto fica como
inferência registrada, não como fato.**

**Parciais 2, 3 e 4 — prioridade do Tonny (ordem 2026-12-04 11:04 -03)
[EXE]+[NET].** Primeiro 2, 3 e 4; o 1 (pesos) só depois da estrutura
completa, com o tempo; o 5 (latência no PC dele) só testando, com
toda a informação primeiro.

- **Executável — inventário NvAR completo (15 strings, igual à 5ª
  rodada):** Config: `CUDAStream`, `EnableLookAway`,
  `EyeSizeSensitivity`, `Landmarks_Size`, `ModelDir`, **`Temporal`**,
  `UseCudaGraph`; Entrada: `Height`, `Image`, `Width`; Saída:
  `BoundingBoxes`, `GazeDirection`, `Image`, `OutputGazeVector`,
  `OutputHeadTranslation`.
- **`Temporal` = 1 é da DETECÇÃO DE ROSTO, não do olhar [EXE]:**
  `FUN_18015f260` é o setup do `FaceBoxDetection` — põe ModelDir,
  CUDAStream e `Temporal` via o thunk SetS32 `FUN_180155670`
  (`mov $0x1,%r8d` em 0x18015f946, `lea Temporal` em 0x18015f94c, VA
  0x180249910), e a string de erro logo depois é "Error setting face
  tracking mode in Face Detection" (VA 0x180249930) / "Error loading
  FaceDetection effect" (VA 0x180249968). O setup do GazeWarp
  (`FUN_1801672a0`) põe ModelDir, CUDAStream, `UseCudaGraph`=0,
  `Landmarks_Size`=68, `EyeSizeSensitivity`=3, `EnableLookAway` — e
  saídas (vetor de olhar, translação da cabeça, direção do olhar).
  **Sem `Temporal`, sem `DetectClosure`, sem nenhum limiar no olhar.**
  Não confundir com o `temporal` do NIM (padrão `0xffffffff`) — é
  outro parâmetro, do recurso de contato visual do NIM.
- **Formato do modelo confirmado: `.trtpkg` (pacote TensorRT) [EXE]:**
  `".trtpkg"`, `"TRTpkg is missing from the "` (VA 0x180242798,
  logada em `FUN_180111240` com o caminho do ModelDir — a checagem
  de arquivo ausente do carregador de modelo), `"Face Gaze Warp
  Models"` (VA 0x180246b88) e `"nvbcast_ar_gw"` (VA 0x180246b78,
  ambas em `FUN_180130ad0` = `getOTAPaths`). Utilitário OTA: nomes
  de áudio `.trtpkg` (`/denoiser_48k.trtpkg`,
  `/dereverb_48k.trtpkg`, `/dereverb_denoiser_48k.trtpkg`,
  `/studio_voice_low_latency_48k.trtpkg`,
  `/studio_voice_mic_profiles_48k.trtpkg`), `"Downloading models for
  GPU index = "`, `"Face Gaze Warp Models"`, `"Face Detection
  Models"` — mas **nenhum nome de arquivo `.trtpkg` do olhar e
  nenhuma URL de download** no utilitário (só URLs de CRL/OCSP da
  DigiCert — revogação de certificado, não download de modelo).
- **Parcial 3 — prova negativa reforçada no cliente [EXE]:** ZERO
  ocorrências de `closure`, `occlu`, `blink`, `confiden` no Core (só
  `threshold` em contextos de monitor de performance:
  `perf_monitor_stats_threshold*`, `threshold_avg/max/min`,
  `stderrthreshold`). `DetectClosure` = 0 ocorrências em todos os
  binários (rodadas 2/3). O cliente nunca põe nenhum parâmetro de
  oclusão — os únicos controles do olhar que ele põe são
  `EyeSizeSensitivity` (2–6) e `EnableLookAway`. Qualquer número
  interno de oclusão vive dentro do modelo `.trtpkg` (pacote OTA).
- **Parcial 4 — prova negativa no cliente [EXE]:** ZERO ocorrências
  de `normali`, `frontal`, `quaternion` no Core; as strings de
  `rotation` são só rotação do quadro de vídeo (`"Honoring source
  rotation of "`, `"rotation angle: "`, transposição NPP para
  rotação, `encodeVideo: … rotation …`). O cliente NÃO faz
  normalização pela pose — ele passa Imagem + landmarks + translação
  da cabeça (`OutputHeadTranslation`, 3 floats) para o modelo; o
  recorte 256×64 normalizado pela pose é feito DENTRO do modelo
  (`nvARPose.dll` / `.trtpkg`).
- **`NvMaxineModels.nvi` lido por completo (197 linhas) [EXE]:**
  pacote `NvModels` v0.9.0.5, timestamp 2022-08-23,
  `skipotadownload=true` (propriedade morta, rodada 8), constraints
  `NvBroadcastMinDrvCheck` + `NvBroadcastSupportedGPUCheck`, driver
  `SupportedDriverVersion` 572.61, fase `installOTADependencies`
  roda o utilitário OTA (`--uninstall` na desinstalação). Nenhum
  detalhe do pacote do olhar no `.nvi` (os 9 pacotes vêm do
  `FeatureVersionList.txt`). `FeatureVersionList.txt` (232 bytes, 9
  pacotes v0.8.0): `nvbcast`, `nvbcast_vfx_gs_v0_8`,
  `nvbcast_ar_fd_v0_8`, `nvbcast_afx_bnr_v0_8`,
  `nvbcast_afx_rec_v0_8`, `nvbcast_afx_bnrrec_v0_8`,
  `nvbcast_vfx_lld_v0_8`, **`nvbcast_ar_gw_v0_8`** (AR Gaze Warp — o
  pacote do modelo de contato visual), `nvbcast_afx_stdvoice_v0_8`.
  O diretório `NvMaxineModels/` tem só `FeatureVersionList.txt`,
  `MaxineThinClientExt.dll`, `NvBroadcastInstallerOTAUtility.exe`,
  `NvMaxineModels.nvi`, `opencv_world4100.dll` — nenhum arquivo de
  modelo.
- **Tabela COMPLETA de parâmetros do contato visual (AR SDK 1.1.0,
  Tabela 3-7; NIM 1.1.0, mesmos nomes em snake_case) [NET]:**
  `ModelDir` (pasta dos `.trtpkg`); `BatchSize` máx. 1 no olhar;
  `Landmarks_Size` 68/126; `LandmarksConfidence_Size` 68/126;
  `GazeRedirect` (ligado = estima + redireciona; desligado = só
  estima); `Temporal` (0/1, otimização temporal dos landmarks);
  `DetectClosure` (flag 0/1, **padrão On no AR SDK / 0 no NIM**);
  `EyeSizeSensitivity` (**faixa 2–5 no AR SDK / 2–6 no NIM**,
  padrão 3); `UseCudaGraph` (bool, padrão False); `EnableLookAway`
  (bool, padrão false — "os olhos seguem as mudanças relativas do
  olhar estimado durante o período de desvio"); `LookAwayOffsetMax`
  (0–10, padrão 5); `LookAwayIntervalMin` (1–600, padrão 100);
  `LookAwayIntervalRange` (1–600, padrão 250);
  `GazePitchThresholdLow` (10–35°, padrão 20),
  `GazePitchThresholdHigh` (10–35°, padrão 30),
  `GazeYawThresholdLow` (10–35°, padrão 20),
  `GazeYawThresholdHigh` (10–35°, padrão 30),
  `HeadPitchThresholdLow` (10–35°, padrão 15),
  `HeadPitchThresholdHigh` (10–35°, padrão 25),
  `HeadYawThresholdLow` (10–35°, padrão 25),
  `HeadYawThresholdHigh` (10–35°, padrão 30); `temporal` só no NIM
  (uint, padrão `0xffffffff` — "quando ligado, o cálculo de
  landmarks do contato visual é otimizado temporalmente").
  Entradas (Tabela 3-8): `Image` (BGR 8 bits, buffer CUDA
  `NvCVImage`), `Width`, `Height`, `Landmarks` (opcional). Saídas
  (Tabela 3-9): `Landmarks`, `HeadPose` (`NvAR_Quaternion`,
  convenção OpenGL: x = direita da câmera, y = cima, z = em direção
  à câmera), `LandmarksConfidence`, `BoundingBoxes`,
  `OutputGazeVector` (pitch e yaw **em radianos**),
  `OutputHeadTranslation` (x,y,z), `GazeDirection` (dois
  `NvAR_Point3f` por elemento: centro entre os olhos + vetor
  unitário da direção do olhar, para visualização).
- **O que isto muda em cada parcial [NET]:** Parcial 2 — arquitetura
  conceitual completa (encoder-decoder desembaraçado, fatores
  latentes, estados Ri por ângulos de rotação, decoder regenera o
  patch 256×64; ~4M imagens, 25% sintéticas; Key68/Key126); camada
  por camada continua DESCONHECIDO (vive no `.trtpkg`). Parcial 3 —
  semântica exata do `detect_closure` (NIM 1.1.0): desligado =
  estimativa continua durante a oclusão (modo só-estimativa);
  ligado = piscada/oclusão travam a redireção; divergência de
  padrão confirmada (AR SDK On vs NIM 0); no Broadcast vale o padrão
  do AR SDK: **LIGADO**; nenhum limiar numérico publicado — é flag
  0/1. Parcial 4 — pose usada DUAS vezes (normaliza o recorte 256×64
  E alimenta a rede); matemática exata continua DESCONHECIDA. Números
  do cone com semântica exata: Low = onde a transição COMEÇA; High =
  onde termina (redirecionado = estimado, redireção desligada);
  transição linear Low→High; faixa permitida 10–35° cada.
- **O que o cliente do Broadcast põe de fato [EXE]:** ModelDir,
  CUDAStream, `UseCudaGraph`=0, `Landmarks_Size`=68,
  `EyeSizeSensitivity`=3, `EnableLookAway`. **Nunca põe:** `Temporal`
  (do olhar), `DetectClosure`, `GazeRedirect`, nenhum dos 8 limiares
  Low/High, nenhum dos 3 parâmetros de lookaway. Tudo o que o cliente
  não põe vale o padrão do AR SDK — no Broadcast: `DetectClosure` =
  On, limiares = 20/30, 20/30, 15/25, 25/30, `LookAwayOffsetMax` = 5,
  `LookAwayIntervalMin` = 100, `LookAwayIntervalRange` = 250 (estes 3
  só valem se `EnableLookAway` estiver ligado).
- **Outras áreas registradas (não só os olhos) [NET]:** AR SDK 1.1.0
  Tabelas 3-1 a 3-20 — Face Tracking (`Temporal` 1/0; com Temporal
  ligado, só 1 rosto: o maior no 1º quadro, depois rastreado);
  Landmark Tracking (`Mode` Performance 0 padrão / Quality 1;
  `BatchSize` máx. 8; Temporal só com `BatchSize`=1); Facial
  Expression (`Temporal` é bitfield: 0x001 rosto, 0x002 landmarks,
  0x004 pose, 0x010 expressões, 0x020 olhar, 0x100 realça fechamento
  de olho/boca; padrão 0x037; `PoseMode` 0=3DOF padrão, 1=6DOF;
  52 coeficientes incl. `EyeBlink_L/R`, `EyeLookDown/Up/In/Out`,
  `EyeSquint`, `EyeWide`; `CameraIntrinsicParams`: focal, cx, cy);
  3D Body Pose (`Mode` 1 padrão / 0; 34 keypoints; `TrackPeople`,
  `ShadowTrackingAge` 90, `ProbationAge` 10, `MaxTargetsTracked` 30);
  LipSync (só 16 kHz mono; `NumInitialFrames` 14, só leitura); Body
  Detection (`FullBodyOnly` 1 padrão). NIM 1.1.0 Advanced Usage:
  modelos baixados do NGC na 1ª execução e cacheáveis em
  `~/.cache/nim`; `MANIFEST_PROFILE_ID` por arquitetura; SSL
  (mtls/tls/desligado); `MAXINE_MAX_CONCURRENCY_PER_GPU`; contêiner
  NIM corrente **1.5.1** (5 nov 2026), 1.5.0 em 30 set 2026.
- **Nada instalado, rodado, baixado por OTA, burlado ou decifrado
  nesta rodada.** OTA: só leitura de strings e do `.nvi` /
  `FeatureVersionList.txt`; execução continua pendente de decisão
  do Tonny.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Abertos para a rodada 15: `FUN_180160ed0`
  por inteiro + argumento da thread em `FUN_1800d5120`
  (`FUN_1800cc710`/`FUN_1800cac10`/`FUN_180139a30`/`FUN_18013d790`/
  `FUN_1800774e0`); `FUN_18012b5b0` (executor da troca de fundo) e
  `FUN_18012ec50` (rebind com replay da imagem parada); quem lê o
  +0x230 do grafo em si; nomes dos campos do meio do
  `D3DKMT_QUERYREGISTRY`; DLL[0,1,2]; mapa[33] d0=3, d1=15; campos
  do pedido +0x14/+0x18/+0x1c/+0x20/+0x24/+0x28/+0x58/+0x60/+0x68/
  +0x6c/+0x6d/+0x70/+0x78. Na ordem do Tonny, a rodada 15 empurra os
  parciais 2, 3 e 4: Run do GazeWarp (`FUN_180168a60`, slot 6) e
  sample público `GazeRedirect` do AR SDK (interface documentada);
  busca de limiar de fechamento no `nvARPose.dll` por strings/xrefs;
  gap exato da normalização pela pose vs o público.

### 10.34 Décima quinta rodada — Run do GazeWarp completo, sample público do AR SDK, loader do `nvARPose.dll`, FaceTrack, threads e troca de fundo [EXE]+[NET] (rodada 15)

Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA15.md`
(708 linhas). Ghidra run CoreR15 (exit 0, 2.162 linhas, projeto
`ghidra_proj30`): `FUN_180160ed0`, `FUN_1800d5120`,
`FUN_18012b5b0`, `FUN_18012ec50`.

- **Run do GazeWarp `FUN_180168a60` (slot 6) — lido por inteiro
  (descompilação da rodada 4, linhas 2457–3267):** guardas
  (handle +0x150 == 0 → `"Effect handle is nullptr"`, retorno −1;
  origem +0x50 ou destino +0x58 == 0 → `"Must set source and
  destination buffers"`, retorno −15); `FUN_18013ce60` (sync CUDA);
  por quadro o cliente alimenta o SDK com SÓ 4 coisas — imagem
  inteira (Input Image), imagem de saída (Output Image), largura e
  altura (1º e 2º u32 do NvCVImage) — **nenhum landmark, nenhuma
  pose, nenhum vetor de olhar por quadro**; mutex global
  `DAT_1802c4990` com espera de 5.000 ms (falha na espera só loga
  e continua); flag suja +0x1ac → reaplica SÓ
  `EyeSizeSensitivity` (+0x1a8) via SetS32 + `NvAR_Load` e zera a
  flag; `NvAR_Run`; falha → `"An error occured while running the
  effect"` (sic). **Nenhuma suavização temporal do olhar no
  cliente** — nenhum estado de quadro anterior. Chamado via vtable
  slot 6 (0 xrefs diretos, radare2). **Teto do parcial 2 no
  cliente:** detecção, landmarks, pose, recorte 256×64 e modelo
  vivem DENTRO de `nvARPose.dll`/`.trtpkg`.
- **Sample público `GazeRedirectionApp` (repositório
  `NVIDIA-Maxine/AR-SDK-Samples`, MIT, clonado nesta rodada):**
  `createGazeRedirectionFeature` põe 19 parâmetros (ModelDir,
  `Landmarks_Size`, `Temporal` = −1 se `bStabilizeFace` — "turn on
  all filtering" — senão 0, `GazeRedirect`, `MultiPerson`,
  `EnableLookAway`, 3 de lookaway, `CUDAStream`, `UseCudaGraph`,
  `EyeSizeSensitivity`, 8 limiares Low/High, `ModelCacheDir`,
  `ModelCacheMode`) e `NvAR_Load`; por quadro só Image/Width/
  Height de entrada e 10 saídas (Landmarks, GazeOutputLandmarks,
  LandmarksConfidence, OutputGazeVector, OutputHeadTranslation,
  HeadPose, GazeDirection, BoundingBoxes) — **confirma o Run do
  cliente**. `LANDMARKS_INFO = {{68, 0.15f}, {126, 0.15f}}` —
  **limiar de confiança média dos landmarks = 0,15** (abaixo →
  `errNoFace`); é o ÚNICO número de limiar de confiança público
  do pipeline — portão de "tem rosto", não de olho fechado.
  Padrões do motor: `bUseCudaGraph=true` (o Broadcast põe 0),
  `eyeSizeSensitivity=3`, lookaway 5/250/100, limiares 20/30,
  20/30, 15/25, 25/30. **0 ocorrências de `DetectClosure` no
  sample.** `set_rotation_from_quaternion` (quaternion→matriz
  padrão, `NvAR_Quaternion` x,y,z,w) e `average_poses` (média de
  quaternions por matriz normal + método da potência, 6 iterações)
  em `utils/renderingUtils.cpp` — **públicas, MIT, reutilizáveis**.
  O header `nvARGazeRedirection.h` NÃO está no repositório (vem
  do instalador do SDK); os modelos NÃO estão no repositório.
- **`nvARPose.dll` — loader `FUN_180154740` decodificado, ordem
  exata:** ModelDir da config → `NV_AR_SDK_PATH` (`USE_APP_PATH`
  = diretório da app) → `%ProgramFiles%\NVIDIA Corporation\
  NVIDIA AR SDK\`; `SetDllDirectoryW`; `PathAppendW("\
  nvARPose.dll")`; falha → `"An error occured while loading
  nvARPose dll: "` + `GetLastError()` + `" Path = "`; sucesso →
  `"nvAR LL done"`. **3ª prova negativa do limiar de fechamento:**
  0 ocorrências relevantes de `detectclosure`/`closure`/`blink`/
  `occlu` nos 9 binários principais (só ruído de C++: "default
  constructor closure", protobuf `Closure`). O arquivo não existe
  no pacote (0 arquivos `*nvar*`/`*pose*` no extract).
- **Gap exato da pose (parcial 4) em 5 itens:** ponto de
  referência, escala, matriz a partir do quaternion, ordem
  (normalizar rosto e depois recortar, ou o contrário), índices
  de landmark da caixa 256×64 — todos dentro do SDK. O cliente
  só lê `HeadPose`/`OutputHeadTranslation` como saída.
- **`FUN_180160ed0` = Run por quadro do FaceTrack:** guardas
  (tag `[NvMaxine_FACE_TRACK]`, −15); `DAT_18023e34c` = **0,5**;
  recorte em +0x838..+0x850 (tamanho, deslocamento =
  `dimensão / *(+0x850) + anterior`, contador +0x828++);
  **escala de processamento +0x848** (0→3/4, 1→2/3, 2→1/2,
  3→1/3, outro→1/1, com arredondamento p/ par nos casos 0 e 1)
  com **cache por hash FNV-1a**; se a resolução == fonte roda no
  lugar, senão redimensiona o buffer +0x750, roda e copia de
  volta (`NvCVImage::copyFrom`). **CORREÇÃO da rodada 14:**
  +0x848 aqui é enum de escala do FaceTrack, NÃO a janela de 15
  quadros (outro objeto). Divisor +0x850 sem valor provado.
- **`FUN_1800d5120` = run do pipeline offline (File Processor,
  `[MDFLIO]`, arquivo → arquivo):** guarda +0xf8 == 0 → retorno
  −3; log `"Loading from file: <+0x20> and saving to output
  file: <+0x0>"`. **Argumento da thread PROVADO:** struct de 16
  bytes `{grafo, função}` + `_beginthreadex(NULL, 0,
  FUN_1800bdd20, struct, 0, &id)`; o trampolim `FUN_1800bdd20`
  chama `função(grafo)` e, se o worker retorna != 0, faz `lock
  cmpxchg` em **`grafo+0xb1c`** (primeiro erro vence, atômico)
  e chama `FUN_1800d6080`; depois libera o struct. Workers por
  flag: +0x148==2 → `FUN_1800d2eb0` ou `FUN_1800c7510` (por
  +0x13c), `FUN_1800d2b40`, `FUN_1800cc710` (se +0x154==1) ou
  `FUN_1800cac10`; +0x14c==2 → `FUN_1800c8a80`, `FUN_1800d34a0`,
  `FUN_1800ccc40`; sempre → `FUN_1800d0060`. Handles em
  +0x368..+0x3d4; flag não-2 = thread não nasce (marca
  +0x3d9..+0x3de sob LOCK); handle já existe → `terminate()`.
  A identidade de cada worker fica para a rodada 16.
- **`FUN_18012b5b0` = BackgroundSourceSwap:** inicializa o
  stream de fundo (bloco de ~600 bytes: quase tudo −1,0f, 0x15,
  0,5, 2, 1; "Basic" + "Full"; falha → −7503); thread produtora
  via trampolim `FUN_180016610` com struct `{grafo,
  &LAB_18012b050}`, handle +0x118..+0x124 (só p/ vídeo na troca,
  ou quando +0x904==0/+0x3a8==0 na inicialização); valida o
  primeiro quadro (inválido → log + erro **−40**); fps =
  +0x288/+0x28c, senão +0xc/+0x10, senão 30/1; retarget
  (`FUN_180122460`, falha → −7503); enfileira pacote tipo 3
  (seq global `DAT_1802ac3fc++`, timestamp em ns) e processa o
  primeiro quadro; **commit:** imagem → guarda em +0x3b0,
  +0x900=tamanho, +0x8fc/+0x8f8=dims, +0x3a8=0; vídeo →
  +0x3a8=1, +0x908/+0x910=fps. Estado de erro +0x2a8
  (geração), +0x2b0 (2=ok, 3=erro), +0x2b4 (código), +0x2c8
  (condition variable). Falha final → −7505.
- **`FUN_18012ec50` = rebind com replay da imagem parada:**
  se +0x718==0 → 0; dims do cache +0x8fc/+0x8f8 (senão log "no
  cached BG dimensions"); retarget (falha → −7503); se
  +0x3a8!=0 → 0; sem imagem parada → log "no cached still image
  to replay"; aloca/redimensiona o wrapper +0x880 (falha →
  −7505); enfileira o pacote tipo 3 e roda "Process Next frame";
  sucesso → `"BG replacement retarget replayed cached still
  image | size=<w>x<h>"`. Sem ela o fundo ficaria preto após o
  retarget.
- **Códigos novos:** −3 = pipeline não inicializado; −15 = sem
  origem/destino; −40 = primeiro quadro de fundo inválido;
  −7503 = falha de retarget/inicialização; −7505 = falha de
  alocação.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5
  parciais, 0 desconhecidos).** Parciais 2 e 4 chegaram ao teto
  do executável (parcial-final); o 3 esgotou o instalador (só
  resta o `.trtpkg`). Novos itens p/ v0.4 (MAPEAMENTO_COMPLETO.md
  itens 28–33): flag suja no Run; guarda de confiança 0,15;
  experimento de normalização pela pose com a matriz 4×4 do
  MediaPipe; fórmula quaternion→matriz e média de quaternions
  (MIT); re-enfileirar o último quadro após remontar o grafo;
  códigos de erro distintos com log `"... | status="`. Abertos
  para a rodada 16: identidade dos 9 workers do pipeline
  offline; produtora de fundo `0x18012b050` + trampolim
  `FUN_180016610` + `FUN_18012ade0`; divisor +0x850;
  `FUN_1800d6080` (destino do primeiro erro em +0xb1c); quem
  escreve as flags de modo +0x148/+0x14c/+0x154. OTA offline só
  com decisão do Tonny.

### 10.35 Décima sexta rodada — 9 workers do pipeline offline, produtora de fundo, divisor do FaceTrack, sinal de parada, Initialize e flags de modo [EXE] (rodada 16)

Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA16.md`
(537 linhas). Ghidra runs CoreR16 (exit 0, 5.815 linhas, projeto
`ghidra_proj31`, 13 funções), CoreR16b (exit 0, 3.769 linhas,
projeto `ghidra_proj32`, 12 funções) e CoreR16c (exit 0, 464
linhas, projeto `ghidra_proj33`, 4 funções).

- **9 workers do pipeline offline `[MDFLIO]` — identidade provada
  pelo nome de thread registrado no próprio código** (cada worker
  põe o seu nome via `FUN_180052a50` e o limpa com
  `FUN_1800bf540` no fim). Cadeia completa, na ordem do
  programador: demux → filas → encode → mux. Todos recebem o
  grafo e saem quando a flag `+0xb18` fica != 0:
  - `processPCMAudio` (`FUN_1800d2eb0`): demux/decode de áudio
    via COM — espera o demuxer `+0x3e0`, `CoInitializeEx(NULL,
    2)`, lê o formato (sample rate `+0x480`, canais `+0x484`,
    GUIDs `DAT_18025dc98`/`DAT_18025dc88`), põe `+0x488=1` +
    broadcast `+0x438` (é o que `encodeAudioPCM` espera); tira
    pacotes do anel `+0x160/+0x168/+0x170` (contagem `+0x178`,
    mutex `+0x180`, condvar `+0x1d0`); extrai o PCM (vtable
    `+0x148`/`+0x18`/`+0x118`) e empurra com `FUN_1800d39a0`
    para o anel que `processAudioFrames` lê; fim → `+0x3d9=1` +
    broadcast `+0x6c0`. Falha de COM → `"processPCMAudio:
    CoInitializeEx failed: ..."` e retorno −9107.
  - `decodeAudio` (`FUN_1800c7510`): decoder de áudio via MFT —
    `FUN_1800da440` acha o decoder (`MFTEnumEx` com flags
    `0x41`, depois `FUN_1800da8c0` escolhe o tipo PCM; sem
    decoder → `"No suitable audio decoder MFT: ..."` e retorno
    −9109); loop `ProcessOutput` (vtable +200):
    `MF_E_TRANSFORM_NEED_MORE_INPUT` pede mais;
    `MF_E_TRANSFORM_STREAM_CHANGE` renegocia o tipo (máx. 4
    vezes, senão `"decoder renegotiated its output type more
    than 4 times; giving up"`); se o formato muda no meio do
    stream depois do encoder configurado → `"decoder switched
    to X ch @ Y Hz mid-stream, after the encoder was configured
    for ..."` (erro fatal).
  - `processAudioFrames` (`FUN_1800d2b40`): tira quadros do anel
    `+0x650/+0x658/+0x660` (contagem `+0x668`, mutex `+0x670`,
    condvar `+0x6c0`); sem callback de saída (`+0x48` nulo ou
    `+0x150==0`) → enfileira no anel PCM `+0x830/+0x838/+0x840/
    +0x848/+0x850` + broadcast `+0x8a8`; senão chama o callback
    `*(+0x48)`(buffer, tamanho, `+0x480`, `+0x484`, ...). Fim →
    `+0x3db=1` + broadcast `+0x8a8`.
  - `encodeAudioPCM` (`FUN_1800cc710`): empacota o PCM com
    timestamp — tira do anel `+0x830..+0x850`; duração = bytes /
    (canais×2) × 10.000.000 / sampleRate (48.000 Hz se há
    callback em `+0x48`, senão `+0x480`/`+0x484`); empurra pacote
    de 0x30 bytes (ptr, fim, tamanho, pts, duração, flag) no
    anel `+0xa20/+0xa28/+0xa30/+0xa38/+0xa40` + broadcast
    `+0xac0`. Formato incompleto (canais==0) → `"encodeAudioPCM:
    decoded audio format is incomplete: ... ch @ ..."` e retorno
    −9110. Fim → `+0x3dd=1` + broadcast `+0xac0`.
  - `encodeAudio` (`FUN_1800cac10`): encoder **AAC** via MFT —
    `MFStartup`, `MFCreateMediaType` (entrada PCM), `"No AAC
    encoder MFT found: ..."`, `ActivateObject` do encoder,
    `SetInputType (PCM)`, `ProcessMessage (BEGIN_STREAMING)`,
    `MFCreateMemoryBuffer`/`MFCreateSample`,
    `ProcessInput`/`ProcessOutput`; bitrate com fallback:
    `"AAC encoder rejected preferred X kbps for Y ch @ Z Hz;
    fell back to W kbps"`; sucesso → `"encodeAudio: AAC X ch @
    Y Hz, Z kbps"`.
  - `decodeVideo` (`FUN_1800c8a80`): decode de vídeo via
    **CUDA/NVDEC** — `cuInit`, `cuDeviceGet`, `cuCtxCreate`
    (falhas logadas); tira pacotes do demux; abortado →
    `"Video decoding aborted"`; demux terminado → `"File
    demuxing already finished, no more video packets to
    decode"`; empurra quadros no anel `+0x730/+0x738/+0x740`
    (contagem `+0x748`).
  - `processVideoFrames` (`FUN_1800d34a0`): tira quadros do anel
    `+0x730..+0x748` (mutex `+0x750`, condvar `+0x7a0`); sem
    callback (`+0x151==0` ou `+0x50==0`) → `FUN_1800d4380`
    (`receiveVideoPacket`); senão chama o callback de
    processamento `*(+0x50)`(quadro, tamanho, `+0x4a8`,
    `+0x4a4`) — falha → `"processVideoFrames: video processing
    callback failed: ..."`; depois espera na condvar `+0x970`
    até o consumidor avançar o contador (backpressure). Fim →
    `+0x3dc=1` + broadcast `+0x970`.
  - `encodeVideo` (`FUN_1800ccc40`): encode de vídeo via
    **CUDA/NVENC** — `cuInit`/`cuDeviceGet`/`cuCtxCreate`,
    helpers `FUN_1800e8020`/`FUN_1800e3e40`/`FUN_1800e6cb0`;
    **rotação do quadro** antes de codificar (scratch com
    `cuMemAlloc`, `"staging the frame for rotation failed:
    ..."`, `"rotation did not complete: ..."`, `"restoring the
    stored orientation failed: ..."`); publica o sequence header
    (`"publishing sequence header (...)"`); `"encodeVideo: BGRA
    frame size mismatch: ..."`; `"encodeVideo: missing video
    dimensions from demux"`. Retornos: −7512, −7600, −9110.
  - `mux` (`FUN_1800d0060`): `CoInitializeEx` +
    `MFStartup(0x20070, 0)`; espera as fontes de áudio `+0x3e0`
    e vídeo `+0x490` (salvo se `+0x148==0` → só vídeo, ou
    `+0x14c==0` → só áudio); cria o SinkWriter no arquivo de
    saída `+0x20` com `MFCreateSinkWriterFromURL` (falha →
    `"mux: MFCreateSinkWriterFromURL failed: ..."`, −9111);
    `"mux: audio-only source -- skipping video stream setup"` /
    `"mux: video-only output -- skipping audio stream setup"`;
    escreve samples com `MFCreateMemoryBuffer`/`MFCreateSample`
    + `WriteSample`; `Finalize` no fim. **É o único worker que
    sempre nasce.**
- **Produtora de fundo — `0x18012b050` NÃO é uma função:** é um
  thunk de 9 bytes (`test %rcx,%rcx; jne 0x18012d180; ret`) —
  por isso o Ghidra não o descompilou (não há função nesse
  endereço). A "produtora" é só `se (grafo != 0)
  FUN_18012d180(grafo)` — **BG Start Streaming** (rodada 14).
  O vizinho `0x18012b060` é o par do FG (`→ FUN_18012d360`).
  Trampolim `FUN_180016610` (4 linhas): chama `função(arg)` do
  struct `{arg, função}`, depois
  `_Cnd_do_broadcast_at_thread_exit()`, libera o struct e
  retorna 0 — é o trampolim genérico de `std::thread`.
  `FUN_18012ade0` = move-assignment de 24 bytes (3 ponteiros,
  zera a origem), chamado sobre `+0x888` em
  `FUN_18012b5b0`.
- **Divisor `+0x850` do FaceTrack — fórmula exata
  (`FUN_180161990`):** `+0x850 = (clamp(x, 0, 100) + 100) ×
  0,01`, faixa [1.0, 2.0]; valor inicial **1.0f** (0x3f800000,
  escrito em `FUN_180139a30` e `FUN_18013d790`, na inicialização
  do bloco `+0x810..+0x850`). O divisor escolhe a escala
  `+0x848` por limiares (confirmados por `pefile`): `< 1.42` →
  0 (3/4); `< 1.76` → 1 (2/3); `< 2.5` → 2 (1/2); `≥ 2.5` → 3
  (1/3) — **o bucket 3 é inalcançável por esta função** (o
  divisor máx. é 2.0); trocar de bucket zera a flag `+0x4d8`.
  A mesma função aplica a força: `config+4 == -1.0f` → `0.5f`
  (padrão); senão `clamp(força, 0, 1.0)` → `+0x704` e
  `FUN_18011e390(handle, "Strength", força)` no efeito.
  `FUN_180160b40` é o copy-assignment do bloco `+0x7d8..+0x830`
  do nó (não o construtor).
- **Sinal de parada `FUN_1800d6080`:** põe `+0xb18 = 1`
  (atomicamente, via `xchg` — o mesmo byte que os 9 workers
  testam no loop) e dá broadcast em **14 condition variables**
  (`+0x1d0`, `+0x218`, `+0x2d8`, `+0x320`, `+0x438`, `+0x6c0`,
  `+0x7a0`, `+0x7e8`, `+0x8a8`, `+0x970`, `+0x9b8`, `+0xac0`,
  `+0x540`, `+0x5f8`). `_Cnd_broadcast` é o `notify_all` do CRT
  (wrapper `FUN_1801bae44`, IAT delay-load `0x180229e70` — fora
  dos imports estáticos; o irmão `0x1801bae5c` é o
  `notify_one`). 7 call sites: o trampolim `FUN_1800bdd20`
  (após o CAS do primeiro erro em `+0xb1c`) + 6 outros
  (`0x1800bf0a2`, `0x1800c0509`, `0x1800c05d9`,
  `0x1800c4e99`, `0x1800d4527`, `0x1800d5bef` — este dentro do
  próprio `FUN_1800d5120`). Qualquer falha grave termina no
  mesmo lugar: flag + broadcast em tudo.
- **Initialize `FUN_1800c2880` + construtor `FUN_1800be390`
  (quem escreve as flags de modo):** o construtor zera tudo e
  põe os padrões: `+0x154 = 3` (container desconhecido),
  `+0x13c = -1` (codec de áudio desconhecido), `+0x40 = -2`
  (codec de vídeo = Auto), `+0xf8 = 0` (não inicializado), e
  inicializa os mutexes/condvars. O `Initialize` (chamado por
  `FUN_1800bbce0`) decide: `+0x154 = FUN_1800cf410(extensão)`
  — `.mp4` → 0, `.m4a`/`.m4v`/`.wav` → 1, `.mp3` → 2, outra →
  3 = erro `"Output file extension not in supported set {.mp4,
  .m4a, .m4v, .wav, .mp3}: ..."` (−10006); `+0x13c` = codec de
  áudio da fonte; `+0x14c = 2` (decode + re-encode) com
  `+0x151 = 0` (re-encode puro) se sem efeitos, ou `+0x151 = 1`
  (callback de efeitos ligado — o caminho que usa o grafo com o
  GazeWarp) se com efeitos; **AV1 → HEVC** (`"AV1 output is
  unsupported by the MP4 sink; encoding as HEVC"`); `+0x148`:
  1 = passthrough de áudio (codec da fonte == codec de saída,
  sem decode), 2 = decode+processa; `+0x150`: callback de áudio
  presente. Erros: efeitos sem stream (−9104), codec não
  suportado no container (−9102), áudio sem encoder (−9103).
  Passthrough por `FUN_1800cfbd0`: codec 0 → MP4, 1 → MP3,
  2/3 → classe 1 (os nomes dos codecs 0..3 não estão no
  binário). `FUN_1800d4550` = **cleanup** do pipeline (libera
  `+0x3e0`/`+0x490`, destrói as filas) — não o init.
  `receiveVideoPacket` (`FUN_1800d4380`): pipeline já com erro
  → `"Pipeline already errored out. Dropping video packet."`;
  dados nulos → `"receiveVideoPacket: data is nullptr or size
  is 0. Processing video frame failed. Stripping down
  pipeline"`, primeiro erro `+0xb1c = -0x2398` (−9112, CAS) +
  `FUN_1800d6080`; senão empurra na fila `+0x8f8` (`+0xa00++`,
  broadcast `+0x970`). `receiveAudioPacket` (`FUN_1800d39a0`):
  empurra o PCM no anel `+0x648..+0x668` com **gap-fill**
  (`"audio gap fill: sample at X ms sits Y ms..."`, máx. 8,
  resumo em `FUN_1800cfe00`: `"audio gap fill: filled X hole(s)
  in the source audio timeline, Y ms"`).
- **CORREÇÃO da rodada 15:** `+0x0` = arquivo de **entrada** e
  `+0x20` = arquivo de **saída** do pipeline offline — a rodada
  15 inverteu os dois no §3.5.2. Prova: o log de
  `FUN_1800d5120` é montado prepondo `"Loading from file: "` à
  string de `+0x0` e anexando `" and saving to output file: "` +
  `+0x20`; e o `mux` cria o SinkWriter com `+0x20`.
- **Novos códigos de erro:** −9102 (vídeo não suportado no
  container), −9103 (áudio não suportado), −9104 (efeitos
  pedidos sem stream), −9107 (`CoInitializeEx`/`MFStartup`),
  −9109 (sem decoder MFT), −9110 (formato de áudio incompleto),
  −9111 (`mux`/SinkWriter), −9112 (pacote de vídeo nulo);
  −10006 (extensão de saída); −7512/−7600 (`encodeVideo`).
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Abertos para a 17: nuance da classe
  1 de saída (`.m4a`/`.m4v` passam mesmo pelo empacotador PCM?);
  nomes dos codecs de áudio 0..3; `FUN_180023170`; `encodeVideo`
  e `decodeVideo` por inteiro (já descompilados, não lidos);
  quem chama `FUN_1800bbce0`. OTA offline só com decisão do
  Tonny.


## 11. Documentos relacionados

- `PLANO_MESTRE.md` — regras, objetivo, fluxo geral (este arquivo é complemento)
- `inspecao-broadcast/INSPECAO_BROADCAST.md` — inspeção detalhada do instalador
- `inspecao-broadcast/INSPECAO_BROADCAST_PROFUNDA.md` — inspeção profunda
  do binário (strings, PE, asar, configs)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md` — segunda rodada:
  inventário PE dos 32 arquivos, radare2, desmontagem direcionada
  (função do GazeWarp, mecanismo de latência, `isTensorCoreGPU`), novos
  status dos DESCONHECIDOS
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md` — terceira rodada:
  Ghidra 12.2 instalado (JDK 25), DIE 4.0.0, descompilação do Core
  (`FUN_1801672a0`, `FUN_1801286a0`) e do ThinClientExt (`isTensorCoreGPU`,
  hosts file, portão RTX+driver 57261), gateway MCP extraído do asar,
  `.inf` do driver de voz, 5 HDRs da luz virtual, todas as áreas do
  programa (§10.15–10.21)
- `PIPELINE_BROADCAST.md` — pipeline 10 passos + adaptação passo a passo
- `MAPEAMENTO_COMPLETO.md` — mapeamento completo dos 8 DESCONHECIDOS,
  trava RTX, pesos e o que muda na v0.4
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA6.md` — sexta rodada:
  os 3 modos de reconcile, `FUN_180144300`/`FUN_180144cd0`, capa
  `pefile`, GUIDs `supportedOS`, `NvBroadcastContainer`, caminho
  completo da instalação e o pensamento do programador (§3.7–§3.8)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA8.md` — oitava rodada:
  `skipotadownload` resolvido, GUIDs (IID + CLSID), `FUN_100f1840` +
  corredor, 3 callbacks de fase, roteador `FUN_180144d80`,
  carregadores do Core (`NVCVImage.dll`, `NvAR_CudaStreamDestroy`,
  carregador seguro de DLL) (§10.27)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA9.md` — nona rodada:
  vtable do `NvMaxineGazeWarp` inteira (slot 2 = configurar, 2º
  argumento = CUDA stream), fábrica do nó (12 tipos por `strcmp`),
  verificação de assinatura (`WinVerifyTrust` + override por registro
  com GUID fixo), `FUN_100ce720` (DllManager), 3ª interface
  (`QueryInterface` em `CNVCustomPhase::InvokePhase`) (§10.28)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA10.md` — décima
  rodada: preset é string (size em +0x140), fps só no
  FaceTrack [registrado como aspect ratio — corrigido na rodada 12,
  ver §10.31], slot 10 = "sensível à resolução", testador de build
  (`VerifyVersionInfoW` + `CurrentBuildNumber`), signingTime e
  pinning de 6 chaves RSA, override completo (chave por build,
  `RegEnumValueW`), os 10 GUIDs do NVI2 por classe RTTI (§10.29)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA14.md` — décima
  quarta rodada: fila (`QueueManager::Push`), orquestrador
  `NodeGraphRetention` inteiro, loops FG/BG com catch-up, executor e
  init/retarget de grafo, D3DKMT fechado (divergência "+1" refutada),
  parciais 2/3/4 na ordem de prioridade do Tonny (inventário NvAR,
  `.trtpkg`, tabela completa AR SDK 1.1.0 + NIM 1.1.0) (§10.33)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA15.md` — décima
  quinta rodada: Run do GazeWarp completo (só imagem+largura+altura
  por quadro, sem suavização no cliente), sample público
  `GazeRedirectionApp` do AR SDK (MIT, limiar de confiança 0,15,
  quaternion→matriz e média de quaternions), loader do
  `nvARPose.dll` (ordem exata de procura) com 3ª prova negativa do
  limiar de fechamento, gap exato da pose em 5 itens, FaceTrack
  (recorte + escala 3/4–1/1 com cache FNV-1a), argumento da thread
  provado (struct `{grafo, função}` + trampolim `FUN_1800bdd20`,
  primeiro erro em `grafo+0xb1c`), pipeline offline `[MDFLIO]`,
  BackgroundSourceSwap (commit do primeiro quadro, erros −40/−7503/
  −7505) e rebind com replay da imagem parada (§10.34)
- `inspecao-broadcast/INSPECAO_BROADCAST_RODADA16.md` — décima
  sexta rodada: os 9 workers do pipeline offline com nome de thread
  no código (`processPCMAudio`, `decodeAudio` MFT, `processAudioFrames`,
  `encodeAudioPCM`, `encodeAudio` AAC, `decodeVideo` CUDA/NVDEC,
  `processVideoFrames`, `encodeVideo` CUDA/NVENC com rotação,
  `mux` SinkWriter), produtora de fundo como thunk de 9 bytes,
  divisor do FaceTrack `(clamp(x,0,100)+100)×0,01` com limiares
  1.42/1.76/2.5, sinal de parada `FUN_1800d6080` (flag + 14
  broadcasts), `Initialize` + construtor com as flags de modo e o
  mapa de extensão (`.mp4`→0, `.m4a`/`.m4v`/`.wav`→1, `.mp3`→2),
  correção dos caminhos de arquivo da rodada 15 (`+0x0` = entrada,
  `+0x20` = saída) (§10.35)
- `v0.3.1/TESTE_VIDEOS.md` — teste com 7 vídeos e melhorias da v0.3.1

### 10.36 Décima sétima rodada — mux, encodeVideo/decodeVideo, codecs de áudio, entrada do File Processor, sonda e probe [EXE] (rodada 17)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA17.md`.

- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** A rodada 17 fechou o File Processor (área de
  arquivo), não o modelo dos olhos.
- **Ghidra runs CoreR17 / CoreR17b (todos EXIT=0): 530 + 1.648 linhas,
  projetos `ghidra_proj34/35`.** Reutilizado o descompilado da rodada
  16 (5.815 linhas) para `mux`, `encodeVideo` e `decodeVideo`.
- **`mux` (`FUN_1800d0060`) por inteiro:** CoInitializeEx +
  MFStartup → espera as fontes nas condvars → SinkWriter com a URL
  = arquivo de saída `+0x20` (falha → −9111) → streams de áudio
  (passthrough clona via `FUN_1800d9c90`; senão rate/canais via
  `FUN_1800d62f0`) e vídeo (passthrough clona com padrões interlace
  2, fps 1/1, frame size 30×1, bitrate 4.000.000; re-encode monta o
  tipo com o subtipo de `FUN_1800dabe0(+0x40)`, rotação
  `MF_MT_VIDEO_ROTATION`, sequence header `+0x590..+0x598` →
  `MF_MT_MPEG_SEQUENCE_HEADER`) → BeginWriting → **dreno
  intercalado por PTS** (anéis +0xa20 áudio / +0xa48 vídeo, escreve
  o menor timestamp +0x18 primeiro; CleanPoint +0x2c; stream 0 =
  áudio, 1 = vídeo) → Finalize (falha → −9111; sucesso →
  `+0xb28` = nº de amostras de vídeo, `+0x3df` = 1).
  **Nuance da classe 1 FECHADA: o `mux` NÃO distingue `.m4a`/`.m4v`
  de `.wav`** — o teste é só `+0x154 == 1` → subtipo PCM
  (`MFAudioFormat_PCM` `{00000001-...}`, 16 bits, block align
  canais×2); caminho AAC usa subtipo `{00001610-...}`, espera a
  flag `+0x588`, copia o blob de config `+0x4d0..+0x4d8` para
  `MF_MT_USER_DATA`, payload type 0, profile level 0x29 = 41 (AAC
  LC).
- **`decodeVideo` (`FUN_1800c8a80`) por inteiro:** cuInit /
  cuDeviceGet / cuCtxCreate (falhas −7512/−7512/−7600); NVDEC via
  `FUN_1800dec20` com codec de `*(param+0x128)`: **0→4 (H264),
  1→8 (HEVC), 2→0xb (11, AV1), outro→0xc (12)**; loop no anel de
  pacotes do demux `+0x268..+0x280` (mutex +0x288, condvar +0x2d8);
  decodifica com `FUN_1800df770`, entrega quadros via
  `FUN_1800bfdf0` no anel `+0x730..+0x748`; fim põe `+0x3da = 1`
  + broadcast +0x7a0. **`+0x490` = objeto-fonte de vídeo do demux;
  `+0x3e0` = o par de áudio.** [CORREÇÃO da rodada 18, ver §10.37:
  `+0x490` NÃO é o objeto demuxer — é um `IMFMediaType` clonado (o
  tipo de mídia de vídeo); `+0x3e0` é o tipo de áudio clonado.]
- **`encodeVideo` (`FUN_1800ccc40`) por inteiro:** codec de saída
  `+0x40` → GUIDs NVENC por VA: **0 → H264
  `{6BC82762-...}`; 1 → HEVC `{790CDC88-...}`; 2 → AV1
  `{0A352289-...}`**; outro → GUID zero. **Preset:
  `NV_ENC_PRESET_P4_GUID` `{90A7B826-DF06-4862-B9D2-CD6D73A08681}`
  — P4 = "Medium / Balanced (recommended)"** (confirmado por fonte
  externa, VisioForge). Exige dimensões `+0x498/+0x49c != 0`
  ("missing video dimensions from demux", −9110). Sessão NVENC:
  alloc 0x2060, `FUN_1800e8020(session, ctx, +0x4b8, +0x4bc)` —
  **+0x4b8 = altura, +0x4bc = largura** (prova do empacotamento MF
  de frame size) [CORREÇÃO da rodada 18, ver §10.37: `+0x4b8` é
  largura e `+0x4bc` é altura — a 17 tinha invertido]; `FUN_1800e3e40(session, params, &codecGUID,
  &presetGUID)`, versão dos params `0xf007000d`; rotação: se
  `+0x4c8 != 0` → params[0xb]=1, [0xf]=rotação, [0x10]=rotação×3/2,
  [0x23]=2; scratch de rotação `cuMemAlloc(+0x4b0 × +0x4ac × 4)` —
  **+0x4ac = largura, +0x4b0 = altura**. **Sequence header AV1 é
  RECONSTRUÍDO:** parseia OBUs (LEB128, bits de tipo), extrai com
  `FUN_1800c3900`, reconstrói via `FUN_1800bdb30` (primeiros bytes
  `0x81`,...), publica com "publishing sequence header (N bytes)
  for codec X", guardado por `FUN_1800c0770` em `+0x590..+0x598` +
  flag `+0x640`. **Duração do quadro `local_2980 =
  +0x4c4×10^7/+0x4c0`** (padrão 0x51615 = 333.333 = 30 fps) —
  **+0x4c0 = fps numerador, +0x4c4 = fps denominador**; PTS =
  duração × índice do quadro. Loop principal tira quadros BGRA do
  anel `+0x8f8..+0x918` (mutex +0x920, condvar +0x970, fim +0x3dc);
  tamanho tem que ser exatamente `+0x4b0×+0x4ac×4`; sem rotação →
  `FUN_1800e8800` (registra o quadro); com rotação → cuCtxPushCurrent,
  cópia para o scratch, ângulo = `360 − +0x4a0` (**contra-rotação
  para deixar em pé**), `FUN_1800de5b0` (kernel de rotação), sync —
  erros "staging the frame for rotation failed" / "rotation did not
  complete" / "restoring the stored orientation failed" (todos →
  −7600). Encode via (vtable+0x10); pacotes de saída (structs de
  0x28 bytes) vão para o anel +0xa48 via `FUN_1800d38c0` (stream 1,
  duração, keyframe = (type−2 < 2); pacotes AV1 extraídos de outro
  jeito via `FUN_1800c17f0`). Ao abortar/terminar: dreno via
  (vtable+0x18), `+0x3de = 1` + broadcast +0xac0.
- **`Initialize` conferido no assembly + chamador de
  `FUN_1800bbce0` (parcial → resolvido):** a saída descompilada da
  rodada 16 mostrava offsets `+0x29/+0x2a/+0x1f` com o aviso "Type
  propagation algorithm not settling" — **o assembly prova que os
  offsets reais são `+0x148/+0x150/+0x14c/+0x151/+0xf8/+0x40`**,
  então a tabela de flags da rodada 16 está certa; só a transcrição
  do Ghidra estava errada. Lição: com esse aviso, conferir no
  assembly. **Correção da rodada 16 (2º argumento de
  `FUN_1800cfbd0`): é `+0x88`, NÃO `+0x154`** (`mov 0x88(%rbx),
  %edx` antes dos dois `call 0x1800cfbd0`); `+0x154` só aparece no
  teste inline de passthrough. Tabela do `cfbd0`: param_2 ∈ {0,1}
  → codec tem que ser 0; == 2 → codec 1; == 3 → codec 2 ou 3;
  == −1 → nunca. Antes das decisões, o `Initialize` chama o probe
  `FUN_1800c1a10` com `pipeline+0x70` e **copia o bloco da fonte
  para o bloco de saída** (+0x90..+0xb8 → +0x104..+0x124,
  +0xb8..+0xc8 → +0x12c..+0x13c); `+0x13c` = +0xc8 (codec de áudio
  da fonte), `+0x101` = 1 (tem vídeo), `+0x102` = 1 (tem áudio),
  `+0x100` = 1. Codec de vídeo de saída `+0x40` = codec da fonte
  `+0x128` quando Auto (−2). Vídeo: efeitos (`+0x59 != 0`) sem
  vídeo → −9104; `+0x88 != 0` ou `+0x128 != 0` → erro −9102.
  **Chamador de `FUN_1800bbce0`: exatamente UM call site em todo
  o Core: `0x1800ba36c`, dentro de `FUN_1800ba210`.**
- **Nomes dos codecs de áudio 0..3 — RESOLVIDOS** (assembly de
  `FUN_1800dac30` + GUIDs por VA): o mapeador compara o GUID do
  subtipo (forma MF do `WAVE_FORMAT`) e devolve o código, guardado
  em `+0x10` do struct de áudio de 0x14 bytes `{sampleRate,
  channels, bits, bitrate_bps, codec}`: **0 = AAC**
  (`{00001610-...}`); **1 = MP3** (`{00000055-...}`, 0x55);
  **2 = PCM** (`{00000001-...}`); **3 = Opus** (`{0000704F-...}`,
  com fallback pelo fourcc "Opus" 0x7375704f); **4 = IEEE Float**
  (`{00000003-...}`); desconhecido → −1. Tabela de passthrough
  agora faz sentido total: MP4 → só AAC; classe 1 → {PCM, Opus};
  MP3 → MP3; **Float (4) nunca passa direto** (sempre re-encode).
  MP3 com efeitos de áudio é impossível (`+0x154 > 1` → "No audio
  encoder available..."; só há encoder AAC + PCM).
- **`FUN_180023170` — NÃO é trava/validação: é um destrutor de
  `std::vector`** (elementos de 0x2c0 = 704 bytes; libera
  `*param_1`, zera 3 qwords); chamado em `FUN_18012ade0` antes do
  move — destrói a fonte de fundo antiga antes de mover a nova
  para o slot `+0x888`. O que é um elemento de 0x2c0 continua sem
  nome (rodada 18).
- **`FUN_1800ba210` = `NvMxnCltMediaFileIO_CreateHandle`, o ponto
  de entrada EXPORTADO** (log "Entered
  NvMxnCltMediaFileIO_CreateHandle"); portões em ordem: param_1
  == 0 → "Handle is null", −4; param_2 == 0 → "Pipeline parameters
  are null", −41; param_3 == 0 → "Output pipeline info is null",
  −41; senão chama `FUN_1800bbce0`. **Quem chama o CreateHandle
  vive fora do Core** (UI Electron / MCP / outro chamador pela
  exportação) — fronteira.
- **`FUN_1800c1a10` = a sonda da fonte**, recebendo
  `pipeline+0x70`: (1) `+0x88 = FUN_1800db810(extensão da entrada)`
  — **+0x88 É a classe do container de entrada**; == −1 →
  "Input extension not in supported set {.mp4,.m4a,.mp3,.wav}:..."
  → −9116; (2) `FUN_1800c3bf0` = o probe do demux (SourceReader);
  (3) portões de validação em ordem, cada um somando 1 motivo em
  `+0xd8` via `FUN_1800c7420(bloco, N)` (N = 0 extensão, 1 sem
  streams, 2 codec de vídeo, 3 bit depth, 4 tamanho do quadro, 5
  codec de áudio): sem streams → "Source file has no video or audio
  streams"; com vídeo e (classe de entrada != 0 OU codec de vídeo
  `+0xb4` != 0) → "Source video codec is not supported. Codec: X"
  — **vídeo só entra como .mp4 (classe 0) + H264 (codec 0)**;
  HEVC/AV1 de entrada são recusados aqui mesmo o `decodeVideo`
  sabendo decodificá-los; bit depth (`+0xac`) > 8 → "Source video
  bit depth is not supported"; tamanho do quadro (`+0x90/+0x94`):
  0 → "unreadable", lado menor < 360 → "below 360p", lado maior >
  4096 → "exceeds 4096 per axis", ímpar → "frame size is odd";
  áudio: `cfbd0(codec de áudio +0xc8, classe de entrada +0x88)`
  falso → "Source audio codec is not supported. Codec: X" —
  **prova final de que +0x88 é a classe do container de entrada e
  `cfbd0` é "codec nativo deste container"**; fim: motivos
  (`+0xd8`) != 0 → "Source file is unsupported due to N reasons",
  −9116.
- **`FUN_1800db810` (classe do container de ENTRADA) — RESOLVIDO:**
  extrai a extensão (último `.` depois da última `/` ou `\`,
  ignorando `:` de drive), minúsculas (`tolower`), compara 4
  caracteres: **`.mp4` → 0; `.m4a` → 1; `.mp3` → 2; `.wav` → 3;
  outra → −1**. **Não há `.m4v` aqui** — o conjunto de entrada é
  `{.mp4, .m4a, .mp3, .wav}`, diferente do de saída (que tem
  `.m4v`): **`.m4v` não entra como fonte**.
- **`FUN_1800c3bf0` (o probe do demux) — RESOLVIDO:** zera o bloco
  e põe os padrões (codec de vídeo `+0xb4` = −1, codec de áudio
  `+0xc8` = −1, tamanho `+0x80` = 0, duração `+0xd0` = 0); checa o
  arquivo com `std::filesystem::status`: não existe → "Probe: file
  does not exist: ..." (−10005); não é arquivo regular → "Probe:
  path is not a file: ..." (−10002); tamanho 0 → "Probe: file is
  empty (size=0): ..." (−10002); CoInitializeEx + MFStartup
  (falha → −9117); `MFCreateSourceReaderFromURL` (falha →
  −10002); `FUN_1800dac30` extrai os metadados; **se a classe de
  entrada < 2 (.mp4 ou .m4a): `FUN_1800dc8a0` percorre as boxes do
  MP4** — retorna 2 → flag `+0x8e` (fragmentado) = 1 + log "Probe:
  ... is a fragmented MP4 (MF reported video bitrate X bps,
  duration Y ms)"; retorna 0 → "Probe: could not walk MP4 boxes
  of ... although MF opened it; reporting not fragmented". Ou seja,
  **o programa distingue MP4 fragmentado de MP4 normal**.
- **`FUN_1800dac30` = `extractStreamMetadata` — RESOLVIDO** (nome
  nos próprios logs): itera os streams com `GetNativeMediaType`
  (vtable +0x28) até falhar, para no primeiro vídeo + primeiro
  áudio. **Vídeo** (major "vids"): struct de 0x28 bytes — codec
  H264→0 / HEVC→1 / AV1→2 / outro→−1; dimensões: tenta o blob de
  16 bytes da chave `DAT_18025dd68`
  (`{D7388766-18FE-48C6-A177-EE894867C8C4}` — um `MFVideoArea` de
  16 bytes, segunda metade = largura/altura; **identidade exata
  não confirmada, candidato `MF_MT_MINIMUM_DISPLAY_APERTURE`**)
  e, se falhar, `MF_MT_FRAME_SIZE` (`{1652C33D-...}`); **fps** =
  `MF_MT_FRAME_RATE` (`{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}`,
  num/den); **bitrate** = `MF_MT_AVG_BITRATE`; **PAR** =
  `MF_MT_PIXEL_ASPECT_RATIO` (`{C6376A1E-...}`, num/den);
  **rotação** = `MF_MT_VIDEO_ROTATION` (só 90/180/270 entram, log
  "Source video is rotated X degrees for display; stored extents
  WxH"); **bit depth** do `MF_MT_MPEG2_PROFILE`: 0 → 0; H264 +
  profile 0x6e (110) → 10 bits, senão 8 bits; não-H264 → 0.
  **Layout do struct de vídeo (base `+0x90`):** `+0x00` largura,
  `+0x04` altura, `+0x08` fps num, `+0x0c` fps den, `+0x10`
  bitrate, `+0x14` PAR num, `+0x18` PAR den, `+0x1c` bit depth,
  `+0x20` rotação, `+0x24` codec. **Áudio** (major "auds"):
  struct de 0x14 bytes `{rate, canais, bits, bitrate_bps, codec}`
  — bitrate = avg bytes/s × 8, ou `MF_MT_AVG_BITRATE` se não
  houver; codec pela tabela acima. Para AAC loga
  "extractStreamMetadata: AAC source advertises Xch @ Y Hz,
  profileLevel=... payloadType=... audioSpecificConfigBytes=...";
  subtipo desconhecido → "extractStreamMetadata: audio subtype
  not recognised; Data1=0x... (fourcc='....')". **Duração:**
  `GetPresentationAttribute` (vtable +0x60) com a chave
  `DAT_18023ac70` → `+0xd0` (100 ns). **Layout do bloco da fonte
  (absoluto no pipeline):** `+0x70` caminho, `+0x80` tamanho do
  arquivo, `+0x88` classe de entrada, `+0x8c` tem vídeo, `+0x8d`
  tem áudio, `+0x8e` MP4 fragmentado, `+0x90..+0xb7` vídeo,
  `+0xb8..+0xcb` áudio, `+0xd0` duração, `+0xd8` nº de motivos +
  `+0xdc..` lista de motivos.
- **`FUN_1800c7420` (lista de motivos de rejeição):** anexa o
  código do motivo em `+0xdc..` (máx. 6, sem duplicar) e soma
  `+0xd8`; se cheia → log "Unsupported-reason list is full;
  dropping reason N".
- **`FUN_1800c0770` (publica o sequence header):** trava o mutex
  `+0x5a8`, copia a string para `+0x590`, põe `+0x640 = 1`
  (header pronto), destrava e dá broadcast em `+0x5f8` (o que o
  `mux` espera).
- **`FUN_1800c17f0` (extrator de pacotes AV1):** percorre os OBUs
  (LEB128) e **descarta os OBUs de tipo 1 (sequence header,
  `(b&0x78)==8`) e tipo 2 (temporal delimiter, `(b&0x78)==0x10`)**,
  copiando o resto — o sequence header vai separado pelo `+0x590`
  e o delimitador temporal não vai para o `mux`.
- **`FUN_1800d38c0` / `FUN_1800d2a40` (anel genérico de pacotes):**
  push copia um pacote de 0x30 bytes `{ptr, fim, tamanho,
  pts+0x18, duração+0x20, stream+0x28, keyframe+0x2c}` (cresce o
  anel com `FUN_1800c6110` se cheio, contagem em `+0x20`); pop
  libera o pacote da cabeça e anda o índice (`+0x18`), zerando-o
  quando esvazia. Layout do anel: `+0x08` array, `+0x10` máscara
  da capacidade, `+0x18` índice da cabeça, `+0x20` contagem.
- **`FUN_1800dabe0` (codec de vídeo → GUID MF):** −1/outro → GUID
  zero; **0 → `MFVideoFormat_H264` `{34363248-...}`; 1 →
  `MFVideoFormat_HEVC` `{43564548-...}`; 2 → `MFVideoFormat_AV1`
  `{31305641-...}`** — fecha o enum de vídeo 0=H264, 1=HEVC,
  2=AV1 em todo lugar.
- **`FUN_1800d9c90` = `CloneMediaType`** (MFCreateMediaType +
  CopyAllItems via vtable +0x100). **`FUN_1800d62f0` (rate/canais
  de áudio):** espera a flag `+0x488`; devolve `+0x480/+0x484`;
  **nuance: com efeitos de áudio (`+0x150 != 0`) e callback de
  saída (`+0x48 != 0`), o rate é FORÇADO para 48.000 Hz.**
  **`FUN_1800da8c0`:** enumera os tipos de saída do decoder MFT
  (vtable +0x70), escolhe o PCM, SetOutputType (vtable +0x80).
- **Correção de GUIDs [NET, complemento]:** `MF_MT_FRAME_RATE` =
  `{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}` (dd08) e
  `MF_MT_PIXEL_ASPECT_RATIO` = `{C6376A1E-8D0A-4027-BE45-
  6D9A0AD39BB6}` (dd18) — a rodada 17 tinha invertido os dois no
  relatório antes de corrigir (fonte: pacote `guid` de
  `windows-camera-go`, que cita os headers MF).
  `MF_MT_FRAME_SIZE` = `{1652C33D-...}` (dcf8) estava certo.
- **Novos itens p/ v0.4 (MAPEAMENTO_COMPLETO.md itens 37–39;
  PLANO_MESTRE.md §7.3 itens 20–22):** preset P4 como padrão +
  contra-rotação (360° − ângulo da fonte) antes de codificar, BGRA
  ×4 bytes; validar a fonte com portões em ordem (extensão →
  streams → codec → bit depth → resolução 360p–4096, par) contando
  todos os motivos de rejeição; probe da fonte antes de tudo
  (existir, ser arquivo, não estar vazio, abrir no SourceReader,
  extrair metadados) com a distinção MP4 fragmentado vs normal e a
  lista de motivos sem duplicar, máx. 6.
- **Abertos para a 18:** quem cria `+0x3e0`/`+0x490` (fontes do
  demux); de onde vêm os campos de encode `+0x4c0`/`+0x4c4` (fps),
  `+0x498`/`+0x49c` (dimensões), `+0x4b8`/`+0x4bc`, `+0x4b4`,
  `+0x4c8` e a ligação da rotação `+0x124` → `+0x4a0`; o que é um
  elemento de 0x2c0 bytes do vetor do `FUN_180023170`;
  `FUN_1800dc8a0` (andador de boxes do MP4); identidade exata da
  chave `{D7388766-...}`; helpers NVDEC/NVENC (`df770`, `dec20`,
  `df210`, `e8020`, `e3e40`, `e6cb0`, `e8800`); quem chama
  `CreateHandle` fora do Core (fronteira). OTA offline só com
  decisão do Tonny.

### 10.37 Décima oitava rodada — demux, campos de encode, `run`, andador de boxes, chave de aperture, helpers NVDEC/NVENC, `BackgroundSourceSwap` e `NodeGraphRetention` [EXE] (rodada 18)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA18.md`.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).** A rodada 18
  fechou o File Processor de ponta a ponta, não o modelo dos olhos.
- **Ghidra runs CoreR18 / CoreR18b (todos EXIT=0): 1.793 + 2.074
  linhas, projetos `ghidra_proj36/37`.** Reutilizado o descompilado
  das rodadas 16–17 (`mux`, `encodeVideo`, `decodeVideo`,
  `Initialize`, construtor).
- **Demux (`FUN_1800c92f0`) por inteiro:** `CoInitializeEx` +
  `MFStartup(0x20070, 0)` (falha → −9107) → resolve o caminho p/
  URL → `MFCreateSourceReaderFromURL` (falha → −10002) →
  `GetNativeMediaType` com `FIRST_AUDIO_STREAM` (−3) e
  `FIRST_VIDEO_STREAM` (−4) → `FUN_1800d9c90` (`CloneMediaType`)
  clona o tipo de áudio em `+0x3e0` e o de vídeo em `+0x490`
  (**correção da 18: `+0x490` NÃO é "o objeto demuxer" — é um
  `IMFMediaType` clonado**). Enumera streams pelo major type GUID
  ("auds"/"vids"); `output_fps_multiplier` (`+0x68`, 1–4, senão
  log `"Invalid output_fps_multiplier=X; clamping to 1"`). Áudio
  p/ re-encode PCM/Opus (`+0x148==2` e `+0x13c ∈ {2,3}`): força
  saída PCM16 no SourceReader. Estimativas: `+0xa18` = nº total de
  quadros, `+0xa10` = amostras de áudio.
- **Campos de encode do pipeline — quem escreve é o demux, só em
  re-encode (`+0x14c==2`):** `+0x498`/`+0x49c` = largura/altura da
  fonte; `+0x4b8`/`+0x4bc` = largura/altura de saída (pedida ou da
  fonte); `+0x4a0` = rotação (`+0x124` — a ligação é a linha
  `mov 0x124(%rdi),%eax; mov %eax,0x4a0(%rdi)`); `+0x4b4` = 1 se
  há efeitos e rotação != 0; `+0x4a4`/`+0x4a8` = dimensões "em pé";
  `+0x4ac`/`+0x4b0` = o que o processador emite; `+0x4c0`/`+0x4c4`
  = fps (fonte × multiplicador, padrão 30/1); `+0x4c8` = bitrate —
  preferido: `MF_MT_AVG_BITRATE` da fonte escalado pela razão de
  áreas (teto 60 Mbps, só no upscale); fallback: 0,1 bit por pixel
  por quadro (piso 1 Mbps, teto 60 Mbps). **CORREÇÃO da 17:
  `+0x4b8` é largura e `+0x4bc` é altura (a 17 tinha invertido).**
- **`run` (`FUN_1800d5120`) por inteiro:** portão `+0xf8==0` →
  −3; 7 threads via trampolim `FUN_1800bdd20` (áudio A, decode,
  áudio B, processVideo, áudio C, encode, mux — slots `+0x368`
  a `+0x3c8`, duplicado → `terminate()`); o demux roda **síncrono
  na thread do `run`, depois das threads de pé**; fim: erro
  `+0xb1c` (primeiro erro vence) ou `"Pipeline finished in X ms"`.
- **MP4 fragmentado (`FUN_1800dc8a0`):** anda boxes de nível
  superior (máx. 1024); fragmentado = `moov` com `mvex` + pelo
  menos um `moof` (retorna 2); `mvex` sem `moof` = 1 (tratado
  como não-fragmentado em silêncio); 0 = não andou.
- **Chave `{D7388766-18FE-48C6-A177-EE894867C8C4}` RESOLVIDA:
  `MF_MT_MINIMUM_DISPLAY_APERTURE`.** Provas: bytes no `.rdata`;
  o código lê blob de 16 bytes e usa a 2ª metade como
  largura/altura (`MFVideoArea`); doc Microsoft "Picture Aspect
  Ratio" mostra o mesmo padrão canônico com fallback
  `MF_MT_GEOMETRIC_APERTURE` → `MF_MT_FRAME_SIZE`; tópico
  Microsoft Q&A "Media Foundation Wrong Size for Video" confirma
  que a área válida vai em `MF_MT_MINIMUM_DISPLAY_APERTURE`;
  commit do Wine lista o GUID no mesmo bloco de outros GUIDs
  idênticos aos do DLL. Ressalva: a linha literal `DEFINE_GUID`
  não foi vista impressa numa fonte aberta (GitLab negou acesso).
- **Helpers NVDEC/NVENC:** `df770` = `NvDecoder::Decode`
  (`CUVIDSOURCEDATAPACKET`, `cuvidParseVideoData`, throw linha
  946); `dec20` = construtor do `NvDecoder` (`cuvidCtxLockCreate`,
  stream próprio ou externo, `cuvidCreateVideoParser` com
  callbacks Sequence/DecodePicture/DisplayPicture/GetOperatingPoint/
  GetSEIMsg; **debug deixado no código: abre `sei_message.txt`
  p/ escrita quando o flag SEI está ligado**); `df210` =
  destrutor; `e8020` = construtor `NvEncoderCuda` (portões:
  `m_hEncoder==0` → throw linha 38, `cuContext==0` → throw linha
  43); `e3e40` = `CreateDefaultEncoderParams` (versões
  `0xf009000d`/`0xf007000d`, consulta de preset, ramos H264/HEVC/
  AV1 pelos GUIDs em 0x18023e350/360/370); `e6cb0` =
  `GetSequenceParams` (buffer 0x400, `nvEncGetSequenceParams`);
  `e8800` = `CopyToDeviceFrame` (portão: tipo de memória 1 ou 2;
  `CUDA_MEMCPY2D` por plano, async com stream). Fonte interna:
  `C:\builds\maxine-clients\maxine-thin-client\core\libs\
  mediafile_io\src\windows\NvDecoder.cpp` /
  `NvEncoderCuda.cpp` / `NvEncoder.cpp`. Thunks `0x180104xxx`
  são wrappers de carregamento tardio (nome exato da função CUDA
  não está no binário).
  **[CORREÇÃO da rodada 19:** a "consulta de preset" do `e3e40`
  não é `nvEncGetEncodePresetConfig` — o ponteiro em `+0x58` é
  `nvEncGetEncodeCaps` e a struct é `NV_ENC_CAPS_PARAM` (versão
  `0x7001000d`, `capsToQuery = 30`); o valor 30 do enum
  `NV_ENC_CAPS` continua sem identificar. E `+0x10` do encoder é
  o `m_hEncoder` (a tabela `m_nvenc` está em `+0xa10`), não o
  `m_nvenc` como a rodada 18 escreveu. Os valores
  `0x40000001`/`0x40000002` = **NV16/P210 confirmados** na rodada
  19 (aparecem literalmente nos switches dos 5 helpers de plano
  do encoder). Ver §10.38.]
- **Elemento de 0x2c0 bytes RESOLVIDO (papel; conteúdo parcial):**
  é o **bloco de parâmetros de um nó do grafo** (POD de 704
  bytes); o vetor em `+0x888` é a cópia retida
  (`NodeGraphRetention`), o de `+0x290` é a de preparo.
  `FUN_18012b5b0` = `BackgroundSourceSwap` (primeiro quadro do
  fundo — imagem ou vídeo — com wrapper `FUN_18011d600`/`e0`,
  pacote com timestamp de QPC, retarget do produtor, thread
  própria p/ vídeo via `FUN_180016610`); `FUN_180130100` =
  `update params` (reconciliação incremental por padrão;
  completa via `FUN_18012f330` só se o processador está parado
  ou a atualização falha). O mapa campo a campo do bloco
  continua desconhecido (padrões `-1,0`, `0,1`, `0,2`, `0,5`,
  int 21 — vivem nas structs do SDK, sem símbolos).
- **`FUN_1800d4380` = `receiveVideoPacket`:** fila de vídeo
  `+0x8f8` com backpressure (máx. 16 pacotes, condvar `+0x9b8`),
  broadcast `+0x970`, erro **−9112** p/ pacote nulo/vazio.
  Chamadores: wrapper 0x1800bca30 (demux, passthrough) e
  `processVideoFrames` (re-encode). **Correção:** as escritas
  `+0x4b4=0`/`+0x4c0=30`/`+0x4c4=1` em 0x1800d4625/0x1800d4636
  estão em `FUN_1800d4550` (cleanup/reset), não em `d4380` —
  o `d4550` solta `+0x490` e repõe os padrões do construtor.
- **Novos itens p/ v0.4 (40–43):** demux guarda clones dos tipos
  nativos e força PCM16 no re-encode; bitrate alvo = bitrate da
  fonte escalado pela razão de áreas, senão 0,1 bpp (piso 1 Mbps,
  teto 60 Mbps); distinguir MP4 fragmentado andando as boxes +
  ler `MF_MT_MINIMUM_DISPLAY_APERTURE` antes de
  `MF_MT_FRAME_SIZE`; parâmetros dos nós retidos + reconciliação
  só quando precisa + backpressure de 16 pacotes + erro −9112.
- **Abertos para a 19:** `FUN_18012f330` (reconciliação completa)
  e `FUN_180129510` (aplicar parâmetros no nó `+0x3b8`); quem
  escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`;
  callbacks do parser NVDEC e helpers de plano do
  `CopyToDeviceFrame`; `FUN_1800d4550` (cleanup) por inteiro;
  `FUN_18012b070` e `FUN_180115590` (para nomear a classe do
  grafo). OTA offline só com decisão do Tonny.

### 10.38 Décima nona rodada — reconciliação completa e incremental por dentro, quem escreve os campos do `NvEncoder`, callbacks NVDEC por inteiro, helpers de plano, cleanup e PushVideoFrame [EXE] (rodada 19)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA19.md`.

- **Ghidra runs CoreR19 / CoreR19b (todos EXIT=0): 1.680 + 1.618
  linhas, projetos `ghidra_proj38/39`.** Lição operacional: não
  lançar o Ghidra via `nohup ... &` dentro de um exec curto (o
  grupo de processos morre); lançar como exec direto em primeiro
  plano e deixar o runtime acompanhar a sessão.
- **Reconciliação completa (`FUN_18012f330`,
  "SetEffectCombinations") por inteiro:** portão frame generation
  (efeito id 20 com enabled → `FUN_18014dd90()`; se indisponível,
  log linha 1235 e retorno −7382); flag `+0x101 = 1`
  ("reconciliando"); vetor vazio + streaming → para o processador
  (`+0x100`/`+0x3a8`/`+0x278` = 0, join da thread `+0x108`/`+0x110`,
  `FUN_18012de20(grafo, 0)`); vetor não vazio + parado → sobe a
  thread BG `FUN_180016610` (a mesma do `BackgroundSourceSwap`);
  por elemento, id 2 → `grafo+0x3a8` = byte +0x48 ("é vídeo" do
  fundo); espera > 25 ms pelo lock → log com `effectCount`,
  `fgxEnabled`, `bgReplaceEnabled`, `bgVideoStream`,
  `fgPushLockWaitMs`, `totalWaitMs` (linha 1312); aplica no nó via
  `FUN_180128fb0(grafo+0x3b8, ...)`; se 0 e `+0x102 == 0`, cria o
  objeto de 0xd0 bytes em `+0x8a0` (mutex `+0x50`, callback
  `FUN_18012e570` em `+0xb0`, back-pointer em `+0xb8`, timeout
  30000 em `+0xc0`, timestamp QPC em `+0xc8`) com thread
  `FUN_180016820`; Basic falhou → log linha 1257 e mapeia o status
  (46 → −7384, 19 → −7385, resto → −7383). O vetor de entrada é
  destruído em todos os caminhos.
- **Aplicar parâmetros no nó (`FUN_180129510`, incremental) por
  inteiro:** `param_1` é o nó (`grafo+0x3b8`); portões
  `nó+0x100 == 0` ("basic-not-initialized", linha 797) e
  `nó+0x58 == 0` ("null-node-manager", linha 802) → retorno 2
  (precisa da completa); por elemento copia 696 bytes (a partir
  de +8; os 8 primeiros = id) para o slot (`FUN_18011fce0`,
  escreve em `slot+0x18`); `FUN_180123c50` (converter); hash
  FNV-1a (offset `0xcbf29ce484222325`, primo `0x100000001b3`) na
  lista em nó+`0xa8`, regenera o bloco (`FUN_1801285a0`) e escreve
  no slot (`FUN_180120220`); preset ausente na lista em nó+`0x68`
  → log "missing-preset" (linha 839), retorno 2;
  `FUN_18014c1b0(node_manager, cópia de nó+0x188..0x1b4, nó+0x60)`
  ("set node parameters"): 0 → retorno 0, senão log linha 846 e
  retorno 2. Retornos: 0 = aplicado, 2 = completa, outro = status
  de `123c50`.
- **Quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`
  RESOLVIDO:** o construtor base `FUN_1800e3640(this, deviceType,
  pDevice, largura, altura, formato, delay, b1..b4)` — `+0x11f0` =
  largura, `+0x11f4` = altura, `+0x11f8` = formato do buffer,
  `+0x2004` = delay, `+0x2028` = CUcontext, `+0x2030` =
  deviceType; zera a tabela NVENC (`+0xa10`, 0x708 bytes) e a
  config (`+0x1200`, 0xe00); abre a sessão com
  `NV_ENC_OPEN_ENCODE_SESSION_EX_PARAMS` (versão `0x7001000d`,
  apiVersion 13) via `nvEncOpenEncodeSessionEx` (`+0x108`); falha
  → exceção linha 70. `NvEncoderCuda` só repassa com deviceType
  = 1 (`NV_ENC_DEVICE_TYPE_CUDA`). Dois call sites com os mesmos
  valores fixos (formato `0x1000000` = ARGB, delay 3, bytes 0/0/1):
  `FUN_1800c4a10` (1280×720 — a sonda `QuerySupportedVideoCodecs`,
  que cria um encoder descartável só para perguntar os codecs) e
  `encodeVideo` `FUN_1800ccc40` (`+0x4b8`×`+0x4bc`, só cria se
  `+0x498`/`+0x49c` != 0). Ou seja: **o encoder do File Processor
  sempre recebe ARGB 8 bits**. Versões de struct implicam **NVENC
  API 13.0**. **Correções da 18 (anotadas no trecho antigo):**
  `+0x10` é o `m_hEncoder` (a tabela `m_nvenc` está em `+0xa10`);
  o ponteiro em `+0x58` é `nvEncGetEncodeCaps`
  (`NV_ENC_CAPS_PARAM`, `capsToQuery = 30`), não
  `nvEncGetEncodePresetConfig` — o valor 30 do enum `NV_ENC_CAPS`
  continua sem identificar.
- **Callbacks do parser NVDEC por inteiro:** os 4 endereços são
  thunks — `0x1800e23a0` = despacho virtual (`mov (%rcx),%rax;
  jmp *(%rax)`, 1º slot da vtable do `NvDecoder`, alvo ainda não
  identificado); `0x1800e00c0` = `jmp 0x1800dfcc0`;
  `0x1800e0f40` = `jmp 0x1800e00d0`; `0x1800e0f50` = `jmp
  0x1800dfa50` (handler SEI, ainda não descompilado).
  `FUN_1800e0f60` = `HandleVideoSequence` (comparado com o sample
  público do SDK — o DLL é um fork da Maxine): portões caps/
  resolução/MBCount (throws linhas 225–227, 230, 244, 257);
  reconfiguração via `FUN_1800e23b0` se o decoder já existe;
  formato de saída em `+0x4c` por croma/bit depth — **0 = NV12, 1
  = P016, 2 = YUV444, 3 = YUV444_16Bit, 4 = NV16, 5 = P216** — com
  fallback 0→1→2→3→4→5 pela máscara de caps (senão throw "No
  supported output format found", linha 300); nº de planos de
  croma `+0x38` = 1 por padrão, 2 só para os formatos 2 e 3 (a
  jump table em `0x1800e237c` é o switch por formato — `mov
  0xe237c(%r8,%rsi,4),%ecx` em `0x1800e1817`, com o caso 2 em
  `0x1800e1824` e a escrita em `0x1800e1829: mov %edx,0x38(%r14)`;
  ao lado, `0x1800e17dc` escreve a altura de croma em `+0x34`).
  **[Correção da rodada 21:** o rótulo antigo "deinterlace
  `+0x38` = 1 (Bob) / 2 (Adaptive)" estava errado — era um
  palpite pelos valores 1/2 coincidirem com o enum
  `cudaVideoDeinterlaceMode` (Bob=1, Adaptive=2). O campo é o
  nº de planos de croma: 1 para 420/422, 2 para 444. Prova: o
  `HandlePictureDisplay` (`e00d0`) usa o `+0x38` como
  multiplicador da altura de croma no tamanho do quadro em host
  e só copia o 2º plano extra quando `+0x38 == 2`. Ver §3.3.2 do
  relatório da 21.]; retorna
  `min_num_decode_surfaces` (byte +0xf do `CUVIDEOFORMAT`).
  `FUN_1800dfcc0` = `HandlePictureDecode`: espera de
  reconfiguração com `+0x90f` (máximo com `CurrPicIdx`, campo
  +0xc4 p/ AV1, +0xb8/+0xbc p/ VC1; loop com `Sleep(1)`, teto 1000
  iterações, senão devolve 0); mapa `+0xe4[CurrPicIdx]`; display
  imediato se `+0x90d` (chama `HandlePictureDisplay` direto —
  por isso o construtor anula o `pfnDisplayPicture` nesse modo).
  **[Correção da rodada 20:** o flag `+0x90f` é sempre 0 nesta
  build (os dois call sites do construtor passam `param_14 = 0`),
  então essa espera de reconfiguração é código morto — nunca
  executa. E o valor 2 que o `+0x90f` escreveria no offset 20 do
  `CUVIDPARSERPARAMS` não é `uReserved1[0]` (leitura da 19 pelo
  header antigo): é o bit 1 do dword de flags do layout atual,
  cujo `bAnnexb` documentado é o bit 0. Ver §10.39.]
  `FUN_1800e00d0` = `HandlePictureDisplay`: despejo SEI (flag
  `+0x90e`, 2 buffers por quadro em `+0x170`/`+0x178`/`+0x180`,
  tamanhos por tipo — 1 → 64 bytes, 4/5 → tamanho da tabela, 137
  → 24, 144 → 8, 147 → 1; AV1 escreve o tamanho cheio);
  `cuvidMapVideoFrame64` + `cuvidGetDecodeStatus` (log "Decode
  Error occurred for picture %d" se status 8/9); aloca quadro se
  faltar (host `new[]`, device `cuMemAlloc`/`cuMemAllocPitch`,
  pitch em `+0x7e8`); 2 cópias `cuMemcpy2DAsync` (luma + croma)
  e 3ª só se Adaptive; `cuvidUnmapVideoFrame64`; timestamp em
  `+0xc0`. `FUN_1800dfc30` = `pfnGetOperatingPoint` (só AV1, ponto
  em `+0x908`, `bOutputAllLayers` em `+0x90c`, retorno `(byte
  +0x90c << 10) | ponto`).
- **Helpers de plano do `NvEncoder` (os 5, por inteiro):**
  `e5ea0` = `GetChromaSubPlaneOffsets` (linha 962),
  `e5be0` = `GetChromaHeight` (989), `e5d40` = `GetChromaPitch`
  (929), `e6150` = `GetChromaWidthInBytes` (1020), `e6e70` =
  `GetWidthInBytes` (877) — tabelas por formato (NV12/YV12/IYUV/
  YUV444/YUV420_10BIT/YUV444_10BIT/ARGB/ARGB10/AYUV/ABGR/ABGR10/
  NV16/P210), todos com throw "Invalid Buffer format" (código 8).
  **Fechamentos:** `0x40000001`/`0x40000002` = **NV16/P210
  confirmados** (aparecem literalmente nos 5 switches); e o **U8
  (`0x40000000`) não está em nenhum dos 5 switches** (cai no
  throw) — divergência do sample público do SDK, que inclui o U8.
- **`FUN_1800d4550` (cleanup/reset) por inteiro:** resets atômicos
  (`xchg`) de `+0xb18`/`+0xb1c`/`+0x3d8–0x3df`; Release COM de
  `+0x3e0`/`+0x490`; escalares zerados e `+0x4c0 = 30`,
  `+0x4c4 = 1`; esvazia os vetores `+0x4d0`/`+0x590` sob as travas
  `+0x4f0`/`+0x5a8`; limpa o mapa `+0x158` e 4 mapas
  (`+0x260`/`+0x648`/`+0x728`/`+0x830`, chaves desconhecidas)
  **CORREÇÃO da 24 (§10.43): os 4 NÃO são mapas — são rings
  (`+0x260` ring de pacotes de vídeo do demux, `+0x648` ring
  PCM, `+0x728` ring de quadros decodificados, `+0x830` ring
  PCM); o padrão do destrutor não distingue mapa de ring.**;
  limpa as filas `+0x8f8` (vídeo) e `+0xa20`/`+0xa48` (áudio);
  zera os contadores e **retorna o valor antigo de `+0xa18`**
  (estimativa de quadros totais). NÃO reseta: threads
  `+0x368–0x3c8`, config, metadados, `+0xf8`, `+0xb20`, `+0x140`.
- **`FUN_18012b070` = PushVideoFrame por inteiro:** 7 args
  (`grafo, dados, param_3, param_4, param_5, param_6=callback,
  camada`); camada 1 = fundo, 0 = vídeo principal, outro = erro
  −40; portão `+0x4b8 == 0` (Basic não inicializado) → caminho D:
  reconstrói o grafo a partir dos retidos (`FUN_180076430` +
  `FUN_18012f220`) e reempurra o fundo guardado via
  `BackgroundSourceSwap`; quadros descartados sem fila: evento
  0x21 se camada 1, log "Queue is not created..." **1 vez a cada
  1000 quadros** (contador atômico global com teto 1000). Caminho
  A (fundo): gerencia o buffer retido `+0x3b0` (realoca se as
  dimensões mudaram), copia os dados (NULL → memset zero + errno
  22 EINVAL) e chama `BackgroundSourceSwap`. Caminho B (vídeo):
  chama `FUN_18012caa0` (push normal, 706 bytes — fica para a
  20). `FUN_180115590` = invólucro fino do `update params`
  (copia o vetor com `FUN_180076430`, chama `FUN_180130100`,
  destrói o vetor sempre). **Nome da classe do grafo:**
  `NodeGraphRetention` (nome dos logs; tag `[OFEFCT] `; sem RTTI
  no DLL, o nome C++ original continua desconhecido). Bônus:
  existe um `PushVideoFrameOffline` (variante do File Processor,
  não descompilada).
- **Mapa do bloco 0x2c0 (parcial, novo):** byte +0 = id do efeito,
  byte +8 = enabled; no efeito 2, bytes +0x48/+0x49 = flags "é
  vídeo"/"bgVideoStream". O resto continua sem mapa.
- **Novos itens p/ v0.4 (44–48):** encoder sempre ARGB, delay 3,
  sessão NVENC API 13; push com 2 camadas + reconstrução a partir
  dos retidos + log de descarte 1/1000; reconciliação incremental
  como caminho normal (vetor sempre consumido); display imediato
  após decodificar + espera de reconfiguração de 1000 ms +
  helpers de plano como tabelas prontas; reset que preserva
  config/metadados e devolve o total de quadros.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e 7),
  5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 20:** `FUN_1800dfa50` (handler SEI) e o alvo do
  1º slot da vtable do `NvDecoder`; `FUN_1800e23b0`
  (reconfiguração do decoder); `FUN_18012caa0` (push normal);
  `FUN_180128fb0` (aplicar no nó na completa); `FUN_1800c4a10`
  (resto do `QuerySupportedVideoCodecs`); `PushVideoFrameOffline`;
  `FUN_18012de20`/`FUN_18012df60` e o objeto 0xd0 bytes em
  `+0x8a0`; enum `NV_ENC_CAPS` valor 30; tipos SEI 136/137/144/
  147; o 2 em `uReserved1[0]` **[correção da rodada 20: não é
  `uReserved1[0]` — é o bit 1 do dword de flags no offset 20 do
  `CUVIDPARSERPARAMS`, e o flag `+0x90f` que o escreveria é
  sempre 0 nesta build]**; dwords AV1 em +0x40/+0x44; mapa
  completo do bloco 0x2c0. OTA offline só com decisão do Tonny.

### 10.39 Vigésima rodada — handler SEI, reconfiguração do decoder, push normal, aplicar-no-nó, sonda de codecs H264-somente, pipeline offline, parar/notificar, objeto de ociosidade e enums conferidos [EXE] (rodada 20)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA20.md`.

- **Ghidra run CoreR20 (EXIT=0): 13 funções, 1.529 linhas,
  projeto `ghidra_proj40`.**
- **Handler SEI (`FUN_1800dfa50` = `NvDecoder::GetSEIMessage`)
  por inteiro:** `CUVIDSEIMESSAGEINFO` = `{+0x00 dados, +0x08
  tabela (entradas 8 bytes {tipo, tamanho}), +0x10 nº msgs, +0x14
  picture_index}`; portão `picture_index > 31` → log `"Invalid
  picture index (%d)"`, retorno 0; soma os tamanhos; `+0x168`
  (`m_pCurrSEIMessage`, struct 0x18 bytes) NULL → log `"Out of
  Memory, Allocation failed for m_pCurrSEIMessage"` (log enganoso:
  testa o ponteiro, não o malloc); `malloc` + `memcpy` dos dados
  e da tabela; guarda no slot do quadro — slot A em `+0x170 +
  idx*0x30`, se ocupado slot B em `+0x188 + idx*0x30`; retorno 1.
  **2 slots por quadro, 32 quadros** (`+0x170..+0x770`, 0x600
  bytes); `+0x770` = `FILE* sei_message.txt`. O handler não
  interpreta tipos — só copia.
- **1º slot da vtable do `NvDecoder` RESOLVIDO:** vtable em
  `0x18023da48`; slot 0 = `0x1800e0f60` = `HandleVideoSequence`;
  os qwords seguintes são strings da tabela de nomes de codec —
  **vtable de um único slot**. Os 4 callbacks do parser estão
  todos resolvidos (`e23a0` = despacho virtual para
  `HandleVideoSequence`; `e00c0` → `dfcc0`; `e0f40` → `e00d0`;
  `e0f50` → `dfa50`).
- **`FUN_1800e23b0` = `NvDecoder::ReconfigureDecoder` por
  inteiro:** portões — mudança de bit depth → throw
  `"Reconfigure Not supported for bit depth change"` (código
  0x321); mudança de croma → throw `"...chroma format change"`;
  resolução acima do máximo → throw `"...width/height >
  maxwidth/maxheight"`, **exceto VP9 com `+0x8f8 == 0`** (tolerado,
  retorno 1, sem reconfigurar); só mudou a área de exibição →
  atualização barata (`+0x2c`/`+0x30`/`+0x34` via `df910`, `+0x38`
  via `df960`), retorno 1. Caminho completo: monta
  `CUVIDRECONFIGUREDECODERINFO`, copia o formato novo para
  `+0x58..+0x94`, recalcula crop/resize; se `+0x90f == 0` e
  `+0x910 < min_num_decode_surfaces` → `+0x910 = min`, `+0x8fa =
  1`; `cuvidReconfigureDecoder`; log `"Session Reconfigure Time:
  X ms"`; sucesso → `+0x8fa = 0`, **retorno `+0x910`**; falha →
  log `"Failed to Reconfigure Decoder"`, retorno 0.
- **Push normal (`FUN_18012caa0`) por inteiro:** `(grafo, dados,
  param_3, altura, largura, param_6)`; trava `+0x228`; se
  `+0x878 == 0` cria o objeto CPU via `FUN_18011d600(largura,
  altura, 7, 1)` — falha → `"Failed to create CPU memory"`,
  retorno `0xffffe2af` = **−7381 (código novo da família)**; se
  as dims mudaram, realoca via `FUN_18011d8e0` — falha →
  `"Failed to allocate CPU memory"`, −7381. `*(obj+0x20) = dados`
  — **o quadro NÃO é copiado**, o objeto só aponta para o buffer
  do chamador. Descritor `{0, tipo=3, largura, altura, 0, 0,
  flags, objPtr, param_6, contadorSequencialGlobal
  (DAT_1802ac3f8), timestampQPCns}` → `FUN_180122370(grafo+0x3b8,
  &desc, grafo+0x6d)`; sucesso 0, senão −1; destrava sempre.
- **Aplicar no nó (`FUN_180128fb0` = `EffectCombinationUpdate`)
  por inteiro:** log begin com `count` = (fim−início)/0x2c0 (4ª
  confirmação do tamanho 704); trava o mutex do nó; `+0x1b8 =
  0`, zera o vetor `+0x218`, `+0x238 = 0`; `125b70` + `1389b0`;
  se `+0x58 != 0`: `14ced0` + `14cf40`; se `+0x1e0 != 0`: log
  `"Previous node manager state cache not cleared - destroying
  now"` + `125550`; se `+0x58 != 0`: `13fc00`; `07d0c0` **limpa a
  tabela de slots**; por elemento copia 696 bytes (a partir de
  +8) e `076000` insere na tabela limpa — **a completa reconstrói
  a tabela do zero; a incremental atualiza no lugar**. Vetor
  vazio → `134290` + `125550` + `122eb0` (desmonta); senão
  `126460`; se 0 → `125970`; senão log `"Skipping frame-gen eager
  load because node graph initialization failed | status="` —
  **frame generation tem eager load opcional; falha só pula**.
  Retorno = status do `126460`.
- **Sonda `FUN_1800c4a10` = `QuerySupportedVideoCodecs` por
  inteiro:** saída struct 3 bytes `{h264@0, hevc@1, av1@2}`;
  `cuInit(0)` → falha: −2; `cuDeviceGet(&dev,0)` → −2;
  `cuCtxCreate(&ctx,0,dev)` → −2. Cria `NvEncoderCuda`
  descartável (0x2060 bytes, 1280×720, ARGB, delay 3); copia o
  GUID de 16 bytes de `DAT_18023af08`, chama `FUN_1800e5b30
  (encoder, &guid, 0x10)`; `h264 = (retorno > 0)`; `hevc = 0`,
  `av1 = 0` (zerados, nunca escritos). Destrutor `FUN_1800e8200`,
  `cuCtxDestroy`, log `"[MDFLIO]QuerySupportedVideoCodecs:
  h264=X hevc=Y av1=Z"`, retorno 0. **GUID lido direto do DLL =
  `{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}` =
  `NV_ENC_CODEC_H264_GUID`; os dois GUIDs seguintes na mesma
  tabela são HEVC `{790CDC88-4522-4D7B-9425-BDA9975F7603}` e AV1
  `{0A352289-0AA7-4759-862D-5D15CD16D254}`, mas o `c4a10` não os
  usa — a sonda é H264-somente e devolve `hevc=0, av1=0`
  sempre.**
- **Pipeline offline por inteiro:** `FUN_180079ea0` =
  `PushVideoFrameOffline` — se `*(processador+0x338) == 0` →
  log `"PushVideoFrameOffline: offline video processor not
  initialized; dropping frame"`, retorno −4; senão repassa para
  `FUN_180115300` (push offline real, não descompilado).
  `FUN_180038ff0` = `HandleMediaIOVideoDataCallback` (roteador):
  estado global via `FUN_18002e520()`; se `*(global+0xf570) ==
  0` → offline (`FUN_180079ea0(global+0x2668,...)`), falha → log
  `"HandleMediaIOVideoDataCallback: PushVideoFrameOffline failed:
  X"`; senão, dados nulos → 0, senão `FUN_1800739e0
  (global+0x2660, *(global+0xf568),...)` (caminho ao vivo, não
  descompilado). `+0x2668` = contêiner do processador offline,
  `+0x2660` = pipeline ao vivo, `+0xf568` = ponteiro passado aos
  dois. `FUN_180033a40` = `InitLocalProcessorOffline`: vídeo sem
  stream → log; se `+0xf570 == 0`: `20e70` + `07e120` (init vídeo
  offline) com cronômetro — falha → status em `+0xf58c` (LOCK),
  `0278c0(..., "initVideoProcessorOffline", status)`, `+0xf588 =
  0`, string `"Media file processing - offline video processor
  init failed"` + `043280` (reporta erro), limpeza, retorno =
  status; sucesso → log `"video processor initialized with X
  effect(s)"` (X = (fim−início)/0x2c0 — 5ª confirmação do 704).
  Se `+0xf570 != 0` → log `"no video effects requested,
  bypassing offline video processor (decoded frames will be
  routed directly to encoder)"`. Áudio: sem stream → log; se
  `+0xf571 != 0` → bypass; senão `20c50` + `07d390` — falha → log
  `"initAudioProcessorOffline failed: X -- audio will pass
  through unchanged"`, `07a670`, `+0xf571 = 1`; sucesso →
  `"audio processor initialized"`. **Assimetria: falha de vídeo
  é fatal; falha de áudio só desvia e segue.** StartPipeline: se
  `+0xf589 == 0`: `0739f0(global+0x2660, *(global+0xf568))` —
  falha → mesmo padrão do vídeo (string `"Media file processing
  - starting..."`); sucesso → logs `"Offline mode init time: Xms
  (videoInit=Ams audioInit=Bms startPipeline=Cms"` e `"pipeline
  started; wall-clock since ProcessMediaFile entry=Xms"`. Se
  `+0xf589 != 0` (cancel) → log `"cancel requested before
  StartPipeline -- rolling back"`, `278c0("cancelled before
  StartPipeline", 0)`, `+0xf588 = 0`. Fim: limpeza, retorno 0.
  Correção de rota: a função `FUN_18006b670`, onde a 19 tinha
  visto o log do `PushVideoFrameOffline`, **não** é o callback de
  mídia — o trecho em `0x18006c0b7` é log de enumeração de
  endpoints de áudio.
- **`FUN_18012de20` por inteiro:** se `param_2 == 0`: trava
  `+0x228`, se `+0x878 != 0` → `FUN_18011d780()` + zera; sempre:
  trava `+0x188`, se `+0x880 != 0` → `11d780` + zera. `+0x878` =
  buffer de vídeo do `12caa0`; `+0x880` = buffer de fundo do
  `12b5b0`. `11d780` é o destrutor/liberação do objeto de memória
  CPU (confirmado no assembly: recebe o objeto em `rcx`).
- **`FUN_18012df60` (segundo passo do `12f330`, após o `128fb0`)
  por inteiro:** se `+0x27a != 0`: resultado em `+0x2b0` (`= 4`,
  `+0x2b4 = −7381`, `+0x2b8 = *(+0x2a8)`, `+0x2c0 = *(+0x27b)`)
  + `_Cnd_broadcast(+0x2c8)`. `+0x27a = 0`, `*(+0x27b) = 0` (2
  bytes), `+0x280`/`+0x288 = 0`, `+0x298 = *(+0x290)`. Se
  `FUN_180128450(grafo+0x618) != 0`: descritor zerado (só contador
  + timestamp QPC) → `FUN_1801286a0(grafo+0x618, &desc)` sob trava
  `+0x1d8` — provável quadro-sentinela (flush/EOS), interpretação
  não confirmada. `+0x278 = 0`, `+0x279 = 0` (xchg). Se `+0x120
  != 0`: se é a thread atual → `FUN_1801bb3ac(5)`; senão
  `_Thrd_join` do handle `+0x118` (falha → `bb3ac(2)`), zera
  `+0x118`/`+0x120` — **segunda thread do grafo** (a BG vive em
  `+0x108`/`+0x110`). Drena os mutexes `+0x188`/`+0x1d8` via loop
  `FUN_180075c90` alternado (termina com os dois travados). Se
  `+0x718 != 0`: `FUN_180122eb0(grafo+0x618)`. Se `+0x880 != 0`:
  `11d780` + zera. **Mapa novo do bloco 0x2c0:** varre o vetor;
  elemento `id == 2` com ints em `+0x2a0` e `+0x2a4` ambos != 0 →
  `grafo+0x90 = int@+0x2a4`, `+0x8c = int@+0x2a0`, `+0x908 =
  (ulong)int@+0x2a0`, `+0x910 = (ulong)int@+0x2a4`; `+0x918 = 0`,
  `+0x920 = −1`; `+0x279 = 1` (marca "primeiro quadro de fundo
  pendente"); para. Destrava `+0x188`/`+0x1d8`, destrói o vetor,
  retorno 0.
- **Objeto 0xd0 bytes em `+0x8a0` — RESOLVIDO como temporizador
  de ociosidade:** `FUN_180016820` (trampolim de thread, 45
  bytes): `(*(struct+0x10))(*(struct+8), *struct)`; depois
  `_Cnd_do_broadcast_at_thread_exit()`, `free(struct)`, retorno
  0. Struct 0x18 bytes `{byte flag @0, ptr @8, fn @0x10}` — o
  `12f330` aloca `{1, obj, FUN_1800558f0}`. `FUN_18012e570`
  (callback em `+0xb0`): log `"Timeout. Idling camera effects
  down to save resources"` e, se `param_1 != 0`, chama
  `FUN_18012e600(param_1)`. Timeout de 30000 ms (em `+0xc0`):
  sem atividade por 30 s, desliga os efeitos de câmera para
  economizar recursos. `FUN_18012e600` (o desligamento em si)
  não descompilado. `FUN_180076430` (helper): clona o vetor de
  parâmetros (`reserve` + `copy`) — explica seu uso em
  `12f330`/`12f220`/`115590`/caminho D do `12b070`: clona o vetor
  antes de passar às funções de reconcile que o consomem.
- **`param_6` do `PushVideoFrame`/`BackgroundSourceSwap` —
  PARCIALMENTE RESOLVIDO:** verificado no `decompiled_r18b.txt`
  (`FUN_18012b5b0`): o `param_6` é copiado para dentro dos dois
  descritores de quadro montados pelo Swap e passado junto ao
  `FUN_180122370` — no mesmo slot em que o `12caa0` o coloca
  (depois do ponteiro do objeto de memória, antes do contador
  sequencial). É um campo de 8 bytes do descritor de quadro, que
  atravessa `PushVideoFrame` → `12caa0`/`12b5b0` → `122370` sem
  ser lido nem alterado por nenhuma das três funções. O sentido
  exato depende de quem chama o `PushVideoFrame` — os chamadores
  ainda não foram mapeados.
- **Enums e sentidos conferidos no header do SDK 13:**
  `NV_ENC_CAPS` valor 30 = **`NV_ENC_CAPS_ASYNC_ENCODE_SUPPORT`**
  (enum `_NV_ENC_CAPS` do `nvEncodeAPI.h`) — o
  `CreateDefaultEncoderParams` pergunta ao driver se o encoder
  suporta encode assíncrono. Tipos SEI: **136 = Time Code**,
  **137 = Mastering Display Colour Volume** (HDR10, 24 bytes —
  confere com o despejo), **144 = Content Light Level
  Information** (payload padrão 4 bytes; o DLL escreve 8 —
  divergência anotada), **147 = Alternative Transfer
  Characteristics** (HLG, 1 byte — confere); tipo 1 = Pic Timing
  (64 bytes; 6 se MPEG-2), tipos 4/5 = tamanho da tabela.
  **Correção à rodada 19:** o "2 em `uReserved1[0]`" não é
  `uReserved1[0]` — é o **bit 1 do dword de flags no offset 20
  do `CUVIDPARSERPARAMS`** (layout atual: `bAnnexb:1,
  reserved:31`; o `bAnnexb` documentado é o bit 0, valor 1). E o
  flag `+0x90f` que o escreveria é **sempre 0** nesta build: os
  dois call sites do construtor (`FUN_1800c8a80` em `0x1800c8d3d`
  e `FUN_1800d7bf0` em `0x1800d8521`) passam `param_14 = 0`. Os
  dois call sites diferem no resto: o primeiro usa frames em
  device (`param_3 = 1`) e `clkRate = 1000` (1 kHz); o segundo
  usa frames em host (`param_3 = 0`) e `clkRate = 10000000`
  (10 MHz, o padrão); os dois escolhem o codec por switch (4 =
  H264, 8 = HEVC, 0xb = AV1, 0xc = VP9). Consequência: o caminho
  que o `+0x90f` destrava — a espera de reconfiguração no
  `HandlePictureDecode` e a supressão do auto-update de `+0x910`
  no `ReconfigureDecoder` — é **código morto nesta build**. O
  sentido pretendido do bit 1 continua sem confirmar.
  **Dwords AV1 em +0x40/+0x44 — PARCIALMENTE RESOLVIDO:** são o
  máximo corrido de largura/altura do stream AV1 (usados como
  `ulMaxWidth`/`ulMaxHeight` na reconfiguração); os 8 primeiros
  bytes do `raw_seqhdr_data` do `CUVIDEOFORMATEX`. O que o driver
  escreve ali não foi confirmado em documento público.
- **Mapa do bloco 0x2c0 (atualizado):** byte +0 = id, byte +8 =
  enabled; efeito 2: bytes +0x48/+0x49 = flags "é vídeo"/
  "bgVideoStream", ints +0x2a0/+0x2a4 = par de dimensões (provável
  largura/altura do vídeo de fundo). O resto continua sem mapa.
- **Novos itens p/ v0.4 (49–50):** push sem cópia + descritor com
  contador global e timestamp QPC em ns; completa reconstrói a
  tabela do zero; eager load do frame-gen opcional; padrão
  "desvia quando não há efeitos", assimetria vídeo-fatal/
  áudio-não-fatal, telemetria de tempo por fase com QPC.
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

### 10.40 Vigésima primeira rodada — push offline/ao vivo e `param_6`/`param_7`, fila ring buffer, threads FG/BG, sonda por GUID, croma, grafo de nós por inteiro e `ProcessMediaFile` [EXE] (rodada 21)

- **Push offline/ao vivo e `param_6`/`param_7` — RESOLVIDO:**
  `FUN_180115300` = guarda-NULL + tail-jump para o
  `PushVideoFrame` (`FUN_18012b070`) — o push offline não tem
  corpo próprio; `FUN_1800739e0` = thunk puro para o
  `FUN_1800baae0` (`NvMxnCltMediaFileIO_ReceiveVideoPacket`:
  handle NULL → −4, senão `FUN_1800bca30()`); `FUN_180122370`
  = guarda da fila (`*(grafo+0x408) == 0` → 34) + repasse ao
  `FUN_180132ec0`. O `PushVideoFrame` tem **7 parâmetros, não
  6**: `param_6` = ponteiro de função (callback, tipo `code *`),
  copiado para dentro dos descritores (`desc+0x38`) e nunca
  chamado nem lido por `12b070`/`12caa0`/`12b5b0` — em todos os
  chamadores observados ele é NULL (0), por isso o sentido fino
  continua sem confirmação; `param_7` = "input layer" (0 =
  vídeo normal → `12caa0`, 1 = fundo → `12b5b0`, outro → log
  `"Unsupported Input layer for push video frame"` e −40). O
  `12b070` loga `"Queue is not created. Not pushing the frame."`
  **1 vez a cada 1000 tentativas** (contador global + contador
  de log que volta a 1 a cada 1000) e, no caminho `param_7 ==
  0`, **cada quadro de vídeo reinicia o temporizador de
  ociosidade de 30 s** (`FUN_180114280(grafo+0x8a0)`).
- **Fila ring buffer (`QueueManager::Push`, `FUN_180132ec0`) —
  RESOLVIDO:** slots de 0x50 bytes; trava mutex em `fila+8`;
  fila parada (`+0x1b8`) → retorno 0 em silêncio; cheia +
  flag 0 → **descarta o mais antigo** (log `"Dropping frame:
  "`); cheia + flag 1 → **espera bloqueante com timeout de
  300 ms** (deadline QPC + 300.000.000 ns; timeout → log
  `"Localprocessing frame push timeout occurred."`, retorno 5);
  copia `desc+0x38`/`+0x40`/`+0x48` para o slot e converte a
  imagem **BGRA→BGR** via `FUN_18011d9d0(desc+0x30, slot+0x30,
  1.0f, 0)` (falha → retorno 20). O flag vem de
  `*(grafo+0x6d)`. Descritor de quadro (0x50 bytes, releitura
  do `12caa0`): `+0x00` = {0, tipo 3}, `+0x08` = {altura,
  largura}, `+0x10` = 0, `+0x18` = 0, `+0x20` = 0, `+0x28` =
  flags, `+0x30` = ponteiro do objeto de memória CPU,
  `+0x38` = `param_6`, `+0x40` = contador sequencial global,
  `+0x48` = timestamp QPC em ns.
- **Ociosidade e threads — RESOLVIDO:** `FUN_18012e600` =
  desligar por ociosidade — não desliga nada diretamente,
  reconcilia o grafo com lista vazia em modo override
  (`FUN_18012f220(grafo, &vetorVazio, 1)`); `FUN_180114280` =
  reiniciar o temporizador — CONFIRMADO (trava `obj+0x50`,
  QPC → ns, grava em `obj+0xc8`, destrava); `FUN_180016610` =
  trampolim da thread BG — CONFIRMADO (struct 16 bytes
  `{ponteiro @0, função @8}`; alvo `LAB_18012b060` → guarda-NULL
  → `FUN_18012d360(grafo)`; irmão `LAB_18012b050` →
  `FUN_18012d180(grafo)`). `FUN_18012d360` = main da thread
  **FG** (fila `+0x3b8`, "FG Start Streaming"): pop via
  `FUN_1801286a0`, catch-up de BG com fórmula `(+0x918 ×
  +0x908 × W) / (+0x910 × H)` e abandono após 99 falhas (log
  `"BG pull stalled: ..."`), post-process-execute/transfer e
  entrega via callback `+0x128` (`dataPtr, W*H*4, timestamp`).
  `FUN_18012d180` = main da thread **BG** (fila `+0x618`, "BG
  Start Streaming"): pop bem-sucedido com `+0x3a8 == 0` é o
  sentinela/EOS empurrado pelo `12df60` — a thread sai.
  Helpers de mutex confirmados: `FUN_1801bad18` = trava
  (try-lock, dono em `+0x48`, recursão em `+0x4c`),
  `FUN_1801bad78` = destrava.
- **Sonda por GUID (`FUN_1800e5b30`) — RESOLVIDO:** wrapper do
  `nvEncGetEncodeCaps` — monta `NV_ENC_CAPS_PARAM` na pilha
  (`version = 0x7001000d` = `NVENCAPI_STRUCT_VERSION(1)` no SDK
  13, GUID copiado, `capsToQuery = param_3`) e chama o ponteiro
  em `encoder+0x58`. No único call site (a sonda `c4a10`),
  `param_3 = 0x10 = 16 = NV_ENC_CAPS_WIDTH_MAX` — a sonda
  pergunta a largura máxima de saída para o H264 e `h264 =
  (maxWidth > 0)`. Fecha a hipótese da 20 (§3.4.1): não é
  consulta de preset.
- **Croma — RESOLVIDO, com CORREÇÃO à rodada 20:**
  `FUN_1800df910(formato)` = fator de altura de croma (1.0f
  para 444/422, 0.5f para 420); `FUN_1800df960(formato)` = nº de
  planos de croma (2 para 444, 1 no resto). **O `+0x38` do
  decoder NÃO é "deinterlace" — é o nº de planos de croma.**
  Prova: o `HandlePictureDisplay` (`e00d0`) usa o `+0x38` como
  multiplicador da altura de croma no tamanho do quadro em host
  — 420: (1×H/2+H) = 1,5 plano; 444: (2×H+H) = 3 planos; 422:
  (1×H+H) = 2 planos — e só copia o 2º plano extra quando
  `+0x38 == 2`. O `HandleVideoSequence` escreve o `+0x38` = 1
  por padrão, 2 só para os formatos 2 e 3 (switch por formato,
  jump table em `0x1800e237c`; escrita em `0x1800e1829`) — os
  valores 1/2 coincidiam com o enum `cudaVideoDeinterlaceMode`
  (Bob=1, Adaptive=2) e geraram o palpite errado. O modo
  deinterlace de verdade vive em
  `CUVIDDECODECREATEINFO.DeinterlaceMode` e não aparece neste
  campo. Correção anotada no trecho antigo (§10.39, §4.22,
  §7.22 e §3.2 da 20). Formatos de saída em `decoder+0x4c`:
  420 → 0/1, 444 → 2/3, 422 → 4/5 (8/16-bit); valores 4/5 só
  existem por derivação do código.
- **Grafo de nós por inteiro — RESOLVIDO:** `FUN_180122eb0` =
  desmontar/limpar o nó (junta a thread do nó em `+0x250`/
  `+0x258` — a terceira thread do grafo —, destrói a fila em
  `+0x50`, o node manager em `+0x58`, o pipeline de frame-gen
  em `+0xf8` e o interpolador em `+0xf0`, zera `+0xe1`,
  destrói o HPCtx, `*(nó+0x100) = 0`); `FUN_180126460` =
  inicializar o grafo (7.968 bytes: snapshot de params,
  `FUN_180123c50` = converte params, bloco default de frame-gen
  com o efeito id 5, dispatch por id — 22 = atalho "no-effect",
  {1,4,6,7,12,19} / {13,2} / 0 / 17, resto = `"Effect not yet
  implemented"` + **erro fatal 2** —, três modos
  fresh/incremental/resolution-retarget, pós-processo VSR com
  presets por nome via `FUN_180121df0` — `"VideoSuperRes"` →
  0x15=21, `"GreenScreen"` → 0, `"NvMaxine_EFFECT_VIGNETTE"` →
  0x11=17); `FUN_180125970` = ativar o frame-gen (portões
  `+0xe1`/`+0x175`/`+0xf8`; **lazy load**: se a superfície de
  entrada não existe, log `"Frame-gen input surface not
  resolvable at enable; first frame will load"` e usa defaults;
  configura com `fgxMultiplier` em `+0xe4` e o 2º parâmetro fgx
  em `+0xe8`, nome não fechado).
- **`ProcessMediaFile` (`FUN_180039f20`, 11.236 bytes) —
  RESOLVIDO por inteiro:** portões de entrada (request NULL →
  −41; path NULL → `"null input or output file path"` → −41;
  path vazio → −10001; array de efeitos NULL com contagem > 0
  → −41); guarda de "já em andamento" (`+0xf575`, −9106);
  limpa os vetores globais de 0x40 bytes em `+0xfa40` e
  `+0xfa58`; junta a thread de fundo do run anterior
  (`+0xf578`/`+0xf580`); log de início com os dois arquivos;
  loop por efeito (entrada de 0x18 bytes `{id, paramsPtr,
  paramsSize}`; `FUN_18002a840(mapa, id)` → nome; bloco 0x2c0
  com template — id em +0, floats −1.0f, 600 bytes zerados,
  cauda `0x15, 0.5f, 0, 2, 1`); switch por id de ENTRADA:
  1/2/3 = background, 4 = face zoom, **5 = VSR (portão de GPU:
  capability 0x14=20; se 0 → `"requires Amepere or newer"` —
  typo no binário — status −7388)**, 12/18 = relight (304
  bytes: HDRI, rotation/fov/intensity/specular, arredondamento
  `round(x*1000)/1000`), **15 = strength + faceTracking
  (candidato a ser o contato visual — NÃO confirmado, nenhuma
  string liga o id 15 aos olhos)**, **20 = frame-gen (portão
  de GPU: capability 0x15=21; se 0 → `"requires Ada or newer"`,
  status −7387; multiplier ≤4, default 2, modelType ≤2)**;
  áudio MicDenoise/MicEchocan/MicStudiovoice (bytes +0x28/
  +0x29/+0x2a, strengths e micProfile); `CreatePipeline`
  (`FUN_1800736f0`, handle em `+0xf568`); **passthrough do
  pipeline ao vivo** para o run offline (flags `+0xf572`/
  `+0xf573`/`+0xf574`/`+0xf576` = 1); bypass de vídeo
  (`+0xf570` = 1 sem efeitos); struct de fonte com callbacks
  `39690` (vídeo/EOS), `39830` (áudio), `37a90` e `2bff0`
  (fundo); **o carregamento de modelo + StartPipeline roda
  numa background thread** (`InitLocalProcessorOffline` passado
  como ponteiro de função para `FUN_180012b50`). O `"king"` da
  lista de strings NÃO é nome de parâmetro: são os 4 bytes
  finais da string `"faceTracking"` montada na pilha.
  **CUIDADO:** `39f20` e `126460` usam `__chkstk` (stack
  dinâmico) — offsets do bloco derivados dos nomes de locais
  da pilha do Ghidra não são confiáveis; só os valores e os
  layouts dos structs de PARAMS de entrada são.
- **Tensão 5 vs 21 (VSR) — RESOLVIDA: duas numerações.** Id
  de ENTRADA 5 = VSR; id INTERNO 21 = VSR. A conversão vive no
  `FUN_180123c50` (não descompilado). O dispatch do `126460`
  nunca vê o 21 porque o VSR é só pós-processo. GreenScreen
  (0) e Vignette (17) têm o mesmo id nas duas numerações.
- **Invólucro `0x1800bc8e0` — PAPEL RESOLVIDO, NOME
  IRRESOLVÍVEL PELO EXECUTÁVEL:** `(param_1)`: NULL → −41,
  senão `FUN_1800c4a10()` — ignora o próprio argumento. Cadeia
  `73920` → `ba820` → `bc8e0` → `c4a10`: três adaptadores de
  ABI em cascata para o mesmo `QuerySupportedVideoCodecs`. A
  tabela de exportação do DLL tem **38 funções só por ordinal,
  sem nenhum nome** (sem name table) — o nome não existe no
  binário. Registrado assim, não como desconhecido aberto.
- **Empurradores de fundo — RESOLVIDO:** `FUN_18002bf70`
  (só empurra se `+0xf572 == 0` — o flag "background bypass")
  e `FUN_18002bff0` (incondicional) empurram como camada de
  FUNDO (`param_7 = 1`, `param_6 = 0`); `FUN_180079e80` = push
  offline com checagem (`+0x28b == 0` e `+0x48 > 0`, senão
  −7379). Registros por `lea`: `2bf70` no
  `InitLocalProcessorOffline` (slot `+0x168` em
  `global+0x2a38`), `2bff0` e `38ff0` no `ProcessMediaFile`
  (slots `+0x168` e `+0x510`; vizinho `+0x508` = `38fa0`,
  áudio), `3d0d0` (PIP/split-screen/VSR) em `global+0xfbf8`.
  `FUN_180039690` = callback de EOS/falha do processador
  offline de vídeo (status 5 e 18 = fim de stream) e 2º
  chamador do caminho ao vivo; `FUN_180073930` = invólucro do
  StartPipeline (`"Initializing Core Media File IO"` +
  `FUN_1800ba830`, não descompilado — **descompilado na 22
  (§10.41): é o `NvMxnCltMediaFileIO_Initialize`, que aloca o
  objeto Media File IO de 0x130 bytes**).
- **Mapas do `d4550` — PARCIALMENTE RESOLVIDO:** o `d4550`
  limpa 7 mapas por swap-com-vazio (`+0x160` via `c6fe0`,
  `+0x268`/`+0x730`/`+0x830` via `c70e0`, `+0x8f8` via `bfa90`
  + `c70e0`, `+0xa20`/`+0xa48` via `bfa10` + `c6eb0`)
  **CORREÇÃO da 24 (§10.43): só o `+0x148`/`+0x160` é mapa
  de verdade — os outros 6 são rings (`+0x260` pacotes de
  vídeo do demux, `+0x648` PCM, `+0x728` quadros
  decodificados, `+0x830` PCM, `+0x8f8` vídeo,
  `+0xa20`/`+0xa48` áudio/vídeo codificado); o padrão do
  destrutor não distingue mapa de ring.**; layout
  do mapa `{+0x08 = buckets, +0x10 = nº de buckets, +0x18 =
  size/seed, +0x20 = nº de elementos}`; `c6fe0` destrói valores
  polimórficos (destrutor virtual), `c70e0`/`c6eb0` dão `free`
  direto (dados simples); `bfa90`/`bfa10` = swap de 5 qwords.
  O mapa `+0x148`/`+0x160` é consultado no `126460` por chave
  int (id de efeito, guardada no offset `+0x10` do nó); o mapa
  `+0x78`/`+0x90` tem o id 21 removido ao desativar o
  pós-processo. As chaves dos outros 5 mapas não foram
  identificadas. **CORREÇÃO da 24 (§10.43): os "outros 5
  mapas" não são mapas — são rings; só o `+0x148`/`+0x160`
  é mapa de verdade.**
- **Bloco 0x2c0 (atualizado):** `+0x00` = id do efeito (uint),
  `+0x08` = enabled, efeito 2: `+0x48`/`+0x49` = flags
  "é vídeo"/"bgVideoStream", `+0x2a0`/`+0x2a4` = par de
  dimensões. Ids por nome: 0 = GreenScreen, 1/2/3 =
  background, 4 = face zoom, 5 = VSR (entrada) / 21 = VSR
  (interno), 12/18 = relight, 15 = strength+faceTracking (nome
  não fechado), 17 = Vignette, 20 = frame-gen, 22 = no-effect.
  Ids 6, 7, 13, 19 seguem sem nome.
  **CORREÇÃO da 22, anotada aqui (a correção em si está em
  §10.41): o efeito 15 NÃO é o contato visual — é a vinheta
  (`CamVignette`); os params "strength + faceTracking" são os
  da vinheta. Os olhos são o id 8 (`CamEyecontact`). O id 6 =
  `CamDenoise`; 7, 13 e 19 não têm nome próprio
  (`CamEffect7`/`CamEffect13`/`CamEffect19`).**
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 22:** `FUN_1800bca30` (corpo ao vivo de
  verdade, 142 bytes), `FUN_1800ba830` (StartPipeline, 108
  bytes), `FUN_180123c50` (conversão de params, 3.996 bytes),
  `FUN_1801286a0` (pop/dequeue da fila, 2.305 bytes),
  `FUN_180128420`, `FUN_18002a840` (lookup id→nome) + onde o
  mapa `local_728` do `39f20` é populado (para fechar o nome do
  efeito 15 e dos ids 6/7/13/19); os 2 call sites do
  `FUN_180114280` (`0x1801098e5`, `0x18010b88e`); o 2º
  parâmetro fgx em `nó+0xe8` (via `FUN_180152f70`); chaves dos
  5 mapas restantes do `d4550`; resto do mapa do bloco 0x2c0;
  sentido fino do `param_6` (sempre NULL nos chamadores
  observados). OTA offline só com decisão do Tonny.
  **Todos resolvidos na 22 (§10.41), exceto: chaves dos 5–6
  mapas restantes do `d4550`, resto do mapa do bloco 0x2c0 e o
  sentido fino do `param_6` (segue aberto).**

### 10.41 Vigésima segunda rodada — o tradutor de ids e a tabela id→nome (os olhos são o id 8), o corpo ao vivo por inteiro, o pop com pacing e latência, o áudio e o frame-gen [EXE] (rodada 22)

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
  vinheta (a vinheta segue o rosto). Os olhos são o id 8 de
  entrada.**
- **O tradutor (`FUN_180123c50`, "convert effect parameters")
  — RESOLVIDO:** itera o mapa de efeitos de entrada em
  `+0x148`/`+0x160` e insere cada bloco 0x2c0 na tabela de
  presets em `+0x60` via `FUN_1801209d0` (o `insert` do
  `unordered_map<int, Bloco>`: FNV-1a da chave de 4 bytes,
  nó de 0x2d0 bytes, chave em `+0x10`, valor em `+0x18`,
  devolve `{nó*, inserido?}`; `"unordered_map/set too long"`
  se estourar). **Layout do nó do mapa (assembly):**
  `+0x00` = próximo, `+0x08` = ?, `+0x10` = id (int), `+0x18`
  = bloco+0x08..+0x2bf (696 bytes). Tabela de tradução
  (jump table `0x180124b98`, conferida no DLL — o Ghidra
  fundiu os cases 5 e 6): 0 → 22 (template no-effect); 1 →
  0, depois 2; 2 → 0, depois 13; 3 → 0; 4 → 1; **5 → nada
  (pulado — o VSR não vira nó, é só pós-processo)**; 6 → 6;
  7 → 5; **8 → 7 (os olhos viram o nó 7, na 1ª categoria do
  dispatch do `126460`)**; 15 → 17 (só se `!bVar9`); 18 →
  19; 20 → frame-gen (só flags, sem nó); 9, 10, 11, 12, 13,
  14, 16, 17, 19 → `"Invalid Effect in JSON"` + erro fatal 6.
  Preâmbulo: procura os ids 5 e 3 no mapa e a chave 15 na
  tabela de slots (`FUN_180128380`, o `contains` do mapa);
  se 5 e 3 existem e estão habilitados e a chave 15 existe →
  `bVar9 = true` e a vinheta (nó 17) NÃO é inserida (o porquê
  não está no executável). **Tensão 5 vs 21, fechamento
  final — são três numerações:** entrada/API 5 =
  `CamSuperres`; nó 5 = o nó de pós-processo, que vem do id
  de entrada 7 (`CamEffect7`, sem nome próprio); preset 21 =
  o id na lista de presets do pós-processo. O id 12
  (`CamRelighting`) é rejeitado na conversão ao vivo (erro 6)
  mas aceito offline — só a variante desk-light (18) existe
  ao vivo. **C47 (48ª):** o `129d00` prova que o "preset 21" é a
  **chave 21 no mapa** — a entrada 5 (`CamSuperres`) tem a sua
  config guardada sob a chave 21 e o `129d00` copia esses 696 B
  para a entrada do nó. O nó 5 **não** é o VSR: é o nó da entrada
  7 (`CamEffect7`). A etiqueta "VSR node 5" da 46ª está corrigida
  para "VSR = chave 21 no mapa; nó 5 = CamEffect7".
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
  `shared_ptr` no fim (decrementos atômicos + destrutores
  virtuais). `FUN_1800d4380` = `receiveVideoPacket`:
  data/size nulos → log `"receiveVideoPacket: data is nullptr
  or size is 0. ... Stripping down pipeline"`, `*(+0xb1c) =
  −9112` e `FUN_1800d6080` (strip down); senão trava
  `+0x920` e **espera enquanto a fila em `+0x918` tiver > 15
  pacotes (backpressure: no máximo 16)**, empurra
  `{data, data+size}` na fila em `+0x8f8` (`FUN_1800bdec0`),
  `+0xa00++`, broadcast em `+0x970`; se já houve erro →
  `"Pipeline already errored out. Dropping video packet."`.
- **O pop ("Process Next frame", `FUN_1801286a0`) —
  RESOLVIDO:** tira o quadro via `FUN_1801322e0(queueMgr,
  300, &desc)` (timeout 300 ms); queue manager nulo → 0x22
  (34); node manager nulo → `"Error running node graph"`,
  0x10 (16); roda o grafo via `FUN_180144520` (itera a
  árvore ordenada em `manager+0xf8`, busca cada nó na hash
  map por id e chama `FUN_1801478c0`; falha → `"Could not
  process node graphs"` + `FUN_18013f3f0` + status).
  **Medidor de latência com o código exato:** ring buffer de
  doubles (`+0x218`/`+0x220`, soma em `+0x238`), média /
  nº de amostras, fps via `FUN_180122200` (razão num/den em
  `+0x198`/`+0x19c`), orçamento = `1000.0/fps`, **limiar =
  orçamento × 1.1** (o double `1.1` em `0x180245be0`); se a
  média passa e já passou > 60 s desde a última notificação
  (`+0x248`), chama o callback em `+0x240` com o **evento
  25** (`"video-effects-quality-drop-lowend-GPU"`, 37 chars)
  e loga `"Sending high effect latency notification (VIDEO,
  event 25) | average frame latency = X ms exceeds threshold
  Y ms (frame budget Z ms + 10%) | fps = W, window = N
  frames, frame = M"`. Fila vazia → log `"The frame queue is
  empty."` **1 vez a cada 100** (contadores `DAT_1802c48f4`/
  `DAT_1802c48f8`). O dequeue (`FUN_1801322e0`) tem
  **pacing**: espera até 95% do intervalo do quadro
  (`(1000/fps − (1000/fps)×0,05) × 1.000.000 ns`, a constante
  `0.05` em `0x180247000`), **limitada a 50 ms** (log `"Queue
  pop pacing wait clamped | requestedMs=X clampedMs=50
  frameRate=Y"` 1 vez a cada 300); se a geração da fila
  (`+0x76`) muda durante a espera → `"Queue pop interrupted
  by queue reset during pacing"` + retorno 5; **detecção de
  fora de ordem** (`"Out of order frame detected in
  QueueManager - Popped frame = X, Previously popped frame =
  Y"`); falha na cópia da imagem → `"Copy camera image
  failed | NvCV_Status=X ..."` 1 vez a cada 300, retorno 20;
  timeout → 5; vazio sem espera → 3
  (`"RTXCameraErrorStatus=3"`).
- **Os 2 call sites do `FUN_180114280` — RESOLVIDO (os dois
  são do ÁUDIO):** `0x1801098e5` em `FUN_1801092a0` = a
  thread `Run()` do processador de áudio (loop enquanto
  `+0xd0 != 0`; dorme 10 ms em polling sem modelo; espera
  amostras no ring buffer em `+0xa0`; roda o modelo via
  `FUN_18010afa0` — falha → `"Audio Model Run is failing.
  Status: X"` 1 vez a cada 100 + passthrough; passthrough →
  `"Running in Passthrough mode"` 1 vez a cada 1000;
  profiling `"Audio-Buffer-Mic-Local"` (22 chars) se
  `+0x2c0 == 0` ou `"Audio-Buffer-Speaker-Local"` (26 chars)
  se `== 1`; relatório de estatísticas a cada ≥1500 ms via
  `FUN_180107f30`; log final `"Processing time X secs for Y
  secs audio (Z secs processing time per sec of audio) for
  model : <nome> on <mic|spkr> pipeline <...>"` + `"Run()
  thread Ended"`; lançada por `FUN_180110ce0`, que loga
  `"Setting best GPU index = ..."` e `"Function pointers
  already fetched."`). `0x18010b88e` em `FUN_18010b840` = o
  processador de um quadro de áudio (confere
  amostras/canais do modelo, senão −42; modelo ausente →
  `FUN_180113440` + passthrough `FUN_180108910`; saída
  interrompida → `"Audio local processor output was
  interrupted. Returning passthrough audio."`). Chamadores do
  `10b840`: `FUN_1800785d0` (`"DrainNvAfx: PushAudioFrame
  failed: "`) e `FUN_180078f80` (`"[CRMAIN] Audio effect
  failed."`, 2 chamadas). **O temporizador de ociosidade de
  30 s é reiniciado por cada quadro de vídeo, cada quadro de
  áudio e cada reconciliação** (4 call sites no total).
- **Frame-gen — RESOLVIDO:** `nó+0xe8` = **`fgxModelType`**
  (e `nó+0xe4` = `fgxMultiplier`): o case 20 do `123c50`
  escreve `+0xe4` de bloco+0x2b8 e `+0xe8` de bloco+0x2bc
  (os mesmos offsets que o `39f20` escreve); o `152f70`
  limita multiplier a [2,4] (`pipeline+0x10c`) e modelType a
  >2 → 1 (`pipeline+0x110`), com 8 parâmetros no total
  (largura/altura → `+0x114`/`+0x118`, mais 3 campos do
  descritor de superfície → `+0x11c`/`+0x120`/`+0x124`;
  defaults lazy 0, 0, 7, 1, 0). `FUN_18014dd90` = a sonda de
  disponibilidade do frame-gen, **cacheada (só roda uma vez
  por processo**, double-checked locking em `DAT_1802c49a0`/
  `DAT_1802c49f0`, via `FUN_18011dce0("VideoFrameGeneration",
  ...)`; sucesso → `"Frame generation availability probe
  succeeded | elapsedMs=X"`; falha → `"... probe failed with
  NvCV status X"`); se ela falha, o `123c50` rejeita a
  combinação inteira (retorno 2) antes de mudar o modo de
  saída.
- **Mapas do `d4550` — PARCIALMENTE RESOLVIDO:** o mapa
  `+0x148`/`+0x160` é o mapa de efeitos de entrada, chave =
  id (numeração JSON), nós `{próximo @+0x00, ? @+0x08, id
  @+0x10, payload @+0x18}`; o construtor `FUN_1800be390`
  inicializa os 7 mapas vazios; `FUN_1800cc710` opera o
  `+0xa20` e `FUN_1800ccc40` o `+0xa48`. Chaves dos outros
  mapas seguem sem identificação. **CORREÇÃO da 24 (§10.43):
  não são 7 mapas — é 1 mapa (`+0x148`/`+0x160`) + 6 rings;
  o `cc710`/`ccc40` operam rings (encodeAudioPCM/
  encodeVideo), não mapas.**
  **CORREÇÃO da 23 (§10.42): `+0xa20` e `+0xa48` NÃO são
  mapas e não têm chaves** — são ring buffers circulares de
  pacotes com timestamp (áudio PCM e vídeo codificado), com
  o mesmo layout do ring `+0x8f8`; `cc710`/`ccc40` são as
  threads `encodeAudioPCM`/`encodeVideo` do processador de
  arquivo offline. Restam 3 mapas sem chave identificada
  (`+0x268`, `+0x730`, `+0x830`). **CORREÇÃO da 24
  (§10.43): os 3 também NÃO são mapas — são rings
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

### 10.42 Vigésima terceira rodada — o processador de nó, o strip down, os rings de pacotes, o descritor do frame-gen, o id 7, o default 12, o reconcile e o commit (rodada 23)

- **Processador de nó — RESOLVIDO:** `FUN_1801478c0` =
  "processar um nó do grafo" (1.708 bytes), o que o
  `144520` chama uma vez por nó — **é aqui que o nó 7 dos
  olhos executa**. Copia o vetor de sub-nós (`nó+0x08`/
  `+0x10`) para a pilha e itera a cópia; se o nó é o nó de
  pós-processo (`*(manager+0xb0)`), valida que o vetor de
  bindings (`nó+0xa8`/`+0xb0`, 24 bytes cada) tem o mesmo
  nº de elementos que o de sub-nós, senão erro −1 com
  `"Post-process graph binding count does not match node
  count"` (`0x180248088`). Por sub-nó: se pós-processo →
  `147700(nó, índice, quadro, superfícieEncadeada)` (o 4º
  argumento é 0 no 1º sub-nó e depois o `+0x58` do
  anterior); se não é pós-processo e índice 0 e quadro != 0
  e (`+0x13`==0 ou `+0x50`==0) → `+0x50 = quadro`; se o
  byte `+0x11`==0 pula o sub-nó; senão chama a **virtual no
  slot 6 da vtable (`*(subNó+0x30)`)** — é aí que o efeito
  roda (nó 7 = GazeWarp) — depois `13cdf0(subNó)`; erro →
  log `"[NM] Post-process graph node failed: selector=
  <subNó+0x08> err=<código>"`. Layout do sub-nó: `+0x00`
  vtable, `+0x08` selector, `+0x11` flag ativo, `+0x13` flag
  "quadro já setado", `+0x50` superfície de entrada,
  `+0x58` superfície de saída encadeada. Call sites:
  `0x1801446a4` (em `144520`) e `0x180144ac7` (em `144a90`).
  **Não existe `147d60` como função separada** — os
  endereços `147d60`/`1479a0`/`147c60` estão DENTRO do
  `1478c0` (pdata).
- **Bindings do pós-processo — RESOLVIDO:** `FUN_180147700`
  = ligar os bindings (`(nó, índice, quadro,
  superfícieEncadeada)`; único call site: `0x180147cee`).
  Guardas → erro −12; binding de 24 bytes `{fonte @+0x00,
  ? @+0x08, flag @+0x10}`; exige `*(binding+0x08)!=0` e
  `*(*(binding+0x08)+0x20)!=0`, senão −6. Flag `+0x10`==0
  → só liga `subNó+0x50` à fonte (ou ao quadro, se índice
  0, ou à superfície encadeada). Flag!=0 e encadeada!=0 e
  fonte!=0 → `subNó+0x50 = fonte` +
  `FUN_18011d9d0(encadeada, fonte, 1.0f, *nó, 0)` (o mesmo
  conversor de imagem do push/pop da fila; float 1.0f em
  `0x180232038`).
- **Segundo chamador + commit — RESOLVIDO:** `FUN_180144a90`
  (310 bytes) = o segundo chamador do `1478c0`; sem call
  site direto no DLL (alcançado por ponteiro/vtable ou de
  fora). Se o nó de pós-processo é NULL, o vetor está vazio
  ou `param_2==0` → retorno −2; senão `1478c0`; se volta 0,
  lê `*(int)(nó+0xf0)` (o modo): 0 → retorno 0; !=1 →
  retorno −1; 1 → `FUN_180134830(&DAT_1802c4620,
  **(manager+0xb0), *(nó+0xf8), *(nó+0x100), *(nó+0x108),
  nó+0x110)` (o commit). `FUN_180134830` = o commit do
  pós-processo: portões — `*(handle+0x1d0)!=0` e os três
  superfícies (`+0xf8`/`+0x100`/`+0x108`) não-NULL com
  `+0x20 != 0` (o teste de "resolvível"), senão retorno
  `0xffffffff`; se o vetor de bindings (`nó+0x110`, 24
  bytes cada) tem < 256 elementos: vazio →
  `FUN_1801562f0(param_3, param_4, &res, param_5, param_2)`;
  não-vazio → `FUN_180155db0(param_3, param_4)`; >= 256 →
  `0xffffffff`.
- **Strip down pipeline — RESOLVIDO:** `FUN_1800d6080`
  (193 bytes) = "strip down pipeline": põe
  `*(sessão+0xb18)=1` sob LOCK (o assembly mostra `xchg`)
  e dá `_Cnd_broadcast` em **14 condvars** (`+0x1d0`,
  `+0x218`, `+0x2d8`, `+0x320`, `+0x438`, `+0x6c0`,
  `+0x7a0`, `+0x7e8`, `+0x8a8`, `+0x970`, `+0x9b8`,
  `+0xac0`, `+0x540`, `+0x5f8`). Não registra o −9112 (isso
  é o chamador `d4380`); tem outros 6 call sites (`bdd42`,
  `bf0a2`, `c0509`, `c05d9`, `c4e99`, `d4527`, `d5bef`).
- **Push no ring — RESOLVIDO (com CORREÇÃO à 22):**
  `FUN_1800bdec0` (175 bytes) = o push no ring de pacotes
  ao vivo (`+0x8f8`): **NÃO é um `push_back` de vetor — é o
  push de um ring buffer circular de strings, com CÓPIA do
  pacote** (`c4f60` + `memmove`), grow por `c62f0` e pop por
  `d2a40`. Layout do ring (o mesmo nas 3 filas): `+0x00`?,
  `+0x08` array de slots, `+0x10` capacidade, `+0x18`
  cursor, `+0x20` contagem; push em
  `(contagem+cursor)&(capacidade−1)`; pop em
  `cursor&(capacidade−1)`. Ajudantes (2ª run): `c62f0`/
  `c6110` = o grow do ring (dobra a capacidade, mínimo 8,
  realoca com rotação; constantes de overflow diferentes);
  `d2a40` = o pop; `c4f60` = a reserva da string do slot.
- **Threads de encode — RESOLVIDO (com CORREÇÃO à 22):**
  `FUN_1800cc710` (1.327 bytes) = `encodeAudioPCM` (thread
  `[MDFLIO]`) e `FUN_1800ccc40` (9.959 bytes) = `encodeVideo`
  — **NÃO são operadoras de mapa: `+0xa20` e `+0xa48` são
  ring buffers de pacotes com timestamp** (nós de 0x30
  bytes `{string dados, start100ns, duration100ns, int 0,
  byte 1}` no áudio; `{string dados, timestamp100ns,
  duration100ns, int flags (1 vídeo / 0 áudio), byte
  isKeyframe}` no vídeo — o push é `d38c0`, 210 bytes, com
  MOVE dos 6 campos). `encodeAudioPCM`: espera no condvar
  `+0x438`, força 48000 Hz se `*(+0x150)!=0` e
  `*(+0x48)!=0`, tira chunks do ring de entrada
  (`+0x838`/`+0x840`/`+0x848`, contagem `+0x850`),
  duração = `((fim−início)/(canais*2))*10.000.000/taxa`
  (100ns); formato incompleto → log
  `"[MDFLIO]encodeAudioPCM: decoded audio format is
  incomplete: <canais>ch @ <taxa>"` e retorno −9110.
  `encodeVideo`: codec por `*(sessão+0x40)` — 0→H264, 1→
  HEVC, 2→AV1 (GUIDs confirmados contra o `nvEncodeAPI.h`
  público: H264 `{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}`,
  HEVC `{790CDC88-4522-4D7B-9425-BDA9975F7603}`, AV1
  `{0A352289-0AA7-4759-862D-5D15CD16D254}`, preset P4
  `{90A7B826-DF06-4862-B9D2-CD6D73A08681}`); `cuInit`/
  `cuDeviceGet`/`cuCtxCreate` com logs de falha; espera
  dimensões do demux (`+0x148`/`+0x14c` — sem dimensões →
  `"encodeVideo: missing video dimensions from demux"`,
  −9110); rotação (`*(+0x4b4)!=0`, scratch
  `largura×altura×4`, ângulo `360 − *(+0x4a0)`); publica o
  sequence header (AV1: parser de OBU com varint LEB128);
  tira quadros BGRA do ring `+0x8f8` (tamanho tem que ser
  `largura×altura×4`, senão `"encodeVideo: BGRA frame size
  mismatch"` → −9110); codifica via virtual
  `(*encoder+0x10)` com timestamp `duraçãoQuadro × índice`
  (default 333333 = 30 fps); insere pacotes no ring
  `+0xa48` via `d38c0`.
- **Descritor do frame-gen — RESOLVIDO (os campos) e
  PARCIAL (o preenchedor):** o descritor é um **`NvCVImage`**:
  `[0]`=width, `[1]`=height, `[2]`=pitch (não lido),
  `[3]`=`+0x0c`=**pixelFormat** (default lazy **7 =
  NVCV_BGRA**), `[4]`=`+0x10`=**componentType** (default
  lazy **1 = NVCV_U8**), byte `+0x17`=**`planar`** (o 4º
  byte do grupo `{pixelBytes @+0x14, componentBytes
  @+0x15, numComponents @+0x16, planar @+0x17, gpuMem
  @+0x18, colorspace @+0x19, reserved @+0x1a–0x1b}`;
  **CORREÇÃO (rodada 26, §3.3):** a 25 lia `+0x17` como
  `reserved` e o grupo como `{componentLayout,
  colorSpace, memSpace, reserved}` — o header público
  `nvCVImage.h` mostra que `+0x17` é o `planar`
  (layout) e o `reserved` de verdade é `+0x1a`–`+0x1b`;
  default lazy 0; o motivo de passá-lo como 8º
  parâmetro do `152f70` não está no executável). Portão "resolvível":
  `*(desc+0x20)!=0` (`deletePtr`) E width!=0, senão log
  `"Frame-gen input surface not resolvable at enable; first
  frame will load"` (`0x1802457f0`) + defaults lazy (0, 0,
  7, 1, 0). `FUN_180125b70` = o acessor thread-safe do
  handle global `&DAT_1802c4620` (init única via
  `_Init_thread_header` + `133b20` + `atexit`);
  `FUN_180125b10` = o seletor: retorna `handle+0x38`, ou
  `handle+0xb8` se o node manager existe E `146e10()`
  passa. `FUN_180125970` = o eager load: guardas
  (`+0xe1!=0`, `+0x175==0`, `+0xf8==0`), seleciona o
  descritor (o mesmo teste), testa a resolubilidade, cria o
  pipeline em `+0xf8` (`1210a0` + `11e870`), lê os 5 campos
  (ou os defaults) e chama `152f70(pipeline, multiplier
  +0xe4, modelType +0xe8, width, height, pixelFormat,
  componentType, reserved)` — os 4 últimos na pilha, o que
  confirma a estrutura de 8 parâmetros. `FUN_18012d360` =
  "FG Start Streaming" (o loop de streaming do frame-gen):
  `215ae0` (HPCtx), pop da fila `+0x3b8` via `1286a0`,
  catch-up do fundo (`"BG pull stalled:
  current_bg_idx_pull_=... target=... last_status=...;
  abandoning catch-up for this FG frame"`),
  `134470`/`1389b0` no handle; se o pop vem vazio → o
  descritor em `handle+0x78`; senão trava `DAT_1802c4800`
  e chama `125670(fila, &DAT_1802c4658)` — e
  `DAT_1802c4658 = handle+0x38` — depois `129cf0`,
  `125bf0` + `134a10` ("post-process-transfer") ou erro
  "post-process-execute" via `12ae30`; entrega o quadro
  pelo callback `+0x128` (ponteiro, `altura×largura×4`,
  timestamp) ou, no caminho do frame-gen, `125b10` +
  `125690(fila, descritor, timestamp, fps_num)`.
  **O handle guarda QUATRO descritores `NvCVImage`
  espaçados de 0x40: `+0x38` (entrada), `+0x78`,
  `+0xb8` (entrada alternativa), `+0xf8` (saída do
  pós-processo).** `FUN_180125670` = o executor do
  pós-processo por quadro (`1478c0` + `134830`, o mesmo
  par do `144a90`) — **NÃO é o preenchedor do descritor**
  (o `param_2` só é testado contra NULL); o preenchedor
  continua sem observação direta (candidatos: `125bf0`,
  `125690`, `134a10`). `FUN_180121fd0` = "reset frame-gen
  pipeline for new output dimensions" (destrói o pipeline
  `+0xf8` e o interpolador `+0xf0`, loga, e re-roda o eager
  load `125970`).
- **Id 7 — RESOLVIDO (o mecanismo):** os cases 6 e 7 do
  `123c50` são byte a byte idênticos, só muda a chave
  (6→nó 6, 7→nó 5) e o slot de saída; o tradutor não trata o
  7 de forma especial — só o renomeia para o nó 5. Não há
  case 7 no `39f20`, nem nome no `2a840` (`"CamEffect7"`),
  nem outra referência ao 7 no DLL — o motivo não está no
  executável. **O default do `126460`:** se o frame-gen
  está ligado (`*(+0xe1)!=0`) E `*(+0x70)==0`, procura a
  chave 5 no mapa de entrada; se NÃO achou → insere na
  tabela de presets (`+0x60`) via `1209d0` um bloco default
  com a **chave 12** (template no-effect, floats −1.0f,
  cauda `{21, 0.5f, 0, 2, 1}`, `enabled` (`+0x08`)=0,
  multiplier 2, modelType 1). O nó 12 está na 1ª categoria
  do dispatch (bitmask `0x810d2`) e o `126460` é o ÚNICO
  produtor dele; o que ele faz ao rodar não está no
  executável.
- **Reconcile — RESOLVIDO:** `FUN_180128fb0` =
  "EffectCombinationUpdate" (o reconcile completo): limpa
  a tabela de slots `+0x130` (`7d0c0`), a preenche a partir
  do vetor que o chamador passa (`76000`), e chama o
  dispatch como `126460(param_1, 0)`; vetor vazio →
  `134290` + `125550` + `122eb0` (teardown); sucesso →
  `125970` (eager load). `FUN_180129510` = "Setting effect
  parameters" (o caminho rápido, de retenção): atualiza os
  parâmetros dos slots NO LUGAR (`11fce0` + cópia para
  `*slot+0x18`), re-roda o tradutor (`123c50`), re-liga os
  presets (`1285a0` + `120220` na tabela `+0x60`), verifica
  cada preset no node manager (`144bf0`) e chama
  `14c1b0` ("set node parameters"); qualquer guarda
  estrutural falha → log `"NodeGraphRetention | update
  params requires full reconcile | reason=
  basic-not-initialized | null-node-manager |
  missing-preset | parameter-update-failed"` e retorno 2
  (o reconcile completo assume). `FUN_180122460` =
  "Resolution retarget": rejeita W/H zero (retorno 0x14),
  dá join na thread trabalhadora (guarda contra deadlock
  via `GetCurrentThreadId`), aplica a nova resolução
  (`121d30`), copia o bloco de resolução `+0x188..0x1b4`,
  `*(+0x230) = (longlong)(fps × 5.0)` (o 5.0 é o double em
  `0x180245be8`; o propósito do ×5.0 não está estabelecido),
  faz o check do VSR (chave 5 no mapa de entrada + a
  superfície do handle em `+0xb8`/`+0xd8`) e decide:
  retarget completo (`133300` queue retarget +
  `137c10` compositor retarget + `126460(param_1, 1)`) ou
  só metadados (log `"ResolutionRetarget | metadata-only
  output update | ..."`). **Os 3 modos do `126460` com as
  strings exatas** (log `"NodeGraphRetention | reconcile
  done | mode=<modo> ..."`): `"fresh"` (`param_2==0`, sem
  estado incremental), `"incremental"` (`param_2==0`, com
  estado) e `"resolution-retarget"` (`param_2!=0`) — o que
  confirma a rodada 6; o dispatch lê a tabela de slots
  `+0x130` pelas chaves 5, 3 e 15 (`121000`/`128380`) para
  escolher o construtor de grafo (`146450` fresh,
  `149230` incremental, `14b770` retarget).
- **Entradas ao vivo e offline — RESOLVIDO:**
  `FUN_18012f330` = `SetEffectCombinations` (o ponto de
  entrada ao vivo): sonda o frame-gen (`14dd90`) se o id
  20 está habilitado (falha → `"Frame generation
  unavailable; rejecting setEffectCombinations before
  stream/cache update"`, `0xffffe2b2`); gerencia o ciclo de
  vida da thread trabalhadora (`16610`); chama o reconcile
  (`128fb0`) no `d4550` embutido em `+0x3b8` da sessão; e
  cria o objeto do **timer de ociosidade de 30 s** (0xd0
  bytes, callback `12e570`, timeout 30000 ms, thread
  `16820`) e chama `114280` (o reset do timer — o mesmo
  da rodada 22). `FUN_180130100` = o despachante "reter ou
  reconciliar": tenta o rápido (`129510` no `+0x3b8`); se o
  processador está parado (`reason=processor-idle`) ou o
  rápido falha (`reason=parameter-update-failed`) → o
  `12f330` (reconcile completo). `FUN_180033a40` =
  **`InitLocalProcessorOffline` — nome CONFIRMADO pelos
  próprios logs** (a minuta da 23 dizia que não estava
  confirmado): vídeo → `7e120` (init do processador de
  vídeo, que RECEBE o vetor de efeitos); áudio → `7d390`;
  pipeline → `739f0` (StartPipeline); logs `"Offline mode
  init time: <X>ms (videoInit=<Y>ms audioInit=<Z>ms
  startPipeline=<W>ms)"` e `"pipeline started; wall-clock
  since ProcessMediaFile entry=<X>ms"`. `FUN_18007e120` =
  `initVideoProcessorOffline`: insere `{id, bloco}` na
  tabela em `param_2+0x28` (um config construído pelo
  `20e70`), trata o bloco id 2 (background replace) via o
  callback em `+0x3c0`, e chama `115520`
  (`setEffectCombinations`). `FUN_18007d390` =
  `initAudioProcessorOffline`: força 48000 Hz, cria o
  processador de áudio (`764b0` + `110ce0`), `114420`
  ("L") e, se canais > 1, `78990` (o build do "R") — o
  áudio offline é estéreo como dois monos. `FUN_18012b5b0`
  = `BackgroundSourceSwap` (a troca da fonte de fundo ao
  vivo): insere o default no-effect com a **chave 2** na
  tabela `+0xa8` (o stream de fundo), chama o retarget
  (`122460`) no objeto em `+0x618` (o "background
  producer" — o `d4550` embutido em `+0x618`), empurra o
  quadro via `122370` e o processa de forma síncrona na
  1ª vez (`"BackgroundSourceSwap | committed first frame |
  generation=... media=image|video dimensions=..."`).
  `FUN_180122eb0` = "stop processing and clear" (o desmonte
  completo, na ordem inversa do init — thread, processador
  local `+0x50`, node manager `+0x58`, pipeline `+0xf8`,
  interpolador `+0xf0`, HPCtx); `FUN_180125550` = limpar o
  cache de estado do node manager (`+0x1d8`/`+0x1e0`).
- **Mapa de entrada `+0x148` — SEM PRODUTOR após 5 runs do
  Ghidra nesta rodada:** todos os caminhos observados operam
  com o VETOR de blocos e com a tabela de slots `+0x130`
  (ou a tabela `param_2+0x28` do config offline) — nenhum
  escreve no `+0x148`. Próximos alvos: `20e70`, `1154a0`,
  `115520`, `76430`, `77b30` — ou a hipótese de que o
  `+0x148` é preenchido dentro do processador de vídeo, não
  no `d4550`.
- **Layout do `d4550` (ampliado):** `+0x10c` = input W,
  `+0x110` = input H, `+0x114` = fps_num, `+0x118` =
  fps_den, `+0x11c` = output W, `+0x120` = output H;
  `+0x130` = tabela de slots; `+0x138` = mapa de entrada
  (buckets `+0x148`, máscara `+0x160`); `+0x188..0x1b4` =
  bloco de resolução (10 ints); `+0x230` = fps×5.0;
  `+0x3b8` = o `d4550` na sessão ao vivo; `+0x618` = o
  "background producer". **CORREÇÃO à 22 (§3.5.1): o call
  site `0x18012bb32` do `122460` NÃO está dentro do
  `PushVideoFrame` (`12b070`)** — está dentro do `12b5b0`,
  que o `12b070` chama em `0x18012b233`/`0x18012b406`.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 24:** a vtable do sub-nó (`subNó+0x30`,
  onde o GazeWarp executa por quadro); `FUN_1801562f0`/
  `FUN_180155db0` (os destinos do commit); `FUN_180146e10`
  (o check global do descritor); `FUN_180125bf0`/
  `FUN_180125690`/`FUN_180134a10` (candidatos a escrever o
  descritor); quem preenche o mapa `+0x148`/`+0x160`
  (`20e70`, `1154a0`, `115520`, `76430`, `77b30`); os 3
  mapas restantes (`+0x268`, `+0x730`, `+0x830`); o papel
  fino do nó interno 12; o 4º argumento do `1209d0`; quem
  chama o `144a90`. OTA offline só com decisão do Tonny.

### 10.43 Vigésima quarta rodada — os destinos do commit, o check global, o despachante-mestre, o construtor fresh, o inicializador de nó, o finalizador, o inicializador de sub-nó e a vtable do sub-nó (rodada 24)

- **Destinos do commit — RESOLVIDOS:** `FUN_1801562f0`
  (184 bytes) = commit de bindings vazio = cópia direta de
  imagem; `FUN_180155db0` (333 bytes) = commit de bindings
  não-vazio. Portões de formato (senão −9): `componentType`
  == 1 (U8) nos dois descritores, **`numComponents
  (+0x16)` == 3 no 1º e 3-ou-4 no 4º**, W/H iguais,
  **`pixelBytes (+0x14)` == 1**, **`gpuMem (+0x18)` ==
  1 (GPU)**, **`planar (+0x17)` == 0 (chunky)**.
  **CORREÇÃO (rodada 26, §3.3):** a 24 lia `+0x16` como
  "memSpace", `+0x14` como "componentLayout" e `+0x17`
  como "reserved" — o header público `nvCVImage.h` mostra
  que `+0x16` é `numComponents`, `+0x14` é `pixelBytes`,
  `+0x17` é `planar` e `+0x18` é `gpuMem`. O `155db0` varre
  os bindings a partir de `param_6+8` (stride 0x18); no
  PRIMEIRO que passa nos portões, copia via `1573d0` (se
  `*param_6==2`) ou `157230` (se `*param_6==7`); nenhum
  passa → −7. Revela: a struct em `nó+0x110` é `{modo
  @+0x00 (2 ou 7), bindings @+0x08...}` — NÃO é o vetor
  `{begin,end,cap}` de `nó+0xa8`/`+0xb0`. O significado dos
  modos 2 e 7 não está no executável.
- **Check global — RESOLVIDO:** `FUN_180146e10` (28 bytes,
  sem entrada no pdata) retorna 1 sse o nó de
  pós-processo (`manager+0xb0`) existe E seu vetor de
  sub-nós não está vazio. É o check que escolhe
  `handle+0x38` vs `handle+0xb8`. Call sites: `1259d9`,
  `125b2e`, `12842d`. Invólucro `128420` (36 bytes), único
  call site `12d6b0` no `12d360`.
- **Despachante-mestre do commit — RESOLVIDO:**
  `FUN_180134470` (946 bytes), chamado pelo `12d360` em
  `12d6db` como `134470(&DAT_1802c4620, popVazio)`.
  Portões: `+0x1d0==0` → retorno 2; `+0x1d8!=0` → retorno
  0. Flags do handle em `+0x18` (bits 1, 2, 4). Vetor de
  bindings em `handle+0x1b0`/`+0x1b8` (24 bytes cada).
  Procura o 1º binding com modo 2 ou 7 E flag `+0x10!=0`.
  Destinos: `155770`, `155db0`, `155a00`, `1562f0`,
  `1560e0` (este sob o mutex `+0x280`), mais conversões
  diretas via `11d9d0` (fallback `+0x38`→`+0x78`).
  Erro → retorno `0x22` (34) com log `" | NvCV_Status=" +
  NvCV_GetErrorStringFromCode`.
- **Verificador de igualdade — RESOLVIDO:**
  `FUN_180146e30` (1.166 bytes), único call site `127a4b`
  no `126460`. Retorna 1 sse o nó atual é idêntico ao
  estado salvo (`d4550+0x1d0`, fotografado pelo `13fc00`):
  nó existe, `*(nó+0xa0)!=0`, `*(nó+0x128)!=0`, cópia do
  descritor em `nó+0x12c..+0x144` bate, contagens de
  sub-nós/bindings/`+0xc0` batem, modo `+0xf0` e
  superfícies `+0xf8`/`+0x100`/`+0x108` batem, bindings
  batem um a um (24 bytes), seletores via `13cad0`.
  Decide incremental (`149230`) vs fresh (`146450`).
  Layout do nó ganha: `+0xa0` (ponteiro), `+0xc0` (vetor
  de ints, um por sub-nó), `+0x128` (byte flag),
  `+0x12c..+0x144` (cópia salva do descritor de entrada).
- **Candidatos ao descritor — RESOLVIDOS (nenhum escreve):**
  `125bf0` (18 bytes) retorna o 1º qword do nó de
  pós-processo (um objeto de contexto); `125690` (731
  bytes) é o despachante por quadro do frame-gen (modo
  pipeline via `153020`, senão modo interpolador com o
  objeto `NvMaxineFrameGeneration`, 0x2d8 bytes,
  construtor `121610`, byte `+0x175` = seletor
  pipeline/interpolador); `134a10` (68 bytes) é o
  "post-process-transfer" (`11d9d0(handle+0xb8,
  handle+0xf8, 1.0f, param_2, 0)` + `19e4f0(param_2)`).
  **CORREÇÃO da 24 (§10.43): o retorno do `125bf0` NÃO é
  descartado** — o `12d360` o passa como 2º argumento ao
  `134a10`. O preenchedor dos campos do descritor
  `handle+0x38` continua aberto (candidatos: `11d600`/
  `11d8e0`, `153020`/`151410`).
- **Quem chama o `144a90` — RESOLVIDO:** única referência
  no DLL inteiro é o `jne 0x180144a90` em `0x18012567c`,
  dentro do `125670`. O `125670` real tem só 22 bytes
  (guarda + tail-jump para o `144a90`). **CORREÇÃO da 24
  (§10.43): o descompilado do `125670` na 23 fundiu o
  corpo do `144a90` (o Ghidra seguiu o tail-jump); o
  `125670` não contém esse corpo.** Cadeia: `12d360` →
  `125670` → tail-jump `144a90` → `1478c0` → modo `+0xf0`
  → `134830`.
- **Construtor fresh — RESOLVIDO:** `FUN_180146450`
  (2.482 bytes), sobre o node manager: (1) `14c1b0` (falha
  → `"Failed to initialize Node Manager - Could not set
  some parameters"`); (2) por nó da lista `+0xc0`,
  `1453e0` (falha → `"Could not initialize node graphs"`);
  (3) se há nó de pós-processo (`+0xb0`), `1453e0` nele
  (falha → `"Could not initialize post-processing node
  graph"`); (4) `14d110`. A escolha do construtor no
  dispatch (`126460`, `0x180127e9b–0x180127ec7`): byte
  `[rsp+0x35]!=0` → `14b770` (retarget); senão, estado
  incremental presente → `149230`; senão → `146450`.
- **Inicializador de nó — RESOLVIDO:** `FUN_1801453e0`
  (4.198 bytes). Caminho pós-processo: copia o vetor de
  sub-nós, valida bindings == sub-nós (senão −1 +
  `"Post-process graph binding count does not match node
  count"`), `1444e0`, por sub-nó/binding exige superfícies
  resolvíveis (`+0x20!=0`, senão −6 + `"Post-process graph
  binding is invalid while initializing"`), põe
  `subNó+0x11=1`, `+0x13=0`, `+0x50` = fonte, `+0x58` =
  2ª superfície do binding, e inicializa cada sub-nó uma
  vez via `144d80` sob o mutex `DAT_1802c4990` (guarda em
  `nó+0xd8`). Caminho nó comum: copia o vetor, se >1
  sub-nó inicializa o buffer temporário via `11d440`
  (falha → `"Error initializing node graph temporary
  buffer"`), encadeia `subNó[i].+0x50 = subNó[i−1].+0x58`
  (o 1º recebe 0; o último `+0x58 = nó+0xa0`, os demais
  `+0x58 = nó+0x20`), inicializa cada um via `144d80`.
  **O `1453e0` NÃO cria sub-nós** — só fia e inicializa os
  já existentes.
- **Finalizador — RESOLVIDO:** `FUN_18014d110` (3.194
  bytes). (1) `13c9c0` em cada sub-nó; (2) procura o
  sub-nó `"NvMaxine_NPP_RESIZE"` (→ `local_170`); (3) a
  **tabela id→nome dos nós internos**: `{6, "Denoising"}`,
  `{12, "Transfer"}`, `{7, "GazeRedirection"}`, `{1,
  "NvMaxine_FACE_TRACK"}`, `{19,
  "NvMaxine_EFFECT_STUDIO_RELIGHTING"}`, `{0,
  "GreenScreen"}`, `{2, "NvMaxine_NPP_BLUR"}`; (4) monta
  a lista ordenada de sub-nós nessa ordem; (5) fia a
  execução com casos especiais: GazeRedirection ligado ao
  FaceTrack/Denoise via `14cad0`; máscara AIGS do
  GreenScreen entregue via virtuais do slot 11 (`+0x58`)
  e do slot 12 (`+0x60`); GreenScreen com resizer liga/
  desliga o resizer (`+0x11`) conforme há facetrack.
  **A ordem dos efeitos vive aqui, chaveada por strings
  de seletor, não por ids.**
- **Nó interno 12 — RESOLVIDO (nome e posição):** é o
  `"Transfer"` (2º na ordem de fiação) — transferência de
  superfície entre estágios. O template default com
  `enabled = 0` é um pass-through inerte, por isso seguro.
  O corpo por quadro não está no executável.
- **Inicializador de sub-nó — RESOLVIDO:**
  `FUN_180144d80` (1.623 bytes), `(manager, subNó, nó)`
  — os dois call sites do `1453e0` passam o nó em `r8`
  (sempre 3 args). Chama a virtual do **slot 2**
  (`*subNó+0x10`) = `initialize(subNó, nó,
  caminhoDoModelo)`, com o caminho escolhido pelo
  seletor: FaceTrack/FaceBoxDetection → `manager+0x539`;
  GreenScreen → `+0x22d` (+ `13c720`); GazeRedirection →
  **`+0x949`** (o caminho do modelo dos olhos);
  Denoising → `+0x845`; Relighting → `+0xf61` (+ `13c720`
  2×); Vignette → `+0x539`; VideoSuperRes → `+0x949`;
  outros (incl. `"Transfer"`) → string vazia; se
  `manager+0x128==0` → string vazia para todos. Sub-nó
  NULL → −12. O corpo (carregar o modelo) vive no efeito,
  fora do DLL.
- **Insert de descritores — RESOLVIDO (com CORREÇÃO):**
  `FUN_1801206f0` (725 bytes) é o `unordered_map::insert`
  para descritores de 20 bytes (FNV-1a; nó de 0x28 bytes
  `{link, prev, descritor[20]}`). **CORREÇÃO da 24
  (§10.43): o `1206f0` NÃO cria o nó** — ele insere num
  mapa LOCAL do dispatch, que depois vai ao factory
  `FUN_180135e30` (2.780 bytes, único call site `126a8d`)
  — alvo da 25.
- **Resets — RESOLVIDOS:** `FUN_1801444e0` (62 bytes) =
  reset do nó (redimensiona o array de flags `+0xd8` ao nº
  de sub-nós via `13fb40`); `FUN_18013c9c0` = reset do
  sub-nó (esvazia o vetor `+0x20`/`+0x28`, zera `+0x60`/
  `+0x68` e o short em `+0x12`, chama a virtual do **slot
  13** (`+0x68`) = reset/limpar).
- **Vtable do sub-nó, mapeada até aqui:** slot 2 (`+0x10`)
  = initialize; slot 6 (`+0x30`) = processar quadro;
  slot 11 (`+0x58`) = setar máscara AIGS; slot 12
  (`+0x60`) = setar flag 1; slot 13 (`+0x68`) = reset.
  Slots 0, 1, 3, 4, 5, 7, 8, 9, 10 sem nome. O corpo do
  slot 6 do nó 7 (o GazeWarp por quadro) vive no efeito
  Maxine, fora do DLL — o teto do que o executável
  mostra.
- **Os 4 "mapas" — CORREÇÃO da 24 (§10.43): NÃO são
  mapas, são rings.** `+0x260` = ring de pacotes de vídeo
  do demux (produtor `c92f0`: backpressure — espera no
  condvar `+0x320` enquanto `*(+0x280) > 0xf` — push
  `bda70`, sinaliza `+0x2d8`; consumidor `c8a80` lê os
  slots como `std::string`); `+0x648` = ring PCM;
  `+0x728` = ring de quadros decodificados; `+0x830` =
  ring PCM (os três já mapeados na 16). O padrão do
  destrutor não distingue mapa de ring — o uso é que
  decide.
- **4º argumento do `1209d0` — CORREÇÃO da 24 (§10.43):
  NÃO existe.** O `1209d0` (712 bytes) toma exatamente 3
  argumentos em registradores (tabela, saída, bloco de
  696 bytes); os dois `mov ... 0x20(%rsp)` da 23
  pertenciam a outras chamadas. Corpo: FNV-1a sobre os 4
  bytes da chave, máscara `tabela+0x30`, buckets em
  `tabela+0x18`; achou → escreve nó + 0; não achou →
  `malloc(0x2d0)`, copia 696 bytes para `nó+0x10`, rehash
  via `123750` se passou o load factor, liga na cadeia
  duplamente ligada, escreve nó + 1. 14 call sites.
- **Produtor do `+0x148` — continua SEM identificação:**
  os 5 candidatos (`20e70`, `1154a0`, `115520`, `76430`,
  `77b30`) não o tocam; o `76000` tem 5 call sites e
  nenhum no `+0x148`; os construtores de grafo operam no
  manager, não no `d4550`; nenhuma função do `d4550`
  passa `&mapa` a um insert; a varredura global do DLL
  não achou nenhum escritor com offset literal `+0x148`
  no `d4550` (só os 4 leitores: `122460`, `123c50`,
  `126460`, `129510`). Novo suspeito: o cluster `13b4a0`.
  (**REFUTADO na 25, §10.44: o `13b4a0` é o destrutor do
  `NvMaxineBlur`; o produtor do `+0x148` continua sem
  identificação.**)
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 25:** o factory `135e30` (2.780 bytes);
  os destinos do commit `155770`/`155a00`/`1560e0` e os
  kernels de cópia `19f460`/`157bf0`/`1578d0`/`1573d0`/
  `157230`; os construtores `149230`/`14b770` (+ `149c80`);
  o preenchedor do descritor `handle+0x38`; o produtor
  do `+0x148` (cluster `13b4a0`); o `13c720` e quem escreve
  os caminhos de modelo no manager; os slots restantes da
  vtable do sub-nó. OTA offline só com decisão do Tonny.

### 10.44 Vigésima quinta rodada — o inicializador de camadas de saída, os 3 destinos do commit, os construtores incremental/retarget, o frame-gen, o factory de efeitos, os slots do GazeWarp e o snapshot (rodada 25)

- **`135e30` NÃO é o factory — CORREÇÃO à 24 (§10.43 e
  §4 item 16 da 24):** é o inicializador das camadas de
  saída (2.780 bytes, `(manager, mapaDeDescritores)`,
  retorno 0/1/2). Portão: `manager+0x1d0 == 0` → log nível
  2, retorno 2. Percorre o mapa (nós de 0x28 bytes:
  `{link, prev, descritor[20], imagem*}`); o 3º int do
  descritor é o `NvMaxineLayerType`; se > 3 → erro
  `"NvMaxineLayerType must be less than
  NvMaxine_NUM_LAYERS"` (logo `NvMaxine_NUM_LAYERS` = 4),
  retorno 1. Senão, por tipo: `malloc(0x40)` +
  `NvCVImage_Alloc(img, manager+0x38, manager+0x3c,
  format=(tipo==0? 2: 5), type=1, chunky=0, memSpace=1,
  alignment=1)`; falha → `"Failed to initialize GPU memory
  for output layer "` + nº, retorno 2. Escreve a imagem em
  `nó+0x20` e marca o bit do tipo na bitmask em
  `manager+0x18`. Formatos 2 e 5 (e o 7 do `12b5b0`) são
  valores do enum `NvCVImage_PixelFormat` — **CONFIRMADO
  na rodada 26 (§3.3) no header público `nvCVImage.h`:
  2 = `NVCV_A`, 5 = `NVCV_BGR`, 7 = `NVCV_BGRA`** (a
  hipótese da 25 estava certa). **CORREÇÃO (rodada 26):
  o `memSpace=1` é `NVCV_GPU` (alias `NVCV_CUDA`), não
  `NVCV_CPU_PINNED` como a 25 hipotetizava** — os
  `#define`s são 0=`NVCV_CPU`, 1=`NVCV_GPU`, 2=
  `NVCV_CPU_PINNED`, 3=`NVCV_CUDA_ARRAY`; a mensagem
  "Failed to initialize GPU memory" estava certa.
- **`13b4a0` NÃO é o produtor do `+0x148` — hipótese da 24
  REFUTADA:** é o destrutor escalar do `NvMaxineBlur`
  (0x480 bytes): põe a vtable `NvMaxineBlur`, chama o slot
  5 (`15b450`, cleanup), põe a vtable `NvMaxineResize` no
  membro `+0x2c8` (o Blur TEM um Resize embutido), chama o
  dtor da base no membro e o `NvCVImage_Dealloc` ×6 em
  `+0x148`/`+0x188`/`+0x1c8`/`+0x208`/`+0x248`/`+0x288`.
  O `lea 0x148` era a 1ª imagem do Blur. O produtor do
  `+0x148` continua sem identificação.
- **Stubs `11d600`/`11d8e0`/`11d6f0`/`11d440` = a API
  `NvCVImage` por delay-load:** mesmo padrão (guarda de
  thread, `11c650()` = GetModuleHandle, `GetProcAddress`,
  cache, tail-call; −11 se não encontrada).
  `11d600` = `NvCVImage_Create`, `11d8e0` =
  `NvCVImage_Realloc`, `11d6f0` = `NvCVImage_Dealloc`,
  `11d440` = `NvCVImage_Alloc`. CUDA e `NvCVImage` NÃO
  estão nos imports estáticos (33 módulos, nenhum
  `nvcuda`/`cudart`) — resolvidos em runtime por
  `GetProcAddress` a partir do módulo carregado pelo
  `11c650`/`11c6c0`.
- **`13c720` = "setar parâmetro string do sub-nó por nome"
  — RESOLVIDO (69 bytes):** `138a00(subNó+0xf0, buf, nome)`
  busca o parâmetro na tabela em `subNó+0xf0`; se o valor
  atual difere, atribui via `007f00`. 3 call sites, todos
  no `144d80`. Os caminhos de modelo no manager são buffers
  char (C strings), não `std::string`. Quem os ESCREVE
  continua sem rastreio; o único outro leitor é a `8f610`
  (testa se o 1º byte de `manager+0x949` é zero — "o modelo
  dos olhos está configurado?", no código de
  configuração/UI).
- **RTTI revela as 13 classes `NvMaxine*` e as vtables
  completas (slots 0–14) — RESOLVIDO estruturalmente:**
  varredura de `.rdata` (218 classes):
  `NvMaxineNode` (base), `NvMaxineFrameGeneration`,
  `NvMaxineUpscaler`, `NvMaxineResize`, `NvMaxineBlur`,
  `NvMaxineFaceDetect`, `NvMaxineFaceTrack`,
  `NvMaxineTransfer`, `NvMaxineDenoising`,
  `NvMaxineGazeWarp` (os olhos, `GazeRedirection`),
  `NvMaxineVignette`, `NvMaxineStudioRelighting`,
  `NvMaxineSuperResolution`. O "sub-nó" da 24 É o objeto
  `NvMaxineNode`. Slot 0 = deleting dtor; slot 1 =
  pós-criação; slot 2 = initialize; slot 3/4 por classe;
  slot 5 = cleanup; slot 6 = processar quadro; slots 7 e 8
  SÓ o FaceTrack; slot 9 compartilhado `128680`; slot 10
  compartilhado `11030`, exceto GazeWarp `31770` (só os
  olhos têm); slot 11/12 só Blur e Relighting (máscara AIGS
  e flag); slot 13 = reset compartilhado `0ff20`; slot 14
  compartilhado `129ce0`, exceto FaceTrack `161920`. A
  vtable da BASE: slot 2 = `125c00` (o initialize da base
  = "não implementado": destrói uma string e retorna −1);
  slots 3/4/6/7/8/11/12 = stub `0fec0` (retorna 0); slots
  1 e 5 = `011c10`.
- **O factory de verdade é o `13bbc0` (2.412 bytes) —
  RESOLVIDO:** cadeia de `strcmp` sobre 12 nomes
  (GreenScreen→AIGS 0x1f0; `NvMaxine_FACE_TRACK`→FaceTrack
  0x858; `Upscale*`→Upscaler 0x288; `NvMaxine_NPP_RESIZE`→
  Resize 0x178; Transfer→0x2f0, com Resize embutido em
  `+0x178`; `NvMaxine_NPP_BLUR`→Blur 0x480; Denoising→0x220;
  `GazeRedirection`→**GazeWarp 0x1b0** (`+0x158 = 68`
  landmarks, **`+0x1a8 = 3` = `EyeSizeSensitivity` padrão
  3**); `NvMaxine_EFFECT_VIGNETTE`→Vignette 0x358, com
  FaceDetect embutido em `+0x130` (floats 0.66/1.0/0.75);
  VideoSuperRes→0x220; VideoFrameGeneration→FrameGen 0x2d8
  (4 `NvCVImage`s, **fator de interpolação padrão 2**);
  `NvMaxine_EFFECT_STUDIO_RELIGHTING`→Relighting 0x358).
  Nome desconhecido → NULL. O pós-criação é o `140410`
  (factory + slot 1; erro `"Failed to create node " +
  nome`). O construtor do Blur (`1397b0`): floats
  `+0x130 = 10.0f`, `+0x134 = 0.5f`, 6 `NvCVImage`s,
  Resize embutido em `+0x2c8`. O construtor do FaceTrack
  (`139a30`, 4.974 bytes): embute FaceDetect em `+0x170`,
  Resize em `+0x350` e Upscaler em `+0x4c8`. Cadeia de
  criação: construtor do grafo → `141e80`/`1484b0` →
  `140410` → `13bbc0` → ctor do efeito → slot 1.
- **Os 3 destinos do commit `134470` — RESOLVIDOS:**
  `155770` (269 B), `155a00` (459 B), `1560e0` (263 B) —
  mesmo molde dos dois da 24 (portões → `19f460` setup →
  kernel → `19e3c0` teardown → 0 ou −1209; portão falho →
  −9; sem binding válido → −7). **O byte é a contagem de
  bindings e a struct é o INÍCIO do array de bindings**
  (`handle+0x1b0`): só copiam com bindings quando a
  contagem é EXATAMENTE 1; o modo é `bindings[0].mode`.
  O ctx é `handle+0x1c8`. Os kernels (`157bf0`, `1578d0`,
  `1573d0`, `157230` + `156d20`/`156bb0`/`157060`/`156ea0`/
  `157580`) NÃO são código C: empacotam argumentos,
  guardam o próprio endereço num global, chamam `19f390`
  e disparam o kernel CUDA via `19da70`. O código de pixel
  é o kernel CUDA (SASS). `19f460` (191 B) = setup do
  lançamento (structs `{tilesX, tilesY, 1, 1}` e
  `{0x10, 0x10, 1, 1}`).
- **Construtores incremental e retarget — RESOLVIDOS:**
  mesmo esqueleto do fresh (`14c1b0` → passo por nó →
  passo do PP → `14d110`). O incremental (`149230`)
  REUSA os nós (FNV-1a sobre o id, busca no mapa
  `manager+0xd0`, `1453e0` por nó). O retarget (`14b770`)
  chama `149c80(manager, nó)` por nó (falha → `"Could
  not retarget node graph buffers"`). O `149c80` (6.885
  bytes) compara o descritor atual (`nó+0xa0`) com a
  cópia salva no nó (`+0x128`..`+0x140`): se difere, loga
  `"Retargeted"` + `"Reinitializing resolution-sensitive
  node after output retarget | preset="`, libera o
  contexto (`19e4f0`) e os buffers temporários
  (`NvCVImage_Dealloc` em `nó+0x20` e `nó+0x60`) e
  reinicializa via `144d80`. **O retarget NÃO reconstrói
  o grafo — só os nós "resolution-sensitive" são
  reinicializados.**
- **Frame-gen — RESOLVIDO:** `153020` (738 bytes) =
  enfileirar um quadro (fila ring em `+0xc0`, máscara
  `+0xd0`, contagem `+0xd8`; se cheia, descarta o mais
  antigo e loga `"Frame-gen pipeline: queue full (worker
  behind), dropping oldest queued frame"`; entrada de
  0x28 bytes; acorda a trabalhadora via
  `_Cnd_broadcast`). `151410` (930 bytes) = o interpolador
  ("FRAME path"): fator limitado a [2,4], `nsPorQuadro =
  fpsDen × 1e9 / fpsNum`, detecção de mudança de descritor
  (cópia salva em `+0x1c4`..`+0x1d4`), recarrega o modelo
  (slots 5/1/2 + `14e590`) com o log `"Frame-gen loading
  model on the FRAME path (expected at effect-enable)"`,
  passthrough via `150740` (desabilitado ou 1º quadro) ou
  `fator−1` quadros interpolados via o callback, com
  timestamps espaçados de `nsPorQuadro / fator`. O
  despachante `125690` (731 bytes) decide pelo flag
  `sessão+0x175`: 0 → fila (`153020`, objeto em
  `sessão+0xf8`); 1 → direto (`151410`, objeto
  `NvMaxineFrameGeneration` em `sessão+0xf0`, 0x2d8 bytes,
  4 `NvCVImage`s). A trabalhadora é a `153310` (1.101
  bytes; chama o `151410` em `1536df`). **O preenchedor
  do descritor `handle+0x38` continua aberto** — o
  descritor (≥0x28 bytes, buffer em `+0x20`) chega pronto
  da sessão via `125690` ← `12d360`; próximo candidato: a
  `12d360` (1.698 bytes).
- **Slots do `NvMaxineGazeWarp` — RESOLVIDOS (o código-
  cliente dos olhos, lido linha por linha):** slot 1
  (`166f00`): cria o handle do efeito via
  `154e10("GazeRedirection")`, guardado em `+0x150`
  (erro `"Error creating Gaze Redirection effect =
  GazeRedirection"`; idempotente). Slot 2 (`1672a0`,
  initialize): copia o caminho para `+0x130`; se sem
  handle, chama o slot 1; ajusta CUDAStream, **`UseCudaGraph
  = 0` (CUDA Graph DESLIGADO, confirma a 3ª rodada)**,
  Landmarks_Size (68), EyeSizeSensitivity, EnableLookAway;
  Load via `155140`; aloca os buffers de saída
  (`166ce0`: `+0x160` vetor de olhar, `+0x178` translação
  da cabeça); registra OutputGazeVector,
  OutputHeadTranslation, OutputGazeDirection; ModelDir via
  `1555b0` num ramo condicional. (Divergência registrada
  com a 3ª rodada: ela leu "ModelDir primeiro"; nesta
  leitura o ModelDir aparece após o Load.) Slot 5
  (`167230`, cleanup): destrói o handle (`155000`), salva
  atual→anterior (`+0x160→+0x168`, `+0x178→+0x180`).
  Slot 6 (`168a60`, por quadro, 5.536 bytes): seta
  Input_Image (`obj+0x50`), Output_Image (`obj+0x58`),
  Input_Width/Height (lidos da imagem); espera de mutex
  com log `"Wait for mutex failed "`; **se a sensibilidade
  mudou (`+0x1ac`), re-ajusta e RECARREGA o modelo via
  `155140` ("Error re-loading Gaze Redirection effect")
  — mudar a sensibilidade exige recarregar o modelo**;
  Run via `1551f0`. **O cliente NÃO passa landmarks, pose
  ou vetor de olhar por quadro** — confirma a 15ª rodada;
  os landmarks chegam via o grafo (`14cad0`, gaze↔facetrack).
  Layout do GazeWarp (0x1b0): `+0x130` string, `+0x148`
  capacidade (0xf = SSO), `+0x150` handle, `+0x158`
  Landmarks_Size (68), `+0x160`/`+0x168` vetor de olhar
  (atual/anterior), `+0x178`/`+0x180` translação da cabeça,
  `+0x1a8` EyeSizeSensitivity (3), `+0x1ac` flag
  "sensibilidade mudou". Dtor `13b790`. Os wrappers
  `155xxx` são os stubs da API NvAR (Create `154e10`,
  Destroy `155000`, Load `155140`, Run `1551f0`, Setters
  por tipo) — os nomes exatos vêm por `GetProcAddress`.
  **CORREÇÃO à 24 (§3.8.5 e §4 item 17): o corpo do slot 6
  NÃO vive fora do DLL — é o `168a60`, e o slot 2 é o
  `1672a0`, ambos NESTE DLL; os pesos é que vivem fora.**
- **Snapshot do grafo — RESOLVIDO:** `13fc00` (589 bytes)
  busca o nó de id 1 no mapa do manager (bucket com a
  constante `0xad2aca7747985764`), copia o vetor de
  sub-nós e, se há um FaceTrack, clona-o via `13d790`
  (5.477 bytes — constrói um FaceTrack novo e termina com
  o slot 7, `160b40(dst, dst, src)`), envolve-o num nó
  novo (`13ed00`, 0x148 bytes) e registra o snapshot via
  `13d1a0`; retorno 7. **Slot 7 = a cópia/clone** (só o
  FaceTrack tem os slots 7 e 8). `125c00` = destruidor de
  string que retorna −1. `1221c0` = o deleting dtor da
  base `NvMaxineNode`.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Correções à 24 anotadas nos trechos antigos (§10.43,
  §3.8.2/§3.8.5/§4 itens 12, 16 e 17 da 24): `135e30` não
  é o factory; `13b4a0` não é o produtor do `+0x148`;
  slot 6 do GazeWarp ESTÁ no DLL.**
- **Abertos para a 26:** kernels CUDA restantes
  (`156d20`/`156bb0`/`157060`/`156ea0`/`157580`) e helpers
  de lançamento; nomes dos slots 1/3/4/7/8/9/10/14;
  produtor do `+0x148` (varredura por `lea` computado);
  escritor dos caminhos de modelo; site exato do
  `handle+0x38` (candidata `12d360`); valores numéricos dos
  enums `NvCVImage_PixelFormat`/`NvCVImage_MemSpace` (no
  header público `nvCVImage.h`); worker do frame-gen
  `153310` e helpers (`153ca0`/`150740`/`152800`/`14e590`/
  `14df70`); como os landmarks chegam ao GazeWarp por
  quadro (`14cad0`). OTA offline só com decisão do Tonny.

### 10.45 Vigésima sexta rodada — o fatbin CUDA, os lançadores, os enums NvCVImage, o VIOPipeline, os nomes dos slots, o alimentador de quadros, o worker do frame-gen e o buffer temporário do nó 7 (rodada 26)

- **O código de pixel dos kernels ESTÁ no DLL (seções
  `.nv_fatb` e `.nvFatBi`):** `.nv_fatb` tem 0x3f3e0
  (255.968) bytes (VMA `0x1802ed000`) e `.nvFatBi` 0x78
  bytes; magic FATBIN (`0x466243B1`) 5×, `nv_fatbin` 1×,
  `cuModuleLoad` 3×, `__cudaRegisterFatBinary` 0×. Os
  kernels são SASS dentro do próprio DLL.
- **Os 5 lançadores dos destinos do commit (todos retornam
  `void`, nenhum chama o `19e3c0`):** `156d20` (375 B, 10
  args, global `DAT_1802c4d48`) e `156bb0` (358 B, 9 args,
  `0x2c4d50`) chamados pelo `155770` (modos 2 e 7);
  `157060` (457 B, 14 args, `0x2c4d08`) e `156ea0` (440 B,
  13 args, `0x2c4d10`) pelo `155a00`; `157580` (406 B, 11
  args, `0x2c4d00`) pelo `1560e0`. Com os 4 da 25, o array
  de globais cobre `0x2c4d00`–`0x2c4d50` (11 slots; sem
  lançador identificado em `0x2c4d18` e `0x2c4d20`). Os
  "6 uns" são a inicialização das structs grid/block de 12
  bytes (sobrescritas pelo pop), não argumentos do kernel.
  **CORREÇÃO (rodada 27, §3.1/§3.2): os 2 slots TÊM
  lançador — `157720` (419 B, 12 args, → `0x2c4d18`,
  `compositeOverConstantGPU`) e `157a80` (358 B, 9 args, →
  `0x2c4d20`, `compositeOverZeroGPU`); o array está completo
  (11/11). E os modos 2 e 7 são Multiply e DarkenAlpha
  (nomes mangled no registrador `1567e0`, 15 kernels).
  **CORREÇÃO (rodada 28, §3.5): o array tem 15 slots
  (`0x2c4d00`–`0x2c4d70`), não 11 — os 4 "sem global"
  publicam em `0x2c4d58`–`0x2c4d70`; e os lançadores SÃO
  chamados por `call` direto.**
- **Os 5 helpers de lançamento — a cadeia fechada:**
  destino → `19f460` push (structs `{tilesX, tilesY, 1}`
  e `{0x10, 0x10, 1}`) → lançador → `19f390` pop (via
  `1b2660` TLS + `1b24a0`) → `19da70` despachante
  `cudaLaunchKernel` (68 call sites; caminho rápido chama
  `19ecd0` direto; lento resolve `"cudaLaunchKernel"` por
  nome + handle via `1af6a0` no fatbin) → destino `19e3c0`
  = **`cudaPeekAtLastError`** (10 call sites; != 0 →
  retorno **−1209**). `1b2540` (267 B) = push de registro
  de 0x38 bytes (inline se contagem em `ctx+0x78` < 2, em
  `ctx+0x08 + contagem*0x38` via `1b0450`; senão nó heap
  via `1b0c20`); `1b24a0` (152 B) = pop LIFO (vazio →
  `0x34`); `1b2660` (78 B) = acessor TLS (TLS+0x9000);
  `1b2650` = relator de erro.
- **Enums `NvCVImage` — CONFIRMADO no header público
  (`NVIDIA-Maxine/Maxine-AR-SDK`, `nvar/include/nvCVImage.h`,
  cópia em `~/.cache/bc26/nvCVImage.h`):** PixelFormat 0 =
  UNKNOWN, 1 = Y, **2 = NVCV_A**, 3 = YA, 4 = RGB, **5 =
  NVCV_BGR**, 6 = RGBA, **7 = NVCV_BGRA**, 8 = ARGB (ou
  YUV420), 9 = ABGR (ou YUV422), 10 = YUV420, 11 = YUV422,
  12 = YUV444. MemSpace são `#define`s: 0 = `NVCV_CPU`,
  **1 = `NVCV_GPU`** (alias `NVCV_CUDA`), 2 =
  `NVCV_CPU_PINNED`, 3 = `NVCV_CUDA_ARRAY`. Struct
  `NvCVImage` (0x40 bytes): width+0x00, height+0x04,
  pitch+0x08, pixelFormat+0x0c, componentType+0x10,
  pixelBytes+0x14, componentBytes+0x15, numComponents+0x16,
  **planar+0x17**, gpuMem+0x18, colorspace+0x19,
  reserved[2]+0x1a, pixels+0x20, deletePtr+0x28,
  deleteProc+0x30, bufferBytes+0x38.
  **CORREÇÕES à 25:** `memSpace=1` do `135e30` é **GPU,
  não CPU_PINNED** (a mensagem "Failed to initialize GPU
  memory" estava certa); o byte `+0x17` é o **`planar`
  (layout)**, não `reserved`; os portões dos destinos do
  commit leem **`numComponents (+0x16)`** (3/3-ou-4/1),
  **`planar (+0x17)`** (0 = chunky), **`gpuMem (+0x18)`**
  (1 = GPU) e **`pixelBytes (+0x14)`** (1) — a 25 lia
  `+0x16` como "memSpace", `+0x17` como "reserved" e
  `+0x14` como "componentLayout"; o `desc3` do `155a00`
  tem `numComponents == 1` (a camada alfa), não
  "memória CPU".
- **O objeto da sessão é o `mediafile_io::VIOPipeline`:**
  `bbce0` = `std::make_shared<VIOPipeline>` (aloca 0xb40,
  `+0x08 = 1` uses, `+0x0c = 1` weaks, vtable
  `0x18023ad10`, chama `be390(obj+0x10, arg2)`); NULL no
  2º arg → −41; `*(arg2+0x10) == 0` → −10001. `be390` =
  o construtor (1.544 B): `+0x40 = −2`, `+0x68 = 1`,
  `+0x88 = −1`, `+0x4c0 = 30` (fps padrão), mutexes em
  `+0x180`/`+0x3e8`/`+0x4f0`/`+0x5a8`/`+0x670`, condvars
  em 10 offsets, mapas `_Tree` com sentinela em `+0x158`/
  `+0x260`/`+0x648`/`+0x728`. **O produtor ESTÁTICO do
  `+0x148` é o `be390`: escreve `+0x140 = 0`, `+0x148 =
  0`, `+0x150 = 0`, `+0x154 = 3`.** O produtor DINÂMICO
  (quem aloca os buckets e seta `+0x138`/`+0x160`)
  continua sem identificação; as únicas outras escritas
  em `+0x148` no DLL são de outros objetos (`1f0a0`,
  `21590`). Os 4 leitores fazem lookup inline igual
  (máscara `+0x160` & hash, buckets `+0x148`, sentinela
  `+0x138`, `nó+0x10 == 5`); três usam a constante
  `0x2d401a55eec16520`, o 4º (`129510`) usa hash FNV.
  **Hipótese `7d800` REFUTADA:** o `7d800` é a
  **reconfiguração do processador de vídeo ao vivo /
  ResolutionRetarget** — compara proporções e dimensões
  antigas/novas, atualiza as entradas de efeito id 5
  (VSR), varre o vetor de efeitos (entradas de 0x2c0
  bytes; id 2 = bgReplacement, id 5 = vsrEnabled); três
  caminhos: adiado (`"Live video processor
  reconfiguration deferred while offline resources are
  active | ..."`), metadata refresh (`1154a0`, `"Live
  video processor metadata refresh | status=..."`) e
  retarget (`115310`, `"ResolutionRetarget | attempt |
  status=..."`, `"ResolutionRetarget | skipped | ..."`);
  falha → −7513 (`−0x1d59`) ou −7503 (`−0x1d4f`).
  (O Ghidra mostra a vtable como `IOPipeline` — artefato
  do demangler; a string crua no DLL é `VIOPipeline`.)
- **Os nomes dos slots (36 funções, CoreR26b):** slot 1 =
  criar o handle do efeito (`11dce0`/`154e10` com o nome:
  `"VideoFrameGeneration"`, `"Upscale"`,
  `"FaceBoxDetection"`, `"Denoising"`, `"Relighting"` +
  `"GreenScreen"`, `"VideoSuperRes"`; FaceTrack/Vignette
  delegam aos embutidos); slot 3 = setter (Blur:
  `+0x130 = valor × 14.0 + 1.0`, `+0x134 = valor`, default
  0.5f se −1; FaceTrack: nível 0–3 por limiares 1.42/1.76/
  2.5, `"Strength"` via `11e390`; Denoising delega a
  `1668f0`; Vignette: 3 floats, defaults 0.6625/1.0/0.75;
  Relighting: **o carregador de HDRI** (`cv::imread`,
  `NvCVImage_Realloc` formato 5, ângulos × π/180);
  SuperRes; FrameGen: fator clamp [2,4] → `+0x1a8`;
  **GazeWarp: EyeSizeSensitivity −1→3, <2→2, >6→6 →
  `+0x1a8`, `+0x1ac = 1` (o flag que dispara o reload do
  modelo no slot 6), `+0x1ad` = look-away**); slot 4 =
  getter (o espelho); slot 7 = clonar (só FaceTrack,
  `160b40`); slot 8 = copiar para si (só FaceTrack,
  chama o slot 7); slot 9 = invalidar/resetar (base:
  Dealloc `+0x70`; FaceTrack: limpa o estado do rosto;
  Denoising: `"Denoise IO invalidated for resolution
  retarget"`; Relighting: realoca o estado AIGS);
  slot 10 = booleano (base 0, só o GazeWarp retorna 1 —
  o significado exato não tem nome no código); slot 11 =
  setar máscara; slot 12 = setar flag; slot 13 = no-op
  (`0ff20`); slot 14 = selecionar preset (FaceTrack:
  tabela `{30, 25, 20, 30, 0.2, 0.08}` /
  `{60, 50, 40, 60, 0.2, 0.08}`, o mais perto de
  `*param_2`). Todos os setters marcam `+0x10 = 0`
  (sujo). Faltam os slots 9 do Blur (`15bb40`) e do
  Upscaler (`15dc60`).
- **Escritor dos caminhos de modelo — cadeia mapeada,
  escritor sem dono:** o leitor `144d80` (buffers char:
  `+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
  `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
  `+0xf61` Relighting); o ponteiro do manager vive em
  `VIOPipeline+0x58` (`128fb0` → `126460` → `14b770` →
  `149c80` → `144d80`); nenhum store nesses offsets
  existe no DLL; o `be390` não seta `+0x58` (vem de
  copy-ctor). O escritor provavelmente é quem chama o
  construtor do manager (fora do DLL ou via OTA).
- **O alimentador de quadros `12d360` ("FG Start
  Streaming"):** loop enquanto `+0x100 != 0`; monta o
  descritor por quadro a partir das dimensões do nó
  (`+0x4`/`+0x8`/`+0xc`/`+0x10`) + timestamp em ns;
  puxa da fila `+0x3b8` via `1286a0`; sincroniza o fundo
  (catch-up: alvo `(+0x918 × +0x908 × +0x10) /
  (+0x910 × +0xc)`, fila `+0x618`, 100 falhas →
  `"BG pull stalled: ...; abandoning catch-up for this
  FG frame"`); pós-processo (`128420`, `125670`/`129cf0`/
  `134a10`); entrega pelo callback `+0x128` (buffer,
  `w×h×4`, timestamp) ou pelo despachante `125690`; o
  callback `+0x130` fecha o quadro.
- **O worker do frame-gen `153310` (construtor + loop):**
  aloca 0x2d8, vtable `NvMaxineFrameGeneration`, fator
  padrão 2 (`+0x1a8`), `+0x1b0 = 1`, `+0x1ac = 1`,
  `+0x1cc = 6` (formato RGBA das imagens de trabalho),
  `+0x1c0 = 0` (não inicializado), 4 `NvCVImage`s em
  `+0x1d8`/`+0x218`/`+0x258`/`+0x298`; o loop espera na
  condvar `+0xe`, tira do ring `+0x18`/`+0x19`/`+0x1a`/
  `+0x1b`, chama o interpolador `151410` e entrega via
  `154580`. Helpers: `153ca0` (enfileirador — tira o
  quadro mais antigo do ring `+0xe8`/`+0xf0`/`+0xf8`/
  `+0x100` e estagia via `11d9d0`; erros `"Frame-gen
  pipeline: failed to allocate queue buffer"` /
  `"... failed to stage frame into queue buffer"`);
  `150740` (passthrough — `11d9d0` para `+0x298` +
  callback `+0x2b8`; `"Error staging frame-gen real
  frame to CPU"`); `152800` (upload — `11d9d0` para
  `+0x218`; se `+0x1c0 == 0` → `"Frame-gen uploadCurrent
  before init / null input"`, −12); `14e590` (o
  inicializador — aloca as 4 imagens RGBA/U8/chunky/GPU/
  align 32, seta `"InputWidth"`/`"InputHeight"`/`"Mode"`
  (de `+0x1ac`: 1→1, 2→2, outro→1)/`"DstImage0"`
  (`+0x258`)/`"FrameMultiplier"` (`+0x1a8`), carrega o
  modelo, **seta `+0x1c0 = 1`**, loga `"Frame generation
  initialized: <w>x<h> multiplier=<f> modelType=<t>"`;
  w/h zero → `"Frame-gen allocWorkBuffers with invalid
  format"`, −7); `14df70` (avança o histórico —
  `11d9d0(+0x218 ← +0x1d8)`, `+0x1b4 = 1`; `"Error
  advancing frame-gen history buffer"`); `153760`
  (cria a thread via `_beginthreadex(16610, {obj,
  153310})`); `1537f0` (para a thread: zera `+0x18`,
  `_Cnd_broadcast(+0x70)`, `_Thrd_join`, `153ab0(+0xb8)`).
- **Como os landmarks chegam ao GazeWarp — RESOLVIDO (o
  lado do cliente):** não há caminho de landmarks no
  cliente. O `14cad0` ("Error initializing node graph
  temporary destination buffer") (re)aloca a imagem em
  `param_2+0x60` a partir do descritor em `param_2+0xa0`
  e a grava em `param_3+0x58`; é chamado pelo `14d110`
  (chamado pelos três construtores do grafo: `146450`,
  `149230`, `14b770`), que procura na lista de nós a
  entrada com `+0x10 == 7` (o nó interno 7 = os olhos)
  e inicializa o buffer temporário DESSE nó. O que o
  cliente liga entre FaceTrack e GazeWarp é a
  **superfície**; os landmarks e a pose são extraídos
  **dentro do SDK/do modelo** (fora do instalador).
  **PRECISÃO (rodada 27, §3.6):** o `14d110` busca o nó 6
  (Denoising) E o nó 7 (GazeRedirection) e chama o `14cad0`
  para aquele que estiver sendo fiado — só para o primeiro
  nó do caminho e só quando o FACE_TRACK existe no grafo.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Correções à 25 anotadas nos trechos antigos (§10.44,
  §3.1 nota e §4 item 8 da 25): PixelFormat confirmado
  (2 = A, 5 = BGR, 7 = BGRA); MemSpace corrigido (1 = GPU,
  não CPU_PINNED); `+0x17` = `planar`, não `reserved`;
  portões do commit corrigidos (`numComponents`/
  `planar`/`gpuMem`/`pixelBytes`).**
- **Abertos para a 27:** slots 9 do Blur (`15bb40`) e do
  Upscaler (`15dc60`); produtor dinâmico do `+0x148`
  (ajudantes de `_Tree` por endereço computado, `13fc00`);
  escritor dos caminhos de modelo (chamadores do
  construtor do manager); slots 5/6/8 da vtable do
  `VIOPipeline`; os 2 slots de kernel sem lançador
  (`0x2c4d18`, `0x2c4d20`); o significado exato do slot
  10; o `14d110` por inteiro; o `153ab0` e o trampolim
  `16610`; o `1517c0`. OTA offline só com decisão do Tonny.

### 10.46 Vigésima sétima rodada — os 2 lançadores restantes, o registrador de kernels (modos 2/7 = Multiply/DarkenAlpha), o slot 10 ("resolution-sensitive"), os slots 9 do Blur/Upscaler, a vtable da sessão corrigida, o `14d110` por inteiro, o snapshot e o insert genérico (rodada 27)

- **Os 2 lançadores "sem dono" EXISTEM:** `157720` (419 B,
  12 args, global `DAT_1802c4d18`) e `157a80` (358 B, 9 args,
  `DAT_1802c4d20`) — mesmo molde dos outros 9 (guardar o
  próprio endereço no global, montar o array de args, pop
  `19f390`, disparo `19da70`). O array de globais está
  completo: `0x2c4d00`–`0x2c4d50`, 11 slots, 11 lançadores.
  **CORREÇÃO (rodada 28, §3.5): 15 slots (`0x2c4d00`–
  `0x2c4d70`), não 11 — e os lançadores SÃO chamados por
  `call` direto.**
- **O registrador `1567e0` (963 bytes) e os 15 nomes de
  kernel:** guarda o handle do fatbin em `DAT_1802c4ce8` e
  `DAT_1802c4d78` e registra 15 kernels via `19f570`
  (`cudaRegisterFunction`) com os nomes mangled do fatbin:
  `setAlphaValue` (`157fa0`), `setAlphaMask` (`157e80`),
  `premultipliedToStraightColor` (`157d60`),
  `straightToPremultipliedColor` (`1580c0`),
  `blendSingleLayerGPU_Multiply` (`156d20`) e
  `blendSingleLayerGPU_DarkenAlpha` (`156bb0`),
  `compositeBlendSingleLayerOverZeroGPU_Multiply` (`1573d0`)
  e `..._DarkenAlpha` (`157230`),
  `compositeBlendSingleLayerGPU_Multiply` (`157060`) e
  `..._DarkenAlpha` (`156ea0`),
  `compositeOverZeroGPU_setAlphaMaskGPU` (`157bf0`),
  `compositeOverConstantGPU_setAlphaMaskGPU` (`1578d0`),
  `compositeOverZeroGPU` (`157a80`),
  `compositeOverConstantGPU` (`157720`), `compositeGPU`
  (`157580`). Chamado pelo `155730` (59 bytes, sem chamador
  direto no DLL — provável inicializador estático).
- **Modos 2 e 7 RESOLVIDOS no nível da operação: modo 2 =
  Multiply, modo 7 = DarkenAlpha** — o mesmo par nos dois
  destinos (`155770` e `155a00`); "sobre zero" = fundo
  transparente, "sobre constante" = cor constante (12 args
  contra 9). A matemática pixel a pixel continua em SASS.
- **Slot 10 = "resolution-sensitive" (RESOLVIDO):** os 2
  call sites são `14a35a` (linha 1167, ramo do nó de
  pós-processo, log `"Initializing post-process node after
  output retarget"`) e `14b095` (linha 1211, ramo do nó do
  grafo, log `"Reinitializing resolution-sensitive node
  after output retarget | preset="`) no `149c80`; se 1, o nó
  é destruído (slot 5) e recriado (slot 1) com reload dos
  caminhos (`144d80`) quando a resolução de saída muda. Só
  o GazeWarp retorna 1.
- **Slots 9 do Blur e do Upscaler (RESOLVIDO):** Blur
  `15bb40` = 7 Deallocs (`+0x70`/`+0x148`/`+0x188`/`+0x248`/
  `+0x288`/`+0x1c8`/`+0x208`) + destrói o handle `+0x138`
  via `19d250` (311 B, o destruidor do handle do efeito);
  Upscaler `15dc60` = 4 Deallocs; ambos `+0x10 = 0`. O slot
  9 está fechado em todas as classes.
- **Vtable do `VIOPipeline` CORRIGIDA:** tem SÓ 4 slots
  (`bcbe0` `_Destroy`, `fc30` `_Delete`, `bbb40` deleting
  dtor, `fec0` `_Get_deleter` = retorna NULL). O que a 26
  leu como "slots 4/7/13/16/20" eram os COLs das vtables
  vizinhas no `.rdata`: `23ad38` =
  `Concurrency::invalid_operation` (`67f0` deleting dtor,
  `92d0` `what()` = `this+8` ou `"Unknown exception"`) e
  `23ad50` = `Concurrency::details::_DefaultPPLTaskScheduler`
  (`d5fe0` = agenda um chore do Concurrency, lança `"Fail
  to schedule the chore!"` se falhar).
- **O `14d110` por inteiro (3.194 bytes):** 4 fases — limpa
  cada sub-nó via `13c9c0`; acha o NPP_RESIZE buscando o nó
  id 0 (GreenScreen, hash FNV `0x4d25767f9dce13f5`); monta a
  tabela id→nome de 7 entradas (0 GreenScreen, 1 FACE_TRACK,
  2 BLUR, 6 Denoising, 7 GazeRedirection, 12 Transfer, 19
  RELIGHTING); fia os nós (máscara AIGS de RELIGHTING `+0xb0`
  → GreenScreen/BLUR via slots 11/12, erro `"AIGS mask is
  invalid"` se NULL; `14cad0` para o nó 6 ou 7, só para o
  primeiro nó do caminho e só com FACE_TRACK; encadeamento
  `+0x50` = saída do anterior, `+0x13 = 1` = fiado).
- **O snapshot `13fc00` e o insert genérico `13d1a0`:** o
  `13fc00` busca o nó id 1 (FACE_TRACK, hash FNV
  `0xad2aca7747985764`), clona cada FaceTrack via `13d790`
  (buffer 0x858), aloca um holder de 0x148 bytes via
  `13ed00` (2 `NvCVImage` + tag 22 em `+0x144`) e insere
  `(chave=1, holder)` no mapa `VIOPipeline+0x1d0` via
  `13d1a0`; retorna 7 se clonou, 0 senão. O `13d1a0` é o
  insert do `unordered_map` (FNV-1a, layout base+0x00
  max_load/+0x08 cabeça/+0x10 tamanho/+0x18 buckets/+0x30
  máscara/+0x38 nº de buckets — casa com a base
  `VIOPipeline+0x130` do mapa `+0x148`); tem só 3 call
  sites e NENHUM insere no mapa `+0x130` — o produtor
  dinâmico do `+0x148` continua sem identificação (os
  leitores buscam a chave 5 = VSR, FNV
  `0x2d401a55eec16520`). O `13d470` tem 4 call sites, todos
  nos gêmeos `140670`/`141280` (3.078/3.059 bytes, mapas em
  `rbx+0xb8`/`+0xf8`, chave `{r12d, edi}`).
- **O `CreateHandle` `ba210` (único chamador do `bbce0`):**
  `NvMxnCltMediaFileIO_CreateHandle` (`"[MDFLIO]"`,
  `"Handle is null"` → −4, `"Pipeline parameters are null"`
  / `"Output pipeline info is null"` → −41) → `bbce0` →
  `be390`. Nenhum dos três seta `VIOPipeline+0x58` (o
  `be390` só faz um store de word 0 e uma cópia de 1 byte no
  copy-constructor); só existem LEITURAS dos caminhos de
  modelo no DLL e a classe do manager não tem RTTI neste
  DLL — o escritor vive FORA do DLL.
- **A limpeza da fila `153ab0` e o trampolim `16610`:** o
  `153ab0` drena o ring da fila (`+0xb8` do frame-gen: Dealloc
  + `free` por entrada, depois libera o array); o `16610`
  chama `{obj, 153310}`, `_Cnd_do_broadcast_at_thread_exit()`
  e `free(arg)`. Ciclo de vida da thread do frame-gen fechado.
- **O `1517c0` (eager load do frame-gen):** chamado pelo
  `153310` quando `+0x21 != 0`; clamp do multiplicador [2,4]
  → `+0x1a8`, modo → `+0x1ac`; sem dimensões → log `"Frame-gen
  eager load skipped (dimensions unknown); deferring to first
  frame"`, −7; com dimensões → slot 1 + slot 2 + `14e590`,
  log `"Frame generation model loaded at effect-enable | ..."`,
  retorna 0.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Correções à 26 anotadas nos trechos antigos (§10.45 e
  R26 §3.4/§3.9/§4 itens 18/22/23/24/25):** a vtable tem só 4
  slots (os "slots 4/7/13/16/20" eram COLs vizinhos); o
  `14cad0` é chamado para o nó 6 E o nó 7; os modos 2/7 são
  Multiply/DarkenAlpha; os lançadores `157720`/`157a80`
  identificados.**
- **Abertos para a 28:** os gêmeos `140670`/`141280`; o
  `13d470`; o `156540`/`156660` (conversão de cor);
  o `155730` e quem o chama; os kernels `157fa0`/`157e80`
  (setAlphaValue/setAlphaMask) sem lançador direto; o
  `13c9c0` e o `146f0`; o `128fb0` por inteiro. OTA offline
  só com decisão do Tonny.

### 10.47 Vigésima oitava rodada — os gêmeos get-or-create, o insert do mapa de entrada, a conversão de cor, o inicializador CRT, os 15 kernels fechados e o `EffectCombinationUpdate` por inteiro (rodada 28)

- **Correção de registro na abertura:** o relatório da 27 (§6)
  afirma que os mestres ganharam §10.46/§4.29/§7.29, mas a
  conferência direta no início da 28 mostrou que nenhuma dessas
  seções existia — os três mestres terminavam com as entradas de
  histórico da rodada 26. Os três foram atualizados com o conteúdo
  da 27 durante a 28 (20:36–20:38 UTC): `BROADCAST_ANALISE.md`
  6.921 → 7.090 linhas (§10.46 na linha 6175),
  `MAPEAMENTO_COMPLETO.md` 3.427 → 3.596 (§4.29 na linha 3501),
  `PLANO_MESTRE.md` 2.545 → 2.646 (§7.29 na linha 2596). Nada foi
  perdido e nada foi duplicado.
- **Os gêmeos `140670` (3.078 B) / `141280` (3.059 B):**
  get-or-create de nó de camada no grafo (output-layer /
  blend-layer). Mesma assinatura e mesmo esqueleto; só muda a
  camada. Portão 1: `*(param_6+8) == 0` → loga "Invalid ...
  layer used for creating node graph" e retorna −1. Busca: FNV-1a
  dos 4 bytes do id, bucket no mapa de nós do grafo (sentinela
  `grafo+0xc0`, buckets `grafo+0xd0`, chave em `nó+0x10`). Se não
  achou: cria o stream CUDA (`154ec0`, erro "Could not initialize
  CUDA stream for node graph"), cria o grafo do nó (`142050` /
  `141e80`, erro "Could not create node graph"), tag
  `holder+0x144 = id`, insere nos DOIS índices do grafo
  (`13d1a0` no `unordered_map +0xb8`, `13d470` no `std::set
  +0xf8`, chave `{ordinal_da_camada, id}`), loga `"Created"` via
  `1472c0`, retorna 0. Se achou: religa via `147f70` (erro "Could
  not rebind retained node graph output"), retorna 0. Chamados só
  pelo `143190` (11 sites: ids 6, 7, 7, 1, 1, 19, 0, 12, 13, 2 e
  17-blend). O `142050` delega parte do trabalho ao `141e80`.
  **Descartados como produtores do `+0x148`** (item 12 da §4 da
  27): inserem nos mapas DO GRAFO (`+0xb8`/`+0xf8` do objeto em
  `VIOPipeline+0x58`), não no mapa `+0x130` do `VIOPipeline`.
  O id 13 não foi identificado (o caminho até o site `143b0f`
  carrega `"Transfer"`, que a tabela do `14d110` atribui ao 12).
- **O `13d470`:** insert do `std::set` (árvore rubro-negra
  `std::_Tree`, nó de 0x28 bytes, chave de 8 bytes em `+0x1c`,
  sem valor — é um conjunto, não um mapa com valor). Guarda de
  tamanho máximo `0x666666666666666` (`2^64/40`, o `_Maxsize`
  para nós de 40 bytes). O grafo mantém DOIS índices sobre as
  mesmas camadas: um hash (busca rápida por id) e um conjunto
  ordenado (iteração em ordem — provavelmente a ordem de fiação).
- **Conversão de cor (`156540` / `156660`):** wrappers com o
  mesmo molde dos lançadores (grade `(largura+15)/16 ×
  (altura+15)/16` blocos 16×16×1, `19f460`, `19e3c0`; retorno 0,
  −1209 se o `19e3c0` falhar, **−9** se qualquer portão de formato
  falhar). `156540` (281 B, premultiplied → straight, lançador
  `157d60`, 6 args); `156660` (350 B, straight → premultiplied,
  3 imagens — a do meio é a máscara/alfa de 1 byte por pixel,
  lançador `1580c0`, 8 args). Portões: formatos espelhados
  (dst 6/src 4 ou dst 7/src 5 e vice-versa), `componentType
  (+0x10)` == 1, `numComponents (+0x16)` 4/3, largura/altura
  iguais, `gpuMem (+0x18)` == 1, `planar (+0x17)` == 0. O slot 6
  do Blur (`15bbd0`) os chama: `straight → premult → blur →
  premult → straight`. As 7 imagens do caminho (`+0x140`,
  `+0x148`, `+0x188`, `+0x1c8`, `+0x208`, `+0x248`, `+0x288`)
  são as 7 que o slot 9 (`15bb40`, R27) desaloca.
- **O `155730` (59 bytes):** nenhum `call`/`lea` dele existe no
  código — a única ocorrência do valor `0x180155730` é um qword
  em `.rdata` (`0x180229f60`), dentro de uma tabela de ponteiros
  (`0x180229e88`–`0x18022a638`, ~250 entradas). O único leitor é
  o `lea` em `0x1801b3522`, dentro do `1b3494` (o inicializador
  do módulo), que chama `1df408`/`1df402` — thunks de importação
  de `_initterm_e`/`_initterm` (`api-ms-win-crt-runtime-l1-1-0.dll`).
  Ou seja: **o `155730` é um inicializador estático C++ — o CRT o
  executa no carregamento do DLL**. Ele faz
  `DAT_1802c4cf0 = 19f520(&DAT_18032d030)` (o
  `__cudaRegisterFatBinary`), `1567e0(handle)`, `19f550(handle)`,
  `atexit(1567c0)` — os 15 kernels já estão registrados antes de
  qualquer efeito rodar.
- **Os 15 kernels fechados (correções à 27):** `157e80` (287 B,
  `setAlphaMask_kernel`, 6 args) e `157fa0` (273 B,
  `setAlphaValue_kernel`, 5 args) TÊM lançador — mesmo molde dos
  outros 13 (publicar o próprio endereço no global, grade 1×1×1,
  `19f390`, `19da70` com a função = si mesma). O array de globais
  vai até **`0x2c4d70`, 15 slots contíguos** (`0x2c4d00`–`0x2c4d70`),
  um por lançador; `0x2c4d78` é o handle do fatbin. A afirmação da
  27 "4 kernels sem global" estava ERRADA, e "os lançadores NÃO
  são chamados por `call` direto" também estava ERRADA (o commit
  → `155770`/`155a00`/`1560e0`/`1562f0` → os lançadores;
  `156540` → `157d60`; `156660` → `1580c0`). Os globais nunca são
  lidos por nenhuma instrução deste DLL (só os 15 stores) e
  nenhum dos 15 é exportado. **Os 4 sem chamador direto
  (`157720`, `157a80`, `157e80`, `157fa0`) são código morto nesta
  build.** O molde dos 15 kernels está fechado: 15/15 com
  lançador, 15/15 com global, 11 chamados diretamente, 4 sem
  chamador. O que cada kernel faz pixel a pixel continua em SASS,
  no fatbin.
- **O `13c9c0` (53 bytes) — o "reset do sub-nó + delega ao slot
  13":** `13ca00(this)` (varre o vetor `+0x38`..`+0x40` liberando
  os handles com `19cf90`, esvazia o vetor); `+0x28 = +0x20`;
  `+0x60 = +0x68 = 0`; `*(word*)(this+0x12) = 0`; termina com
  tail-call ao slot 13 da vtable. Chamadores: `14d110` (fase 1) e
  `143cc0` (2×, o desanexador). **O `146f0`:** append genérico de
  vetor (`push_back` de 8 bytes, `_Emplace_back_with_unused` da
  MSVC) — não está no `pdata`, foi lido nos bytes do DLL; 21 call
  sites. **Vtables vizinhas:** `0x180247408` = `NvMaxineAIGS`
  (GreenScreen, slot 6 = `159af0`, slot 13 = `13c980`),
  `0x180247488` = `NvMaxineResize` (slot 6 = `15a790`, slot 13 =
  `ff20`), `0x180247520` = `NvMaxineBlur` (slot 6 = `15bbd0`, slot
  13 = `13c9a0`). O slot 10 é o MESMO `11030` (retorna 0) nas três
  classes: só o GazeWarp retorna 1. **Correção:** o slot 13 NÃO é
  no-op em todas as classes — é o "reset" da classe; o slot 6 é o
  "processar um quadro" de cada sub-nó.
- **O `128fb0` por inteiro — `EffectCombinationUpdate`:**
  `(VIOPipeline, &vetor_de_efeitos)`, chamado só pelo `12f330`
  (o `SetEffectCombinations`). Em ordem: mede o tempo; loga
  `"EffectCombinationUpdate | begin | count=<n> effects=<lista>"`
  (`n = (fim-início)/0x2c0`); pré-check `1bad18`; zera `+0x1b8`,
  o vetor `+0x218` e `+0x238`; `125b70()` (getter TLS/singleton)
  → `1389b0`; se o manager (`+0x58`) existe: `14ced0`/`14cf40`;
  **o teste em `+0x1e0`** (tamanho do mapa do snapshot `+0x1d0`):
  se != 0, loga `"Previous node manager state cache not cleared -
  destroying now"` e chama `125550`; se o manager existe:
  `13fc00(manager, pipeline+0x1d0)` (o snapshot do FaceTrack);
  **`7d0c0(pipeline+0x130)` — LIMPA o mapa de entrada**; **o
  PREENCHIMENTO: para cada efeito, copia a entrada inteira de
  0x2c0 bytes para um buffer na pilha e chama `76000(pipeline+0x130,
  &saída, &cópia)`**; se `count == 0`: `134290`, `125550`,
  `122eb0` (teardown do grafo vazio); senão `126460(pipeline, 0)`
  (o inicializador do grafo), `125550`, e se ok `125970` (o eager
  load do frame-gen), senão loga `"Skipping frame-gen eager load
  because node graph initialization failed | status="`; loga
  `"EffectCombinationUpdate | end | status=<s> count=<n>
  effects=<lista> elapsedMs=<ms>"` e retorna o status.
  **O produtor do `+0x148` está RESOLVIDO: é o `76000`**, chamado
  pelo `128fb0` uma vez por efeito da nova combinação, depois de
  limpar o mapa com o `7d0c0`. Os outros 4 call sites do `76000`
  são inserções pontuais no mesmo mapa (retarget ao vivo, init
  offline, troca de fundo).
- **CoreR28c (10 funções, `decompiled_r28c.txt`, 889 linhas,
  exit 0):** `76000` (insert/find do mapa de entrada: FNV-1a do
  id, procura por `nó+0x10`, aloca nó de 0x2d0, copia 0x2c0 bytes
  por valor, rehash via `7cd70`+`4c9f0`, guarda
  `tamanho == 0x5b05b05b05b05b` → throw "unordered_map/set too
  long"); `7d0c0` (`clear`: caminho curto `7cef0` se
  `tamanho < buckets>>3`, senão libera nó por nó e reseta o
  sentinela); `142050` (portão da output-layer → −1, delega ao
  `141e80`); `141e80` ("montar tudo ou desfazer tudo": cria os
  sub-nós via `140410`, destrói os já criados se um falhar,
  copia o preset para o holder de 0x148 bytes); `147f70` (o
  rebind: compara o descritor inteiro — valid, largura, altura,
  formato, tipo, planar, gpu_mem — flag `allocation_changed`,
  refia os a jusante, erro "Error rebinding node graph tempo...");
  `1472c0` (o log "Created"/"Rebound" com os dois descritores
  `NvCVImage`); `125550` (o destruidor do cache do snapshot:
  `143cc0` + `free` por clone, depois limpa o mapa `+0x1d0`);
  `125b70` (getter do singleton TLS em `0x1802c4620`);
  `154ec0` (criador do stream CUDA via `NvAR_CudaStreamCreate`
  resolvido por `GetProcAddress`, −11 se ausente);
  `13ca00` (liberador dos handles a jusante do reset).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item pendente
  NÃO trava a rodada nem o upload — marca-se o que falta, com
  clareza, item por item, e segue para a próxima. A CoreR28c
  ainda rodava quando a ordem de fechar chegou e terminou durante
  o fechamento — a §3.8 do relatório da 28 foi escrita com o
  resultado real dela, sem pendência dela.
- **Abertos para a 29:** o `171f60` (o blur em si); o `143190`
  por inteiro e o id 13; o `143cc0`; o `125970`/`134290`/`122eb0`;
  os slots 6 do Resize (`15a790`) e do AIGS (`159af0`). OTA
  offline só com decisão do Tonny.

### 10.48 Vigésima nona rodada — o blur separável, o criador de camadas por inteiro com o id 13 resolvido, o desanexador, os dois fins do `EffectCombinationUpdate` e os slots 6 do Resize e do AIGS (rodada 29)

- **Verificação de abertura:** ao contrário da 28, desta vez as
  seções da rodada anterior existiam de fato — §10.47 (linha 6302),
  §4.30 (linha 3652), §7.30 (linha 2692), totais 7.280 / 3.691 /
  2.750 linhas. Sem lacuna para fechar.
- **A run CoreR29 já tinha sido iniciada antes da rodada começar**
  (às 21:01 UTC, por um agente-irmão, projeto
  `ghidra_proj49`, os mesmos 8 endereços dos ângulos 1–4 e 7) e um
  rascunho do relatório já existia (cabeçalho e §3.0). Aguardou-se o
  término (21:07 UTC, exit 0), reutilizou-se a saída
  (`decompiled_r29.txt`, 2.102 linhas, 8 funções) e completou-se o
  rascunho. A §3.0 do rascunho foi verificada no assembly.
- **O `171f60` (266 B, o blur em si):** blur separável em 2 direções
  com intermediário transposto e 4 lançamentos por quadro.
  Assinatura `(img1, img2, img3, img4, raio, param_6, stream)`.
  Portões → −9 (fmt img1==img2; componentType==1; numComponents
  ∈ {3,4} e iguais; w/h img1==img2, img3==img4; img3 transposto de
  img1; gpuMem==1; planar==0). Lançamentos: `172370(img1→img2)` +
  `171dd0`(4)/`171cd0`(3) (img2→img3) + `172370(img3→img4`, grade
  transposta) + `171dd0`/`171cd0`(img4→img2, saída final em `+0x288`).
  Erros −1209 (pós-`19e3c0`) e −2009 (pós-segundo kernel). Raio =
  `2*(int)(*(float*)(+0x130) + 0.5f) + 1`. Os dois call sites no
  `15bbd0` (`15ccf9`, `15cde6`) são dois RAMOS alternativos (desvio
  em `15cc2b` pelo flag `+0x440`): com ou sem a conversão
  straight→premultiplied. Os lançadores `171cd0`/`171dd0` (251 B),
  `172370` (402 B) e os de resize `1718b0`/`171a10`/`171b70` (339 B)
  formam o cluster `0x171xxx`; os inicializadores `171ed0`/`172510`
  (129 B, na tabela do CRT) são quase certo os registradores
  desses kernels, como o `155730` é dos 15 do composite.
- **O `143190` (2.859 B, o criador de camadas) por inteiro:** status
  inicial −2; contador ordinal em `-0x49(%rbp)` (começa em 0);
  primeira ação `13ff10(manager+0xf8)` (limpa o `std::set` do
  grafo). Nove buscas por FNV-1a no mapa de entrada (ids 1, 0, 12,
  13, 2, 6, 7, 19, 17) — as 9 constantes de 64 bits foram
  verificadas uma a uma como FNV-1a do id em 4 bytes LE. Ordem de
  criação (só se o id estiver no mapa de entrada E no mapa_2):
  Denoising 6 (ordinal 0 — o portão exige o id 1 no mapa_2, ou seja,
  o denoiser só é criado se o FaceTrack estiver lá) → GazeRedirection
  7 (olhos) → FACE_TRACK 1 → Relighting 19 → GreenScreen 0 (DOIS
  sub-nós: GreenScreen + NPP_RESIZE) → Transfer 12 → **Transfer 13**
  → Blur 2 → Vignette 17 (via o gêmeo blend-layer `141280`, só se
  o `0x11` estiver no vetor de camadas). Fim: `*(manager+0x108) =
  ordinal+1` (a contagem final de camadas). **O id 13 é o segundo
  Transfer (item 30 da §4 da 28 — RESOLVIDO).** Ajudantes: `13d6e0`
  (cópia de vetor de nomes, 6×; o `pdata` corta em `13d72e`, mas o
  corpo vai até `13d77e`); `13ff10` (o `clear` do `std::set`, 104 B);
  `121000` (o find do mapa_2, sem `pdata`); `23060` (destrói o vetor
  de nomes); `0eeba0` (o vetor de 1 nome do GazeRedirection).
- **O `143cc0` (567 B, o desanexador) por inteiro:** se holder ==
  NULL → 0; senão `19e4f0(*holder)` (sincroniza o stream CUDA —
  `holder+0x00` é o handle do stream); trava o mutex global
  (`13d560`, libera com `ReleaseMutex`); copia o vetor de
  sub-holders e itera a cópia; para cada um: `13c9c0` (reset) +
  slot 5 (cleanup) — no primeiro erro, aborta e retorna o código;
  no fim `154f60(*holder)` (NvAR_CudaStreamDestroy, o par do
  `154ec0`) + `*holder = 0`, `11d6f0(holder+0x20)` e
  `11d6f0(holder+0x60)`. Chamadores (4): `12556e`, `13f270` (2×),
  `144000`. **CORREÇÃO à 28 (§3.6):** o `143cc0` chama o `13c9c0`
  só 1× (em `143d8c`) — o 2º site (`143f94`) pertence ao **`143f00`**
  (245 B, lido no assembly): destruir um sub-nó = log `" post-process
  node: <arg>"` + `13c9c0` + slot 5 + slot 0 (deleting dtor). O
  `143f00` é chamado pelo `13ff80` ("Desativar o pós-processo") e
  pelo `1484b0` (2×).
- **O `125970` (408 B, eager load do frame-gen), o `134290` (476 B)
  e o `122eb0` (1.089 B):** `125970` e `122eb0` são idênticos aos
  descompilados da 21 (`diff` vazio). `125970`: portões `+0xe1`,
  `+0x175`, `+0xf8`; superfície de entrada do singleton em `+0xb8`
  (se `146e10() != 0`) ou `+0x38`; se não resolvível, loga "Frame-gen
  input surface not resolvable at enable; first frame will load" e
  usa os defaults; cria o handle em `+0xf8` (`1210a0` + `11e870`) e
  chama `152f70`. `134290`: o teardown do compositor (o singleton):
  portão `+0x1d0`; trava dois mutexes (`+0x1e0`, `+0x230`); sincroniza
  e destrói o stream (`+0x1c8`, log "Deleting CUDA stream inside
  compositor"); desaloca 4 imagens + `134220(+0x138)` + `11d6f0(+0x168)`;
  `137880`; limpa `+0x1d0`; log "CUDA stream clear done". `122eb0`:
  join da thread, limpa `+0x50`, `134290(singleton)` se `+0x108 ==
  0`, `13f270(manager)` + free, limpa o frame-gen (`+0xf8`) e o
  interpolador (`+0xf0`), destrói o HPCtx. No `128fb0`, ramo
  `count == 0`: `134290` → `125550` → `122eb0`; ramo ok:
  `125970`.
- **Os outros 4 call sites do `76000`:** `7d800` (retarget ao vivo,
  mapa local na pilha), `7e120` (init offline, mapa em `+0x28`),
  `12b5b0` ×2 (troca de fundo: mapa local na pilha e mapa em
  `+0xa8`) — todos com a mesma cópia de 0x2c0 bytes antes do insert.
  O `7d0c0` já estava resolvido na 28 (§3.8).
- **Os slots 6 do Resize (`15a790`, 3.254 B) e do AIGS (`159af0`,
  2.740 B):** Resize: lê dims de `+0x50`/`+0x58`; ROIs de `+0x60`/
  `+0x68` se o flag `+0x12`; ROI custom com manter-proporção →
  erro −2 ("Specifying custom ROIs is currently unsupported when
  maintaining aspect ratio"); validação de ROIs → −8; letterbox
  (escalas em `+0x130`/`+0x138`, offsets em `+0x134`/`+0x13c`);
  despacho por formato: 5→5 `171a10`, 7→7 `171b70`, 2→2 `1718b0`
  (339 B cada); sem recorte ou dims iguais → `11d9d0` direto.
  AIGS: portões em ordem — handle `+0x180` == 0 → −12 ("Effect is
  not initialized"); src/dst null → −6 ("Source or destination
  image is null"); src.data == 0 → −6 ("Buffer is empty"); se não
  ligado (`+0x190 == 0` ou `+0x188 == 0`): bind once
  (`11e450` "SrcImage0"/"DstImage0", `11e5d0` "State", `13ce60`,
  `11e220(handle, 1)`); se ligado: `11d9d0(+0x188 → dst)`; dst.data
  == 0 → −6 ("Destination buffer is empty").
- **Correção de registro:** nenhuma lacuna nesta rodada (ver §0 do
  relatório da 29).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e 7),
  5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.** Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA29.md`; nova seção
  §10.48. Abertos para a 30: os inicializadores `171ed0`/`172510`;
  o `13f270` por inteiro; o `143f00` no Ghidra e o `13d560`; os flags
  `+0x440` (Blur) e `+0x190` (AIGS); as funções `121fd0`, `133d70`,
  `12df60`, `12fc90`; o `121000`. OTA offline só com decisão do Tonny.

### 10.49 Trigésima rodada — os inicializadores `171ed0`/`172510` (correção à 29), o destrutor do manager, o `143f00` no Ghidra, o guarda de mutex, os flags `+0x440`/`+0x190`, os 4 chamadores do teardown e o find do mapa_2 (rodada 30)

- **Verificação de abertura:** as seções da rodada anterior existiam
  de fato — §10.48 (linha 6465), §4.31 (linha 3743), §7.31 (linha
  2779), totais 7.412 / 3.791 / 2.810 linhas. Sem lacuna para fechar.
  (A conferência final desta rodada está na §6 do relatório.)
  **Correção de registro:** a primeira redação desta linha citava
  §4.30/§7.30 e os totais 7.280 / 3.691 / 2.750 — números de antes
  da 29; os corretos são §4.31/§7.31 e 7.412 / 3.791 / 2.810.
- **A run CoreR30** (projeto `~/workspace/ghidra_proj_r30/ghidra_proj50`,
  script `DecompileAddrsR4` reutilizado, exit 0): 11 endereços —
  `171ed0`, `172510`, `13f270`, `143f00`, `13d560`, `121fd0`,
  `133d70`, `12df60`, `12fc90`, `121000`, `13c9c0` —
  `~/.cache/bc30/decompiled_r30.txt` (711 linhas, 11/11 funções,
  nenhuma `NO FUNCTION`). O `121000` (sem `pdata`) foi achado pelo
  Ghidra e lido também nos bytes do DLL.
- **Os inicializadores `171ed0`/`172510` (129 B cada) — CORREÇÃO à
  hipótese da 29:** cada um registra UM kernel só, não os 6
  lançadores do cluster. `171ed0`: `19f520()` → handle em
  `0x2c4df0`/`0x2c4df8`/`0x2c4e10`; `19f570(handle, 172370,
  "_Z15fastBlur_kernelPhiS_iiiiPfjjj", ...)`; `19f550`; `atexit
  (172350)`. `172510`: o mesmo molde (`0x2c4e18`/`0x2c4e20`/
  `0x2c4e38`); `19f570(handle, 172810,
  "_Z53simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernelPhiiifiiiiiif",
  ...)`; `atexit (1727f0)`. Ou seja: `172510` registra o kernel da
  vinheta DarkenAlpha com queda por parabolóide elíptico, não um
  resize. A tabela do CRT (`0x180229e88`–`0x18022a638`, 246 entradas)
  tem só esses 2 registradores no cluster. Os outros 5 lançadores
  (`171cd0`/`171dd0`/`1718b0`/`171a10`/`171b70`) são lazy-init: lançam
  via `call *%r10` com o `CUfunction` num global (`0x2c4de0`,
  `0x2c4dd0`, `0x2c4dc0`, `0x2c4da0`, `0x2c4db0`) e um contador
  (`0x2c4dc8` no `1718b0`); se desatualizado, chamam o resolvedor
  `1b39a4`. Os outros `19f570` do DLL: `1567e0` (15, composite),
  `ece10` (3.233 B, ~50, kernels YUV→RGB) e `de4e0` (2, mediafile_io).
- **O `13f270` (376 B, o destrutor do manager) por inteiro:** ordem
  `13ff10(manager+0xf8)` → loop na lista em `+0xc0` (por nó:
  `143cc0(manager, *(nó+0x18))` → `13f100(holder)` → `free 0x148`,
  `*(nó+0x18) = 0`) → `13fe50(manager+0xb8)` (limpa o mapa) →
  `143cc0(manager, *(manager+0xb0))` + `13f100` + `free 0x148`,
  `*(+0xb0) = 0` → `13f020(manager+0x110)` (destrói o vetor de
  `shared_ptr`: `lock xadd -1` no contador, deleter ou deleting dtor)
  → destruição dos nós do set (`569a0` + `free 0x28`) → `9c380
  (+0xb8)` → `1bacd4` (`_Mtx_destroy_in_situ`) em `+0x50` e `+0x00`.
  O 2º `13ff10` (site `13ef1c`) é do `13ee20` (construtor/reset,
  417 B), não do destrutor. **Correção ao descompilado do Ghidra:**
  o 2º `143cc0` leva o holder em `+0xb0` como 2º argumento (o
  Ghidra o perdeu; o assembly mostra `rdx = *(manager+0xb0)`).
  O `13f100` (356 B) desaloca as imagens em `+0x20`/`+0x60`,
  chama `234f0` em `+0x110`/`+0xa8` e destrói as strings em
  `+0xd8`/`+0xc0`.
- **O `143f00` (245 B) no Ghidra:** `(sub-nó, verbo)` — log
  `"[OFEFCT] <verbo> post-process node: <nome>"` (prefixo
  `"[OFEFCT] "` em `0x18022af28`; o nome é `param_1[1]`, o campo
  `+0x08`, o mesmo do `strcmp` `13cad0`); verbos `"Clearing"`
  (`13ff80`), `"Removed"` e `"Discarding"` (`1484b0`); depois
  `13c9c0`, slot 5, slot 0 com arg 1 (o deleting dtor roda sempre),
  e log do erro via `13f3f0` se o slot 5 falhou.
- **O `13d560` (376 B, o guarda de mutex) por inteiro:**
  `WaitForSingleObject(handle, 5000)` (importação `0x1802291b8`);
  retorno 0 → o guarda existe; falha → `"Wait for mutex failed "`
  (`0x180247b60`) + o código via `25bb0` e exceção. Chamado em 3
  lugares (`143d04`, `145912`, `146147`).
- **Os flags `+0x440` (Blur) e `+0x190` (AIGS) — quem seta e quem
  limpa:** as 3 vtables lidas no `.rdata` (AIGS `0x180247408`, Blur
  `0x180247520`, Resize `0x180247488`, 15 slots cada). Slot 12 =
  setar flag: Blur `13cdd0` (`*(+0x440) = dl; *(+0x10) = 0`),
  AIGS `13cdc0` (`*(+0x190) = dl`); chamado pelo `14d110` com
  `dl = 1` (4 sites: `14d922`, `14d9bc`, `14da15`, `14da72`), depois
  de testar o nome do sub-nó com o `strcmp` `13cad0` (pares
  Blur+GreenScreen, Blur+Relighting, GazeRedirection+Relighting) —
  e o `14d110` é o aplicador da máscara do AIGS (slot 11 seta
  `+0x188` no AIGS / `+0x140` no Blur; se `r14 == NULL`, loga
  `"AIGS mask is invalid"`). Slot 13 = reset: Blur `13c9a0`
  (zera `+0x140`, `+0x440`, `+0x10`), AIGS `13c980` (zera `+0x188`
  e `+0x190`), chamados via o reset `13c9c0` (53 B: `13ca00` esvazia
  o vetor em `+0x38`..`+0x40`; zera `+0x28`/`+0x60`/`+0x68`/`+0x12`;
  tail-call ao slot 13). **Não há limpeza por quadro:** o slot 9
  do AIGS (`159760`) recria o State e NÃO toca `+0x190`/`+0x188` —
  depois do primeiro bind, os quadros copiam `+0x188 → dst` até um
  reset. Bônus: slot 3 do Blur (`13cc50`) é o setter da força
  (`+0x130`/`+0x134`, de onde sai o raio); slot 3 do AIGS
  (`13cc40`) seta `+0x1d8`; slot 12 vizinho `13cde0` usa `xchg`
  em `+0x260` (classe não identificada). A função `251a0` também
  zera um byte em `+0x190`, mas ali `+0x188` é `std::string` —
  outra classe, não confundir. **Os dois flags nascem 0 nos
  construtores:** o ctor do Blur (`1397b0`, 456 B, 1 call site em
  `13be92`) zera `+0x440` (`xor %esi,%esi` em `1397f2`, `mov
  %sil,0x440(%rdi)` em `139942`) e fixa `+0x130 = 10.0f` /
  `+0x134 = 0.5f`; o ctor do AIGS zera `+0x180`/`+0x188`/`+0x190`.
  **Achado novo — o Blur embute um Resize:** no fim do ctor do
  Blur, `lea 0x2c8(%rdi),%rbx` (`1398f8`) aponta para um sub-objeto
  em `this+0x2c8` que recebe a vtable do Resize (`0x180247488`,
  string `"NvMaxine_NPP_RESIZE"`) — a vtable `0x180247488` ali não
  é a do Blur (a do Blur, `0x180247520`, é instalada em `1397d4`).
- **As 4 funções chamadoras:** `121fd0` (243 B, o reset do
  retarget: destrói o frame-gen `+0xf8` via `152e90`+`free` e o
  interpolador `+0xf0`, loga `"Resolution retarget reset frame
  generation pipeline for new output dimensions"` e recria via
  `125970` se `+0xe1`; 2 sites, ambos no `122460`, o retarget);
  `133d70` (378 B, o destrutor do compositor: `134290()` + 3
  mutexes + imagens + strings; sem `call` direto — só o `jmp` em
  `0x1802277c7`); `12df60` (853 B, o BG Stop Streaming: condvar
  com status 4 / erro −7505 / broadcast, join da thread BG
  (`+0x118`..`+0x124`), `122eb0` em `+0x618` se `+0x718`, releitura
  do vetor procurando o id 2 = Blur e copiando `+0x2a0`/`+0x2a4`
  para `+0x8c`/`+0x90` e `+0x908`/`+0x910`); `12fc90` (1.133 B, o
  Stop mestre FG+BG: join da thread FG (`+0x108`..`+0x114`, log
  `"Stopping frame processing thread."`), `122eb0` em `+0x3b8`,
  depois o bloco BG com `122eb0` em `+0x618` e log `"Stopping BG
  frame processing thread."`, libera `+0x878`/`+0x880` via
  `11d780`, limpa os mapas com `7d0c0` em `+0x28` e `+0xa8`; único
  call site `115172`, na `115130`, chamada pelo thunk `115280`).
- **O `121000` (0x9c bytes, o find do mapa_2) por inteiro:** FNV-1a
  padrão desenrolado sobre os 4 bytes da chave (base
  `0xcbf29ce484222325`, primo `0x100000001b3` — as 3 constantes
  testadas da 29 batem com o padrão); bucket `hash &
  *(mapa+0x30)`, entradas de 0x10 bytes, chave int em `nó+0x10`,
  próximo em `+0x08`; retorno do iterador (nó ou sentinela
  `*(mapa+8)`) em `*saída`. Chamadores: `126460` (4×) e `143190`
  (5×).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e 7),
  5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 31:** os 4 call sites do slot 12 fora do
  `14d110` (`dac30` com `dl = −1`, `19930a`, `1e0e95`,
  `207d00`); os campos `+0x2a0`/`+0x2a4` da entrada do Blur; o
  `13f3f0`; o 3º argumento do `11e450("SrcImage0")`; o chamador
  do `133d70` e a cadeia `115280` → `115130` → `12fc90`; o
  `13cde0`; o registrador `ece10`; os registradores dos 5
  lançadores lazy. OTA offline só com decisão do Tonny.

### 10.50 Trigésima primeira rodada — os 4 call sites do slot 12 fora do `14d110` (correção à 30), os campos `+0x2a0`/`+0x2a4` (fps do Blur + força do VSR), o logador `13f3f0`, Src/Dst do AIGS, o destrutor do compositor via `atexit`, o slot 12 do Relighting e o registrador YUV→RGB (rodada 31)

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA31.md` (931 linhas). Run Ghidra CoreR31 (projeto `~/workspace/ghidra_proj_r31/ghidra_proj51`): 9/9 funções, 2.244 linhas, EXIT=0. Evidência em `~/.cache/bc31/`. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0 desconhecidos.

**Ângulo 1 — os 4 call sites do slot 12 fora do `14d110` (CORREÇÃO à §3.0 da 30):** os 8 sites de `call *0x60` NÃO são todos o slot 12 dos efeitos. Só os 4 dentro do `14d110` são (Blur/AIGS/Relighting, com `dl = 1`). Os outros 4 são offsets `0x60` de OUTRAS vtables — ou um campo de função: (a) `0db7a1` (em `0dac30`, enumerador de tipos de mídia) = `IMFSourceReader::GetPresentationAttribute(MF_SOURCE_READER_MEDIASOURCE = −1, MF_PD_DURATION = {6C990D33-BB8E-477A-8598-0D5D96FCD88A}, &PROPVARIANT)` — GUID confirmado no DLL e pela documentação pública (complemento); (b) `1993c6` (função real `1992b0`) = callback de função no campo `+0x60` do struct do resampler de áudio (interpolação por `ceil`, blocos de 0x80 bytes) — NÃO é vtable; (c) `1e0f5c` (função real `1e0de0`, abertura de fonte MF: `MFCreateSourceResolver` → `CreateObjectFromURL` → QI `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` = `IID_IMFMediaSource` → `MFRequireProtectedEnvironment`) = slot 12 do objeto-fonte MF com um struct de callback (`LAB_1801df4c0`); (d) `20941e` (em `207d00`, criação da instância de captura `[VIDSRC]`) = slot 12 do objeto de captura com um struct de 40 bytes. Nenhum deles seta flag de efeito. Lição: o offset `0x60` aparece em 4 interfaces com 4 assinaturas — "slot 12" não é um conceito único.

**Ângulo 2 — os campos `+0x2a0`/`+0x2a4` do registro de 0x2c0:** o registro é um registro GENÉRICO de parâmetros por efeito; cada tipo de nó mapeia os seus próprios parâmetros para os mesmos offsets fixos via os slots 3 (setter, registro → nó, marca sujo) e 4 (getter, nó → registro). Na entrada do Blur (id 2): `+0x2a0` = numerador e `+0x2a4` = denominador da fps (cadeia `12df60` → pipeline `+0x8c`/`+0x90`/`+0x908`/`+0x910`, com reset `+0x918 = 0`, `+0x920 = −1`, só se os dois forem != 0; espelho `12b5b0` com `+0x288`/`+0x28c` = 30/1; fórmula `12d180`). No SuperResolution: `+0x2a0` = int em `nó+0x188` (sem nome) e `+0x2a4` = float em `nó+0x18c` = **força do VSR (Video Super Resolution), padrão 0,5** (o validador `170ab0` loga `"[OFEFCT] Invalid non-finite VSR strength; using default: "` e fixa 0,5 se o float não for finito); o setter marca `nó+0x1b0 = 1` (sujo). O par do Blur (slot 3 = `13cc50`, slot 4 = `13ca80`, o getter começa em `nó+0x134`) ainda não foi descompilado — a leitura de fps é do lado do pipeline e aguarda a confirmação do lado do nó (32). O uso de `+0x900`/`+0x908`/`+0x910` no `ccc40` pertence a outro struct (contexto do escritor de arquivo) e não contradiz a leitura.

**Ângulo 3 — o `13f3f0` (235 B):** o logador de erro NvCV — `(código:int, mensagem)`: monta `"<msg> | NvCV_Status=<n> (<NvCV_GetErrorStringFromCode(n)>)"` e emite; não lança exceção nem retorna o código. Chamado pelo `143f00` com o código do slot 5 e pelo slot 6 do AIGS com −6.

**Ângulo 4 — o 3º argumento do `11e450` (stub lazy de `NvVFX_SetImage`):** Src ← `*(this+0x50)` (`"SrcImage0"`, em `15a1c1`), Dst ← `*(this+0x58)` (`"DstImage0"`, em `15a1de`). CORREÇÃO à §5 item 4 da 30 (que citava o endereço do setup da Dst com o nome da Src). O que vive em `+0x58` do AIGS continua sem identificação (32). O stub seguinte `11e510` tem o mesmo molde (outra função NvVFX, nome não lido).

**Ângulo 5 — o chamador do `133d70` e a cadeia `115280` → `115130` → `12fc90`:** NÃO há `call` direto ao `133d70`; só o `jmp` no thunk de 12 bytes em `0x1802277c0`, registrado no `atexit` (`1b31f4`) por 3 inicializadores lazy (`125b70` 1×, `12d360` 4×, `144a90` 1×) no molde de guarda CRT. O compositor é um singleton global em `0x1802c4620`, construído na primeira necessidade (`133b20`) e destruído só na saída do processo. O `115280` (60 B) é o wrapper destrutor da sessão; o `115130` (313 B) é o destrutor da sessão — libera `+0x3b0`, chama o `12fc90` (Stop mestre), destrói os mutexes, chama `terminate()` se os handles de thread `+0x110`/`+0x120` ainda estiverem setados. Chamadores do `115280`: `76d80`, `77742`, `7a790`, `7e120` (identidades para a 32) + o thunk ajustador `0x18021b4a0` (sem referência de 8 bytes no arquivo inteiro; quem salta para ele continua aberto).

**Ângulo 6 — o `13cde0`:** slot 12 do **Relighting** (vtable `0x1802479d0`, classe confirmada pela RTTI `.?AVNvMaxineStudioRelighting@@`, preset `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`, objeto de `0x358` bytes no factory `13bbc0`): troca atômica (`xchg`) do byte em `+0x260` pelo `dl`, retorna 0. O trio de setters (Blur `+0x440`, AIGS `+0x190`, Relighting `+0x260`) tem o mesmo formato; só o do Relighting é atômico.

**Ângulo 7 — o registrador `0xece10` (3.233 B) e o `1b39a4`:** o `ece10` registra a família de conversão YUV→RGB — 49 kernels (`YuvToRgb`/`Yuv422ToRgb`/`Yuv444ToRgb` × uchar/ushort × RGBA32/BGRA32/RGB24/BGR24/RGBA64/BGRA64, mais as variantes Planar) + 1 `RgbToYuvKernel` (só BGRA64) + 3 constantes (`matYuv2Rgb`, `matRgb2Yuv`, `yuvOffsets`) — com o handle do módulo em dois globais (`0x1802c30d0`/`0x1802c32c8`). CORREÇÃO (à §3.7 item 4 da 30 e à §3.7 da 31): o `1b39a4` NÃO é "o resolvedor CUDA" nem "o resolvedor lazy genérico" — é o guarda CRT `_Init_thread_header` (104 B, TLS `%gs:0x58`, contador em `0x1802ad714`); o `GetProcAddress` vive no bloco guardado de cada chamador; os lançadores `0xebxxx` não usam o `1b39a4` (a resolução preguiçosa vive dentro do cudart).

**Método novo — RTTI por RVA32:** os COLs neste binário guardam RVAs de 32 bits (não ponteiros de 64 bits): `COL+12` = RVA do TypeDescriptor, nome em `+16`. Verificado: GazeWarp → `.?AVNvMaxineGazeWarp@@`; Relighting → `.?AVNvMaxineStudioRelighting@@`; SuperResolution → `.?AVNvMaxineSuperResolution@@` (vtable `0x180247a78`, slot 3 = `170c30`, slot 4 = `16ee10`, slot 9 = `128680` — o mesmo do Resize).

**v0.4 (novo):** cada entrada de efeito precisa do par getter/setter por tipo (slots 3/4) com flag de sujo; todo float de parâmetro precisa do validador (não-finito → log + padrão); "slot 12" não é um conceito único — cada classe tem o seu setter; o compositor segue o molde construir-no-primeiro-uso / destruir-na-saída; a conversão YUV→RGB precisa da tabela (matriz 3×3 + offsets), não de um conversor único.

 §10.50. Abertos para a 32: o par do Blur (`13cc50`/`13ca80`); o int do SuperRes (`+0x188`); o `+0x58` do AIGS; as 4 chamadoras do `115280` e quem salta para o thunk ajustador `0x18021b4a0`; confirmar o IID `{279A808D...}` no `mfobjects.idl`; o stub `11e510`. **Resolvido na própria 31:** o GUID `{6C990D33...}` é o `MF_PD_DURATION` (a duração do arquivo, lida pelo `0dac30` via `GetPresentationAttribute`). **Consolidação:** o relatório da 31 foi escrito por dois agentes em paralelo e fundido numa só versão (§§0–6, 3.0–3.8, sem duplicatas) — não há mais duas §§3.1. OTA offline só com decisão do Tonny.

### 10.51 Trigésima segunda rodada — o par do Blur (força com sentinela −1,0 e raio = força×14+1), o int do SuperRes (nível de qualidade do VSR), o slot 2 do AIGS por inteiro (Mode + CudaGraph 0), as 4 chamadoras do `115280`, o stub `NvVFX_SetObject` e os dois GUIDs (rodada 32)

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md` (531 linhas). Runs Ghidra CoreR32 (projeto `~/workspace/ghidra_proj_r32/ghidra_proj52`): 11/11 funções, 2.217 linhas, EXIT=0; CoreR32b (projeto `~/workspace/ghidra_proj_r32/ghidra_proj52b`): 1/5 funções (`158620`, 687 linhas) + 4× "NO FUNCTION AT" (`24290`, `278c0`, `45ef0`, `33a40` — o Ghidra não criou função nesses 4 inícios do `pdata`). Evidência em `~/.cache/bc32/`. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0 desconhecidos.

**Ângulo 1 — o par do Blur `13cc50`/`13ca80` (slots 3/4, vtable `0x180247520` confirmada no DLL):** slot 3 lê `registro+4` como float; se `== −1.0f` → força 0,5 (padrão); senão `clamp(f, 0, 1.0)`; `nó+0x130 = força × 14.0 + 1.0` (raio, 1–15); `nó+0x134 = força`; `nó+0x10 = 0`; retorna 0. Slot 4 devolve só `nó+0x134` para `registro+4` (o raio é derivado, não é parâmetro). Fecha o ângulo 2 da 31 dos dois lados (pipeline E nó): o registro de 0x2c0 é genérico por tipo — o Blur usa `+4` para a força e `+0x2a0`/`+0x2a4` para fps num/den. **CORREÇÃO à §3.5 item 4 da 31 (origem × destino):** o quarteto `(largura, altura, fps_num, fps_den)` da ENTRADA está em `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4` (`piVar[0xa6..0xa9]`, `0xa6×4 = 0x298`); o `+0x280..+0x28c` é o DESTINO no pipeline (`12d180` copia a entrada para o pipeline). A conclusão (fps num/den em `+0x2a0`/`+0x2a4`) não muda.

**Ângulo 2 — o int do SuperRes em `+0x188` (RESOLVIDO):** é o **nível de qualidade do VSR** (int) — prova: o slot 6 (`16f5e0`, Run por quadro, 5.317 B) loga `"Setting VSR quality level to: "` + `*(int)(nó+0x188)` e chama `11e750(handle, "QualityLevel", *(int)(nó+0x188))`. O mesmo slot 6: se o flag sujo `+0x1b0 != 0`, valida a força `+0x18c` via `170ab0` (não-finito → 0,5), loga `"Setting VSR strength to: "`, chama `11e390(handle, "Strength", *(float)(nó+0x18c))` e limpa o flag (`+0x1b0 = 0`); guardas: handle `+0x180` == 0 → erro −12 (`"Super Resolution effect not initialized"`); `+0x50`/`+0x58` NULL → `"Must set source and destination buffers"`; depois `11e220(handle, 1)` = Run do efeito. Slot 1 (`16e930`): cria o seletor `"VideoSuperRes"` via `11dce0` em `+0x180`. Slot 2 (`16ee30`): guarda o stream em `+0x18`, copia o preset, cria se não existe, senão `CudaStream` + Load — o mesmo molde do GazeWarp, sem ModelDir nem parâmetros no configurar (qualidade e força vão pelo caminho sujo do slot 6).

**Ângulo 3 — o que vive no `+0x58` do AIGS (RESOLVIDO EM PARTE):** `+0x58` = ponteiro da imagem de destino (Dst); `+0x50` = Src (relido da §3.1 da 31). Slot 11 do AIGS (`13cb00`): `*(nó+0x188) = param_2` — o `+0x188` do AIGS é um ponteiro (a imagem em cache). Cuidado: o `+0x188` do SuperRes é outra coisa (int, qualidade) — mesmo offset, tipos diferentes por classe. **Quem escreve o `+0x58` continua sem identificação:** o slot 2 do AIGS (`158620`, descompilado na CoreR32b) NÃO escreve `+0x50`/`+0x58`, e o executor `1478c0` (23) também não (varredura: zero ocorrências). Candidatos: frame-gen `153020`/`151410`, alimentador `12d360`, roteador `144d80`, `13c720`.

**Ângulo 4 — as 4 chamadoras do `115280` (RESOLVIDO EM PARTE):** nenhuma está em nenhuma vtable deste DLL (zero referências de 8 bytes) — são funções internas. `76d80` (46 B) = destruidor do holder de 8 bytes (chamado via thunk `0x18021b5de`). `774e0` (função real por trás do site `77742`, 659 B no `pdata`) = destruidor do objeto dono da sessão — vetores `+0x800`–`+0x890`, `shared_ptr`s, mutexes, `24e10`/`22260`/`23170`, sessão em `+0x338` via `115280` + `free`, holder EMBUTIDO em `+0x40` via `115280` (sem `free`); chamado de `0x18024290` (2.225 B) e via thunk `0x180217e30` (ajuste `+0x2668`). `7a790` (58 B) = "fechar sessão" (zera `+0x338`, destrói, libera); chamado de `0x180278c0` (392 B) e `0x18045ef0` (1.564 B). `7e120` (1.879 B) = "substituir sessão / aplicar nova combinação de efeitos" — `76000` por entrada, `77c80`, holder novo em `+0x338`, `76bc0`, `1154a0` (initVideoProcessorOffline), `115370`, zera o quarteto do Blur e chama o callback em `+0x3c0` para preenchê-lo, `115520` (setEffectCombinations); chamado de `0x18033a40` (2.682 B). Os NOMES das 4 chamadoras de 2º nível continuam abertos (o Ghidra não criou função nelas — 33).

**Ângulo 5 — a tabela de thunks e o `0x18021b4a0` (RESOLVIDO EM PARTE):** o thunk é um thunk ajustador MSVC (`mov 0x30(%rdx),%rcx; add $0x40,%rcx; jmp 0x180115280`). A tabela em `.rdata` (VA `0x1802867d5`–`0x18028689b`) tem 48 registros de 5 bytes (`0x2e` + RVA32), em ordem crescente, cobrindo os thunks `0x21b280`–`0x21b5d0` (passo `0x20`), com o `0x21b4a0` no índice 36. Nenhuma referência de 8 bytes a nenhum thunk existe no arquivo — o thunk só é alcançável por chamada virtual através de uma vtable que NÃO está neste DLL. NÃO é tabela CFG (`DllCharacteristics = 0x160`, `GUARD_CF` desligado). Identidade da tabela e quem a referencia continuam abertos (33).

**Ângulo 6 — o stub `11e510` (RESOLVIDO):** é o stub lazy de **`NvVFX_SetObject`** — prova dupla: string `"NvVFX_SetObject"` em `0x1802449d8` (a do `11e450` é `"NvVFX_SetImage"` em `0x1802449c8`) e o próprio descompilado mostra `GetProcAddress(hModule, "NvVFX_SetObject")` via `11cac0`, com o mesmo molde de guarda (`1b39a4`/`1b3944`, guarda `0x1802c4560`, ponteiro `0x1802c4558`, −11 se não resolvido).

**Ângulo 7 — os dois GUIDs (RESOLVIDOS):** IID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` = **`IID_IMFMediaSource`** (confirmado no `mfidl.idl` do Wine e do MinGW-w64 — **não** no `mfobjects.idl`, que o `mfidl.idl` importa; o item 5 da §5 da 31 citava o arquivo errado). GUID `{6C990D33...}` = `MF_PD_DURATION` — **confirmação independente** da §3.4.1 da 31 (que já o identificava), com segunda fonte pública e releitura no DLL em `0x18023ac70`; o `0dac30` lê a duração do arquivo via `IMFSourceReader::GetPresentationAttribute(0xFFFFFFFF, MF_PD_DURATION, &PROPVARIANT)`.

**Ângulo 8 — o par do AIGS `13cc40`/`13ca70` (slots 3/4, só no assembly, RESOLVIDO):** slot 3 copia 1 byte de `registro+1` para `nó+0x1d8`; slot 4 devolve. O byte `+0x1d8` é o parâmetro **`"Mode"`** do efeito GreenScreen — o slot 2 (`158620`) chama `11e750(handle, "Mode", (char)nó+0x1d8 != 0)` (string `"Mode"` em `0x180248ab8`; erro → `"Error setting the mode"`). A semântica do Mode (0/1 = quê) continua aberta.

**Ângulo 9 — o slot 2 do AIGS `158620` por inteiro (RESOLVIDO):** mutex `+0x130`; handle == 0 → slot 1 (`"Error creating g_s effect"`); ModelDir do preset se não vazio (`"Error setting the model path"`); Mode de `+0x1d8`; **`"CudaGraph" = 0`** (`"Error setting CUDA graph for aigs:"` — desligado também no AIGS); stream em `+0x18`; `"CudaStream"`; Load (`"Error loading g s effect"`); estado de saída: se `+0x1e0 != 0` → `11ded0` + zera; libera `+0x1e8`; `11dc30(handle, &local)` → `+0x1e0`; `malloc(8)` → `+0x1e8` (falha → erro −6 `"Buffer is empty"`); destrava e retorna. Mesmo molde do GazeWarp (criar → ModelDir → parâmetro próprio → CudaGraph 0 → stream → Load), com o parâmetro próprio sendo o "Mode".

**v0.4 (novo):** força de efeito como float 0–1 com sentinela −1,0 → padrão 0,5, clamp, valor derivado guardado à parte (raio = força×14+1) e getter que só devolve o parâmetro; par (qualidade int + força float) com caminho sujo — só reaplicar no Run com flag sujo, com log "Setting ... to: " antes de cada setter por nome, e limpar o flag depois; trocar a combinação de efeitos = criar sessão nova e destruir a velha, nunca trocar dentro da sessão viva; configurar de cada efeito na mesma ordem (criar → ModelDir → parâmetro próprio → CudaGraph desligado → stream → Load) com o estado de saída liberado e realocado a cada reconfiguração; duração do arquivo via `GetPresentationAttribute` com índice `0xFFFFFFFF` e chave `MF_PD_DURATION`.

 §10.51. Abertos para a 33: quem escreve o `+0x58` (Dst) do AIGS (candidatos: frame-gen `153020`/`151410`, alimentador `12d360`, roteador `144d80`, `13c720`); os nomes das 4 chamadoras do `115280` (`24290`, `278c0`, `45ef0`, `33a40` — criar as funções à mão no Ghidra ou ler o assembly); a identidade da tabela de 48 registros em `.rdata` (VA `0x1802867d5`) e quem referencia o início dela; a semântica do "Mode" do GreenScreen; os nomes dos stubs lazy `11e750`/`11e390`/`11e220`/`11e2d0`/`11e170`/`11dce0`/`11e690`/`11dc30`/`11ded0` (candidatos por string de erro vizinha). OTA offline só com decisão do Tonny.

## 12. Histórico de atualizações deste arquivo

- 2026-12-04 03:50: criação, a pedido do Tonny — arquivo individual do Broadcast
  para registrar tudo e consultar direto, sem ficar preso na memória.
  Conteúdo inicial: download, inspeção, pipeline 10 passos, pesos e trava RTX
  em apuração, metodologia Craft Anything, regras.
- 2026-12-04 04:00: mapeamento completo concluído, com prioridade corrigida
  pelo Tonny (fonte principal = o executável). Inspeção profunda do binário
  (§3.2–3.4): strings e PE de `NvBroadcastCore.dll`, OTA utility, MCP exe,
  câmera virtual, `.nvi`; cabeçalho JSON do `app.asar` (17.860 arquivos);
  configs lidas. Seções 5 (pesos), 6 (trava RTX) e 7 (DESCONHECIDOS)
  resolvidas: 2 resolvidos, 3 parcialmente, 3 continuam desconhecidos.
  Nova seção 10: o programa parte por parte, com origem marcada
  ([EXE] / [NET] / DESCONHECIDO).
- 2026-12-04 (segunda rodada): inventário PE completo (32 arquivos),
  radare2 5.5.0 instalado, desmontagem direcionada com `objdump` + caça
  de xrefs (função de setup do GazeWarp, fórmula de latência 110% do
  orçamento de quadro, `isTensorCoreGPU` por SetupDi/registro —
  **conclusão corrigida na 3ª rodada, run 4: é NvAPI**).
  Resultados: DESCONHECIDO nº 8 passa a parcialmente resolvido (mecanismo
  + fórmula conhecidos); nº 5 e nº 6 continuam desconhecidos, agora com o
  motivo (não existem no cliente — vivem no modelo por OTA); `nvbcast_vfx_rl`
  identificado como "Studio lighting models"; URL de download com negativo
  verificado (não está fixa no binário). Nova contagem: 2 resolvidos,
  4 parcialmente, 2 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`; nova seção §3.4.
- 2026-12-04 (terceira rodada): **Ghidra 12.2 instalado de verdade**
  (OpenJDK 25 — o 21 foi recusado; modo headless, heap 768 MB; script
  próprio `DecompileAddrs.java`), DIE 4.0.0 instalado, FLOSS com timeout
  (600 s, sem resultado) e capa sem regras (não rodou) — tudo registrado
  com erro exato. Descompilação do Core (`FUN_1801672a0` setup do GazeWarp
  com ordem exata: ModelDir → criar → CUDAStream → UseCudaGraph=0 →
  Landmarks_Size → EyeSizeSensitivity → EnableLookAway → carregar →
  OutputGazeVector → OutputHeadTranslation → OutputGazeDirection;
  `FUN_1801286a0` latência com janela deslizante e cooldown > 120 s
  confirmado) e do ThinClientExt (`isTensorCoreGPU` = `FUN_10004ff0`;
  hosts file `127.0.0.1 maxine-plugin-extensions.nvidia.com`;
  portão RTX+driver `FUN_1000c46c` com limiar inteiro **57261**).
  Arquivo completado com todas as áreas (§10.15–10.21: fundo virtual,
  áudio/voz, enquadramento, luz virtual, processamento de arquivos,
  telemetria, dispositivos/Stream Deck/S2S/LivePortrait) e §10.14 com as
  12 ferramentas MCP + enums. Contagem mantida: 2 resolvidos, 4
  parcialmente, 2 desconhecidos (5 e 6) — com provas mais fortes. Run 4 do
  Ghidra **concluída após o fechamento inicial e registrada em tempo
  real**: `isTensorCoreGPU()` usa **NvAPI** (não SetupDi — correção da
  2ª rodada), 0x20010/0x20050/351 **resolvidos** (arquitetura Turing+ e
  `tensorCores`), `FUN_1000c563` é epílogo de sucesso (não gatilho OTA);
  novos desconhecidos: 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c,
  0x593e8644). Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md` (§3.1b); nova
  seção §3.6.
- 2026-12-04 (quarta rodada): **os 2 desconhecidos restantes mudaram de
  status** — nº 5 (reflexo) RESOLVIDO como negativo documentado (sem
  tratamento dedicado; óculos = fator latente; reflexo forte degrada) e
  nº 6 (oclusão) PARCIALMENTE RESOLVIDO (não há limiar numérico — é a
  flag `DetectClosure`, padrão On no AR SDK, padrão 0 no NIM 1.0.0).
  **Contagem nova: 3 resolvidos (1, 5, 7), 5 parcialmente (2, 3, 4, 6,
  8), 0 desconhecidos** — primeira vez sem nenhum dos 8 totalmente
  desconhecido. `CheckConstraint` descompilado (Ghidra run 5a,
  `FUN_1000b520`): 6 constraints, incluindo a nova `RTXVoiceRemovalCheck`
  e o código de falha 7; init NvAPI + 4 thunks descompilados (hooks de
  tracing pré/pós em toda chamada NvAPI; `nvpowerapi.dll` e modo 1 são
  código morto neste build); **17 variantes de hash, 0 acertos — IDs
  NvAPI não são deriváveis do nome**; duas cópias do ThinClientExt
  provadas idênticas; `.rsrc` do instalador/`setup.exe`;
  `NvBroadcastContainer` (não existe no pacote); telemetria do gateway
  MCP lida por completo (não vaza caminhos de arquivo); divergência VAD
  (`.inf` 1.1.0.1 vs `.nvi` 1.0.1.42); capa com regras oficiais baixou
  (1.057 regras) mas travou (timeout 300 s). **Confirmação do Tonny
  (05:54): FOCO TOTAL 100% no executável** — nada de comprar/NPU;
  engenharia reversa completa primeiro, repositórios depois. **Reforço
  do Tonny (06:01): o desconhecido tem que ser descoberto — análise
  linha por linha, código por código, até 100% do executável.** Runs 6
  e 7 do Ghidra no Core **concluídas e registradas em tempo real**:
  run 6 (`FindGazeWarp`, EXIT=0, 290 s — 3 strings, 8 funções, RTTI da
  classe) e run 7 (`-noanalysis`, EXIT=0, 23 s, 0 ERROR — 7 funções,
  3.267 linhas, análise linha por linha no §3.11): `getOTAPaths` (mapa
  de 5 pacotes OTA; `vfx_rl` pedido por nome mas fora do manifesto),
  fábrica de efeitos, criação preguiçosa, Run por quadro do GazeWarp
  (mutex 5.000 ms; EyeSizeSensitivity só com reload do efeito),
  roteador de parâmetro, executor do pipeline; `FUN_180143190` sem papel
  confirmado — **resolvido na rodada 5 (montador da cadeia)**. Imports
  do Core: 0 NvAR — **SDK dinâmico via `nvARPose.dll`, não estático
  (correção da rodada 5)**; CUDA/TensorRT por `LoadLibrary`. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` (§3.10–3.13); novas
  seções §3.7.
- **Quinta rodada (2026-12-04, INSPECAO_BROADCAST_RODADA5.md):** as 6
  funções do `CheckConstraint` descompiladas (Ghidra run 5b) — código 7
  fechado ("arquitetura de GPU incompatível"); thunks NvAR identificados
  por `GetProcAddress` (`SetObject`/`SetS32`/`SetU32`/`Load`/`Run`) e o
  carregador de `nvARPose.dll` descompilado (correção: SDK dinâmico);
  `FUN_180143190` resolvido (montador da cadeia); cadeia do quadro
  fechada (`FUN_180126460` reconstrutor, `FUN_18013ce60` sync CUDA);
  inventário NvAR completo (15 parâmetros); **atalho DirectML na RX 580
  investigado** (ONNX Runtime docs + PyPI + ops do `warp.onnx`) — a
  testar no PC do Tonny, item da v0.4. Novas seções §3.8.
- **Sexta rodada (2026-12-04, INSPECAO_BROADCAST_RODADA6.md):** as 3
  variantes de "processar um quadro" **RESOLVIDAS** — são os 3 modos de
  reconcile do grafo de nós (`fresh` / `incremental` /
  `resolution-retarget`, `FUN_180146450` / `FUN_180149230` /
  `FUN_18014b770`), todos chamados só por `FUN_180126460` (correção da
  hipótese da rodada 5); `FUN_180144300` (destruir nós obsoletos) e
  `FUN_180144cd0` (busca no mapa) **RESOLVIDOS**; run 11 do Ghidra
  (`FUN_180144000`, `FUN_180120490`, `FUN_18014c1b0` — fps para o
  Face Track [registrado como proporção largura/altura — corrigido na
  rodada 12, ver §10.31], erro -12); **capa com backend
  `pefile` no ThinClientExt ENCERRADO** (o backend só cobre escopo de
  arquivo: 3 regras casaram; `vivisect` não termina); manifesto do
  `setup.exe` **RESOLVIDO** (5 GUIDs `supportedOS`; o requisito Win 10
  vive no `setup.cfg`); `NvBroadcastContainer` **RESOLVIDO** (entrada
  legada de desinstalação, sem binário); flags da OTA utility mapeadas
  por strings (teste offline **pende da decisão do Tonny**);
  **caminho completo da instalação mapeado passo a passo** (SFX → NVI2
  → portões → fases → OTA → lançamento) com o **pensamento do
  programador** registrado (§3.9, §10.22): portões sim/não com mensagem
  própria, ordem ambiente → SO/arquitetura → driver/GPU → pacote →
  migração → instalar, e "preparar → colocar → configurar → ligar".
  **REGRA BLOQUEADA do Tonny (06:29):** nada de RTX, nada de comprar
  hardware, nada pago, nada de cartão de crédito. Novas seções §3.9 e
  §10.22. Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Novos parciais: `skipotadownload` =
  true (efeito exato em runtime), ordem NVI2↔`CustomInstallPhase`,
  `FUN_180143cc0` / `FUN_1801453e0` / `FUN_18014d110` sem análise linha
  por linha.
- **Sétima rodada (2026-12-04, INSPECAO_BROADCAST_RODADA7.md):** ordem
  NVI2↔`CustomInstallPhase` **RESOLVIDA no essencial** —
  `FUN_1000c160` é um despachante por nome de ação
  (`SetInstallDirPermissions` / `RunTimeConfig` / `SetDNSEntryInHostFile`
  / `InstallOTADependencies`), chamado por
  `CInstallationCheckingBase::PerformExtensionsCallbackAction`
  (`FUN_100f1840`, pre-install check + install check + corredor
  genérico); caminho completo de 14 passos registrado com o `.nvi` como
  lista declarativa de fases. `skipotadownload`: padrão `true` no
  `NvMaxineModels.nvi` linha 17; ordem no código é
  construir-propriedade (`FUN_10030bf0` = construtor `CNVBoolProp`) →
  `isTensorCoreGPU()` → portão `FUN_1000c46c` (aborta antes de baixar) →
  epílogo → download. **Correção da run 14b: o epílogo chama
  `InstallOTADependencies` incondicionalmente — não há `if
  (skipotadownload)` no código lido; a afirmação anterior ("com `true`
  o instalador pula o OTA") foi retirada. Onde o valor do bool é lido
  continua DESCONHECIDO (rodada 8).**
  `InstallOTADependencies` (`FUN_10011b40`), `ProcessOTAFeatureDownload`
  (`FUN_1000f170`) e `ProcessOTAFeatureVerification` (`FUN_10010e50` →
  `FUN_10011027`) descompilados — verificação por eventos nomeados com
  `WaitForMultipleObjects(2, INFINITE)`. Ciclo de vida do nó
  **RESOLVIDO linha por linha**: init `FUN_1801453e0` e retarget
  `FUN_180149c80` (ramo pós-processo + principal; destroy/recreate só
  dos nós sensíveis à resolução; flag `+0x28` zerado no fim). Executor
  `FUN_18014d110` **RESOLVIDO linha por linha**: monta e valida a
  corrente (não executa efeitos); ordem fixa dos 7 tipos com o olhar em
  3º; `"AIGS mask is invalid"` nas 3 junções GreenScreen/Blur.
  Inventário completo das mensagens de erro do instalador (.nvi, NVI2,
  extensão, OTA, Core). OTA offline **só registrado, não executado** —
  aguarda decisão do Tonny. Incidente: a run 13 do Ghidra (Core) foi
  morta por restart do serviço e o JDK 25 sumiu (diretório de sistema
  efêmero) — **reinstalado via tarball do Adoptium em `~/.cache/jdk/`
  (sobrevive a restarts) e a run 13 refeita como 13c (EXIT=0, 485
  linhas, 8/8 funções)**: o "buffer temporário do grafo" é um
  `NvCVImage` (`NvCVImage_Alloc`/`Dealloc` por `GetProcAddress`);
  `FUN_180143cc0` (destroy do nó), `FUN_1801444e0`, `FUN_18014cad0`,
  `FUN_18013c9c0` (reset — **correção: a fase A do executor reseta os
  nós, não aplica presets**), `FUN_18013ca00`, `FUN_18019e4f0`
  (sincronização da stream CUDA com rastreio `"cudaStreamSynchronize"`).
  Novas seções §10.23–§10.26. Contagem
  dos 8 originais sem mudança: 3 resolvidos, 5 parcialmente,
  0 desconhecidos. Novos parciais: GUID de `IID_INVExtensionSite`,
  **onde o valor de `skipotadownload` é lido** (o `if` não está em
  `FUN_1000c160`/`FUN_1000c563`/`FUN_10011b40` — correção da run 14b),
  `FUN_18019f290`, `FUN_18011c650` (DLL do `NvCVImage`),
  `FUN_180154f60`. Fechados na run 14b: `FUN_1000c563` (epílogo chama
  `InstallOTADependencies` incondicionalmente), `FUN_10030bf0`
  (construtor `CNVBoolProp`, não leitor), `FUN_1000f3d8` (loop de espera
  do download — 21 eventos por feature, 0–100% em passos de 5%),
  `FUN_1002fd90` (concat de `CAutoString`), `FUN_100118b0`/`FUN_1000e6c0`
  (setter/getter das propriedades de progresso), `FUN_1000ec20`
  (`--getfeaturecount`, timeout 10 s).
- 2026-12-04 (rodada 8): `skipotadownload` RESOLVIDO (é buscado do
  mapa para um objeto na pilha que ninguém lê — propriedade morta;
  **correção: o construtor BUSCA o valor, não registra**);
  `IID_INVExtensionSite` `{7DE104B3-F612-43D5-99F6-89E4888AC024}` e
  `CLSID_UseNVExtensionSite` `{F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}`
  RESOLVIDOS; `FUN_100f1840` + corredor `FUN_100f07a0` RESOLVIDOS
  linha por linha (fases initialization → Analyze → constraints →
  after constraints check; 3 callbacks + 3 IIDs das fases);
  roteador `FUN_180144d80` RESOLVIDO (3º arg = contexto opaco
  repassado; presets em offsets fixos do grafo; Relighting com 2
  roteações); `FUN_18019f290` (`cuStreamSynchronize_ptsz`),
  `FUN_18011c650`/`FUN_18011c6c0` (loader do `NVCVImage.dll`),
  `FUN_180154f60` (`NvAR_CudaStreamDestroy`), `FUN_18011a650`
  (carregador seguro de DLL com verificação de assinatura)
  RESOLVIDOS. Ghidra runs 15–20 (728 linhas no relatório).
  Incidentes: run 17 falhou por disco cheio (`/tmp` tmpfs 512 MB) e
  por caminho com `.` (`.cache`) recusado pelo Ghidra — **projetos
  Ghidra agora em `~/workspace/ghidra_proj_r<N>/`**. Correção de
  leitura: o alvo do carregador é `FUN_18011a650`, não `0x1801a650`.
  Nova seção §10.27. Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parcialmente, 0 desconhecidos. Novos itens p/ v0.4:
  padrão "validar antes de carregar + erro com o caminho", padrão
  "variável de ambiente → diretório padrão", padrão "contexto opaco
  repassado".
- 2026-12-04 (rodada 9): vtable do `NvMaxineGazeWarp` inteira
  RESOLVIDA (0x1802478c0, 15 slots — slot 2 = configurar, slot 1 =
  criar, slot 5 = liberar, slot 6 = Run, slots 3/4 = aplicar/ler
  configurações com clamp 2–6 e padrão 3 no código); **o 2º
  argumento do slot 2 (3º do roteador) é o CUDA stream (CUstream)**,
  guardado em nó+0x18; o ModelDir É a string do preset (correção da
  rodada 3); fábrica do nó `FUN_18013bbc0` RESOLVIDA (12 tipos por
  `strcmp`, GazeRedirection = 0x1b0 bytes, padrões 68 e 3 no
  construtor); verificação de assinatura RESOLVIDA (`WinVerifyTrust`
  + override por registro com o GUID
  `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}`); `FUN_100ce720`
  RESOLVIDO linha por linha (DllManager, `IID_IClassFactory` provado
  byte a byte — correção: é do NVI2, não do Thin); 3ª interface —
  papel RESOLVIDO (`QueryInterface` em `CNVCustomPhase::InvokePhase`,
  caminho de build Jenkins/VS2022 registrado), nome continua sem
  nome; `FUN_1801a1b40`/`FUN_1801b11a0` RESOLVIDOS. Ghidra runs 21,
  22b, CoreR9b (EXIT=0, 2026-12-04 11:43 UTC — slots 9/10/14 e
  `FUN_180141e80` fechados: slot 9 = `NvCVImage_Dealloc` em +0x70,
  slot 10 = retorna 1, slot 14 = grava dword em +0x14; fábrica =
  "constrói tudo ou desfaz tudo"). Nova seção §10.28. Contagem dos 8 originais sem
  mudança: 3 resolvidos, 5 parcialmente, 0 desconhecidos. Abertos:
  quem liga o flag nó+0x140 (candidato `FUN_180169400`).
- 2026-12-04 (rodada 10): os 4 ângulos da rodada 9 RESOLVIDOS.
  (1) +0x140 NÃO é flag — é o size da `std::string` do preset
  (+0x130/+0x140/+0x148); correção da rodada 2: 0x180169400 é um
  trecho do Run (slot 6), não uma função de recarga. (2) Testador
  de build RESOLVIDO (`FUN_180117dd0`: `VerifyVersionInfoW` +
  fallback `CurrentBuildNumber` do registro, com cache); signingTime
  RESOLVIDO (`FUN_180116900`: OID 1.2.840.113549.1.9.5 +
  `CryptDecodeObjectEx`); pinning RESOLVIDO (`FUN_1801169c0`: 6
  chaves públicas RSA 2048 bits em DER, `memcmp`); override
  COMPLETO (`FUN_180118110`: chave por build — 17130 decide entre
  `nvlddmkm` e `Global` — + `RegEnumValueW` comparando o nome do
  GUID); tabela final dos limiares (6000/9200/14212/17130) com o
  que cada um destrava. (3) Os 10 GUIDs do NVI2 RESOLVIDOS (papel
  + classe RTTI de cada um; nomes das interfaces sem prova).
  (4) +0x14 RESOLVIDO (fps float, só FaceTrack) [registrado como
  aspect ratio — corrigido na rodada 12, ver §10.31] e slot 10
  RESOLVIDO (predicado "sensível à resolução"). radare2 5.5.0
  instalado (`/usr/bin/r2`). Ghidra runs 24–25 (projeto
  `ghidra_proj_r10/ghidra_proj24`). Nova seção §10.29. Contagem
  dos 8 originais sem mudança: 3 resolvidos, 5 parcialmente,
  0 desconhecidos. Abertos: quem preenche ctx+0x18/ctx+0x20;
  `FUN_1801164f0` / `FUN_18011a540` / `FUN_1801161a0`; resto do
  verificador; nomes das 10 interfaces.
- 2026-12-04 (décima primeira rodada — completada após parar no
  meio, sem relatório final): verificador `FUN_18011a920` agora
  100% interpretado (`FUN_180117ab0`: Win7+/diretórios de sistema;
  `FUN_1801185b0`: parser DER do OID Microsoft
  1.3.6.1.4.1.311.3.3.1); localizadores `FUN_1801164f0` (driver via
  D3DKMT, vendor 0x10de, campo +0x21c com condição == 0) e
  `FUN_18011a540` (GetSystemDirectoryW); `FUN_1801161a0` (SetupAPI,
  hardware IDs `PCI\VEN_10DE&CC_0300/0302`) e `FUN_180118800`
  (wrapper RegQueryValueExW); escritor de grafo+0x1a0/+0x1a8 achado
  (`FUN_180122460`, retarget — par guardado em 32 e 64 bits;
  falta o significado exato dos uints do pedido); nomes das
  interfaces: 8 confirmados por offset exato no `.tlb`, 3 parciais
  (diferença sistemática 0x64, base vs. numerada); GUID base comum
  `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` ainda sem nome. Ghidra
  runs 26/26c (projeto `CoreR10`); scanner RTTI corrigido
  (atributos do ClassHierarchyDescriptor não têm que ser 0).
  Nova seção §10.30. Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parcialmente, 0 desconhecidos. Abertos: significado
  dos uints do pedido de retarget; nome do GUID base comum; base
  vs. numerada nos 3 parciais; campo +0x21c do D3DKMT.
  [Fechado na rodada 12 — ver §10.31: uints do pedido = fps num/den;
  GUID base = `LIBID_NVI2Lib`; Extension resolvida nos dois, MsiPhase
  e StdProp com base resolvida (GUID da tabela parcial); +0x21c
  continua sem papel confirmado, mas os tipos D3DKMT foram corrigidos
  (31=`PHYSICALADAPTERDEVICEIDS`, 48=`QUERYREGISTRY`).]
- 2026-12-04 (décima segunda rodada — INSPECAO_BROADCAST_RODADA12.md):
  pedido de retarget **RESOLVIDO** (`FUN_180076bc0` = construtor de
  cópia do struct 0x80 bytes; `FUN_180121d30` = cópia-atribuição que
  reusa a lista; `FUN_180122200` = fps como double em grafo+0x230);
  **correção da rodada 11: pedido+0x0c/+0x10 = fps num/den, não
  largura/altura; slot 14 do FaceTrack = fps, não aspect ratio**;
  3 call sites identificados por função (`FUN_18012b5b0`
  BackgroundSourceSwap, `FUN_18012cd70` entrada do retarget,
  `FUN_18012ec50` rebind da troca de fundo, com logs e erro
  `0xffffe2b1`); GUID base **RESOLVIDO** como `LIBID_NVI2Lib`
  (3 provas convergentes); `IID_INVExtension`,
  `IID_INVExtensionSite`, `IID_INVMsiPhase` e
  `IID_INVStandardPropertyAction` **RESOLVIDOS**; GUIDs da tabela
  `{6E9CBF32}` (provável `INVMsiPhase2`, não provado) e `{CFDE84A5}`
  (**NÃO é o StdProp**) continuam parciais; enigma `0x64`
  **RESOLVIDO** (interfaces adjacentes, não erro do scanner);
  D3DKMT **corrigido** (31=`PHYSICALADAPTERDEVICEIDS`,
  48=`QUERYREGISTRY`, buffer 28 bytes exato; "índice != 0" era
  hAdapter != 0); campo +0x21c e seletor = 2 continuam sem papel
  confirmado. Ghidra run 27 (projeto `CoreR10`, EXIT=0). Nova seção
  §10.31. Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parcialmente, 0 desconhecidos. Abertos: GUIDs restantes da DLL
  (DLL[0,1,2], DLL[40..63]); campos desconhecidos do pedido; layout
  de `D3DKMT_ADAPTERREGISTRYINFO`; quem lê grafo+0x230.
- 2026-12-04 (décima terceira rodada — INSPECAO_BROADCAST_RODADA13.md):
  **parse do `.tlb` refeito do zero** — o da rodada 12 estava desalinhado
  +8 bytes (nomes certos, campo "A" errado); formato correto pelo crate
  `msft-typelib` (docs.rs): 300 typeinfos, 275 GUIDs, 1186 nomes. **7 tis
  sem nome resolvidas; {6E9CBF32}=INVMsiPhase2 confirmado; ti 0x3fac=
  INVStandardPropertyAction; correção: INVExtension3 NÃO é DLL[11]
  (DLL[11]=INVPropertyValue); DLL[0..63] mapeado (só DLL[0,1,2] sem nome
  no .tlb); mapa `.data` com 64 slots (não 63); 59 coclasses →
  interfaces.** Ghidra run CoreR13 (projeto `ghidra_proj28`, EXIT=0,
  7 funções): **FUN_1801286a0 = "Process Next frame"** (média móvel,
  evento 25, **cooldown corrigido para 60 s** — não ">120 s" da rodada 3);
  **FUN_180122200 com exatamente 2 callers** (retorna o fps, não escreve
  +0x230 — correção da rodada 12); **FUN_18014c1b0 = reconcile FNV-1a**
  com 4 call sites; **slot 14 do FaceTrack recebe o fps float e o guarda
  em +0x14**; **orquestrador FUN_180126460 com os 3 modos nomeados**
  (retarget/incremental/full). D3DKMT: imports confirmados por strings
  em VA; **+0x21c = status que tem que ser 0 (provado)**; caminho do
  driver em +0x220 com prefixo `\SystemRoot\system32\` trocado pelo
  System32 real; **divergência +1 do enum do Learn documentada**
  (31 e 48 provados pela forma dos buffers). Nova seção §10.32.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5 parcialmente,
  0 desconhecidos. Abertos: DLL[0,1,2]; mapa[33] d0=3, d1=15; nomes dos
  campos do QUERYREGISTRY no `d3dkmthk.h` real; campos do pedido
  +0x14/+0x18/+0x1c/+0x20/+0x24/+0x28/+0x58/+0x60/+0x68/+0x6c/+0x6d/
  +0x70/+0x78; quem lê grafo+0x230; as 4 funções do meio que chamam
  Process Next frame; FUN_180132ec0.
- 2026-12-04 (décima quarta rodada — INSPECAO_BROADCAST_RODADA14.md):
  Ghidra run CoreR14 (projeto `ghidra_proj29`, EXIT=0, 2.146 linhas):
  **FUN_180132ec0 = `QueueManager::Push`** (ring buffer, cheia
  descarta o mais antigo ou espera até 300 ms, BGRA→BGR por push,
  retornos 0/5/0x14); **FUN_180126460 = orquestrador
  `NodeGraphRetention` inteiro** (portão: manager nulo → fresh,
  manager existe → incremental, retarget → `FUN_18014b770`; log com
  `mode=… requestedPresets=… elapsedMs=…`); **4 funções do meio
  resolvidas** (`FUN_18012d180` BG Start Streaming,
  `FUN_18012d360` FG Start Streaming com **catch-up do BG**,
  `FUN_18012df60` BG Stop Streaming com código −7505,
  `FUN_18012e750` BackgroundSourceSwap prepare com erros −41/−40/
  −7509/−7510); executor `FUN_18014d110` (7 estágios por hash FNV-1a,
  máscara AIGS), init `FUN_1801453e0` e retarget `FUN_180149c80` de
  um grafo. **Ângulo 2 parcial:** +0x848 do grafo = janela da média
  móvel do BG (escritores: retarget fps×5, construtores 15/0,
  cópia 16 bytes); leitores com base provada: `Process Next frame` e
  `FUN_180160ed0`; funções de thread sem prova de base ficam para a
  15. **Ângulo 3 FECHADO no essencial — correção da rodada 13: NÃO
  há divergência "+1"** (UAPI Linux + winapi-rs 0.3.7: 30/31/32/47/
  48/49; o Learn omitia `PHYSICALADAPTERCOUNT`=30); struct
  `D3DKMT_QUERYREGISTRY` não existe em header público. **Parciais
  2/3/4 na ordem de prioridade do Tonny:** inventário NvAR (15
  strings); `Temporal`=1 é da detecção de rosto, não do olhar;
  formato `.trtpkg` confirmado; pacote OTA `nvbcast_ar_gw_v0_8`;
  prova negativa reforçada (0 `closure`/`occlu`/`blink`/`confiden`,
  0 `normali`/`frontal`/`quaternion` no Core); tabela completa AR
  SDK 1.1.0 (Tabela 3-7) + NIM 1.1.0 (`DetectClosure` On vs 0;
  `EyeSizeSensitivity` 2–5 vs 2–6; limiares Low/High com semântica
  exata; arquitetura conceitual: encoder-decoder desembaraçado,
  fatores latentes + Ri, ~4M imagens, 25% sintéticas; pose usada 2
  vezes). Nova seção §10.33. Contagem dos 8 originais sem mudança:
  3 resolvidos, 5 parciais, 0 desconhecidos. Abertos para a 15:
  `FUN_180160ed0` + argumento da thread em `FUN_1800d5120`;
  `FUN_18012b5b0` e `FUN_18012ec50`; quem lê o +0x230 do grafo em
  si; nomes dos campos do meio do QUERYREGISTRY; DLL[0,1,2];
  mapa[33] d0=3, d1=15; campos do pedido; Run do GazeWarp
  (`FUN_180168a60`) e sample `GazeRedirect` (parcial 2); busca de
  limiar de fechamento no `nvARPose.dll` (parcial 3); gap exato da
  pose (parcial 4). OTA offline só com decisão do Tonny.

- 2026-12-04 (décima quinta rodada): Run do GazeWarp
  (`FUN_180168a60`) lido por inteiro — por quadro o cliente só
  alimenta imagem+largura+altura, nenhuma suavização no cliente;
  sample público `GazeRedirectionApp` do AR SDK clonado (MIT):
  interface completa (19 parâmetros, 10 saídas), limiar de
  confiança média dos landmarks **0,15**, fórmulas públicas
  quaternion→matriz e média de quaternions; loader do
  `nvARPose.dll` decodificado (ModelDir → `NV_AR_SDK_PATH` →
  `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`) e 3ª prova
  negativa do limiar de fechamento (0 ocorrências nos 9 binários);
  gap exato da pose em 5 itens; FaceTrack (`FUN_180160ed0`:
  recorte, escala 3/4–1/1 com cache FNV-1a, correção da rodada 14
  sobre o +0x848); argumento da thread provado em
  `FUN_1800d5120` (struct `{grafo, função}` + trampolim
  `FUN_1800bdd20`, primeiro erro em `grafo+0xb1c`, pipeline
  offline `[MDFLIO]`); `FUN_18012b5b0` (BackgroundSourceSwap,
  commit do primeiro quadro, erros −40/−7503/−7505) e
  `FUN_18012ec50` (rebind com replay da imagem parada). Nova seção
  §10.34. Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Parciais 2 e 4 no teto do executável
  (parcial-final). Abertos para a 16: identidade dos 9 workers do
  pipeline offline; produtora de fundo `0x18012b050` + trampolim
  `FUN_180016610` + `FUN_18012ade0`; divisor +0x850; `FUN_1800d6080`;
  quem escreve as flags de modo +0x148/+0x14c/+0x154. OTA offline
  só com decisão do Tonny.

- 2026-12-04 (décima sexta rodada): os 9 workers do pipeline
  offline `[MDFLIO]` com identidade provada pelo nome de thread no
  código (`processPCMAudio`, `decodeAudio` MFT, `processAudioFrames`,
  `encodeAudioPCM`, `encodeAudio` AAC, `decodeVideo` CUDA/NVDEC,
  `processVideoFrames`, `encodeVideo` CUDA/NVENC com rotação,
  `mux` com SinkWriter no arquivo de saída); produtora de fundo
  `0x18012b050` é um thunk de 9 bytes para o BG Start Streaming;
  trampolim `FUN_180016610` e move `FUN_18012ade0`; divisor do
  FaceTrack `(clamp(x,0,100)+100)×0,01` [1.0, 2.0] com limiares
  1.42/1.76/2.5 e força com padrão 0.5; sinal de parada
  `FUN_1800d6080` (flag `+0xb18` + 14 broadcasts); `Initialize`
  `FUN_1800c2880` + construtor `FUN_1800be390` com as flags de modo
  (`+0x148` passthrough/decode, `+0x14c` decode+re-encode,
  `+0x154` pela extensão, `+0x151` efeitos) e o mapa
  `.mp4`→0/`.m4a`/`.m4v`/`.wav`→1/`.mp3`→2; **correção da rodada
  15: `+0x0` = entrada, `+0x20` = saída**; erros −91xx e −10006.
  Nova seção §10.35. Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parciais, 0 desconhecidos. Abertos para a 17:
  nuance da classe 1 de saída; nomes dos codecs de áudio 0..3;
  `FUN_180023170`; `encodeVideo`/`decodeVideo` por inteiro;
  quem chama `FUN_1800bbce0`. OTA offline só com decisão do
  Tonny.
- 2026-12-04 (décima sétima rodada): File Processor mapeado de ponta
  a ponta — `mux` por inteiro (nuance da classe 1 fechada: o `mux`
  não distingue `.m4a`/`.m4v` de `.wav`, só testa `+0x154 == 1` →
  PCM); `encodeVideo` por inteiro (GUIDs NVENC H264/HEVC/AV1, preset
  P4 `{90A7B826-...}`, contra-rotação 360° − ângulo, sequence header
  AV1 reconstruído, duração = `+0x4c4×10^7/+0x4c0`); `decodeVideo`
  por inteiro (NVDEC, codec 0→4/1→8/2→0xb/outro→0xc); codecs de
  áudio 0=AAC/1=MP3/2=PCM/3=Opus/4=Float; `FUN_180023170` =
  destrutor de `std::vector` (0x2c0 por elemento); entrada exportada
  `NvMxnCltMediaFileIO_CreateHandle` (único chamador de
  `FUN_1800bbce0`); sonda `FUN_1800c1a10` com portões em ordem e
  lista de motivos (`+0xd8`); probe `FUN_1800c3bf0` +
  `extractStreamMetadata` (`FUN_1800dac30`) com layouts dos structs
  de vídeo/áudio e do bloco da fonte; classe de entrada
  `.mp4`→0/`.m4a`→1/`.mp3`→2/`.wav`→3 (sem `.m4v` na entrada);
  MP4 fragmentado detectado por `FUN_1800dc8a0`. Correções:
  `MF_MT_FRAME_RATE` = `{C459A2E8-...}` (não `{C6376A1E-...}`);
  2º argumento de `cfbd0` é `+0x88` (não `+0x154`); offsets do
  `Initialize` confirmados no assembly. Nova seção §10.36.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5 parciais,
  0 desconhecidos. Abertos para a 18: quem cria `+0x3e0`/`+0x490`;
  campos de encode `+0x4c0`/`+0x4c4`/`+0x498`/`+0x49c`/`+0x4b8`/
  `+0x4bc`/`+0x4b4`/`+0x4c8` e a ligação da rotação `+0x124` →
  `+0x4a0`; elemento de 0x2c0 do vetor; `FUN_1800dc8a0`; chave
  `{D7388766-...}`; helpers NVDEC/NVENC. OTA offline só com decisão
  do Tonny.
- 2026-12-04: rodada 18 concluída — demux (`FUN_1800c92f0`) e `run`
  (`FUN_1800d5120`) por inteiro; campos de encode rastreados (quem
  escreve é o demux, só em re-encode); andador de boxes do MP4
  (`FUN_1800dc8a0`); chave `{D7388766-...}` RESOLVIDA como
  `MF_MT_MINIMUM_DISPLAY_APERTURE`; helpers NVDEC/NVENC
  (`df770`, `dec20`, `df210`, `e8020`, `e3e40`, `e6cb0`, `e8800`);
  elemento de 0x2c0 bytes = bloco de parâmetros de um nó do grafo
  (`BackgroundSourceSwap` + `NodeGraphRetention`); `receiveVideoPacket`
  (`FUN_1800d4380`, backpressure 16 pacotes, erro −9112). Correções:
  `+0x4b8` = largura / `+0x4bc` = altura (a 17 tinha invertido);
  `+0x490` = `IMFMediaType` clonado (não objeto demuxer); escritas
  `+0x4b4`/`+0x4c0`/`+0x4c4` são do cleanup `FUN_1800d4550`, não do
  `d4380`. Nova seção §10.37. Contagem dos 8 originais sem mudança:
  3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8),
  0 desconhecidos. Abertos para a 19: `FUN_18012f330` e
  `FUN_180129510`; quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no
  `NvEncoder`; callbacks NVDEC e helpers de plano; `FUN_1800d4550`
  por inteiro; `FUN_18012b070` e `FUN_180115590`. OTA offline só com
  decisão do Tonny.
- 2026-12-04: rodada 19 concluída — reconciliação completa
  (`FUN_18012f330`) e incremental (`FUN_180129510`) por inteiro
  (retornos 0/2/status, hash FNV-1a, objeto 0xd0 bytes em `+0x8a0`);
  quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`
  RESOLVIDO (construtor base `FUN_1800e3640`; encoder sempre ARGB,
  delay 3, NVENC API 13; `FUN_1800c4a10` = sonda
  `QuerySupportedVideoCodecs`); callbacks NVDEC por inteiro
  (thunks, `HandleVideoSequence`/`HandlePictureDecode`/
  `HandlePictureDisplay`/`GetOperatingPoint`, formatos de saída
  0–5 = NV12/P016/YUV444/YUV444_16Bit/NV16/P216, nº de planos
  de croma (1 para 420/422, 2 para 444) **[correção da rodada
  21 — o rótulo antigo "deinterlace Bob/Adaptive" estava
  errado; ver §3.3.2 do relatório da 21]**, despejo SEI, display
  imediato, espera de reconfiguração
  de 1000 ms); 5 helpers de plano do encoder por inteiro
  (NV16/P210 confirmados, U8 fora dos switches — divergência do
  sample); cleanup `FUN_1800d4550` por inteiro (retorna o antigo
  `+0xa18`, preserva config/metadados); `PushVideoFrame`
  (`FUN_18012b070`) por inteiro (2 camadas, reconstrução a partir
  dos retidos, log de descarte 1/1000) e nome da classe do grafo =
  `NodeGraphRetention`. Correções anotadas no trecho antigo (§10.37
  e §3.5.5 da 18): `+0x10` = `m_hEncoder` (tabela `m_nvenc` em
  `+0xa10`); `+0x58` = `nvEncGetEncodeCaps` (`capsToQuery` = 30),
  não `nvEncGetEncodePresetConfig`. Nova seção §10.38. Contagem dos
  8 originais sem mudança: 3 resolvidos (1, 5 e 7), 5 parciais
  (2, 3, 4, 6 e 8), 0 desconhecidos. Abertos para a 20:
  `FUN_1800dfa50`, alvo do 1º slot da vtable do `NvDecoder`,
  `FUN_1800e23b0`, `FUN_18012caa0`, `FUN_180128fb0`,
  `FUN_1800c4a10` (resto), `PushVideoFrameOffline`,
  `FUN_18012de20`/`FUN_18012df60`, objeto 0xd0 bytes em `+0x8a0`,
  enum `NV_ENC_CAPS` valor 30, tipos SEI 136/137/144/147. OTA
  offline só com decisão do Tonny.
- 2026-12-04 (vigésima rodada): Ghidra run CoreR20 (13 funções,
  1.529 linhas, projeto `ghidra_proj40`): handler SEI
  (`FUN_1800dfa50`, 2 slots por quadro × 32 quadros) e 1º slot da
  vtable do `NvDecoder` RESOLVIDO (`0x1800e0f60` =
  `HandleVideoSequence`, vtable de um único slot);
  `ReconfigureDecoder` (`FUN_1800e23b0`) por inteiro (portões de
  bit depth/croma/resolução, exceção VP9, retorno `+0x910`); push
  normal (`FUN_18012caa0`, sem cópia do quadro, descritor com
  contador global + timestamp QPC, erro novo −7381) e aplicar-no-nó
  (`FUN_180128fb0`, completa reconstrói a tabela do zero, eager
  load do frame-gen opcional); sonda `QuerySupportedVideoCodecs`
  por inteiro (H264-somente: GUID `{6BC82762-4E63-4CA4-AA85-
  1E50F321F6BF}`, `hevc=0, av1=0` sempre); pipeline offline por
  inteiro (`PushVideoFrameOffline`, roteador
  `HandleMediaIOVideoDataCallback`, `InitLocalProcessorOffline` —
  falha de vídeo fatal, falha de áudio só desvia); `12de20`/`12df60`
  por inteiro (liberar buffers retidos, segunda thread do grafo,
  mapa novo do bloco 0x2c0: ints +0x2a0/+0x2a4 do efeito 2);
  objeto 0xd0 bytes em `+0x8a0` RESOLVIDO como temporizador de
  ociosidade (30 s, `"Timeout. Idling camera effects down to save
  resources"`); `param_6` parcialmente resolvido (campo de 8 bytes
  do descritor, atravessa sem ser lido); enums conferidos no header
  do SDK 13 (`NV_ENC_CAPS` 30 = `ASYNC_ENCODE_SUPPORT`; SEI
  136/137/144/147). **Correção à 19 anotada no trecho antigo
  (§10.38 e §3.3.1 da 19): o 2 do parser não é `uReserved1[0]` —
  é o bit 1 do dword de flags no offset 20 do
  `CUVIDPARSERPARAMS`, e o flag `+0x90f` é sempre 0 nos dois call
  sites do construtor (espera de reconfiguração = código morto
  nesta build).** Nova seção §10.39. Contagem dos 8 originais sem
  mudança: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0
  desconhecidos. Abertos para a 21: `FUN_180115300`,
  `FUN_1800739e0`, `FUN_1800e5b30`, `FUN_1800df910`/`FUN_1800df960`,
  `FUN_18012e600`, `FUN_1800558f0`, `FUN_180016610`,
  `FUN_180122370`/`FUN_180122eb0`/`FUN_180128450`/`FUN_1801286a0`,
  `FUN_18007e120`/`FUN_18007d390`/`FUN_18007a670`,
  `FUN_1800739f0`, `FUN_180126460`/`FUN_180125970`/`FUN_180125550`;
  sentido do bit 1 do flags dword do parser; conteúdo de
  `raw_seqhdr_data[0..8]` para AV1; sentido exato do `param_6`;
  resto do mapa do bloco 0x2c0. OTA offline só com decisão do
  Tonny.
- 2026-12-04 (vigésima primeira rodada): Ghidra runs CoreR21 (15
  funções, 2.353 linhas, projeto `ghidra_proj41`) e CoreR21b (16
  funções, 2.582 linhas, projeto `ghidra_proj41b`): push offline
  (`FUN_180115300` = guarda-NULL + tail-jump para o
  `PushVideoFrame`) e ao vivo (`FUN_1800739e0` → `FUN_1800baae0`
  = `NvMxnCltMediaFileIO_ReceiveVideoPacket`); `param_6` =
  callback (sempre NULL nos chamadores observados) e `param_7` =
  input layer (0 = vídeo, 1 = fundo, outro = −40);
  `QueueManager::Push` (`FUN_180132ec0`, ring buffer: flag 0 =
  descarta-mais-antigo, flag 1 = espera até 300 ms, conversão
  BGRA→BGR); threads FG (`FUN_18012d360`, fila `+0x3b8`) e BG
  (`FUN_18012d180`, fila `+0x618`, sentinela/EOS);
  `FUN_18012e600` (idle-down = reconcile com lista vazia em modo
  override) e `FUN_180114280` (reinício do temporizador
  CONFIRMADO — cada quadro reinicia os 30 s);
  `FUN_1800e5b30` (wrapper do `nvEncGetEncodeCaps`, sonda pergunta
  `NV_ENC_CAPS_WIDTH_MAX` = 16 para o H264);
  `FUN_1800df910`/`FUN_1800df960` (fator de altura de croma / nº
  de planos de croma); grafo por inteiro (`FUN_180122eb0`
  desmonta, `FUN_180126460` inicializa — efeito desconhecido =
  erro fatal 2, modos fresh/incremental/resolution-retarget,
  `FUN_180125970` ativa o frame-gen com lazy load);
  `ProcessMediaFile` (`FUN_180039f20`, 11.236 bytes) por inteiro
  (portões de entrada, guarda de já-em-andamento, switch de ids
  de entrada — 5 = VSR com portão Ampere, 15 = strength +
  faceTracking, 20 = frame-gen com portão Ada —, passthrough do
  pipeline ao vivo, modelo + StartPipeline numa background
  thread); tensão 5 vs 21 (VSR) RESOLVIDA como duas numerações;
  invólucro `0x1800bc8e0` com papel resolvido e nome irresolvível
  (38 exports só por ordinal); mapas do `d4550` (7 mapas por
  swap-com-vazio, layout e destructors). **Correção à 20 anotada
  no trecho antigo (§10.39, §4.22, §7.22 e §3.2 da 20): o `+0x38`
  do decoder NÃO é "deinterlace" — é o nº de planos de croma
  (1 para 420/422, 2 para 444); o rótulo antigo era um palpite
  pelos valores 1/2 coincidirem com o enum
  `cudaVideoDeinterlaceMode`.** Nova seção §10.40. Contagem dos
  8 originais sem mudança: 3 resolvidos (1, 5 e 7), 5 parciais
  (2, 3, 4, 6 e 8), 0 desconhecidos. Abertos para a 22:
  `FUN_1800bca30`, `FUN_1800ba830`, `FUN_180123c50`,
  `FUN_1801286a0`, `FUN_180128420`, `FUN_18002a840` + mapa
  id→nome; call sites do `FUN_180114280`; 2º parâmetro fgx em
  `nó+0xe8`; chaves dos 5 mapas restantes; resto do mapa do
  bloco 0x2c0; sentido fino do `param_6`. OTA offline só com
  decisão do Tonny.
- 2026-12-04 (vigésima segunda rodada): Ghidra runs CoreR22 (9
  funções, 2.465 linhas, projeto `ghidra_proj42`) e CoreR22b (8
  funções, 1.183 linhas, projeto `ghidra_proj42b`): corpo ao vivo
  (`FUN_1800bca30` → `FUN_1800d4380` = `receiveVideoPacket`, com
  backpressure de 16 pacotes e erro −9112; `FUN_1800bd0d0` =
  busca de sessão por chave de 64 bits com hash FNV-1a) e
  StartPipeline (`FUN_1800ba830` =
  `NvMxnCltMediaFileIO_Initialize`, objeto de 0x130 bytes);
  **o tradutor `FUN_180123c50` e a tabela id→nome
  `FUN_18002a840` — os olhos são o id 8 (`CamEyecontact`), o
  efeito 15 é a vinheta (`CamVignette`)**; pop
  (`FUN_1801286a0` = "Process Next frame", com o medidor de
  latência de 110% com o código exato — limiar = orçamento ×
  1.1, evento 25, 1 vez por minuto — e o dequeue
  `FUN_1801322e0` com pacing de 95% do intervalo, clamp de
  50 ms e detecção de fora de ordem; `FUN_180144520` = rodar o
  grafo; `FUN_180122200` = fps como razão num/den); os 2 call
  sites do `FUN_180114280` são do áudio (thread `Run()`
  `FUN_1801092a0` e processador de quadro `FUN_18010b840`);
  frame-gen (`nó+0xe8` = `fgxModelType`, `FUN_180152f70` com 8
  parâmetros, sonda `FUN_18014dd90` cacheada); `FUN_1801209d0`
  = insert do `unordered_map` (nó 0x2d0, chave em `+0x10`);
  mapas do `d4550` (mapa `+0x148`/`+0x160` = efeitos de entrada,
  chave = id JSON); bloco 0x2c0 (`+0x2b8` = multiplier,
  `+0x2bc` = modelType do frame-gen). **Correções à 21
  anotadas nos trechos antigos (§10.40 e §3.5.1/§4 da 21): o
  efeito 15 é a vinheta, não os olhos (os olhos são o id 8);
  não existe mapa id→nome a popular (o nome vem do switch
  `2a840`); o case 5 do `123c50` é pulado, não fundido com o
  6.** Nova seção §10.41. Contagem dos 8 originais sem
  mudança: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e
  8), 0 desconhecidos. Abertos para a 23: `FUN_1801478c0`,
  `FUN_1800d6080`, `FUN_1800bdec0`, `FUN_1800cc710`/
  `FUN_1800ccc40`; campos do descritor de superfície do
  frame-gen; identidade fina do id 7; quem preenche o mapa
  `+0x148`/`+0x160`; motivo da supressão da vinheta; id 12
  rejeitado ao vivo; sentido fino do `param_6`. OTA offline só
  com decisão do Tonny.
- 2026-12-04 (rodada 23): 5 runs Ghidra (CoreR23, CoreR23b,
  CoreR23c, CoreR23d, CoreR23e — 30 funções, 6.394 linhas de
  descompilado): **processador de nó `FUN_1801478c0`** (a
  virtual `subNó+0x30` é onde o nó 7 dos olhos executa);
  **bindings do pós-processo `FUN_180147700`**; **segundo
  chamador `FUN_180144a90` + commit `FUN_180134830`**
  (portão `handle+0x1d0`, 3 superfícies resolvíveis, < 256
  bindings → `1562f0` vazio / `155db0` não-vazio);
  **strip down `FUN_1800d6080`** (flag `+0xb18` + broadcast
  em 14 condvars); **push no ring `FUN_1800bdec0`** (com
  cópia) + grow `c62f0`/`c6110` + pop `d2a40`;
  **encodeAudioPCM `FUN_1800cc710` / encodeVideo
  `FUN_1800ccc40`** (codec por `+0x40`, GUIDs NVENC
  confirmados, preset P4, rotação, OBU AV1);
  **descritor do frame-gen = `NvCVImage`** ([3]=pixelFormat
  default 7 BGRA, [4]=componentType default 1 U8, byte
  `+0x17`=`planar` (**CORREÇÃO da 26:** a 25 lia
  `reserved`; o `reserved` é `+0x1a`–`+0x1b`); `125b70`
  singleton, `125b10` seletor `handle+0x38`/`+0xb8`,
  `125970` eager load, `12d360` "FG Start Streaming",
  `125670` executor do pós-processo — não o preenchedor —,
  `121fd0` reset do pipeline); **id 7 =
  renomeação para o nó 5** (case idêntico ao 6) e **default
  12 do `126460`**; **reconcile `128fb0` / update-params
  `129510` / retarget `122460`** (modos fresh/incremental/
  resolution-retarget com as strings exatas);
  **SetEffectCombinations `12f330` / despachante `130100`
  / InitLocalProcessorOffline `33a40` (nome confirmado) /
  `7e120` / `7d390` / BackgroundSourceSwap `12b5b0` /
  teardown `122eb0` / `125550`**; **mapa `+0x148` sem
  produtor após 5 runs**. **Correções à 22 anotadas nos
  trechos antigos (§10.41, §3.5.2/§3.1.3/§3.5.1 da 22):
  `+0xa20`/`+0xa48` são rings, não mapas; `bdec0` é push de
  ring com cópia; call site `12bb32` está no `12b5b0`, não
  no `PushVideoFrame`; nome `InitLocalProcessorOffline`
  confirmado.** Nova seção §10.42. Contagem dos 8 originais
  sem mudança: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4,
  6 e 8), 0 desconhecidos. Abertos para a 24: vtable
  `subNó+0x30`; `1562f0`/`155db0`; `146e10`; `125bf0`/
  `125690`/`134a10`; quem preenche o mapa `+0x148`
  (`20e70`, `1154a0`, `115520`, `76430`, `77b30`); 3 mapas
  restantes; papel fino do nó 12; 4º argumento do `1209d0`;
  quem chama o `144a90`. OTA offline só com decisão do
  Tonny.
- 2026-12-04 (vigésima quarta rodada): **destinos do commit
  `1562f0`/`155db0` (portões de formato, erro −9; struct
  `nó+0x110` = `{modo 2 ou 7, bindings}`) / check global
  `146e10` (nó PP existe e tem sub-nós) / despachante-mestre
  `134470` (flags `+0x18`, bindings `+0x1b0`, destinos
  `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) / verificador
  `146e30` (decide incremental vs fresh) / `125bf0`
  (contexto do nó PP) / `125690` (despachante do frame-gen:
  pipeline vs `NvMaxineFrameGeneration`) / `134a10`
  (post-process-transfer) / quem chama o `144a90`
  (`125670`, guarda + tail-jump) / construtor fresh `146450`
  / inicializador de nó `1453e0` (cadeia `+0x50`/`+0x58`,
  buffer temporário `+0x20`) / finalizador `14d110` (tabela
  id→nome: 6 Denoising, 12 Transfer, 7 GazeRedirection, 1
  FACE_TRACK, 19 RELIGHTING, 0 GreenScreen, 2 NPP_BLUR;
  elo gaze↔facetrack via `14cad0`; máscara AIGS via slots 11
  e 12) / inicializador de sub-nó `144d80` (slot 2 =
  initialize com o caminho do modelo; gaze → `manager+0x949`)
  / `1206f0` (insert de descritores) / resets `1444e0`/
  `13c9c0` (slot 13) / vtable do sub-nó mapeada (slots 2, 6,
  11, 12, 13)**; **nó 12 = "Transfer"**; **os 4 "mapas" são
  rings**; **não existe 4º argumento do `1209d0`** (FNV-1a,
  14 call sites); **produtor do `+0x148` sem identificação
  após varredura global** (novo suspeito: cluster `13b4a0`).
  **Correções à 23 anotadas nos trechos antigos (§10.42,
  §3.3.3, §4 itens 6 e 9 da 23): `125670` não contém o corpo
  do `144a90`; retorno do `125bf0` é usado; 4º argumento do
  `1209d0` não existe; os 4 "mapas" são rings.** Nova seção
  §10.43. Contagem dos 8 originais sem mudança: 3 resolvidos
  (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
  Abertos para a 25: factory `135e30`; destinos do commit
  `155770`/`155a00`/`1560e0` e kernels de cópia; construtores
  `149230`/`14b770`; preenchedor do descritor `handle+0x38`;
  produtor do `+0x148`; `13c720` e os caminhos de modelo no
  manager; slots restantes da vtable. OTA offline só com
  decisão do Tonny.
- 2026-12-04 (vigésima quinta rodada): 7 runs do Ghidra
  (CoreR25–CoreR25g, 30 funções descompiladas). **O
  `135e30` NÃO é o factory — CORREÇÃO à 24: é o
  inicializador das camadas de saída** (`NvMaxine_NUM_LAYERS`
  = 4; formatos 2 e 5 do `NvCVImage_PixelFormat`); **o
  factory de verdade é o `13bbc0`** (12 nomes, com
  `GazeRedirection` → GazeWarp 0x1b0, `EyeSizeSensitivity`
  padrão 3, 68 landmarks); **o `13b4a0` NÃO é o produtor do
  `+0x148` — é o destrutor do `NvMaxineBlur`**; stubs
  `11d600`/`11d8e0`/`11d6f0`/`11d440` = API `NvCVImage` por
  delay-load; `13c720` = setar parâmetro string do sub-nó;
  **RTTI: 13 classes `NvMaxine*` e vtables completas
  (slots 0–14)**; os 3 destinos do commit (`155770`/
  `155a00`/`1560e0`) e os kernels como lançadores CUDA (o
  código de pixel é SASS); construtores incremental
  (`149230`) e retarget (`14b770`/`149c80` — só os nós
  "resolution-sensitive" são reinicializados); frame-gen
  (`153020` enfileirador, `151410` interpolador com fator
  2–4, `125690` despachante, trabalhadora `153310`); **os
  slots do GazeWarp lidos linha por linha** (`166f00` slot
  1, `1672a0` slot 2 com `UseCudaGraph = 0`, `167230` slot
  5, **`168a60` slot 6 por quadro — CORREÇÃO à 24: o corpo
  ESTÁ neste DLL**, não fora; mudar a sensibilidade exige
  recarregar o modelo); snapshot do grafo (`13fc00`/
  `13d790`, slot 7 = clone do FaceTrack). Contagem dos 8
  originais sem mudança: 3 resolvidos (1, 5 e 7), 5
  parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA25.md`;
  nova seção §10.44. Abertos para a 26: kernels CUDA
  restantes, nomes dos slots, produtor do `+0x148`,
  escritor dos caminhos de modelo, site do `handle+0x38`
  (`12d360`), enums `NvCVImage`, worker `153310`,
  landmarks para o GazeWarp. OTA offline só com decisão
  do Tonny.
- 2026-12-04 (vigésima sexta rodada): 5 runs do Ghidra
  (CoreR26, CoreR26b–e; 58 funções descompiladas). **Fatbin
  CUDA no DLL** (seções `.nv_fatb`/`.nvFatBi`, magic 5×) —
  o código de pixel dos kernels é SASS dentro do próprio
  DLL; **os 5 lançadores dos destinos do commit** e os 5
  helpers de lançamento (cadeia push → lançador → pop →
  `cudaLaunchKernel` → `cudaPeekAtLastError`, erro −1209);
  **enums `NvCVImage` confirmados no header público**
  (2 = A, 5 = BGR, 7 = BGRA; MemSpace 1 = GPU);
  **CORREÇÕES à 25:** `memSpace=1` é GPU (não CPU_PINNED),
  `+0x17` é `planar` (não `reserved`), os portões leem
  `numComponents`/`planar`/`gpuMem`/`pixelBytes`; **o
  objeto da sessão é o `mediafile_io::VIOPipeline`**
  (`bbce0` = make_shared, `be390` = construtor — o
  produtor ESTÁTICO do `+0x148`); **hipótese `7d800`
  refutada** — é o ResolutionRetarget ao vivo (3 caminhos,
  logs); **os nomes dos slots 1/3/4/7/8/9/10/11/12/13/14**
  (slot 3 do GazeWarp: EyeSizeSensitivity 2–6, `+0x1ac = 1`
  dispara o reload; slot 3 do Relighting carrega o HDRI);
  **o alimentador `12d360`** ("FG Start Streaming") monta
  o descritor por quadro; **o worker do frame-gen
  `153310`** (construtor + loop) e os helpers (`153ca0`,
  `150740`, `152800`, `14e590` — que liga o flag `+0x1c0`,
  `14df70`, `153760`/`1537f0`); **o buffer temporário do
  nó 7** (`14cad0`/`14d110`) — não há caminho de landmarks
  no cliente. Contagem dos 8 originais sem mudança: 3
  resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0
  desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA26.md`;
  nova seção §10.45. Abertos para a 27: slots 9 do Blur e
  do Upscaler, produtor dinâmico do `+0x148`, escritor dos
  caminhos de modelo, vtable do `VIOPipeline`, slots de
  kernel sem lançador, significado do slot 10, `14d110`,
  `153ab0`/`16610`, `1517c0`. OTA offline só com decisão
  do Tonny.
- 2026-12-04 (vigésima sétima rodada): 3 runs do Ghidra
  (CoreR27, CoreR27b–c; 16 funções descompiladas + a
  `92d0` lida no assembly). **Os 2 lançadores "sem dono"**
  (`157720` → `0x2c4d18`, 12 args, `compositeOverConstantGPU`;
  `157a80` → `0x2c4d20`, 9 args, `compositeOverZeroGPU`) —
  array de kernels completo (11/11)
  **[CORREÇÃO (rodada 28, §3.5): o array tem 15 slots
  (`0x2c4d00`–`0x2c4d70`), não 11 — e os lançadores SÃO
  chamados por `call` direto.]**; **o registrador
  `1567e0`** (15 kernels com os nomes mangled do fatbin) e
  **os modos 2/7 = Multiply/DarkenAlpha**; **o slot 10 =
  "resolution-sensitive"** (call sites `14a35a`/`14b095` no
  `149c80`, logs `"Initializing post-process node after
  output retarget"` / `"Reinitializing resolution-sensitive
  node after output retarget | preset="`) — só o GazeWarp
  retorna 1; **os slots 9 do Blur (`15bb40`) e do Upscaler
  (`15dc60`)** (Blur: 7 Deallocs + destrói o handle `+0x138`
  via `19d250`); **CORREÇÃO à 26: a vtable do `VIOPipeline`
  tem só 4 slots** (`_Destroy`, `_Delete`, deleting dtor,
  `_Get_deleter` = NULL — os "slots 4/7/13/16/20" eram os
  COLs das vtables vizinhas: `Concurrency::invalid_operation`
  e `Concurrency::details::_DefaultPPLTaskScheduler`); **o
  `14d110` por inteiro** (tabela id→nome de 7 entradas;
  fiação por máscara AIGS; `14cad0` para o nó 6 E o nó 7);
  **o snapshot `13fc00`** (clona o FaceTrack, insere chave
  1 no mapa `VIOPipeline+0x1d0`, retorna 7) **e o insert
  genérico `13d1a0`** (FNV-1a; 3 call sites, nenhum no mapa
  `+0x130` — o produtor do `+0x148` continua sem
  identificação; os leitores buscam a chave 5 = VSR);
  **o `CreateHandle` `ba210`** (único chamador do `bbce0`;
  cadeia de criação fechada — nenhum dos três seta
  `VIOPipeline+0x58`, então o escritor dos caminhos de
  modelo vive fora do DLL); **o `153ab0`** (limpeza da fila)
  **e o `1517c0`** (eager load do frame-gen, −7 sem
  dimensões). Contagem dos 8 originais sem mudança: 3
  resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0
  desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA27.md`;
  nova seção §10.46. Abertos para a 28: os gêmeos
  `140670`/`141280`, o `13d470`, o `156540`/`156660`, o
  `155730`, os kernels `157fa0`/`157e80`, o `13c9c0`/`146f0`,
  o `128fb0`. OTA offline só com decisão do Tonny.
- 2026-12-04 (vigésima oitava rodada): os gêmeos `140670`/`141280`
  (get-or-create de nó de camada, descartados como produtores do
  `+0x148`), o `13d470` (insert do `std::set`), a conversão de cor
  (`156540`/`156660`, o blur em espaço pré-multiplicado), o `155730`
  (inicializador estático C++ rodado pelo CRT no carregamento do DLL),
  os 15 kernels fechados (correções à 27: array com 15 slots, lançadores
  chamados por `call` direto, 4 sem chamador = código morto), o
  `13c9c0`/`146f0` (reset e append de vetor), o `128fb0`
  (`EffectCombinationUpdate`) por inteiro com o produtor do `+0x148`
  resolvido (o `76000`), e a CoreR28c (10 funções de apoio). Correção
  de registro: a 27 afirmou ter atualizado os mestres, mas as seções
  §10.46/§4.29/§7.29 não existiam — fechadas durante a 28. Contagem
  sem mudança: 3 resolvidos, 5 parciais, 0 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA28.md`; nova seção
  §10.47. Abertos para a 29: o `171f60`, o `143190` por inteiro e o id
  13, o `143cc0`, o `125970`/`134290`/`122eb0`, os slots 6 do Resize e
  do AIGS. OTA offline só com decisão do Tonny.
- 2026-12-04 (vigésima nona rodada): o `171f60` (blur separável em
  2 direções com intermediário transposto, 4 lançamentos por quadro,
  os 2 call sites são ramos alternativos pelo flag `+0x440`), o
  `143190` por inteiro (9 buscas FNV-1a verificadas, ordem fixa de
  criação, o id 13 é o segundo Transfer — item 30 resolvido), o
  `143cc0` por inteiro (desanexador: sync do stream, mutex, reset +
  slot 5 por sub-nó, destrói o stream) com correção à 28 (o 2º
  `13c9c0` é do `143f00`, não do `143cc0`), o `125970`/`134290`/
  `122eb0` (os dois fins do `128fb0`, idênticos aos da 21), os 4
  outros call sites do `76000` conferidos, e os slots 6 do Resize
  (`15a790`, ROI/letterbox/despacho por formato) e do AIGS
  (`159af0`, portões e bind once). A run CoreR29 já estava em
  andamento (agente-irmão) e foi reutilizada; o rascunho do
  relatório foi completado. Contagem sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA29.md`; nova seção
  §10.48. Abertos para a 30: os inicializadores `171ed0`/`172510`;
  o `13f270` por inteiro; o `143f00` no Ghidra e o `13d560`; os
  flags `+0x440` e `+0x190`; as funções `121fd0`, `133d70`,
  `12df60`, `12fc90`; o `121000`. OTA offline só com decisão do
  Tonny.

- 2026-12-04 (trigésima rodada): os inicializadores `171ed0`/`172510`
  **com CORREÇÃO à 29:** cada um registra UM kernel só (`172370`
  fastBlur; `172810` vinheta DarkenAlpha `OptEllParaboloidSeg`) — os
  outros 5 lançadores são lazy-init na primeira chamada; o `13f270`
  por inteiro (destrutor do manager: set → holders → mapa →
  `shared_ptr` → set/mapa → 2 mutexes); o `143f00` no Ghidra (log
  `"[OFEFCT] <verbo> post-process node: <nome>"`, verbos
  `Clearing`/`Removed`/`Discarding`); o `13d560` (guarda de mutex com
  `WaitForSingleObject` 5.000 ms e exceção); os flags `+0x440` (Blur)
  e `+0x190` (AIGS) — seta o slot 12 via `14d110` (`dl = 1`), limpa
  o slot 13 via o reset `13c9c0`, sem limpeza por quadro; as 4
  funções chamadoras (`121fd0` reset do retarget, `133d70` destrutor
  do compositor, `12df60` BG Stop, `12fc90` Stop mestre FG+BG); o
  `121000` por inteiro (find FNV-1a do mapa_2). Contagem sem mudança:
  3 resolvidos, 5 parciais, 0 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA30.md`; nova seção
  §10.49. Abertos para a 31: os 4 call sites do slot 12 fora do
  `14d110`; os campos `+0x2a0`/`+0x2a4` do Blur; o `13f3f0`; o 3º
  argumento do `11e450("SrcImage0")`; o chamador do `133d70`; o
  `13cde0`; o registrador `ece10`. OTA offline só com decisão do
  Tonny.

- 2026-12-04 (trigésima primeira rodada): os 4 call sites do slot
  12 fora do `14d110` **com CORREÇÃO à 30** (só os 4 do `14d110`
  são o slot 12 dos efeitos; os outros 4 são offsets `0x60` de
  outras vtables — enumerador MF, fonte MF, captura VIDSRC — ou
  um campo de função no resampler de áudio; o `0dac30` lê a
  duração do arquivo via `IMFSourceReader::GetPresentationAttribute`
  com `MF_PD_DURATION`); os campos `+0x2a0`/`+0x2a4` do registro
  0x2c0 — registro genérico por tipo, Blur = fps num/den,
  SuperResolution = int sem nome + força do VSR (float, padrão
  0,5, validador `170ab0`); o `13f3f0` (logador de erro NvCV);
  Src ← `+0x50`, Dst ← `+0x58` do AIGS (correção ao endereço
  citado na 30); o `133d70` só via thunk `2277c0` no `atexit`
  (compositor singleton global); a cadeia `115280` → `115130` →
  `12fc90` (destruidor/destrutor da sessão, `terminate()` se as
  threads não pararam); o `13cde0` (slot 12 do Relighting, `xchg`
  atômico em `+0x260`); o registrador `ece10` (49 kernels YUV→RGB
  + 3 constantes). **Correção: o `1b39a4` é o guarda CRT
  `_Init_thread_header` (104 B), não o resolvedor** — anotada na
  §3.7 da 30 e na §3.7 da 31. Método novo: COLs RTTI guardam
  RVA32 (`COL+12` → TypeDescriptor, nome em `+16`) — verificado
  em GazeWarp, Relighting e SuperResolution (vtable `0x180247a78`).
  Relatório escrito por dois agentes em paralelo e fundido numa só
  versão consolidada. Contagem sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA31.md`; nova seção
  §10.50. Abertos para a 32: o par do Blur (`13cc50`/`13ca80`); o
  int do SuperRes (`+0x188`); o `+0x58` do AIGS; as 4 chamadoras
  do `115280` e quem salta para o thunk `0x18021b4a0`; confirmar o
  IID `{279A808D...}` no `mfobjects.idl`; o stub `11e510`. OTA
  offline só com decisão do Tonny.

- **2026-12-04 — Rodada 32:** par do Blur `13cc50`/`13ca80`
  (força float com sentinela −1,0 → padrão 0,5, raio =
  força×14+1 em `+0x130`, força em `+0x134`); int do SuperRes
  `+0x188` = nível de qualidade do VSR (log no slot 6
  `16f5e0`); slots 1/2 do SuperRes; slot 11 do AIGS
  (`+0x188` = ponteiro da imagem em cache); `+0x58` do AIGS
  = Dst, `+0x50` = Src — quem escreve o `+0x58` continua
  aberto (não é o slot 2 nem o executor `1478c0`); 4
  chamadoras do `115280` (`76d80`, `774e0`, `7a790`,
  `7e120`) com os nomes de 2º nível abertos; tabela de 48
  thunks em `.rdata` (VA `0x1802867d5`), não é CFG; stub
  `11e510` = `NvVFX_SetObject`; IID `{279A808D...}` =
  `IID_IMFMediaSource` (no `mfidl.idl`); `{6C990D33...}` =
  `MF_PD_DURATION` (confirmação independente da 31); par do
  AIGS `13cc40`/`13ca70` = byte "Mode" do GreenScreen; slot 2
  do AIGS `158620` por inteiro (criar → ModelDir → Mode →
  CudaGraph 0 → stream → Load → estado realocado).
  CORREÇÃO à §3.5 item 4 da 31: quarteto da entrada em
  `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4` (o `+0x280..+0x28c` é
  o destino no pipeline). Ghidra CoreR32 11/11 (2.217
  linhas) + CoreR32b 1/5 (4× "NO FUNCTION AT"). Contagem sem
  mudança: 3 resolvidos, 5 parciais, 0 desconhecidos.
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md`;
  nova seção §10.51. Abertos para a 33: quem escreve o `+0x58`
  do AIGS; os nomes das 4 chamadoras do `115280`; a identidade
  da tabela de 48 registros em `.rdata`; a semântica do "Mode";
  os nomes dos stubs lazy. OTA offline só com decisão do Tonny.

  §10.52. Rodada 33 (2026-12-04). Itens 59–72 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **Quem escreve `+0x58` (Dst) e `+0x50` (Src) dos nós: `FUN_180149c80`**
    (reconciliador por nó do retarget de resolução, relido da rodada 25).
    Com bindings: para cada nó, a entrada de 0x18 bytes do vetor
    `param_2[0x15]..param_2[0x16]` dá Src em [0] e Dst em [1]
    (`nó+0x50 = entrada[0]`, `nó+0x58 = entrada[1]`); depois o slot 10
    (sensível à resolução) decide recriar. Sem bindings: `nó+0x50 = 0`;
    `nó+0x58 = param_2[0x14]` (saída do grafo retido) se for o último
    nó, senão `param_2 + 0x20` (imagem embutida no grafo retido).
    Negativas rechecadas: slot 2 do AIGS (`158620`), executor `1478c0`,
    roteador `144d80`, alimentador `12d360`, frame-gen `153020`/`151410`,
    `13c720`, `14c1b0`, fresh `146450`, incremental `149230` — nenhum
    escreve `+0x50`/`+0x58`. Os Runs só LÊEM (GazeWarp `168a60`,
    AIGS slot 6 `159af0` → `NvVFX_SetImage("DstImage0"/"SrcImage0")`).
    **Pendente (P1):** os PRIMEIROS valores de Src/Dst no fresh e no
    incremental — candidatos `14b770`/`126460` ou factory `13bbc0` +
    `140410` (o factory só zera `+0x58`). **[Resolvido na 34:
    os primeiros valores são ZERO na criação (`13ed00` zera o
    holder); os primeiros valores reais chegam via `149c80` a partir
    das entradas de binding do vetor do singleton TLS
    (`125b70()+0x1b0`). Ver §10.53.]** **[Correção C6, rodada 35: o
    layout da binding não é `[Src][Dst][flag][id]` — ver §10.54.]**
  - **Correção C1 — tabela de thunks:** não são 48 registros, são **47**
    (`0x2e` + RVA32) em 4 grupos; início real VA **0x1802865d5**
    (offset 0x2851d5), não 0x1802867d5; o thunk `0x21b4a0` está no
    grupo 3, não no índice 36. Grupos: 15 (0x21b280–0x21b440, lê
    `[rdx+0x50]`), 19 (0x21b610–0x21b850, `[rdx+0x20]`), 3
    (0x21b480–0x21b4a0, `[rdx+0x30]`), 10 (0x21b4b0–0x21b5d0,
    `[rdx+0x30]`). Molde: `mov disp(%rdx),%rcx; add $imm,%rcx; jmp`;
    ajustes 0xa0–0x3d0 = offsets de sub-objetos (0x1d8 = Mode do AIGS,
    0x1e0 = estado do AIGS). **Nada no DLL referencia a tabela**
    (0 ocorrências de RVA32/VA64/LEA/imediato; só referências internas
    entre os grupos). Não é CFG (GUARD_CF desligado). Identidade
    oficial pendente (P3). **[CORREÇÃO C4, rodada 34: são 48
    registros, não 47 — as corridas são 15+19+14; a 3ª corrida tem
    14 registros (não 3+10), e a 33 perdeu o registro com RVA
    0x2177b0 em 0x285464. A rodada 32 estava certa. Ver §10.53.]**
  - **Correção C2 — dígito faltando:** os 4 endereços do ângulo 2
    foram escritos com 8 dígitos (`0x18024290`) em vez de 9
    (`0x180024290`); a VA de 8 dígitos fica abaixo da base
    (0x180000000) — por isso o Ghidra da 32 falhou nos 4. Mesma
    armadilha no `1e0bd0` (certo: `0x1801e0bd0`, não
    `0x18001e0bd0`).
  - **Stubs lazy — 9/9 nomeados** (primeiro `lea` de string após o
    início do stub, tabela em 0x180244890–0x180244ac0, 28 nomes):
    **[CORREÇÃO C5, rodada 34: a tabela tem 26 nomes, não 28.]**
    `11dc30` = `NvVFX_AllocateState`, `11dce0` = `NvVFX_CreateEffect`,
    `11ded0` = `NvVFX_DeallocateState`, `11e170` = `NvVFX_Load`,
    `11e220` = `NvVFX_Run`, `11e2d0` = `NvVFX_SetCudaStream`,
    `11e390` = `NvVFX_SetF32`, `11e690` = `NvVFX_SetString`,
    `11e750` = `NvVFX_SetU32` (mais `11e450` = `NvVFX_SetImage`,
    `11e510` = `NvVFX_SetObject`, da 32). Correção: `11dc30` não é
    "getter de estado", é `AllocateState`. Bônus: há mais stubs entre
    os 11 (`CudaStreamCreate`, `CudaStreamDestroy`, `DestroyEffect`,
    `GetU32`, `GetVersion`, `SetStateObjectHandleArray`) — inventário
    completo pendente (P5b).
  - **"Mode" do GreenScreen [NET]: 0 = Quality (padrão), 1 = Performance**
    (VFX SDK User Guide 1.3.0; nas 4 variantes, 0/1 = cadeira como
    foreground, 2/3 = cadeira como background). O cliente só passa 0/1
    (`11e750(handle, "Mode", byte+0x1d8 != 0)` = `NvVFX_SetU32`) —
    Mode 2/3 inalcançáveis. Quem escreve `registro+1` pendente (P4b).
    Bônus [NET]: modos do VSR (Standard 0–4, Denoise 8–11, Deblur
    12–15, High-Bitrate 16–19, Streaming 21/23) dão o sentido do
    "QualityLevel" `+0x188` do SuperRes.
  - **Ângulo 2 — as 4 chamadoras (Ghidra CoreR33b, 4/4, 712 linhas):**
    `24290` = **destruidor do singleton** (objeto de `2e520()`):
    libera `+0x30a0`/`+0x2f10`, trava `+0xf070`, destrói vetores
    `+0x3020`/`+0x3030`/`+0x3028`, dá `join` em 2 threads
    (`+0xf538`/`+0xf540`, `+0xf578`/`+0xf580`), põe
    `+0xf589 = 1` (cancelamento), destrói a sessão via
    `774e0(+0x2668)`; alcançado pelo thunk `0x1802269d0`
    (`lea 0x1802b2f70,%rcx; jmp 24290`, molde `atexit`).
    `278c0` = **rollback do `InitLocalProcessorOffline`**: loga
    `"InitLocalProcessorOffline: <etapa> failed: <código>"`, teardown
    (`1e0bd0` → `7a790` → `7a670` → `737a0` → zera `+0xf568` →
    `3e180` → limpa `+0xf572`–`+0xf575`), loga `"rollback complete --
    in-progress flag cleared"`; chamado 3× pelo `33a40` com
    `"initVideoProcessorOffline"`, `"StartPipeline"`,
    `"cancelled before StartPipeline"`. `45ef0` (85 B) =
    **parar o stream de fundo**: trava `+0x2ba8`, retorna
    `1e0bd0(+0x2b48)`; chamado pelo `5fdf0`, que loga
    `"Failed to stop BG stream"` se != 0. `33a40` =
    **`InitLocalProcessorOffline`** (nome da 21, re-provado):
    vídeo (`20e70` + `7e120`, mede ms, log com N efeitos; falha →
    rollback + erro `"Media file processing - offline v..."` via
    `43280`), áudio (`20c50` + `7d390`; falha → passthrough,
    `+0xf571 = 1`), pipeline (`739f0`; falha → rollback
    `"StartPipeline"`; OK → `"Offline mode init time: <X>ms
    (videoInit=<Y>ms audioInit=<Z>ms startPipeline=<W>ms)"`).
  - **Correção C3 à 32:** o 2º chamador do `7a790` é o
    **`FUN_180045f50` (1.564 B)**, não o `45ef0` (85 B); e o
    `33a40` já tinha nome confirmado desde a 21. `45f50` =
    **`StopProcessMediaFile`** (nome pelos logs): cancela
    (`+0xf589 = 1`), `join` na thread, `73a90` (StopPipeline),
    `73880`/`73860` (status/stats), mesmo teardown do rollback
    (`1e0bd0(+0x2d08)` → `7a790` no site 0x180046347 → `7a670` →
    `737a0` → zera `+0xf568` → `3e180` → limpa flags), callback
    `42c00` (sucesso) ou erro `"Media file processing - stop
    pip..."` via `43280`; sem pipeline → log no-op, retorno
    0xffffdc6f (−9025). `5fdf0` (1.644 B) = aplicador da
    configuração de fundo (`"CamBkgreplace"`, via `88c80`/`5a640`).
    `1e0bd0` = **parar-e-limpar o holder com mutex**: trava
    `(holder+8)`, se `*holder != NULL` e `+0x78 == 0` → método
    virtual slot 7 (`*(rax+0x38)`), `1df580(obj, 1)`, zera
    `*holder`; holders: `+0x2b48` (fundo) e `+0x2d08` (pipeline).
    Nenhuma das 4 está em vtable (0 referências de 8 bytes).
  - **Mapa do singleton (objeto de `2e520()`):** `+0x2660` =
    processador, `+0x2668` = dono da sessão, `+0x2b48`/`+0x2ba8` =
    holder do BG + mutex, `+0x2d08` = holder da pipeline,
    `+0xf568` = ponteiro de estado, `+0xf570` = vídeo com efeitos,
    `+0xf571` = áudio com efeitos, `+0xf572`–`+0xf575` = flags de
    progresso, `+0xf588` = em progresso, `+0xf589` = cancelamento,
    `+0xf58c` = último erro (int, atômico). Pensamento do
    programador: **destruir = primeiro cancelar, depois esperar,
    depois liberar**; rollback e stop repetem a mesma sequência
    canônica de teardown.
  - **Ferramentas (lições da 33):** `analyzeHeadless` não cria o
    diretório do projeto (`mkdir -p` antes); `-import` falha se o
    programa já está no projeto (usar `-process NvBroadcastCore.dll`);
    `createFunction(Address)` não existe no Ghidra 12.2 (usar
    `createFunction(addr, "FUN_" + addr)`); `objdump
    --start-address` não funciona em PE (usar o `core_dis.txt`).
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA33.md`;
  nova seção §10.52. Abertos para a 34: P1 (primeiros Src/Dst),
  P2 (`1e0bd0` + slot 7), P3 (tabela de 47), P4b (`registro+1`),
  P5b (stubs lazy completos), P6 (`43280`/`42c00`, `atexit` do
  `24290`). OTA offline só com decisão do Tonny.

  §10.53. Rodada 34 (2026-12-04). Itens 73–88 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P1 — primeiros valores de Src/Dst: ZERO na criação.** `13ed00`
    (construtor do holder de 0x148 bytes) zera tudo, incluindo
    `+0x50`/`+0x58`, e põe `+0x144 = 0x16` (22). `141e80` (construtor
    do grafo: aloca via `13ed00`, cria sub-nós via `140410` =
    factory `13bbc0` + slot 1, guarda o descritor de output-layer em
    `+0xa0`, copia campos para `+0x128`/`+0x130`/`+0x138`) e
    `140410` não escrevem `+0x50`/`+0x58`. Os primeiros valores REAIS
    chegam via `149c80` (retarget), das entradas de binding (0x18
    bytes: Src, Dst, flag, id em +0x14) do vetor copiado em `126460`
    de `*(125b70()+0x1b0)` (singleton TLS).
    **[Correção C6, rodada 35: o layout da binding acima estava
    errado — o correto é `[kind dword @+0][não escrito @+4][imagem
    @+8][flag byte @+0x10][padding @+0x11][id dword @+0x14]`
    (provado pelo assembly do `137460`); +0x00 não é um ponteiro Src.
    A leitura do loop COM bindings do `149c80` fica em dúvida — ver
    §10.54.]**
  - **Cadeia de criação (`140670`/`141280`/`142050`/`147f70`):**
    `140670` (output-layer): guarda `*(param_6+8)==0` → -1 "Invalid
    output layer used for creating node graph buffers"; hash FNV-1a
    do effectId; miss → `142050` → `141e80`, escreve effectId em
    `nó+0x144`, insere nos mapas +0xb8/+0xf8, log "Created"; hit →
    rebind `147f70`. `141280` (gêmeo, blend-layer): guarda "Invalid
    blend layer used for creating node graph buffers", `param_6` =
    entrada de binding. `142050`: guarda "Invalid output layer used
    for node graph", delega a `141e80`. `147f70` (rebind): compara o
    descritor em cache campo a campo, `*(nó+0xa0) = novoDesc`,
    `*(nó+0x140)` = flag suja, log "Rebound" via `1472c0`.
  - **`143190` (montador):** ordem fixa Denoising (6) → Gaze (7) +
    FaceTrack (1) → 0 → 12 → 13 → NPP_BLUR (2) → Vignette (17, via
    `141280` com entrada de binding) → 19; `*(manager+0x108) =
    contagem+1`. `146450` (fresh) e `14b770` (retarget) só ITERAM a
    lista em `manager+0xc0` — não a constroem.
  - **`128fb0` = "EffectCombinationUpdate":** log "begin | count=N
    effects=", limpa o mapa de entrada (`7d0c0`, `pipeline+0x130`),
    insere cada descritor 0x2c0 via `76000` (chave = 1º dword = id
    do efeito), chama `126460`, termina com `23170`.
  - **`133b20` (construtor do TLS, CoreR34):** 5× `NvCVImage_InitView`
    (`11d440`) em `+0x38`/`+0x78`/`+0xb8`/`+0xf8`/`+0x168`, 3 mutexes
    em `+0x1e0`/`+0x230`/`+0x280`, vetor `+0x0` com 4 entradas de 16
    bytes (via `133980`); o vetor de bindings `+0x1b0` nasce VAZIO.
    **P1b (resta):** quem preenche `+0x1b0` — candidatos `1376b0`,
    `135e30`, `137460`.
  - **`1e0bd0` descompilado (CoreR34, EXIT=0):** confirma o assembly
    da 33 — trava `(holder+8)`, se `*holder != NULL` e byte
    `+0x78 != 0` → método virtual slot 7 (`*(vtable+0x38)`, sem
    args), `1df580(obj, 1)`, retorno `(código>>31) & ~0xcb`
    (`0xffffff34` se negativo, senão 0), zera `*holder`, destrava.
    **P2b (resta):** o nome do método do slot 7 (candidato `Stop()`)
    e quem escreve os holders `+0x2b48`/`+0x2d08`.
  - **Correção C4 — tabela de thunks: são 48 registros, não 47.**
    Análise de fase: só offsets ≡ 0x2851d5 (mod 5) dão RVAs de thunk
    válidos; corridas 15 @0x2851d5 (0x21b280..0x21b440), 19 @0x285261
    (0x21b610..0x21b850), **14 @0x285455 (0x21b480..0x21b5d0)** — a
    33 dividiu a 3ª em 3+10 e perdeu o registro RVA 0x2177b0 em
    0x285464. A leitura `[RVA32][0x2e]` está refutada (o último RVA
    dela na corrida 1, 0x21b430, cai dentro do thunk em 0x21b420).
    A rodada 32 estava certa. Thunks decodificados (30+): molde
    `mov slot(%rdx),%rcx; add $imm,%rcx; jmp <método>`; destinos =
    poucos métodos compartilhados (0x259d0, 0xc840, 0x23000, 0x22ee0,
    0x6280, 0x76e40, 0x76d80, 0x115280, 0x23170, 0x250e0, 0x25080,
    0x24e10, 0x22530, 0x25a00). O padrão é saída padrão do MSVC —
    mesma tabela + mesmo molde em NVPrxy64.dll (19 corridas),
    NvBroadcastMCP.exe (5), NvVirtualCameraFilter_x64.dll (8),
    opencv (672), dxil, NVI2 — não é específico da NVIDIA, não é
    CFG, nada no DLL referencia a tabela. **P3 (resta):** o nome
    oficial da tabela e o significado do byte `0x2e` (46) — nenhum
    documento público do MSVC nomeia uma tabela de 5 bytes.
  - **Correção C5 — stubs lazy: 26 nomes, não 28.** Inventário
    completo (script `stubs.py`: tabela de strings + `lea` no
    `core_dis.txt` + função envolvente via pdata): NvCVImage (9) —
    `11d440` Alloc, `11d530` Composite, `11d600` Create, `11d6f0`
    Dealloc, `11d780` Destroy, `11d810` InitView, `11d8e0` Realloc,
    `11d9d0` Transfer, `11daa0` TransferRect; NvVFX (17) —
    `11dc30` AllocateState, `11dce0` CreateEffect, `11dd90`
    CudaStreamCreate, `11de30` CudaStreamDestroy, `11ded0`
    DeallocateState, `11df80` DestroyEffect, `11e010` GetU32,
    `11e0d0` GetVersion, `11e170` Load, `11e220` Run, `11e2d0`
    SetCudaStream, `11e390` SetF32, `11e450` SetImage, `11e510`
    SetObject, `11e5d0` SetStateObjectHandleArray, `11e690`
    SetString, `11e750` SetU32. Bloco contíguo
    0x18011d440–0x18011e750; cada stub resolve via `11cac0`
    (`GetProcAddress`) e guarda o ponteiro (padrão singleton TLS).
  - **P6 — callbacks de telemetria (CoreR34):** `43280` =
    "reportError" (só se `*código != 0`, severidade 1, mensagem de
    `param_3`, copia os vetores de contexto `+0xfa40`/`+0xfa58`,
    lambda 66283bafc5777ad3726618aaa759d8c1 → `41b30`).
    `42c00` = "reportCompletion" (código 0 = sucesso, severidade 2
    ou 0; senão "Media file processing - run failed" via `55d30`,
    anexa stats de vídeo `+0x10` e áudio `+0x18` via `2c090`, lê 4
    strings de caminho `+0xfa70`/`+0xfa90`/`+0xfab0`/`+0xfad0` + 1
    string `+0xfaf0` quando `+0xfb10` setado, lambda
    0a55d37545266335238dac53fc468d8b → mesmo `41b30`). Campos de
    telemetria do singleton mapeados (`+0xfa40`–`+0xfb10`).
    **P6b (resta):** confirmar o registro `atexit` do destruidor
    `24290` e os nomes dos eventos das lambdas.
  - **P4b — "Mode" no mecanismo:** os slots 3/4 são chamados pelo
    aplicador de presets `14c1b0` com registro = entrada-do-preset
    +0x18 (Mode = entrada+0x19, força = entrada+0x1c float); o
    roteador `144d80` NÃO toca no Mode — despacha pelo nome do nó e
    aplica parâmetros nomeados via `13c720` ("GreenScreen" ←
    preset+0x22d, Relighting ← +0xf61), depois chama o slot 2 com
    (nó, stream, string-do-preset). O `1206f0` (CoreR34b) é só o
    insert/find genérico do unordered_map (FNV-1a, nós 0x28, valor
    0x18). O loop sem bindings do `149c80` encadeia Src/Dst
    (`nó[i].Src = nó[i-1].Dst`, primeiro Src = 0) e chama slots
    9/10/5/1 + roteador. **P4c (resta):** qual byte do descritor
    0x2c0 alimenta a `entrada+0x19` na classificação do `126460`.
  - **CoreR34b — `137880`/`137990`/`133980`:** `137880` = reset do
    TLS (desaloca imagens do vetor `+0x0`, limpa bitset, chama
    `1376b0`); `137990` = setter de faixa de bitset; `133980` =
    crescimento do vetor `+0x0`. Nenhuma preenche `+0x1b0`.
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA34.md`;
  nova seção §10.53. Abertos para a 35: P1b (quem preenche
  `+0x1b0` — `1376b0`/`135e30`/`137460`), P4c (byte de origem do
  "Mode" — `param_3` do `14c1b0` + ramificação do GreenScreen no
  `126460`), P2b (nome do slot 7 + escritores dos holders), P3
  (nome oficial da tabela de 48), P6b (`atexit` do `24290` + nomes
  dos eventos). OTA offline só com decisão do Tonny.

- 2026-12-04 (trigésima quinta rodada): itens 89–102 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos). P1b resolvido: o `137460` preenche o vetor de bindings
  `+0x1b0` (único chamador: `126460`, só com vetor classificado não-vazio
  e `grafo+0x108 == 0`); `1376b0` = o limpador; `135e30` = inicializador
  das output layers. Entrada de classificação `[7, 1, 2, 1, 0x11]`
  (GreenScreen, máscara alfa A/U8); só o ramo 0x11 alimenta o vetor
  classificado. Correção C6: o layout da binding da rodada 34 estava
  errado — o correto é `[kind @+0][não escrito @+4][imagem @+8][flag byte
  @+0x10][padding @+0x11][id @+0x14]`; a leitura do loop COM bindings do
  `149c80` fica em dúvida. P4c parcial: `14c1b0` (registro = entrada+0x18,
  Mode = +0x19, strength = +0x1c, coleção = `grafo+0x60`); `14ced0`/
  `14cf40` (sincronizador CUDA, string `"cudaStreamSynchronize"`)/`1389b0`
  não escrevem a coleção. P2b parcial: escritores diretos dos holders
  `+0x2b48`/`+0x2d08` só o construtor `0x18007fce0`; +0x2b48 parece um
  mutex (LockCount=-1). P3 parcial: cada corrida da tabela de 48 é
  precedida por um registro `[0x36][RVA]`; o nome oficial continua sem
  fonte pública. P6b parcial: `24290` = destruidor completo do singleton
  offline (join das 2 threads, flag `+0xf589`, telemetria `+0xfa40`/
  `+0xfa58`/`+0xfa70`, destruidor virtual em `+0xf7a0`); atexit e nomes
  dos eventos dos lambdas continuam pendentes. Adendo: a run de
  rótulos do Ghidra NÃO rotulou a tabela de 48, mas RESOLVEU o
  `atexit` do `24290` (thunk `0x1802269d0` → `_register_onexit_function`
  / `_crt_atexit`; 5 cópias inline do init de magic static, registro
  uma só vez) — item 102.

  §10.54. Rodada 35 (2026-12-04). Itens 89–102 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P1b — RESOLVIDO: quem preenche o vetor de bindings `+0x1b0`
    é o `137460`.** Descompilado na run CoreR35 (`decompiled_r35.txt`,
    linhas 562–650), EXIT=0. Único preenchedor: chamado de UM só
    lugar, o `126460` (`0x180126f03`), só quando o vetor classificado
    NÃO está vazio **e** `*(grafo+0x108) == 0` (grafo novo). Quando o
    vetor classificado está vazio, o `126460` chama o `1376b0`
    (limpar). O `137460`: limpa primeiro via `1376b0`; exige largura
    e altura do TLS (`+0x38`/`+0x3c`) não-nulas, senão retorna 2;
    para cada entrada de 0x14 bytes do vetor classificado, valida o
    1º dword (**2 ou 7**; se 7, exige `entrada+8 == 2` e
    `entrada+0xc == 1`, senão limpa e retorna 2), aloca 0x40 bytes e
    inicializa com `NvCVImage_Alloc` (`11d440`) com `(largura, altura,
    entrada+8, entrada+0xc, 0, 1, 1)`, e anexa uma entrada de 0x18
    bytes ao vetor (cresce com `11e8d0` se preciso). Retorna 0.
  - **Entrada de classificação (0x14 bytes) — provada pelo assembly
    do ramo 0x11 no `126460` (`0x1801269d0`–`0x180126a1e`):** `[kind
    @+0][byte 1 @+4][formato @+8][tipo @+0xc][id @+0x10]`. GreenScreen
    = `[7, 1, 2, 1, 0x11]` (formato 2 = A, tipo 1 = U8 — a imagem de
    binding do GreenScreen é uma máscara **alfa (A/U8)** com a
    largura/altura do TLS). **Só o ramo 0x11 alimenta o vetor
    classificado** — o único `addq $0x14,0x48(%rsp)` em todo o
    `126460` está no ramo 0x11 (`0x180126a1e`); os ramos bitmask,
    0xd/2 e 0 só inserem no MAPA (`1206f0`). O caso `entrada[0] == 2`
    da validação é defensivo/morto neste build.
  - **Entrada de binding (0x18 bytes) — provada pelo assembly do
    `137460` (`0x1801375ae`–`0x1801375f6`):** `[kind dword @+0][NUNCA
    ESCRITO @+4][imagem (NvCVImage*) @+8][flag byte @+0x10][padding
    @+0x11][id dword @+0x14]`. Os bytes +0x04..0x07 e +0x11..0x13
    nunca são escritos na função (grep completo) — lixo de pilha.
  - **Correção C6 — layout da binding da rodada 34 estava errado.**
    Não é `[Src (8B), Dst (8B), flag (4B em +0x10), id (4B em
    +0x14)]`. O id ESTÁ em +0x14 (o scan da vinheta em `143190` lê
    certo), mas +0x00 NÃO é um ponteiro Src (é o kind 7) e +0x10 é
    um BYTE de flag (não um dword). Consequência: a leitura da rodada
    34 do loop COM bindings do `149c80` ("`nó+0x50 = entrada[0]`
    (Src), `nó+0x58 = entrada[1]` (Dst)") fica em DÚVIDA — a 1ª
    qword da binding é `[kind][lixo]`, não um ponteiro. O `149c80`
    NÃO acessa o TLS+0x1b0 diretamente (grep no range
    `0x180149c80`–`0x18014aacf`: nenhum `125b70`, nenhum `0x1b0`).
    O loop SEM bindings do `149c80` está confirmado (encadeamento:
    `*(nó+0x50) = Dst do nó anterior`, último nó `*(nó+0x58) =
    param_2[0x14]`). Alvo nº 1 da 36: relêr o loop COM bindings do
    `149c80`.
  - **`1376b0` = o limpador do vetor de bindings (CoreR35):** itera
    `+0x1b0/+0x1b8`; para cada entrada com `*(entrada+8) != 0`,
    `NvCVImage_Dealloc` (`11d6f0`) + `free`; zera `*(entrada+8)` e o
    byte `*(entrada+0x10)`; no fim `*(+0x1b8) = *(+0x1b0)` (esvazia,
    capacidade mantida). Chamado por `137460`, `137880` e `126460`
    (vetor vazio). Não preenche nada.
  - **`135e30` = inicializador das output layers (CoreR35):** itera
    a lista em `*(param_2+8)`, lê o LayerType em `entrada+0x18`; se
    `> 3`, erro `"NvMaxineLayerType must be less than ..."` e retorna
    1. Para o tipo `t`, se a imagem em `*(TLS+0 + t*0x10 + 8)` não
    existe, aloca e chama `NvCVImage_Alloc` com `(largura, altura,
    formato=5 se t != 0 senão 2)`; se falhar, `"Failed to initialize
    GPU memory for output layer N"` e retorna 2. Marca o bit `t` no
    bitmask em TLS+0x18. Retorna 0. **Não toca em +0x1b0.** (Aviso
    do Ghidra: "Type propagation not settling" — a lógica está
    legível mesmo assim.)
  - **P4c — PARCIAL (mecanismo fechado, fonte do byte sem prova).**
    `14c1b0`: registro = `entrada+0x18`, Mode = byte `+0x19`,
    strength = float `+0x1c`; coleção = `grafo+0x60` (lista em
    `+0x68`); chave = dword em `entrada+0x10`. O `param_2` é um
    struct de preset copiado de `grafo+0x188/+0x198/+0x1a8` —
    confirmado no assembly do `129510` (`0x180129b6f`–`0x180129ba8`:
    três `movups` + `lea 0x60(%rdi),%r8; lea 0x4f0(%rbp),%rdx; mov
    0x58(%rdi),%rcx; call 14c1b0`). Os 3 ajudantes do `128fb0`
    (CoreR35b, `decompiled_r35b.txt`, 113 linhas) **não escrevem a
    coleção**: `14ced0` = varredura de notificação (itera o mapa de
    nós `+0xc0`, chama `19e4f0()`); `14cf40` = **sincronizador do
    stream CUDA** (singleton `1a1b40`, `1a1c50(ctx)`, string
    `"cudaStreamSynchronize"`, slots `+0x10/+0x20/+0x8` do contexto,
    depois `19f290(stream)`); `1389b0` = notificador com mutex
    (`+0x230`, `19e4f0()` se `+0x1c8 != 0`). **Resta:** quem escreve
    a lista de `grafo+0x60`. Hipóteses: (a) byte +0x19 vem do byte
    +0x04 da entrada de classificação (= 1 p/ GreenScreen); (b) vem
    do byte +0x19 do próprio descritor 0x2c0. Alvo nº 2 da 36: o
    `76000`.
  - **P2b — PARCIAL (escritores achados, slot 7 sem nome).** Grep
    completo em `core_dis.txt`: as ÚNICAS escritas diretas em
    `+0x2b48`/`+0x2d08` na DLL são as do construtor `0x18007fce0`:
    `movl $0xffffffff,0x2b48(%rcx)` (`0x18008163d`) e `mov
    %rax,0x2d08(%rcx)` (`0x180081737`, `%rax = 0`). O padrão
    `[qword=0 @+0x2b40][dword=-1 @+0x2b48][16 bytes zero @+0x2b50]`
    é inicialização de CRITICAL_SECTION (LockCount=-1) — **+0x2b48
    parece um mutex, não o ponteiro do objeto segurado**. Chamadores
    do `1e0bd0` confirmados: `0x180027410` (+0x2b48, `lea`),
    `0x1800278c0` (+0x2d08, `add`), `0x180045ef0` (+0x2b48, `lea`),
    `0x180045f50` (`StopProcessMediaFile`, +0x2d08, `lea`). Nome do
    slot 7 continua sem prova (`Stop()` segue candidato). Alvo nº 3
    da 36: o store indireto do ponteiro do objeto e o nome do slot 7
    (via vtable: slot 7 + campo +0x78).
  - **P3 — PARCIAL (tabela rechecada byte a byte; nome sem fonte).**
    **Correção de endereço (erro desta rodada, não da 34):** os
    endereços "0x2851d5 / 0x285261 / 0x285455" são **offsets de
    arquivo** — a tabela está em VA `0x1802865d5` (`.rdata`). Dump
    correto confirma os 48 registros e revela: **cada corrida é
    precedida por um registro `[0x36][RVA]`** — `[0x36][0x21b270]`
    (corrida 1), `[0x36][0x21b600]` (corrida 2), `[0x36][0x21b470]`
    (corrida 3). Os thunks 0x36 são o PRIMEIRO de cada sequência
    (menor ajuste): `0x21b270: mov 0x50(%rdx),%rcx; add $0x50; jmp
    0x259d0`; `0x21b600: mov 0x20(%rdx),%rcx; add $0x50; jmp
    0x259d0`; `0x21b470: mov 0x30(%rdx),%rcx; add $0x10; jmp
    0xc840`. Duas buscas na internet (complemento) não nomearam a
    tabela (só o já conhecido: Old New Thing, Clang vtordisp, Geoff
    Chappell). **Adendo (run de rótulos do Ghidra, resultado após o
    fechamento): o Ghidra NÃO rotulou a tabela** — em `0x1802865d5`
    só `data: undefined value=0x2e`, sem símbolo, sem função e sem
    refs; idem em `0x1802865d0` (`0x36`) e nos thunks `0x21b270`/
    `0x21b280` (só `undefined value=0x48`). Resta a comparação com
    DLL mínima MSVC (alvo nº 4 da 36).
  - **P6b — PARCIAL (`24290` lido; eventos pendentes; atexit
    RESOLVIDO no adendo).**
    `FUN_180024290` (CoreR35, linhas 651–949): destruidor completo
    do singleton offline — libera `+0x30a0`/`+0x2f10`; trava o mutex
    `+0xf070`; destrói os vetores `+0x3020`/`+0x3030`/`+0x3028`; faz
    **join das 2 threads** (`+0xf540` e `+0xf580`, com guarda de
    auto-join → terminate) e marca a flag `+0xf589 = 1` sob
    LOCK/UNLOCK; destrói os campos de telemetria `+0xfa40`/`+0xfa58`/
    `+0xfa70`; chama o **destruidor virtual do objeto em `+0xf7a0`**;
    checa `+0xfb20`/`+0xf9e0`/`+0xf710`/`+0xf580`/`+0xf540` (terminate
    se setados); destrói o vetor em `+0x8d8` (2 elementos de 0x40
    bytes). O bloco de `+0xf2a8` aparece duas vezes (o 2º é
    inalcançável — artefato registrado). **Adendo (run de rótulos):
    o atexit RESOLVIDO** — o thunk `0x1802269d0` é um tail-jump para
    o `24290` com `this = 0x1802b2f70`; registrado via o wrapper
    `0x1801b31f4` (estilo `atexit`, 0/−1) → `_register_onexit_function`
    / `_crt_atexit` (`api-ms-win-crt-runtime-l1-1-0.dll`, IAT
    `0x1802299d8`/`0x1802299e8` provada por script); 5 cópias inline
    do mesmo init de magic static (guard `0x1802c2bc8`, construtor
    `0x18001f0a0`) em 3 funções — registro exatamente uma vez.
    **Restam:** só os NOMES dos eventos dos lambdas
    `66283baf...`/`0a55d375...` — os nomes RTTI existem
    (`.?AV<lambda_66283bafc5777ad3726618aaa759d8c1>@@` em foff
    0x2abb7c; `.?AV<lambda_0a55d37545266335238dac53fc468d8b>@@` em foff
    0x2abbbc), mas os corpos (`operator()`) não foram descompilados.
    Alvo nº 5 da 36.
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA35.md`;
  nova seção §10.54. Abertos para a 36: P1b-restante (loop COM
  bindings do `149c80`), P4c (quem escreve `grafo+0x60` — o `76000`),
  P2b (store indireto + nome do slot 7), P3 (DLL mínima MSVC),
  P6b (só os `operator()` dos lambdas). OTA
  offline só com decisão do Tonny.


- 2026-12-04 (trigésima sexta rodada): itens 103–118 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos). P1b RESOLVIDO: o loop COM bindings do `149c80` lê o
  vetor de bindings do próprio grafo (`+0xa8`, nº de nós) — `nó+0x50 =
  binding[0]` (Src, com carry do nó anterior se flag==0 e Src==0),
  `nó+0x58 = binding[1]` (Dst); quem preenche é o construtor `142390`
  (move-assign a partir do descritor do `126460`, entradas 0x28,
  GreenScreen `[7, ?, ?, 1, 0x11]`); `14b770` = driver do retarget.
  Correção C7: a leitura da 34 do loop estava certa para o vetor do
  grafo; C6 vale SÓ para o vetor TLS. P4c: `76000` = insert genérico
  `unordered_map<int, Descritor0x2c0>` (nó 0x2d0, FNV-1a) — hipótese
  REFUTADA (5 call sites, nenhum em `grafo+0x60`); fonte do byte
  +0x19 segue sem prova. P2b RESOLVIDO (mecanismo): o store indireto é
  o `1e0990` (`mov %rbx,(%rsi)` em `0x1801e0ab9`, único chamador
  `0x180038234`); `1e0fb0` = inicializador (config → `+0x60`, Q via
  `051490`/`1e0de0`, flag `+0x78=1`); `"[VIDSRC] "` → P é fonte de
  vídeo; `1df580` = destruidor (slot 7 + slot 2 de Q). Correção C8: as
  escritas do `7fce0` em `+0x2b48`/`+0x2d08` são no sub-objeto
  `singleton+0x3200` (= `+0x5d48`/`+0x5f08`), não nos holders. P3:
  a tabela `[tag][RVA]` é emissão padrão do MSVC (55 runs no Core,
  1.340 no opencv, 45 no NvTelemetry64, 0 nas DLLs em C); nome oficial
  segue sem fonte. P6b parcial: vtable do `Func_impl` mapeada (6
  slots: `_Clone`, `_Move`, `_Do_call`, `_Target_type`, `_Delete_this`,
  `_Get`); `operator()` = worker `270f0` — chama o slot 37 (`+0x128`)
  do `ITelemetry` com (telemetry, captura, `"undefined"`, 0); a
  captura é o snapshot dos vetores `+0xfa40`/`+0xfa58`; os nomes dos
  eventos não existem como literal no Core (vivem no
  `NvTelemetry64.dll` ou nos dados em runtime).

- 2026-12-04 (trigésima sétima rodada): itens 119–134 resolvidos;
  contagem dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais,
  0 desconhecidos). P1b-resto RESOLVIDO: o 1º qword (+0) das entradas
  0x28 do descritor é o ponteiro para o nome do efeito
  (`"VideoSuperRes"`, `"GreenScreen"`,
  `"NvMaxine_EFFECT_VIGNETTE"`); o `142390` copia só `[8..0x20)`
  porque o nome não faz parte da fiação. Descritor 0x60 fechado
  (assembly `0x18012785f`–`0x1801278a4`). P4c RESOLVIDO (escritor):
  quem escreve a lista de `grafo+0x60` é o `120220` =
  `unordered_map::emplace` (2 call sites: `0x180121f26` no `121df0`
  e `0x180129a9f` no `129510`); a coleção é
  `std::unordered_map<int, Descritor0x2c0>` (base +0x60, `_Myhead`
  +0x68, contagem +0x70, buckets +0x78, máscara +0x90) — correção
  à 36: o mapa começa em +0x60, não +0x50. A lista em `+0xa8` é o
  `_List` de OUTRO unordered_map (base +0xa0); os elementos
  carregam 2 chaves (+0x10 = chave do mapa de descritores, +0x14
  = chave do mapa +0x60). Fonte do byte +0x19 (Mode) segue sem
  prova direta — chega pronto dentro do descritor 0x2c0. `1285a0`
  = cópia do descritor + regra do VSR (se efeito==5 e largura
  +0x2a8 ou altura +0x2ac for 0, preenche com init; padrão
  3840×2160). P2b RESOLVIDO: classe de Q = `SourceReaderCallback`
  (0x1a0 bytes, `1f16e0`, GUID `MEDIATYPE_Video`); slot 6 =
  StartCapture (`fd500`, `"Starting capture"`, `ReadSample` no
  primeiro stream de vídeo), slot 7 = StopCapture (`f81b0`,
  `"Ending capture"`, libera reader + Q+0x128 + dispositivo D3D
  em Q+0xc0); slot 4 = Open (`fc140`,
  `MFCreateSourceReaderFromURL` +
  `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` +
  `MF_SOURCE_READER_ASYNC_CALLBACK` = o próprio objeto); slot 12
  = RegisterCallback (`207250`, callback de dados → Q+0xe0,
  adaptador de log → Q+0xe8); slot 20 = SetFPS (`2072c0`, 30/1,
  travado no FPS da fonte); slot 22 = GetInfo (`207170`); slot 23
  = SetDimensions (`207280`); slot 5 (`fc830`) segue sem nome.
  `1df770` = carregador de imagem estática (WIC, 32bppBGRA, EXIF
  tag 274). P6b RESOLVIDO (implementação): o `ITelemetry` vive no
  Core (`NvTelemetry::Maxine::Telemetry`, vtable `0x18023fa90`);
  slot 37 = SendEvent (thunk `fc890` → `fc8b0`, anonymized=0);
  slots 36/38 = SendAnonymousEvent / SendAnonymousEvent_2 (nome
  `"undefined"`, singleton global); `fc8b0` descompilado (942
  linhas): guarda de anonimato (`"Trying to send non-anonymous
  telemetry anonymized."`) + JSON (`ProcessMediaFileSessionInfo`,
  `GDPRCategory`, `parameters`, `inputFileInfo`,
  `outputFileInfo`, `videoEffects`). Correção à 36: a
  implementação NÃO está no `NvTelemetry64.dll` (só exporta
  `NvAFXPLUGIN_RegisterTelemetryCallback`; namespace
  `Telemetry::NVIDIA`, sem `Maxine@NvTelemetry`). P3 — PARCIAL
  (avanço grande): a "tabela de 48" NÃO é uma tabela — o padrão
  `[0x2e][RVA→thunk]` aparece 316 vezes em todo o `.rdata` (75
  destinos distintos; top `0x1800259d0` 66×); nome oficial segue
  sem fonte pública.

  §10.55. Rodada 36 (2026-12-04). Itens 103–118 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P1b — loop COM bindings do `149c80` relido linha por linha
    (assembly `0x18014a230`–`0x18014a349` + descompilado fresco
    CoreR36, idêntico ao r25c) — RESOLVIDO.** O loop lê o vetor de
    bindings do próprio grafo (`grafo+0xa8/+0xb0`, entradas de 0x18
    bytes), não o TLS. Se o grafo ≠ retido (`*(manager+0xb0)`) ou o
    vetor está vazio → loop SEM bindings (`LAB_18014ae29`); senão
    confere a contagem (bindings == nº de nós, senão erro −1
    `"Post process graph binding count..."`). Por nó `i`: validação
    (erro −6 `"Post process graph binding is invalid..."`):
    `binding+8 != 0`, `*(binding+8+0x20) != 0`, `binding+0` se
    não-nulo com `*(binding+0+0x20) != 0`; se a flag `binding+0x10
    != 0`, exige Src-anterior ≠ 0 e `binding+0 != 0`. Escritas:
    `nó+0x28 = nó+0x20`; `nó+0x11 = 1`; `nó+0x13 = 0`;
    **`nó+0x50 (Src) = binding[0]`** se flag ≠ 0 ou `binding[0] !=
    0`, senão **carry do Src do nó anterior** (`r13` atravessa
    iterações, inicial 0); **`nó+0x58 (Dst) = binding[1]`** sempre.
    **Correção C7 — a leitura da rodada 34 do loop estava CERTA
    para o vetor do grafo** (`[Src ptr @+0][Dst ptr @+8][flag byte
    @+0x10][id @+0x14]`); a correção C6 vale SÓ para o vetor TLS
    (`125b70()+0x1b0`: `[kind @+0][não escrito @+4][imagem @+8]
    [flag byte @+0x10][id @+0x14]`). Provas de vetores distintos:
    structs diferentes (TLS via `125b70()` vs grafo retido
    `manager+0xb0`), offsets diferentes (`+0x1b0` vs `+0xa8`),
    contagens diferentes (TLS ≤1 entrada, só GreenScreen; grafo =
    exatamente nº de nós).
  - **Quem preenche o vetor do grafo — `142390`** (construtor do
    grafo, CoreR36 linhas 1–646): `FUN_180142390(manager,
    descritor*)` valida o descritor com `14cf60` (erro `"Invalid
    post-processing graph configuration..."`); copia 0x18 bytes por
    entrada do vetor do descritor (`descritor+0x10/+0x18`, entradas
    de 0x28 bytes, a partir de `entrada+8`) para um vetor local e
    faz **move-assign** para o grafo retido (`*(retido+0xa8)=begin`,
    `*(retido+0xb0)=end`, `*(retido+0xb8)=cap`, destrói o antigo com
    `0234f0`); mesmo padrão para `retido+0xc0` (a partir de
    `descritor+0x30`), campos `+0xf0/+0xf8/+0x100/+0x108` e vetor
    `+0x110`. **Quem monta o descritor — `126460`** (assembly
    `0x180127880`–`0x180127c30`): descritor na pilha (`rbp+0x420`,
    0x60 bytes): `[0x15 @+0][ptr @+8]`, vetor de entradas 0x28 em
    `+0x10` (`rbp+0x430`), campo em `+0x28` (`rbp+0x448`:
    `[1][rbx][rax]`), zeros em `+0x40`, vetor de bindings 0x18 em
    `+0x48` (`rbp+0x468`). Append do GreenScreen
    (`0x180127973`–`0x180127a19`, guardado pelo byte `0x31(%rsp)`):
    entrada `[7 @+0][rbx @+8][flag 1 @+0x10][id 0x11 @+0x14]`; antes
    passa por `121df0` (insert em mapa `rbp+0x3e0`, chave string
    `0x180244b90`, id `0x11`). Depois chama `146e30` e `142390`
    (`lea 0x420(%rbp),%rdx`); destrói vetores locais depois
    (`04e690` em `0x180127bd3`, `free` em `0x180127ae7`).
    **`14b770` (driver do retarget, CoreR36 linhas 647–1078):**
    itera o mapa `manager+0xc0` chamando `149c80(manager, grafo)`
    por grafo (assembly `0x18014bb60`–`0x18014bb67`), depois `149c80`
    no retido (`0x18014bb85`–`0x18014bb98`); se retido é NULL ou
    `149c80` retorna 0, chama `14d110(manager)`; se `149c80` falha,
    loga `"Could not retarget post-processing node graph buffers"`.
    Função `14b770` em pdata: `0x18014b770`–`0x18014c1a7`.
    **v0.4:** a fiação Src/Dst vive no vetor de bindings do grafo,
    preenchido uma vez pelo construtor a partir do descritor — nunca
    no executor por quadro. O carry do Src (flag 0 + Src 0 = herda
    o Src anterior) permite "pular" um nó sem reescrever a tabela.
    O vetor TLS é o estoque de imagens (máscaras alfa), não a
    fiação.
  - **P4c — `76000` descompilado; hipótese REFUTADA.**
    `FUN_180076000` (CoreR36 linhas 1079–1222) =
    **`std::unordered_map<int, Descritor0x2c0>::insert/emplace`**
    genérico: hash FNV-1a dos 4 primeiros bytes de `param_3`
    (chave = dword em `param_3+0`, mesmo FNV-1a do `14c1b0`);
    procura no bucket (`param_1+6` buckets, máscara `+0xc`, lista
    `+0x10`, contagem `+0x20`); se a chave existe (`== entrada+0x10`)
    retorna existente com `param_2[1]=0`; senão aloca nó de **0x2d0
    bytes** e copia **0x2c0 bytes** de `param_3` para `nó+0x10`
    (5×0x80 + 0x40), insere, incrementa contagem, retorna
    `param_2[1]=1`; rehash via `07cd70`+`04c9f0` se o fator de carga
    passar do máximo. 5 call sites, nenhum em `grafo+0x60`:
    `0x18007da8e` (`7d800`, mapa local `lea 0x78(%rsp)`),
    `0x18007e20e` (`7e120`, `r14+0x28`), `0x1801292a0` (`128fb0`,
    **`rdi+0x130`**), `0x18012bb07` (`12b5b0`, local `lea
    0x118(%rsp)`), `0x18012c591` (`12b5b0`, `r14+0xa8`). Conclusão:
    o `76000` NÃO escreve `grafo+0x60/+0x68`. Fonte do byte +0x19
    (Mode) continua sem prova; hipóteses vivas: (a) byte +0x04 da
    entrada de classificação; (b) byte +0x19 do descritor 0x2c0.
    Alvo da 37: quem escreve a lista de `grafo+0x60` pelo lado do
    `14c1b0`/`129510` (mapa em `grafo+0x50`?) e identificar o `rdi`
    do `128fb0` (mapa de descritores em `+0x130`).
  - **P2b — store indireto achado: `FUN_1801e0990` (criador, função
    irmã do `1e0bd0`), assembly `0x1801e0990`–`0x1801e0b59`,
    descompilado CoreR36b — RESOLVIDO (mecanismo).** Assinatura
    `1e0990(holder, config*, ?, flagAtivo)`: `rcx`=holder→`rsi`,
    `rdx`=config→`rbp` (exige `config+8 != 0`), `r8b`=flag ativo→
    `r15`. Fluxo: trava mutex `holder+8`; lê objeto antigo; se
    antigo existe e byte `antigo+0x78 != 0`, destrói com `1df580` e
    zera `*holder`; `malloc(0x80)` para o novo P
    (`0x1801e0a5c`); zera os 0x80 bytes; `P+0x78 = 0` inicialmente;
    chama inicializador `1e0fb0(P, &stackStruct)`
    (`0x1801e0ad8`); se `P+0x78 != 0` E flag ativo, chama **slot 6
    (`+0x30`) do objeto interno** (`0x1801e0aee`–`0x1801e0af9`);
    se slot 6 retornar negativo, destrói tudo com `1df580` e
    retorna `0xffffff34`. **O store: `0x1801e0ab9: mov %rbx,(%rsi)`
    — `*holder = novo P`.** O holder chega como parâmetro, por isso
    nenhum `mov...,0x2b48(%r)`/`0x2d08(%r)` existe na DLL.
    **Único chamador: `0x180038234`** (em `37a90`, setup do
    processamento de arquivo), que passa holder em `rcx`, config em
    `rdx` (`lea -0x60(%rbp)`) e flag invertido em `r8b`. A mesma
    função `37a90` também chama `1e0bd0` com holder `r9+0x110`
    (`0x180037b00`). **Correção C8 (rodada 35 §3.5 estava errada):**
    as escritas do construtor `7fce0` em `+0x2b48`/`+0x2d08` são
    relativas ao sub-objeto em `singleton+0x3200` — chamado de
    dentro do construtor do singleton `1f0a0` em `0x18001f6e0: lea
    0x3200(%r14),%rcx; call 0x18007fce0` (`r14` = singleton base
    `0x1802b2f70`). Logo são `singleton+0x5d48` e
    `singleton+0x5f08`, NÃO os holders `singleton+0x2b48`/
    `+0x2d08`. O construtor do singleton `1f0a0`
    (`0x18001f0a0`–`0x180020a72`) não escreve nada em `+0x2b48`/
    `+0x2d08` (grep no range: zero). O padrão `[qword=0 @+0x2b40]
    [dword=-1 @+0x2b48]` pertence ao sub-objeto `+0x3200`. Os
    holders reais só são escritos pelo `1e0990`.
    **Objeto P (0x80 bytes)** é um wrapper `{ Q* @+0;...; flag
    byte @+0x78;...}`; Q é o objeto polimórfico. `1e0bd0` (rodada
    34, assembly `0x1801e0bd0`–`0x1801e0c64` reconfirmado):
    `obj=*holder` (=P); se P≠0 e `P+0x78 != 0`, chama **slot 7
    (`+0x38`) de Q** (`0x1801e0c05`–`0x1801e0c17`, `this`=Q=`*P`);
    depois `1df580(P,1)`; `*holder=0`; destrava. Slot 6 na criação
    / slot 7 na destruição = par start/stop; `Stop()` segue
    candidato para o slot 7, agora com evidência estrutural. Nome
    da classe de Q e nomes oficiais dos slots 6/7 seguem sem prova;
    Q é criado dentro de `1e0fb0`. **1e0fb0 (CoreR36b):**
    exige `config+0x10 != 0` (callback de dados) e `config+0x20
    != 0` (string, caminho/nome); copia a config para
    `P+0x60/+0x64/+0x68/+0x6c/+0x70`; cria o objeto com `01e300` +
    `051490` e o registra com `1e0de0(P, &local, 1)` — é aí que o
    Q nasce e é guardado em `P+0`; se tudo dá certo,
    **`*(P+0x78) = 1`** e retorna 0. O prefixo `"[VIDSRC] "` (no
    erro `"No Data callback is provided."`, retorno −200) revela o
    subsistema: **P é uma fonte de vídeo (video source)**.
    **`1df580` (destrutor de P, CoreR36b):** se Q existe, chama o
    **slot 7 (`+0x38`)** de Q; depois o **slot 2 (`+0x10`)** de Q
    (destrutor virtual/Release) e zera `*P`; libera o vetor em
    `P+0x48/+0x50/+0x58`; chama `04d920(P+0x18)`; dá `free(P)` se
    `param_2 & 1`. Detalhe: no caminho do `1e0bd0`, o slot 7 é
    chamado duas vezes (uma pelo `1e0bd0`, se a flag está ligada, e
    outra dentro do `1df580`, incondicional se Q existe) — ou o
    Stop é idempotente, ou há guarda dentro de Q; registrado sem
    afirmar mais. `1df580` não aparece em nenhuma vtable da
    `.rdata` (scan por qword `== 0x1801df580`: zero) — chamado só
    diretamente, em 3 lugares: `0x1801e0a4d` e `0x1801e0b12` (no
    `1e0990`), `0x1801e0c24` (no `1e0bd0`). Holders extras (o
    `1e0bd0` é genérico): `r9+0x110` (`0x180037b00`, em `37a90`) e
    `r14+0x4e0` (`0x18007c194`). Holder é sempre `{ P* @+0; mutex
    @+8}`. Chamadores do `1e0bd0` com holders do singleton:
    `0x180027462` (`27410`: `lea 0x2b48(%rdi)` após acessor `2e520`
    + lock do mutex `singleton+0x2ba8`), `0x180027963` (`278c0`:
    `add $0x2d08`), `0x180045f21` (`45ef0`: `lea 0x2b48`),
    `0x18004633b` (`45f50` StopProcessMediaFile: `lea 0x2d08`).
    `2e520` retorna `&0x1802b2f70` (lea em `0x18002e549`/
    `0x18002e56b`).
  - **P3 — PARCIAL (avanço grande: tabela é emissão padrão do
    MSVC).** Script `~/.cache/bc36/p3_scan2.py`, resultado em
    `~/.cache/bc36/p3_runs.txt`: varredura da `.rdata` por corridas
    de registros `[tag][RVA32]` (tag 0x2e ou 0x36) cujo RVA aponte
    para thunk adjustor (`mov disp(%rdx),%rcx; add imm,%rcx; jmp
    rel32`). 1ª versão (`p3_scan.py`) retornou 0 até para o próprio
    Core — o teste de thunk exigia `b[5]==0x48`, mas o thunk usa
    `mov disp32(%rdx),%rcx` (`48 8B 8A 50000000`); corrigido.
    Também o limite de RVA 0x400000 era pequeno demais para o
    opencv (75 MB) — corrigido com `maxva`. Resultados:
    `NvBroadcastCore.dll` **55 runs** ≥3; `opencv_world4100.dll`
    (MSVC, Rich header) **1.340 runs**; `NvTelemetry64.dll` (MSVC,
    Rich header) **45 runs**; `psl.dll`, `libcrypto-3-x64.dll`,
    `libcurl.dll`, `libssl-3-x64.dll` **0 runs** (DLLs em C, sem
    herança virtual C++). Padrão 0x36-primeiro / 0x2e-resto se
    repete nas três DLLs C++. Nossas 3 corridas no scan:
    `0x1802865d0 n=16` (36+15×2e), `0x18028665c n=20` (36+19×2e),
    `0x180286850 n=15` (36+14×2e) — 51 registros = 48 thunks + 3
    marcadores 0x36, exatamente o dump da rodada 35. **Nome
    oficial segue sem prova** (nenhuma fonte pública o nomeia;
    Ghidra não rotulou; framing em volta das corridas são outros
    RVAs pequenos, sem cabeçalho). Candidatos já descartados:
    RTTI, GuardCF, PGO, vbtable, EH. Resta: compilar DLL mínima
    no MSVC com herança virtual e ver o nome que o linker dá à
    seção — sem MSVC neste Linux (sem `clang`, `mingw`, `wine`;
    só `gcc`/`g++` nativos).
  - **P6b — PARCIAL (mecanismo fechado, nomes abertos).** A vtable
    do `std::_Func_impl_no_alloc` tem **6 slots**, mapeada por
    comportamento e confirmada pelo Ghidra (run CoreR36b):
    [0]=`_Clone` (`4b6c0`/`4b990`: `malloc(0x388)`, grava a vtable,
    copia a captura com `21590`); [1]=`_Move` (`0fec0`: `xor
    %eax,%eax; ret`, no-op); [2]=`_Do_call` (`4c270`: thunk `mov
    (%rdx),%rdx; add $0x8,%rcx; jmp worker`); [3]=`_Target_type`
    (`4d780`/`4d7f0`: `lea <type_info>,%rax; ret` — o Ghidra
    resolve o global para o descritor RTTI de cada lambda:
    `0x1802adda0` = `lambda_0a55...`, `0x1802add60` =
    `lambda_66283...`); [4]=`_Delete_this` (`4be10`: destruidor da
    captura `251a0` + `free(0x388)` se bool=1); [5]=`_Get`
    (`4cbc0`: `lea 0x8(%rcx),%rax`). Prova de 6 slots: o qword em
    `0x180231e00` (`0x180268f90`) é o COL da próxima vtable
    (`0x180231e08`), lido byte a byte (assinatura 1, `pSelf`
    aponta para ele mesmo). **O `operator()` — o worker `270f0`**
    (`0x1800270f0`–`0x18002726f`): as duas vtables têm o mesmo
    slot 2 (`4c270`), logo os dois lambdas compartilham o mesmo
    corpo — chama o método virtual do **slot 37 (`+0x128`)** do
    `ITelemetry` com (telemetry, captura, string `"undefined"`,
    0). Os outros 4 workers da família (`27280`→slot 20,
    `275a0`→slot 25, `27730`→slot 39, `27a50`→slot 18) montam a
    mesma string `"undefined"` (constante `0x18022ba28`): a
    identidade do "evento" é o nº do slot do `ITelemetry`, não uma
    string no corpo do lambda. **A captura** (o que difere entre
    os dois lambdas) é construída em `42c00`/`43280` como snapshot
    dos vetores de telemetria do singleton (`+0xfa40`/`+0xfa58`,
    os mesmos que o destruidor `24290` destrói) — pares chave/valor
    em string. **Os nomes dos eventos continuam abertos**: não há
    literal de nome de evento no `NvBroadcastCore.dll` — o nome
    vive no `NvTelemetry64.dll` (onde o `ITelemetry` é
    implementado) ou nos dados em runtime. O `atexit` do `24290`
    já foi RESOLVIDO na rodada 35 (item 102) — não refeito.
  - **Ferramentas (lições da 36):** `analyzeHeadless` com
    `-process` no mesmo projeto para a 2ª run (não `-import`); o
    aviso `Decompiling 180054830: Unable to read bytes at
    ram:183020100` é de função fora do conjunto, sem efeito; para
    cirurgia de linhas nos mestres usar `split('\n')` (nunca
    `splitlines()`); o scan de thunks exigia `48 8B 8A` (o
    `mov disp32(%rdx),%rcx` real), não `b[5]==0x48`.
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA36.md`;
  nova seção §10.55. Abertos para a 37: P4c (quem escreve a lista
  de `grafo+0x60` — lado `14c1b0`/`129510`, o `rdi` do `128fb0`),
  P2b (nome da classe de Q e dos slots 6/7, via `1e0de0`/`37a90`),
  P1b-resto (o 1º qword das entradas 0x28 do descritor), P6b
  (slot 37 do `ITelemetry` no `NvTelemetry64.dll`), P3 (nome
  oficial da tabela de 48). OTA offline só com decisão do Tonny.

  §10.56. Rodada 37 (2026-12-04). Itens 119–134 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P1b-resto — RESOLVIDO: o 1º qword (+0) das entradas 0x28 é o
    ponteiro para o nome do efeito.** Entrada 0x28 = `[nome* @+0]
    [valor0 @+8][valor1 @+0x10][valor2 @+0x18][id @+0x20][dword
    em valor+0xc @+0x24]`. Prova no `121df0` (append do vetor
    0x28): `*entrada = param_2` (o ponteiro da string —
    `"VideoSuperRes"`, `"GreenScreen"`,
    `"NvMaxine_EFFECT_VIGNETTE"`, os 3 call sites do `126460`,
    strings `0x180245088`, `0x180244b80`, `0x180244b90`, ids
    `0x15`, `0`, `0x11`); `entrada+8/+0x10/+0x18 = valor0/1/2`;
    `entrada+0x20 = id`, `entrada+0x24 = dword em valor+0xc`.
    O `142390` copia só `[8..0x20)` (3 qwords = o binding) porque
    o nome não faz parte da fiação — ele só identifica a entrada
    no mapa de descritores. Detalhe que quase confundiu a leitura:
    no assembly da cauda do `126460`, o temporário `[7][rbx][1]
    [0x11]` em `rbp+0x370` é montado DEPOIS da chamada do `121df0`
    da vinheta — ele serve ao append do vetor 0x18
    (descritor+0x48), não ao valor da entrada 0x28 da vinheta.
    **Descritor 0x60 (fechado, assembly `0x18012785f`–
    `0x1801278a4`):** `+0x00` = qword `0x15`; `+0x08` = ponteiro;
    `+0x10/+0x18/+0x20` = vetor 0x28 (nasce vazio); `+0x28` =
    dword; `+0x30/+0x38/+0x40` = 3 qwords (zerados no init);
    `+0x48/+0x50/+0x58` = vetor 0x18 (nasce vazio; recebe o
    GreenScreen/Vignette).
  - **P4c — RESOLVIDO (escritor): quem escreve a lista de
    `grafo+0x60` é o `120220` (emplace).** `FUN_180120220` (run
    CoreR37, `decompiled_r37.txt` linhas 1–96) =
    `unordered_map::emplace`: hash FNV-1a dos 4 bytes da chave;
    procura no bucket; se acha, devolve o nó com `bool=0`; senão
    aloca nó de **0x2d0** bytes, grava a chave em `nó+0x10`, zera
    o valor em `nó+0x18` (0x2b8 bytes), constrói com `1211f0`,
    insere, devolve com `bool=1`. **2 únicos call sites na DLL:**
    `0x180121f26` (no `121df0`, construção — chave = id do efeito
    `0x15`/`0`/`0x11`, depois copia o descritor 0x2c0 para
    `*nó+0x18`) e `0x180129a9f` (no `129510`, atualização — chave
    = dword em `elemento+0x14`, descritor reconstruído pelo
    `1285a0`). A coleção é `std::unordered_map<int,
    Descritor0x2c0>` (base `+0x60`, `_Myhead` `+0x68`, contagem
    `+0x70`, buckets `+0x78`, máscara `+0x90`). **Correção ao
    palpite da 36:** o mapa NÃO começa em `+0x50` — começa em
    `+0x60`, com o `_Myhead` em `+0x68`. **A lista em `+0xa8` é o
    `_List` de OUTRO unordered_map** (base `+0xa0`, `_Myhead`
    `+0xa8`, contagem `+0xb0`, buckets `+0xb8`, máscara `+0xd0`),
    acessado pelo `121df0` via `11ff60(param_1[1]+0xa0, ...)`; os
    elementos carregam 2 chaves (`+0x10` = chave do mapa de
    descritores, `+0x14` = chave do mapa `+0x60`). Quem preenche
    o mapa `+0xa0` e o que são as 2 chaves segue aberto (o
    `11ff60` não foi descompilado). **O byte +0x19 (Mode) segue
    sem prova direta:** o `120220` escreve o descritor inteiro,
    mas a fonte do byte não aparece em nenhum dos 2 call sites —
    ele chega pronto dentro do descritor 0x2c0; quem o escreve é
    quem MONTA o descritor 0x2c0 (fora do `120220`/`121df0`/
    `129510`). Fluxo do `129510` relido: 1º loop (lista `+0xa8` →
    mapa `+0x60` via `120220`) → 2º loop (lista `+0x68` do mapa
    `+0x60`, confere cada preset com `144bf0`; se falta, log
    `"missing-preset"`, retorno 2) → copia os 10 dwords de
    `+0x188..+0x1b4` (resolução) e chama `14c1b0(node_manager,
    &resolução, +0x60)`.
  - **`1285a0` — cópia do descritor + regra do VSR (CoreR37,
    linhas 97–178).** Copia os 0x2c0 bytes do descritor e, se
    `param_2 == 5` (SuperRes) e a largura em `descritor+0x2a8`
    ou a altura em `+0x2ac` for 0, preenche com `param_4`/
    `param_5` (no `129510`: largura/altura init em
    `retention+0x11c/+0x120`); se `param_4 == 0` ou `param_5 ==
    0`, usa o padrão **3840×2160** (`0xf00` × `0x870`). **v0.4:**
    o tamanho de saída do upscaler vive em `descritor+0x2a8/
    +0x2ac`, com fallback 3840×2160 quando não informado.
  - **P2b — RESOLVIDO: a classe de Q é `SourceReaderCallback`;
    slot 6 = StartCapture, slot 7 = StopCapture.** `FUN_1801f16e0`
    (CoreR37b, `decompiled_r37b.txt` linhas 1–98): `malloc(0x1a0)`
    com GUID `MEDIATYPE_Video`
    (`{73646976-0000-0010-8000-00AA00389B71}`); a base instala
    `SourceReaderBase::vftable` em `object+8`, depois a derivada
    sobrescreve as DUAS vtables com `SourceReaderCallback::vftable`
    (linhas 63–64) — **o nome vem do símbolo do Ghidra**.
    Retorno: `*P = object+8` (Q aponta para o sub-objeto
    `SourceReaderBase`). Inicializa: mutex em `object+0x88`
    (`052a50`), flag `object+0x90 = 1`, CRITICAL_SECTION em
    `object+0xf8` (= Q+0xf0), mutex `_Mtx` em `object+0x138` (=
    Q+0x130). **Vtables lidas do `.rdata` (24 slots cada):**
    vtable 1 `0x180262078` (face `IMFSourceReaderCallback`,
    `object+0`); vtable 2 `0x180262148` (face `SourceReaderBase`,
    `object+8`, COL `0x18026e0c8`, assinatura 1, offset 8):
    [0]=`1f2a74`, [1]=`1f16d0`, **[2]=`1f2b2c` (Release, delega
    para `1f2a80(object)`)**, [3]=`1fc130`, **[4]=`1fc140`
    (Open)**, **[5]=`1fc830` (SEM NOME — nunca chamado)**,
    **[6]=`1fd500` (StartCapture)**, **[7]=`1f81b0`
    (StopCapture)**, [8]=`1f2b70`, [9]=`1f85d0`, [10]=`1f4a50`,
    [11]=`1f15b8`, **[12]=`207250` (RegisterCallback)**,
    [13–17]=`1fd480, 1fb2f0, 1faec0, 1fd4c0, 1fb2e0` (iguais à
    vtable 1, slots 2–6), [18]=`1fae60`, [19]=`1fae00`,
    **[20]=`2072c0` (SetFPS)**, [21]=`207400`, **[22]=`207170`
    (GetInfo)**, **[23]=`207280` (SetDimensions)**. Os slots
    12/20/22/23 são os mesmos endereços nas duas vtables.
    **Slot 6 = StartCapture** (`fd500`, CoreR37d linhas 1–56):
    log `"[VIDSRC] Starting capture"`; trava a CRITICAL_SECTION
    em Q+0xf0; se o reader (Q+0x120) é NULL, log `"NULL reader"`,
    retorna `−0x7fffbffb` (E_FAIL); senão chama o slot 9 do reader
    = `IMFSourceReader::ReadSample(0xfffffffc, 0, ...)` —
    `0xfffffffc` = `MF_SOURCE_READER_FIRST_VIDEO_STREAM`;
    `"Successfully started capture"` / `"Failed to start
    capture"`. **O "start" é o primeiro `ReadSample`
    assíncrono.** **Slot 7 = StopCapture** (`f81b0`, CoreR37d
    linhas 57–245): log `"[VIDSRC] Ending capture"`; `Q+0xcd =
    0`; trava o mutex Q+0x130; `Q+0x180 = 1`; destrava; entra na
    CRITICAL_SECTION; libera (Release) o reader (Q+0x120), o
    objeto em Q+0x128 e o **dispositivo D3D em Q+0xc0** (se o
    refcount não for zero, log `"Non-zero refcount while
    releasing D3dDevice"`); retorna 0. **A fonte de vídeo de
    fundo usa D3D11.** **Slot 4 = Open** (`fc140`, CoreR37d linhas
    246–509): `Q+0x78 = flag`; `Q+0xac = 1`;
    `MFCreateAttributes(&attrs, 5)`; `SetUINT32(attrs,
    MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING, 1)` — GUID
    `{0F81DA2C-B537-4672-A8B2-A681B17307A3}` confirmado no
    `mfreadwrite.idl` do Wine: é o **ADVANCED** (YUV→RGB-32,
    deinterlace, resize, frame-rate conversion dentro do MF);
    `SetUnknown(attrs, MF_SOURCE_READER_ASYNC_CALLBACK, object)`
    — GUID `{1E3DBEAC-BB43-4C35-B507-CD644464C965}` confirmado no
    mesmo IDL: **o callback assíncrono é o próprio objeto**;
    `MFCreateSourceReaderFromURL(path, attrs, &reader)` →
    Q+0x120; `1f66c0(object)` = configuração do reader; log
    `"Successfully initialized source reader for file playback"`.
    **Slot 12 = RegisterCallback** (`207250`, CoreR37d linhas
    510–525): `struct+8 → Q+0xe0` (callback de dados, o `P+0x68`
    do `1e0de0`), `struct+0x10 → Q+0xe8` (adaptador de log
    `1df4c0`), `struct+0x1c → Q+0xcc`. **Slot 20 = SetFPS**
    (`2072c0`, CoreR37d linhas 526–566): recusa `num==0`
    (`"Cannot set the FPS to 0. Please choose FPS>0!"`) e
    `den==0` (`"Cannot have FPS Denominator as 0!"`); só escreve
    `Q+0x30 = num`, `Q+0x38 = den` se o FPS da fonte já é
    conhecido (`Q+0x20 != 0 && Q+0x28 != 0`), senão `"Could not
    set the FPS as the source FPS is 0!"`. O `1e0de0` chama com
    (30, 1) — **o fundo de vídeo roda a 30 fps, com trava no FPS
    da fonte**. **Slot 22 = GetInfo** (`207170`, CoreR37d linhas
    567–584): preenche 11 dwords `{0, 3, Q+0x10, Q+0x14, Q+0x18,
    Q+0x1c, Q+0x20, Q+0x28, Q+0xc}`; o `1e0ce0` copia
    `{Q+0x10, Q+0x14, Q+0x20}` para o `37a90`. **Slot 23 =
    SetDimensions** (`207280`, CoreR37d linhas 595–611): `Q+8 =
    1`, `Q+0x10..0x1c = 4 dwords` (largura/altura/fps); nunca
    chamado neste caminho (`P+0x10 == 0` no `1e0de0`).
    **`1df770` (CoreR37b linhas 99–753) = carregador de imagem
    estática:** WIC (`CLSID_WICImagingFactory
    {317D06E8-5F24-433D-BDF7-79CE68D8ABC2}`,
    `IID_IWICImagingFactory
    {EC5EC8A9-C395-4314-9C77-54D7A935FF70}`), converte para
    **32bppBGRA `{6FDDC324-4E03-4BFE-B185-3D77768DC90F}`**, lê a
    orientação EXIF (tag 274) do JPEG, aplica flip/rotator, copia
    os pixels e chama o callback de dados `(buffer, byte_size,
    height, width)`. O `37a90` decide imagem vs vídeo pela
    extensão (`"mkv"`/`"mov"` → vídeo via `1e0990`; imagem via
    `1df770`). `1df580`/`1e0bd0` reconfirmados (idênticos aos da
    36b).
  - **P6b — RESOLVIDO (implementação): o `ITelemetry` vive DENTRO
    do Core.** **Correção à rodada 36 (refutada):** o
    `NvTelemetry64.dll` (8.169.072 bytes) exporta UMA única função
    (`NvAFXPLUGIN_RegisterTelemetryCallback`), não contém nenhuma
    referência a `Maxine@NvTelemetry`, e suas classes de telemetria
    estão no namespace `Telemetry::NVIDIA` — outro namespace,
    outra interface. A implementação está no Core, classe
    `NvTelemetry::Maxine::Telemetry` (fonte:
    `core\libs\telemetry\src\nv_maxine_client_telemetry.cpp`),
    COL `0x18026b0a0`, **vtable `0x18023fa90`**, 2 bases
    (`Telemetry`, `ITelemetry`), herança simples. Slots: 36 =
    `0x1800fc730`, **37 = `0x1800fc890`** (thunk 0x20 bytes →
    `0x1800fc8b0` com o 5º argumento zerado), 38 = `0x1800f7050`,
    39 = `0x1800f71b0` (thunk). **Slot 37 = SendEvent
    (não-anônimo).** **Slots 36/38 nomeados:** slot 36 =
    **SendAnonymousEvent** (`fc730`): monta a string de 9 bytes em
    `0x18022ba28` = **`"undefined"`** e chama
    `fc8b0(_DAT_18022b160, param_2, &"undefined", 1)` — com
    anonymized=1 e o **singleton global** (`_DAT_18022b160`,
    qword 0 na imagem, preenchido pelo `InitTelemetry`); slot 38
    = **SendAnonymousEvent_2** (`f7050`): mesma estrutura, chama
    `0x1800f71d0` com anonymized=1. **`fc8b0` descompilado
    (CoreR37b linhas 887–1828, 942 linhas):** assinatura
    `(this, param_2, param_3, anonymized, param_5, param_6)`; se
    `anonymized != 0`, lança exceção C++
    `"Trying to send non-anonymous telemetry anonymized."`; monta
    um JSON na mão com raiz `"ProcessMediaFileSessionInfo"`,
    campo `"GDPRCategory"` e a árvore `parameters` →
    `inputFileInfo` (`videoResolution`, `videoFramerate` — de
    `param_2+0x90/+0x98/+0xa0/+0xa8`) → `outputFileInfo`
    (`format`, `audioCodec` — de `param_2+0xb0/+0xd0/+0xd8/+0xe0/
    +0x100`) → **`videoEffects`**. O nome do EVENTO não é literal
    — chega em `param_3` (a string do chamador, ex.:
    `"undefined"`).
  - **P3 — PARCIAL (avanço grande, nome oficial segue aberto): a
    "tabela de 48" NÃO é uma tabela.** Varredura completa do
    `.rdata` (molde do thunk nas duas variantes): **316 registros
    `[0x2e][RVA32]`** cujo RVA aponta para um thunk válido, todos
    no molde longo (`mov rcx,[rdx+X]; add rcx,imm; jmp alvo`); os
    48 da região 0x2865d5 são 15+19+14 deles. **75 destinos
    distintos** (top: `0x1800259d0` 66×, `0x180025a00` 27×,
    `0x180025980` 25×, `0x180006280` 19×, `0x180023000` 16×).
    Offsets lidos: 32 (49×), 64 (69×), 96 (58×), 48 (48×), 80
    (40×), 56 (19×), 184 (9×), 400 (9×), 40 (5×), 72 (3×), 88
    (2×), 104/120/128/176/496 (1×). Ajustes: 128–312, positivos,
    passos de 8. Interpretação honesta: o molde é o de thunk de
    ajuste do MSVC para herança virtual/múltipla (confirmado por
    devblogs Microsoft 2004 e pelo teste Clang de vtordisp), mas
    nenhuma fonte pública descreve uma TABELA de registros de 5
    bytes `[tag][RVA]` — e nada no DLL referencia os registros (0
    xrefs). Hipótese mais forte: não existe "a tabela de 48" como
    estrutura nomeada — são entradas soltas de um padrão de emissão
    do linker/compilador, agrupadas por acaso em 3 corridas.
    **Correção de leitura da rodada 34:** a 34 dizia que a tabela
    é "emissão padrão do MSVC" com base em 55 runs — a contagem
    nova (316) confirma que o padrão é sistêmico, mas muda o
    objeto: não é uma tabela, é um padrão recorrente.
  - **Ferramentas (lições da 37):** 1ª tentativa da CoreR37b
    falhou (script velho `DecompileAddrs` com args separados por
    vírgula → NPE) — usar SEMPRE `DecompileAddrsR4` com args
    separados, no projeto já analisado com `-noanalysis`; o
    símbolo do Ghidra resolve o nome da classe
    (`SourceReaderCallback::vftable`) — ler o descompilado do
    construtor antes de caçar RTTI à mão; GUIDs MF se confirmam no
    `mfreadwrite.idl` do Wine (raw.githubusercontent.com), não no
    GitLab (bloqueado por Anubis).
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA37.md`;
  nova seção §10.56. Abertos para a 38: P2b-resto (slots 5/3/8/9/
  10/11 de Q, quem chama o slot 23, o `1f66c0`), P4c-resto (fonte
  do byte +0x19/Mode — o chamador do `126460` e o `11ff60`),
  P6b-resto (o envio real da telemetria — `f71d0`/`f7050`),
  P3 (nome oficial — DLL mínima MSVC), o `1e0de0` descompilado.
  OTA offline só com decisão do Tonny.
  §10.57. Rodada 38 (2026-12-04). Itens 135–150 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P2b-resto — RESOLVIDO (só os slots 3 e 11 de Q ficam
    pendentes): os slots sem nome do `SourceReaderCallback`.**
    Slot 5 (`fc830`) = inicializador do leitor: libera reader
    antigo (Q+0x120) e media source (Q+0x128) sob a seção crítica
    Q+0xf0; obtém o descritor de apresentação e chama
    `MFRequireProtectedEnvironment` (conteúdo protegido → falha);
    cria atributos com
    `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` + callback
    assíncrono = o próprio objeto; `MFCreateSourceReaderFromMediaSource`.
    Escada: param_4 == 0 → slot 8; em falha, se Q+0x9 != 0, limpa o
    byte e tenta o slot 8 de novo ("Resolution not supported, trying
    with camera's supported list"); em nova falha → `1f66c0`
    ("Falling back to default configuration"); em falha: "config src
    reader failed:". param_4 != 0 → slot 9; em falha: "enum src
    reader modes failed:". Fim: "Successfully initialized source
    reader". Slot 8 (`f2b70`) = ConfigureSourceReader: slot 10; em
    falha → `1f2d90` ("No native modes configurable for the device.
    Trying decodable subtypes now."); em falha: "No native or
    decodable modes configurable for the device.:err:" → E_FAIL; em
    sucesso Q+0xc8 = 1 e Q+0xd8 = id do modo. Slot 9 (`f85d0`) =
    EnumerateSourceReaderModes: itera os tipos via slot 5 do reader
    em `MF_SOURCE_READER_FIRST_VIDEO_STREAM` (0xfffffffc); por modo
    lê `MF_MT_SUBTYPE`, `MF_MT_FRAME_SIZE`, `MF_MT_FRAME_RATE`;
    lista de modos com entradas de 0x30 bytes [largura, altura,
    fps_num, fps_den, byte flag, 3 qwords]. Slot 10 (`f4a50`, 1.149
    linhas) = ConfigureNativeModes: verifica o tipo nativo contra o
    modo enumerado, `SetCurrentMediaType`, grava o id em *param_3,
    chama o slot 20 SetFPS(Q, Q+0x20, Q+0x28), retorna 0. `1f66c0`
    = ConfigureSourceReaderDefaults: tipo nativo 0, fps em Q+0x20/
    +0x24/+0x28/+0x30 (denominador 0 → 1), tabela de 4 GUIDs em
    `0x18025d898` ({00000016-...}, {00000015-...}, {00000014-...},
    {00000018-...}, {00000017-...}) + fourccs NV12/YUY2/IYUV/I420 em
    0x18025d918–0x18025d998; em acerto, largura Q+0x18, altura
    Q+0x1c, tamanho Q+0x60. Slot 3 (`fc130`) = retorna 0x78 = 120
    (significado não identificado — PENDENTE). Slot 11 (`f15b8`) =
    wrapper de `FUN_1801f1610(objeto-8)` (não descompilado —
    PENDENTE). Quem chama o slot 23 com valores reais: o `1e0de0`
    chama com (Q, P+8, P+0xc, 0, 0) se P+0x10 != 0 — mas no caminho
    dele o byte é 0; o escritor de P+0x10 é a próxima pista
    (PENDENTE).
  - **Correção C9 (à rodada 37): o GUID em `0x180260738` é
    `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`** — a rodada 37 escreveu
    "C7AE" (troca de bytes); bytes brutos `8d 80 9a 27 c7 ae c8
    40...`; Wine `mfidl.idl` confirma = `IID_IMFMediaSource`.
    `IMFMediaSource` herda `IMFMediaEventGenerator` (slots 3–6);
    métodos próprios a partir do slot 7: GetCharacteristics (7),
    CreatePresentationDescriptor (8), Start (9), Stop (10), Pause
    (11), Shutdown (12). GUIDs confirmados por leitura de bytes
    brutos: `MF_MT_SUBTYPE` {F7E34C9A-42E8-4714-B74B-CB29D72C35E5},
    `MF_MT_FRAME_SIZE` {1652C33D-D6B2-4012-B834-72030849A37D},
    `MF_MT_FRAME_RATE` {C459A2E8-3D2C-4E44-B132-FEE5156C7BB0},
    `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`
    {0F81DA2C-B537-4672-A8B2-A681B17307A3},
    `MF_SOURCE_READER_ASYNC_CALLBACK`
    {1E3DBEAC-BB43-4C35-B507-CD644464C965}. Conteúdo protegido é
    rejeitado com E_FAIL (`MFRequireProtectedEnvironment` S_OK =
    PMP obrigatório — Microsoft Learn "How to Play Protected Media
    Files").
  - **`1e0de0` — RESOLVIDO (descompilado; confirma a leitura em
    assembly da rodada 37).** `FUN_1801f16e0()` cria Q;
    `MFCreateSourceResolver` → `CreateObjectFromURL(caminho,
    MF_RESOLUTION_MEDIASOURCE=1, props=0, &tipo, &objeto)` (slot 3
    do resolver, +0x18); QI com o GUID `0x180260738` → media
    source; slot 8 = CreatePresentationDescriptor;
    `MFRequireProtectedEnvironment` (S_OK → E_FAIL); libera
    resolver/objeto/fonte; se P+0x10 != 0 → slot 23 (SetDimensions)
    com (Q, P+8, P+0xc, 0, 0); RegisterCallback com callback =
    P+0x68, adaptador de log = `0x1801df4c0`, dword = 1 (slot 12);
    slot 4 (Open, Q, caminho, flag); slot 20 (SetFPS, 30, 1);
    retorno 0 ou 0xffffff38 (-200). Chamador: `1e0fb0` (o call em
    `0x1801e10dc` está dentro dele — via `.pdata`); `1e0fb0` é
    chamado do `1e0990` (call em `0x1801e0ad8`) e é a entrada de
    carregamento de arquivo (inicializa P, chama `1e0de0`, marca
    P+0x78 = 1 em sucesso).
  - **P4c-resto — RESOLVIDO EM PARTE: `11ff60` = o emplace do mapa
    +0xa0.** FNV-1a sobre a chave de 4 bytes (param_3); buckets em
    mapa+0x18, máscara +0x30, contagem +0x10, fator de carga máximo
    +0x0; nós de 0x18 bytes (+0x00/+0x08 links, +0x10 chave dword,
    +0x14 = 0 na criação — o chamador `121df0` carimba o id do
    efeito ali); retorna {nó*, inserido?}; joga
    "unordered_map/set too long" no sentinela 0xaaaaaaaaaaaaaaaa.
    Chamador único: `121df0` (call em `0x180121e81`, rcx =
    objeto+0xa0). **O `126460` tem 3 chamadores:** `122460`
    (retarget, dl=1), `128fb0` (EffectCombinationUpdate, edx=0) e o
    **wrapper `126390`** (novo — via `.pdata`, a função que contém
    o call em `0x1801263bb`): só reconcilia se `rcx+0x140 != 0`
    (tamanho da string do preset); chama o `126460` com edx=0; em
    erro registra com o código 0x125 = 293 e r9d=2 via
    `18fc60`/`196410`/`4610`/`6470`/`1223a0`. **Fonte do byte
    +0x19/Mode — NÃO RESOLVIDA:** a chave de 4 bytes do `11ff60` é
    um argumento de pilha vindo do `126460` via `121df0`; o
    significado semântico da chave continua aberto (PENDENTE).
  - **P6b-resto — RESOLVIDO, com 2 correções à rodada 37.
    `f71d0` = builder do evento "GetMediaFileInfo"** (cabeçalho
    ts/clientId/clientVer/userId/externalUserId/idpId/
    eventSchemaVer; parâmetros mediaFileInfo: format, audioCodec,
    videoCodec, videoResolution, videoFramerate, errorMessage,
    unsupportedReasonsList; serializa via `FUN_1800f24e0`).
    `f7050` = slot 38, wrapper anônimo (chama `f71d0` com o flag
    1). **Correção C10: os slots 36 (`fc730`) e 38 (`f7050`) NÃO
    são remetentes anônimos funcionais** — fazem `mov $0x1,%r9b`
    e a implementação joga a exceção "Trying to send non-anonymous
    telemetry anonymized." quando o flag é 1 (`test %r9b,%r9b;
    jne <throw>` — `0x1800fc7b7`/`0x1800fc8fa`→`0x1800ff44f`,
    `0x1800f70d7`/`0x1800f7218`→`0x1800f8361`); só os slots 37/39
    (thunks, flag 0) funcionam — o caminho anônimo está
    morto/quebrado nesta build (ou desativado de propósito).
    **Correção C11: o tail dos builders NÃO chama os slots 14/15/22
    da vtable — chama campos de ponteiro de função do objeto em
    +0x70 (envio sem resposta), +0x78 (envio com resposta), +0xb0
    (tratador da resposta)**, mais um ponteiro em +0x30 (NULL →
    sem resposta). Prova em assembly (`0x1800f80ce`–`0x1800f814e`):
    `mov 0x78(%r12),%rax; call *%rax` — leitura direta do campo,
    sem passar pela vtable. O transporte (para onde +0x70 aponta)
    é injetado em tempo de execução — não está no Core; candidato:
    `NvTelemetry64.dll` via `NvAFXPLUGIN_RegisterTelemetryCallback`;
    quem escreve os 4 campos é PENDENTE. **Vtable de Telemetry
    (`0x18023fa90`) lida por completo — 40 slots:** 14 = `f4ac0`
    (thunk → `f4ae0` "Click"), 15 = `f5d80` (thunk → `f5f00`
    "EffectChanged"), 22 = `f3f30` (thunk → `f40b0`
    "CameraSelectionChanged"), 36 = `fc730`, 37 = `fc890` (thunk),
    38 = `f7050`, 39 = `f71b0` (thunk). **Família de eventos
    completa — 5 builders, mesmo esqueleto:** `fc8b0`
    "ProcessMediaFileSessionInfo", `f71d0` "GetMediaFileInfo",
    `f4ae0` "Click" (itemType, requestedState, additionalData),
    `f5f00` "EffectChanged" (effectName, requestedEffectState,
    timeTakenMs, + additionalDetails/status/errorCode/errorMsg),
    `f40b0` "CameraSelectionChanged" (camName, camResolution,
    camFramerate).
  - **P3 — PARCIAL (avanço grande, nome oficial segue aberto).**
    Varredura de todo o pacote (script da rodada 36): o padrão
    `[tag][RVA→thunk]` aparece SÓ em binários C++ 64-bit MSVC —
    Core: **572 registros (493× 0x2e = 46, 79× 0x36 = 54)** (a
    rodada 37 contou 316, só 0x2e); NVPrxy64.dll 18, NvBroadcastMCP.exe
    4, dxil.dll 12, NvVirtualCameraFilter_x64.dll 4,
    NvBroadcastInstallerOTAUtility.exe 17; **0 em todos os binários
    C / 32-bit / de terceiros** (NVI2.dll, NVPrxy32.dll, NVI2UI.dll,
    NvInstallerUtil.dll, MaxineThinClientExt.dll, dxcompiler.dll,
    d3dcompiler_47.dll, ffmpeg.dll, NvVirtualCameraFilter_x86.dll,
    nvrtxaudcap64v/32v.dll, setup.exe, libcurl/libssl/libcrypto,
    opencv_world4100.dll, psl.dll, NvTelemetry64.dll). A tag NÃO
    correlaciona com a forma do thunk, o alvo (só 9 de 248 destinos
    têm as duas tags) nem o offset `[rdx+X]`. Thunks de 32 bytes,
    int3, em sequência, zero xrefs de código. Mecanismo confirmado
    como emissão MSVC 64-bit C++ de adjustor thunks (devblogs
    Microsoft, Clang microsoft-abi, Lukasz Lipski — o mecanismo,
    não o nome). MSVC indisponível neste servidor — a DLL mínima
    não foi compilada.
  - **Pensamento do programador (novos portões):** a escada do
    leitor (nativo → decodificável → padrões → falhar, cada degrau
    com seu log e seu portão); o portão do conteúdo protegido
    (S_OK = desistir com E_FAIL, sem contornar); o portão do
    preset (`126390`: sem preset não há o que reconciliar); o
    guarda de anonimato (C10: explodir a chamada é melhor que
    vazar userId por canal anônimo); um builder por evento, mesmo
    molde; o transporte é um callback injetado (C11: o Core monta
    o JSON, outro envia — o Core não sabe para onde vai).
  - **Ferramentas desta rodada:** Ghidra 12.2 headless, 4 corridas
    exit 0 (CoreR38 8/8, 4.368 linhas; CoreR38b 3/3, 620 linhas;
    CoreR38c 3/3, 156 linhas; CoreR38d 3/3, 1.051 linhas), projeto
    `ghidra_proj58` reutilizado; scripts `telemetry_vtable.py`,
    `pdata.py` (limites de função via `.pdata`), `p3_scan.py`,
    `guid_check.py`; objdump para confirmar o tail e os guardas em
    assembly. Incidente: a 1ª tentativa do CoreR38 morreu por
    reinício do serviço — relançada em background, 8/8, sem perda
    (documentação em tempo real). MSVC indisponível — DLL mínima
    não compilada. Internet só como complemento (Wine `mfidl.idl`,
    Microsoft Learn, devblogs Microsoft/Clang/Lipski).
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA38.md`;
  nova seção §10.57. Abertos para a 39: P4c-resto (a chave de 4
  bytes do `11ff60` e o escritor de P+0x10), P6b-resto (quem escreve
  os callbacks +0x70/+0x78/+0xb0/+0x30 do objeto Telemetry),
  P2b-resto (`1f1610` e o retorno 120 do slot 3), P3 (nome oficial),
  `1e0fb0` e `126390` no Ghidra. OTA offline só com decisão do Tonny.
  §10.58. Rodada 39 (2026-12-05). Itens 151–165 resolvidos; contagem
  dos 8 DESCONHECIDOS inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - **P4c-resto — RESOLVIDO (a chave de 4 bytes do `11ff60`): é o
    id de entrada do efeito — 5 = CamSuperres, 3 = GreenScreen, 15
    = CamVignette.** Prova em assembly: as 3 call sites do `121df0`
    dentro do `126460` fazem `movl $0x5/$0x3/$0xf,0x20(%rsp)`
    (chave na pilha) com r9d = id interno 21/0/17 e o nome
    ("VideoSuperRes", "GreenScreen", "NvMaxine_EFFECT_VIGNETTE").
    O `121df0` passa a chave ao `11ff60` (FNV-1a sobre 4 bytes,
    compara com nó+0x10) e carimba o id interno em nó+0x14. O
    mesmo trio (5, 3, 15) é buscado pelo `121000` no mapa em
    grafo+0x130 → flags `vsrEnabled`/local_14c8/local_14c7. O id
    interno 21 (VSR) é o que o caminho de desativação procura no
    mapa em grafo+0x78 (nó+0x10 == 0x15) quando o `13ff80()` retorna
    0. Nome oficial desse espaço de ids segue sem fonte no binário.
  - **P4c-resto — PARCIAL (o escritor de P+0x10):** holder P (0x80
    bytes) nasce zerado no `1e0990`; `1e0fb0` não escreve P+0x10
    (só copia param_2 → P+0x60..0x70); `1e0de0` só LÊ P+0x10 (portão
    do slot 23 SetDimensions); `1df580` (destrutor) não escreve.
    Único chamador do `1e0990`: call em `0x180038234` dentro do
    `37a90` (LoadFileForLocalProcessorBGstream). Pistas para a 40:
    o `37a90` inteiro, o slot 6 de Q (StartCapture), o
    reaproveitamento do holder (o `1e0990` REUSA o holder quando
    P+0x78 == 0, sem zerar) e o slot 22 (o `1e0ce0` é um getter de
    dimensões via slot 22 — ver abaixo). Layout do holder P
    fechado: +0x00 = ponteiro para Q; +0x08 = largura; +0x0c =
    altura; +0x10 = flag "dimensões informadas" (byte); +0x18 =
    std::string; +0x48/+0x50/+0x58 = std::vector; +0x60..0x6c = 4
    dwords; +0x70 = caminho; +0x78 = flag "carregado".
  - **P6b-resto — RESOLVIDO (quem escreve os callbacks de
    telemetria): `FUN_1800f0cf0` carrega TODOS os ponteiros de
    função do objeto Telemetry por `GetProcAddress` no handle da
    `NvTelemetry64.dll` (em +0x28).** +0x70 =
    `NvTelemetrySendEvent` (m_sendEvent); +0x78 =
    `NvTelemetrySendEvent_2` (m_sendEvent2); +0x80 =
    `NvTelemetrySendAnonymousEvent`; +0x88 =
    `NvTelemetrySendAnonymousEvent_2`; +0x90/+0x98/+0xa0 =
    `NvTelemetrySendFeedback_3/4/5`; +0xa8 =
    `NvTelemetrySendFeedback_2`; **+0xb0 = `FreeTelemetryString`**
    (m_freeTelemetryString — o "handler de resposta" da 38 era o
    liberador da string que o `_2` devolve); +0xb8 =
    `GetActivityById`; +0xc0 = `ReleaseActivity`; +0xc8 =
    `AddActivity`; +0xd0 = `SetLocalizedEndpoints`; +0xd8 =
    `DeleteActivity`; +0xe0/+0xe8/+0xf0/+0xf8 = consents de
    usuário/dispositivo (get/set); +0x100 =
    `SubscribeForTelemetryNotifications`; +0x108 =
    `UnsubscribeFromTelemetryNotifications`; +0x110 = `DeviceId`;
    +0x118 = `DeviceIdFree`; +0x120 = `SetDistributedTracingState`;
    +0x68 = `UninitializeTelemetry`. Cada ponteiro crítico tem
    throw "Check m_... failed" com arquivo e linha
    (`nv_maxine_client_telemetry.cpp`, linhas 2131–2224); os sem
    check são opcionais. **Portão do +0x30:** o bloco `_2` +
    subscribe só é carregado se `*(param_1+0x30) != 0` (o
    shared_ptr do assinante) — com assinante, o caminho é
    `SendEvent_2` + `FreeTelemetryString`; sem, é `SendEvent`.
    O check do +0xb0 é condicional: só dispara se alguma função
    que devolve string estiver carregada. `f1b00` = carregador da
    DLL (`LoadLibraryEx` interno, throw "Failed to load dll with
    error code: " + `GetLastError()`). `f1cd0` = callback de
    notificação do subscribe: tipos 0..5 → métodos virtuais
    0..5 do objeto em +0x30 (0/1/2 com std::string, 3/4/5 com
    vector). Ordem de vida: ctor `ef0e0` (zera +0x40..+0x127,
    carrega a DLL, pega `InitializeTelemetryStandalone_2` em
    +0x60, chama-o com o deviceId) → `f0cf0` → subscribe →
    destrutor `ef850` (unsubscribe, Uninitialize, decrementa o
    shared_ptr, `FreeLibrary`).
  - **`NvAFXPLUGIN_RegisterTelemetryCallback` — RESOLVIDO: é um
    EXPORT do Core (ordinal 31, RVA 0xa2ab0), não um import.**
    Nenhum DLL do pacote exporta esse nome — quem chama é o
    hospedeiro de fora. Corpo: log "[AUDAPI]
    NvAFXPLUGIN_RegisterTelemetryCallback" e grava param_1/param_2
    em +0x58/+0x60 do singleton magic-static `9d460`
    (`&DAT_1802c2e60`, o estado global do AUDAPI — OUTRO objeto,
    não o Telemetry). Único chamador interno: o `6cc30`
    ("Initializing Core Audio IO", call em `0x18006dc33`), que
    registra o callback de telemetria do campo +0x20 da struct de
    config (e o de eventos, do +0x18). O `6cc30` tem um único
    chamador: o `36cd0`, que chama `6cc30(param_1 + 0x8b0)`.
  - **P2b-resto — RESOLVIDO (slot 11 de Q): `1f1610` é o deleting
    destructor do SourceReaderCallback.** Escreve a vtable nas
    duas posições, libera os COM em Q+0x128 e Q+0x130 via slot 2
    (Release), `DeleteCriticalSection` em Q+0xf8,
    `_Mtx_destroy_in_situ` em Q+0x138, destrutor do std::string
    em Q+8, `free(param_1)` se `param_2 & 1`. O slot 11 (`f15b8`)
    é só um wrapper que chama `1f1610(objeto-8)`. Bônus: Q+0x120
    = reader antigo, Q+0x128 = media source, Q+0x130 = segundo
    objeto COM (provável descritor ou device manager).
  - **P2b-resto — PARCIAL (slot 3 de Q): `fc130` retorna a
    constante 0x78 = 120, sem argumentos e sem efeitos.** Zero
    chamadas diretas em todo o Core — só pode ser chamado via
    vtable (slot 3). Significado sem prova (capacidade? timeout?
    tamanho de struct?); fica para a 40.
  - **P3 — NÃO RESOLVIDO (nome oficial) / mecanismo documentado:**
    thunk de 32 bytes, forma única nos 572 registros válidos:
    `mov rcx,[rdx+X]; add rcx,imm; jmp alvo` (o `this` vem do
    campo +X do objeto em rdx, soma deslocamento fixo, salta para
    o método real) + thunks só-`jmp` (ex.: `0x1800259d0`, 66×).
    A tag (0x2e=46 / 0x36=54) NÃO se correlaciona com o conteúdo
    do thunk (todos `rcx <- rdx`, `add:rcx`, imediatos todos
    positivos, X sem correlação) — codifica algo fora do thunk.
    Registros espalhados por quase todo o `.rdata` (0x229008–
    0x2ab03d; 903 candidatos, 572 válidos; 489× em corridas de 5
    bytes), não uma tabela única — o último termina antes da
    string "BCryptOpenAlgorithmProvider". Mecanismo = ABI de
    herança múltipla do MSVC (adjustor thunk — fontes: blog da
    Microsoft/Raymond Chen e artigo RTTI MSVC). Eliminados:
    vtable, RTTI COL/CHD/BCD, Guard-CF FIDs (Guard CF desligado),
    `.pdata`/`.xdata`, import, delay-load, vtordisp clássico
    (`sub ecx,[ecx+x]; sub ecx,y; jmp` — diferente do nosso).
    clang/clang-cl indisponíveis. Para a 40: classificar a
    estrutura que contém cada corrida e testar a tag contra o
    alvo do `jmp`.
  - **`1e0fb0` — RESOLVIDO: entrada de carregamento de arquivo.**
    Copia param_2 (5 campos) → P+0x60..0x70; converte o caminho
    para wide e chama `1e0de0(P, caminho_wide, 1)`; sucesso marca
    P+0x78 = 1 e retorna 0; falha retorna -200 (0xffffff38).
    Portão: caminho ou campo +2 zerado → -200 sem tentar.
  - **`126390` — RESOLVIDO: wrapper do `126460` com o portão do
    preset.** Se `*(param_1 + 0x140) != 0`, chama
    `126460(param_1, 0)`; em erro loga "Node graph initialization
    failed with status " com o código 0x125 = 293 e retorna o
    erro; sem preset, retorna 0 sem reconciliar.
  - **`1e0ce0` — RESOLVIDO: getter de dimensões/formato do vídeo.**
    Preenche struct de saída de 16 bytes (param_2); sob o mutex
    em param_1+1, se o objeto existir, chama o **slot 22 (0xb0)**
    da vtable dele; senão usa o padrão (local_48 = 0x100000000).
    NÃO escreve P+0x10. O slot 22 fica como pista para a 40.
  - **Novos portões (pensamento do programador):** o portão do
    +0x30 (modo simples vs completo do Telemetry); o portão
    condicional do `FreeTelemetryString`; o padrão "Check m_...
    failed" com dois níveis de exigência (críticos com throw,
    opcionais sem check); o portão do preset no `126390`; o
    portão de entrada do `1e0fb0` (-200); o portão do slot 23
    (só se P+0x10 != 0); a ordem de vida do Telemetry (abre, usa,
    fecha na ordem inversa).
  Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA39.md`
  (595 linhas); nova seção §10.58. Abertos para a 40: P+0x10 (o
  `37a90` inteiro, o slot 6 de Q, o reaproveitamento do holder, o
  slot 22), P3 (estrutura que contém as corridas; tag × alvo do
  `jmp`), slot 3 de Q (o significado do 120), o callback em +0x20
  da struct de áudio (quem preenche no objeto maior), o nome
  oficial dos ids internos 21/0/17. OTA offline só com decisão do
  Tonny.

### 10.59. Rodada 40 (2026-12-05). P+0x10 resolvido (negativo); vtable de Q completa; P3 e slot 3 avançam; `36cd0` é código morto.

**P+0x10 — RESOLVIDO como negativo (não existe escritor no Core).**
`37a90` inteiro (`LoadFileForLocalProcessorBGstream`, r39c): portão
`param_4==0` ou `*(param_4+0x168)==0` → −41; `local_258 = param_4+0x110`
(slot do holder, sessão+0x2b48); tipo 1 = arquivo (imagens jpg/png/jpeg/bmp,
vídeos mp4/avi/mkv/mov, senão −10006; `_waccess` → −10005; imagem +
`param_3==0` → `df770`; vídeo → `1e0990`); tipos 3/4/5 = dado já disponível;
sem caminho → −10001; tipo inválido → −40. `1e0990` (CoreR40): −200 sem data
callback; P==0 → aloca 0x80 e zera tudo; P existe e P+0x78!=0 → destrói via
`1df580`, realoca; P existe e P+0x78==0 → **REUSA sem zerar** (hipótese da
r39 confirmada no código); depois `1e0fb0`, e slot 6 (StartCapture) ≥ 0 → 0,
senão −204. `1e0de0` (CoreR40): `f16e0(P, caminho, flag)` — 3 args provados
no disassembly (o Ghidra rendeu 0 — correção C12); `MFCreateSourceResolver`,
slot 3 `CreateObjectFromURL`, slot 0 `QueryInterface`, slot 8 +
`MFRequireProtectedEnvironment` → −0x7fffbffb se protegido; **se
`*(char*)(P+0x10)!=0` → slot 23 (`SetDimensions`) com (P+8, P+0xc, 0, 0)** —
só lê (confirmado no assembly: `cmp %r12b,0x10(%rdi)` em `0x1801e0ef9`);
slot 12 (`RegisterCallback`, `local_48 = 0x801df4c0`, `uStack_78 = P+0x68`);
slot 4 (`Open`, caminho, 1); slot 20 (`SetFPS`, 30, 1); senão −200. `1e0fb0`:
copia params → P+0x60..0x70, chama `1e0de0`, P+0x78=1 em sucesso. `1df580`:
slot 0x38 em Q, slot 0x10 (Release), libera vector P+0x48 e string P+0x18.
`1e0bd0`: trava mutex slot+8; se P!=0 e P+0x78!=0 → slot 0x38, `1df580`,
`*slot=0`. `fd500` (slot 6, StartCapture): `"[VIDSRC] Starting capture"`,
`EnterCriticalSection(Q+0xf0)`, slot 9 = `ReadSample(0xfffffffc, 0, 0)`.
`f81b0` (slot 7, StopCapture): `"[VIDSRC] Ending capture"`, Q+0xcd=0,
Q+0x180=1, libera reader Q+0x120, media source Q+0x128 e D3D Q+0xc0 (aviso
`"Non-zero refcount while releasing"` + `"D3dDevice"`). `31780` (único
chamador do `37a90`, 3 call sites, todos com `param_2=NULL` — a saída nunca
é usada): handler de notificação de atividade do OBS Sink — tipo 1 = estado
(1 inativo longo, 2 inativo curto, 3 ativo → inicia streaming), tipo 2 = app
tracker (1 DLL carregada, 2 DLL descarregada, 3 streaming iniciado,
4 streaming parado, 5 ativado a partir de inativo, 6 totalmente inativo);
os 3 caminhos copiam a spec de BG (272 bytes, sessão+0x2a38) e chamam
`37a90(cópia, NULL, 0, sessão+0x2a38)`. `df770` (imagem estática, WIC:
`CoCreateInstance` da `IWICImagingFactory`, `"Could not create IF. Err: "`,
data callback em `param_2+8`). Varredura de todo o `.text`: os únicos
`movb $1,+0x10` são cor de nó da `std::_Tree` — **nenhuma função escreve
P+8/P+0xc/P+0x10**. Layout da região de BG da sessão: +0x2a38 = spec (272 B);
+0x2b48 = slot do holder; +0x2b50 = mutex do holder; +0x2ba0 = data callback;
+0x2ba8 = mutex do BG.
**O mecanismo PROVADO (CoreR40c):** slot 23 = `207280` (`SetDimensions`):
`Q+8=1; Q+0x10=largura; Q+0x14=altura; se (p4 && p5) { Q+0x18=p4; Q+0x1c=p5;
} return 0;` — **quem escreve as dimensões é o próprio `SetDimensions`,
DENTRO de Q**. Slot 22 = `207170` (`GetInfo`): `out={0, 3, largura, altura,
Q+0x18, Q+0x1c, Q+0x20 (qword), Q+0x28 (qword), Q+0xc}`. Slot 20 = `2072c0`
(`SetFPS`): só grava Q+0x30/Q+0x38 se Q+0x20 e Q+0x28 (fps da fonte) != 0
(erros `"Cannot set the FPS to 0…"`, `"Cannot have FPS Denominator as 0!"`,
`"Could not set the FPS as the source FPS is 0!"`). Slot 12 = `207250`
(`RegisterCallback`): copia callback → Q+0xe0 (de +8), Q+0xe8 (de +0x10),
Q+0xcc (de +0x1c). `207d00` (carregador paralelo, 1.328 linhas): `local_b4==1`
→ `1f16e0` (arquivo/MF); `==2` → `1ff200` (câmera/DShow); chama slot 12 e
então **`if (*(char*)(lVar47+0x11)!=0) slot23(Q, largura+0x14, altura+0x18,
+0x1c)`** — o padrão é usado ao vivo no carregador paralelo. `207d00` não
tem call direto em `.text`, mas É referenciado como VA de 8 bytes em
`0x262bc0` (VA `0x180263fc0`), numa tabela de ponteiros em `0x180263fa8`
(`2077a0, 20a3c0, 207d00, 207c80, 207ae0, 20a380, 207c10, 207bf0, 20a400, …`)
— método virtual alcançável, não código morto; a classe fica pendente.
`1eb750` (outro chamador do `1f16e0`): Q local, slot 5, slot 7, `1df4d0` —
nem ele chama o slot 23. **Conclusão: o ramo do `SetDimensions` no `1e0de0`
é código morto nesta build no caminho do BG.** Pendente: quem preenche a
spec do BG (UI/preset, fora do Core) e identificar o construtor em
`0x1800815e0` (inicializa +0x2938..0x2bc0, `-1` em +0x2a18 e +0x2b48) — o
`-1` em +0x2b48 pode tocar o slot do holder.
**`1f16e0`** (CoreR40b): `SourceReaderCallback`, 0x1a0 bytes; nomes de classe
no decompile (`SourceReaderBase`, `SourceReaderCallback`); Q+0x24=1,
Q+0x30=1, Q+0x40=1, **Q+0x78=1**, Q+0x90=1, Q+0xdc=−1, Q+0x120=1, mutex
Q+0x138, critical section Q+0xf8, string Q+0x88; Q+0 e Q+8 =
`SourceReaderCallback::vftable` (o da base é sobrescrito pelo da derivada);
**retorna `*param_1 = Q+8`** (o `this` ajustado). Erros: `"[VIDSRC] Invalid
capture pointer"` (0x80004003), `"[VIDSRC] Failed to allocate source reader
callback"` (0x8007000e). **`1ff200`** (CoreR40c):
`SourceReaderCallbackForDShowDevices`, 0x168 bytes, `ISampleGrabberCB::
vftable` + `SourceReaderBase::vftable` → sobrescritos com o da derivada;
mesma inicialização-base; retorna `*param_1 = Q+8`.
**Vtable de Q completa — `SourceReaderCallback::vftable` em `0x180262148`
(26 slots):** 0=`f2a74` (QueryInterface), 1=`f16d0` (AddRef), 2=`f2b2c`
(Release), 3=`fc130` (120), 4=`fc140` (`Open`: grava o byte do 3º arg em
Q+0x78), 5=`fc830`, 6=`fd500` (StartCapture), 7=`f81b0` (StopCapture),
8=`f2b70`, 9=`f85d0` (EnumerateSourceReaderModes), 10=`f4a50`
(ConfigureNativeModes), 11=`f15b8` (→ `1f1610` deleting dtor), 12=`207250`
(RegisterCallback), 13=`fd480`, 14=`fb2f0`, 15=`faec0`, 16=`fd4c0` (thunk
adaptador), 17=`fb2e0`, 18=`fae60`, 19=`fae00`, 20=`2072c0` (SetFPS),
21=`207400`, 22=`207170` (GetInfo), 23=`207280` (SetDimensions), 24=`205b70`,
25=`2071f0`.
**P3 — PARCIAL (avanço):** 572 registros válidos `[tag][RVA]`
(0x2e/0x36); varredura de todas as tags: 711 registros, **tags em quantidade
TODAS ≡ 6 mod 8** (0x0e:37, 0x2e:493, 0x36:79, 0x3e:21, 0x7e:9, 0x86:7,
0xce:10, 0xd6:5); 165 corridas; maior corrida 60 entradas em `0x18027ec7e`.
64 bytes ANTES de cada corrida: **todas as 165 "outro"** — nenhuma vtable,
COL ou ASCII ≥8; corridas perto de TypeDescriptors RTTI e strings
(`"bad cast"`, `"string too long"`, `"iostream"`, `"Entered Initialize MTC
Core"`, `"[CRMAIN]"`, `"NvBroadcastClientCore"`, `"MTC Core Loaded"`); os
registros ficam **soltos no `.rdata`, não dentro de nenhuma estrutura**.
Thunks: 402 diretos (0 saltos), 170 com 1 salto; 117 alvos finais distintos,
todos em `.text`, NENHUM como VA de 8 bytes no arquivo; maiores:
`0x180006280` (96), `0x1801bacd4` (86 — stub de import para a IAT),
`0x180022310` (39), `0x180025a00` (30), `0x1801bae5c` (29 — stub de import).
Tag × slot de vtable: **571 de 572 alvos em NENHUMA vtable**; 0x2e: X
32..496, imm 8..64528; 0x36: X 32..400, imm 8..1552. **0 referências
RIP-relativas em `.text` para as corridas; 0 relocações (3.297 entradas);
0 ocorrências de VA/RVA de início de corrida como valor de 4 ou 8 bytes.**
Forma exata (32 B): `mov rcx,[rdx+X]; add rcx,imm; jmp alvo` (+ thunks
só-`jmp`, ex. `0x1800259d0`). Mecanismo = adjustor thunk de herança múltipla
do MSVC; nome oficial segue sem fonte.
**Slot 3 de Q — PARCIAL (o 120):** `fc130` = `return 0x78;` (120) — `mov
$0x78,%eax; ret`. Aparece como VA de 8 bytes 6×, em 3 vtables. Vtable de Q
confirmada começando em `0x180262148` (slot 3 = `fc130`, slot 4 = `fc140`…).
Outras duas vtables (`0x180262038`, `0x180263138`) têm `fc130` em 2 slots
consecutivos, cercados por stubs `df0e4`. Zero chamadores diretos; `call
*0x18(%rax)` 130× em `.text` (padrão genérico de slot 3 COM, amplo demais).
Slots 0–2 são IUnknown (slot 2 = Release provado pelo helper `1df4d0`:
`call *0x10(%rax)`), então o slot 3 é o primeiro método próprio de
`SourceReaderCallback`; slot 4 é `Open`, não `OnFlush` — **não é
`IMFSourceReaderCallback`**. Significado do 120 segue aberto (candidatos:
capacidade, timeout, tamanho de struct — 120 não é o tamanho de Q, 0x1a0,
nem do Q DShow, 0x168).
**`36cd0` — PARCIAL (código morto nesta build):** 31 linhas — copia strings
`pai+0xfc10 → +0xa30`, `+0xfc18 → +0xa38`, `+0xfc38 → +0xa58`; chama
`6cc30(pai+0x8b0)`; guarda o resultado em `pai+0xf564`. **0 chamadores no
Core inteiro** (`.text` de 600.310 linhas); **0 referências VA8** (só 1 RVA4
= a própria entrada `.pdata`); busca binária por VA de 8 e de 4 bytes: 0
ocorrências. Provável código morto nesta build, ou invocado de fora do Core.
O objeto maior (campos até +0xfc50 e +0xf564) e quem preenche `pai+0xfc10..`
seguem abertos.
**`1df4c0` — NÃO é função (correção C14):** thunk adaptador de 12 bytes em
`0x1801df4c0`: `mov %edx,%r8d; mov %ecx,%edx; xor %ecx,%ecx; jmp 0x1801df4f0`
(rearranja args, pula para o handler real). `1df4d0` = helper de Release
(`mov (%rcx),%rcx; if rcx: call *0x10(%rax)`).
**Correções:** C12 — `1f16e0` no `1e0de0` tem 3 args (P, caminho, flag),
não 0. C13 — a struct de callback do slot 12 no `1e0de0`: `local_48 =
0x801df4c0` é o endereço do código do callback; `uStack_78 = P+0x68`.
C14 — `1df4c0` não é função, é thunk adaptador. C15 — o flag de dimensões
tem DOIS níveis: P+0x10 é o flag de ENTRADA do holder (nunca escrito);
o flag que o `SetDimensions` escreve é **Q+8** (com Q+0x10 = largura e
Q+0x14 = altura), lido de volta pelo `GetInfo`.
**v0.4 (novos, itens 101–105):** holder de fonte de vídeo com flag
"dimensões informadas" + largura + altura no padrão `SetDimensions`/
`GetInfo`; `SetFPS` só aceita fps se o fps da fonte for conhecido (com as
3 mensagens de erro); callback de leitura com thunk adaptador de 12 bytes;
reuso do holder ao trocar o BG (reusa se não carregado, destrói + realoca
se carregado — lógica do `1e0990`); loader de imagem estática via WIC
(`IWICImagingFactory`) para BG estático.
Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA40.md`.
Contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos). Abertos para
a 41: P+0x10-resto (quem preenche a spec do BG; identificar o construtor em
`0x1800815e0` e o `-1` em +0x2b48), P3-resto (nome oficial), slot 3-resto
(significado do 120), `36cd0`-resto (exports; o objeto maior),
slots 13/14/15/17/18/19/21/24/25 de Q, a tabela de métodos em `0x180263fa8`,
a vtable em `0x180262038` (provável `SourceReaderBase::vftable`), o nome
oficial dos ids internos 21/0/17. OTA offline só com decisão do Tonny.

### 10.60. Rodada 41 (2026-12-05). Singleton global do Core (construtor `1f0a0`, acessador `2e520()`); 120 = `ERROR_CALL_NOT_IMPLEMENTED`; vtable de Q 100% mapeada (26 slots, 3 Inits); `36cd0` é a thread de áudio; P3 avança (CFG descartado, adjustor thunk confirmado); 6 correções à 40 (C18–C23).

**Singleton global do Core — RESOLVIDO.** `1f0a0` (908 linhas, CoreR41b) é o
construtor do objeto global único em `.data` em `0x1802b2f70`. Quem chama
`1f0a0` (5 locais, sempre o mesmo objeto): `0x18002e575` (dentro de `2e520()`,
o acessador), `0x18003115b` (em `30e50`, handler de troca de GPU, acessador
inlinado), `0x180031524/0x180031569/0x1800315b2` (em `31180`, outro handler
de GPU, acessador inlinado 3×). `2e520()` é o padrão MSVC "magic static"
(`_Init_thread_header`, constrói na 1ª vez, `atexit` com o destrutor,
`_Init_thread_footer`). O destrutor é `24290` (via thunk `2269d0`: `lea
0x1802b2f70,%rcx; jmp 0x180024290`; 299 linhas, CoreR41f): destrói os vetores
em `+0x3020`/`+0x3030`/`+0x3028` (elementos 0x50/0x20), os ponteiros em
`+0x30a0`/`+0x2f10`/`+0xf2a8`, o mutex em `+0xf070`, os handles das threads
em `+0xf538`/`+0xf540` e `+0xf578`/`+0xf580`, e chama `24e10(+0xfc10)`.
**O singleton NÃO tem vtable** (nem o ctor nem o dtor escrevem um ponteiro
de vtable) — não há nome oficial de classe no RTTI; o identificador é a tag
de log `[CRMAIN] ` (string em `0x18022a9e8`). O construtor base é `20aa0`
(chamado em `this+8`: zera `+0x0..0x17`, põe `0xf` em `+0x28` — `std::string`
vazia). `1f0a0` chama `07fce0` em `this+0x3200` — **a sessão** (ver abaixo).
Atenção: o Ghidra tipou `param_1` de `1f0a0` como `undefined4 *`, então os
offsets `param_1 + N` no decompile são DWORDs (×4 = bytes); ex.:
`param_1 + 0xc80` = byte `+0x3200`. O construtor monta uma string de
data/hora (`_time64` + `_localtime64_s` + `std::stringstream`):
`AAAA-MM-DD_HH-MM-SS` (separadores `-`, `_`, `-`), usada com
`"audio_no_effect"` e `".wav"` — **nome de arquivo `.wav` com timestamp**
(gravação de áudio) e efeito de áudio padrão. Strings lidas do DLL: `"-"`
(`0x18022af80`), `"_"` (`0x18022ba9c`), `".wav"` (`0x18022ba94`).
**Mapa de campos do singleton:** `+0x8` sub-objeto base; `+0x8b0` sub-objeto
(2×0x40); `+0x2f10`/`+0x30a0` ponteiros; `+0x3020`/`+0x3028`/`+0x3030`
vetores; `+0x3200` **a sessão**; `+0x5C38` **spec do BG** (= sessão+0x2a38);
`+0x5D48` **slot do holder do BG** (= sessão+0x2b48, nasce `-1` no dword
baixo); `+0xbc00`/`+0xbc08` e `+0xbc30`/`+0xbc38` filas da sessão (704 B por
entrada); `+0xbd60` mutex da sessão; `+0xf070`/`+0xf108` mutexes; `+0xf2a8`
ponteiro; `+0xf2e0` estado da GPU (`-1` = nenhum); `+0xf2e4` nome da GPU
(string); `+0xf3f0` GPU Device ID; `+0xf3f4` GPU subSystemId; `+0xf400`
tabela; `+0xf538`/`+0xf540` handle/id da thread `2b450`; `+0xf548` HWND;
`+0xf550` device notification; `+0xf558` nome da classe da janela; `+0xf560`
retorno da thread `36d50`; `+0xf578`/`+0xf580` handle/id da thread `377d0`;
`+0xf589` flag; `+0xfc10` sub-objeto (`24e10`); `+0xfc18` ligado a
`"audio_no_effect"`. **O construtor em `0x1800815e0` — RESOLVIDO:** é
`07fce0` (5.691 linhas, CoreR41), inicializador por zeramento do sub-objeto
em `r14+0x3200`, com `-1` em `+0x130/+0x27b0/+0x28e0/+0x2a18/+0x2b48`
(relativos ao sub-objeto). **O `-1` em sessão+0x2b48 — RESOLVIDO (C22):** a
sessão É o sub-objeto em singleton+0x3200, então o slot do holder nasce
`0x????????FFFFFFFF` (dword baixo `-1`, alto nunca escrito). **Quem
preenche a spec do BG — segue pendente:** nenhum escritor no Core; vem da
UI/preset, fora do Core (a r42 rastreia o outro DLL/preset).
**`36d70` — "Maxine Core initialization" (CoreR41e, 444 linhas).** Log
`"Entering Maxine Core initialization"`, tag `[CRMAIN] `. Ordem:
`4a840()`/`524b0()` (falha → `"Error in core initialization"`, `-0x1d58`);
`SetPriorityClass(ABOVE_NORMAL, 0x8000)`; singleton (`2e520()`), trava o
mutex em `+0xf108`; `"Initializing MTC Core"`; `2d9a0(singleton,
singleton+0xf2e0)` (estado da GPU); copia tabelas para `+0xf400`;
`344c0(singleton)`; lança as 4 threads; `3e480(singleton)`. **As 4 threads**
(todas via `_beginthreadex` + trampolim `16610`, par `{singleton, func}`):
`2b450` = janela de troca de dispositivo (`RegisterClass`, wndproc `4aad0`,
`CreateWindowExA`, HWND em `+0xf548`, `SetWindowLongPtrA(GWLP_USERDATA,
singleton)`, `RegisterDeviceNotificationA` em `+0xf550`, loop `GetMessageA`
até `WM_QUIT`, `"Destroying device change window of display adaptor"`,
`UnregisterDeviceNotification`, `UnregisterClassA`; handle/id em
`+0xf538`/`+0xf540`, e se `+0xf540 != 0`, `terminate()`); `36cd0` = áudio
(`6cc30`, "Initializing Core Audio IO"); `377d0` = monitor de performance
da GPU (`"Perf monitor is going to be initialized for GPU name ="` + nome
em `+0xf2e4` + `" GPU Device ID = "` + `+0xf3f0` + `" GPU subSystemId = "`
+ `+0xf3f4`; `173f40()`, callback `3fdf0`, `175b90(..., 1, deviceId,
subSystemId)`; `"Failed to initialize perf monitor."`; handle/id em
`+0xf578`/`+0xf580`); `36d50` = sessão (`33830(singleton, 0)`, retorno em
`+0xf560`, **só lançada se `90dd0(sessão) != 0`**). `90dd0` (CoreR41f):
trava o mutex em sessão+0xbd60, retorna o total de itens pendentes em duas
filas (head/tail em `+0xbc00`/`+0xbc08` e `+0xbc30`/`+0xbc38`, entradas de
704 bytes = 0x2c0) — o portão da thread da sessão. **Correção C21:
`36cd0` NÃO é código morto** — é a thread de áudio, lançada indiretamente
(o endereço é passado como dado ao `_beginthreadex`, não como `call`).
**O objeto maior até +0xfc50 — RESOLVIDO:** é o singleton global
(`0x1802b2f70`), que vai até pelo menos `+0x10000`; não é um objeto
separado.
**120 — RESOLVIDO.** `fc130` = `mov $0x78,%eax; ret` — retorna 120 (0x78),
confirmado byte a byte (`b8 78 00 00 00 c3`). **120 =
`ERROR_CALL_NOT_IMPLEMENTED`** (Win32, Microsoft Learn, "System Error
Codes (0-499)": *"120 (0x78) — This function is not supported on this
system."*). Os 3 slots da base (`SourceReaderBase`, 10 slots:
`[df0e4×3, fc130×3, df0e4×4]`) que retornam 120 são os 3 métodos **Init**
(slot 3 = InitDShow, slot 4 = InitFromFile/URL, slot 5 =
InitFromMediaSource); cada derivada sobrescreve só os Init que suporta e
herda o 120 nos outros (Q herda o 120 no slot 3; DShow sobrescreve o slot 3
com `03380` e herda o 120 nos slots 4 e 5). Um único stub de 6 bytes é o
"não implementado" dos 3 Inits. **`03380` (Init DShow, CoreR41d):**
`IFilterGraph` (GUID `{56a868b1-0ad4-11ce-b03a-0020af0ba770}`), slot 3 =
`ICaptureGraphBuilder2::SetFiltergraph`, cria o filtro SampleGrabber,
`ISampleGrabber` (IID `{6b652fff-11fe-4fce-92ad-0266b5d7c78f}`), slot 8
(configurar); logs `"Failed to get video interfaces! err :"`,
`"Failed to set capture filter graph! err :"`,
`"Failed to create an instance of the Grabber filter"`,
`"DShow: Failed to get the pointer to Grabber interface:"`,
`"DShow: Failed to configure the source reader err :"`. **`fc140` (Init de
arquivo/URL, CoreR41d):** `MFCreateAttributes(5)`,
`SetUINT32(MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING
{0f81da2c-b537-4672-a8b2-a681b17307a3}, 1)`,
`SetUnknown(MF_SOURCE_READER_ASYNC_CALLBACK
{1e3dbeac-bb43-4c35-b507-cd644464c965}, this-8)`,
`MFCreateSourceReaderFromURL(url, attrs, &this+0x120)` sob CS (`+0xf0`),
`FUN_1801f66c0(this-8)` ("config src reader"); logs `"file create attrib
failed:"`, `"file create src from file failed:"`, `"file create cap attrib
failed:"`, `"config src reader failed:"`,
`"Successfully initialized source reader for file playback"`. **`fc830`
(Init de dispositivo/MediaSource, CoreR41d):** slot 8 do MediaSource
(presentation descriptor), `MFRequireProtectedEnvironment` — se S_OK
(conteúdo EXIGE DRM), devolve `E_FAIL` (`0x80004005`) e loga
`"require prot env:"` (**recusa conteúdo protegido por DRM**); mesmos
atributos MF que o slot 4; `MFCreateSourceReaderFromMediaSource(source,
attrs, &this+0x120)`; fonte guardada em `+0x128` (AddRef); slots 8 e 9 da
primária; `f66c0`.
**Vtable de Q — 100% mapeada (26 slots, todos decodificados).**
`SourceReaderCallback` (RTTI: COLs `0x18026dfb8` offset 0 e `0x18026e0c8`
offset 8) herda de `IMFSourceReaderCallback` (primária @ `0x180262110`, 6
slots) E de `SourceReaderBase` (secundária @ `0x180262148`, 26 slots).
Primária: 0=`f2a60` (QueryInterface — monta GUIDs, chama `f2be0`; string
`"undefined"` em `0x18022ba28`), 1=`f16c0` (AddRef — ANOMALIA, §abaixo),
2=`f2a80` (Release — ANOMALIA), 3=`f2510` (OnReadSample — ANOMALIA),
4=`fec0` (OnFlush, `xor eax,eax; ret` = S_OK), 5=`fec0` (OnEvent, idem).
Secundária: 0=`f2a74`, 1=`f16d0`, 2=`f2b2c` (thunks `sub rcx,8; jmp`
para a primária), 3=`fc130` (120), 4=`fc140`, 5=`fc830`, 6=`fd500`
(StartCapture — `"Starting capture"`, `"NULL reader"`,
`"Successfully started capture"`), 7=`f81b0` (EndCapture — `"Ending
capture"`, libera reader `+0x120`, fonte `+0x128`, D3D `+0xc0` com aviso
`"Non-zero refcount while releasing"`), 8=`f2b70` (SetMediaType —
slot 10 da primária ou `f2d90`; põe `+0xC8=1`), 9=`f85d0`
(EnumerateModes, 1.403 linhas — `"Enumerating source reader modes"`,
`"...with supported resolutions"`, `"...with supported FPS and
resolutions"`, `"Enumerating all modes for the device"`,
`"No native media types / modes found for the device."`), 10=`f4a50`
(ConfigureNativeMediaType, 1.149 linhas — `"Found native mode with
MediaType: ("`, `"Failed to verify native MediaType with enumerated
mode. MediaType Id: "`, `"Failed to set current media type (native): "`,
`"An invalid device is selected"`, chama o slot 11), 11=`f15b8`
(thunk → `f1610`, lançador de exceção de telemetria com o caminho-fonte
`C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\
nv_maxine_client_telemetry.cpp`, linha `0x88f` = 2191 — revela a árvore de
build `maxine-clients/maxine-thin-client/core/libs/`), 12=`07250`
(copia campos: `+0xe0/+0xe8/+0xcc`), 13=`fd480` (getter byte `+0x79`),
14=`fb2f0` (getter dword `+0x7c`), 15=`faec0` (getter byte `+0x5c`),
16=`fd4c0` (setter byte `+0x5c`), 17=`fb2e0` (getter qword `+0x60`),
18=`fae60` (GetSourceReader travado — reader `+0x120` + AddRef, CS
`+0xf0`), 19=`fae00` (GetMediaSource travado — fonte `+0x128` + AddRef),
20=`072c0` (SetFPS — `"Cannot set the FPS to 0. Please choose FPS>0!"`,
`"Cannot have FPS Denominator as 0!"`,
`"Could not set the FPS as the source FPS is 0!"`; grava `+0x30/+0x38`),
21=`07400` (UpdateFrameTiming — QueryPerformanceCounter/Frequency),
22=`07170` (GetMode — struct `{0, 3, width, height, cropW, cropH,
fpsNum, fpsDen, flags}`), 23=`07280` (SetMode — `+0x8=1, +0x10, +0x14,
+0x18/+0x1c` se crop), 24=`05b70` (CreateD3DDevice —
`D3D11CreateDevice(NULL, HARDWARE, 0, 0x800 /* VIDEO_SUPPORT */)`,
device em `+0xc0`), 25=`071f0` (FindModeIndex — tabela de 12 modos em
`0x180263e10`: 3840×2160, 2560×1440, 1920×1080, 1440×1080, 1280×960,
1280×720, 1024×768, 1024×576, 960×720, 960×540, 640×480, 640×360;
retorna o índice ou -1; modo atual = índice 0). **Correção C18:** os slots
13/14/15/17/18/19 NÃO apontam para `fa130` — são funções pequenas e
distintas (a r40 foi enganada pela fusão do Ghidra; o script novo
`DecompileAddrsR41d.java` cria a função antes de decompilar e desfez a
fusão). **Correção C19:** o slot 3 da vtable PRIMÁRIA de Q não é `return
120` — o 120 é o slot 3 da SECUNDÁRIA; a primária tem slot 3 = `f2510`
(OnReadSample). **Correção C20:** a vtable de `SourceReaderBase` tem 10
slots, não 26 (a r40 listou os slots 12-25 de Q como se fossem da base).
**ANOMALIA da vtable primária (nova, r42):** `f16c0` (AddRef), `f2a80`
(Release) e `f2510` (OnReadSample) NÃO desmontam como início de função
(objdump linear e Ghidra forçado dizem "(no instruction)"; `f16c0` é o
último byte de um `call` em `f16bc`; `f2510` é o último byte de um `movdqu`
em `f250d`, dentro de `f24e0`; `f2a80` cai no meio de `f2a60`). Mas as
entradas SÃO as certas (os thunks da secundária pulam para elas, e a classe
DShow compartilha o `f16c0` como AddRef). Hipótese: a região
`f1600..f2600` está com a desmontagem dessincronizada (dados no meio do
código). O `OnReadSample` (`f2510`, chegada de quadro) é o item nº 1 da
r42. **`fa130` (572 linhas, CoreR41):** telemetria `MicPerfInfo` (JSON com
`clientId`, `clientVer`, `userId`, `externalUserId`, `idpId`,
`eventSchemaVer`, `event`, `MicPerfInfo` com `GDPRCategory="functional"`,
`personalization="deviceOnly"`, `micUsageDuration`, `micModelLoadTime`,
`micPacketsRenderedPerMin`, `micApplicationNameList`, `micActiveEffects`;
exceção `"Trying to send non-anonymous telemetry anonymized."` se
`param_4 != 0`). **Não é método de Q.**
**Tabela de métodos em `0x180263fa8` — RESOLVIDO:** é o slot COL
(`0x18026e280`) da vtable `CameraSourceReader`, seguido da vtable
(`0x180263fb0`, 14 entradas). Não é uma tabela separada — layout padrão
MSVC (COL + vtable). O mesmo vale para Q (COLs `0x18026dfb8`/`0x18026e0c8`)
e para `SourceReaderBase` (COL `0x18026df38`). **Correção C23:** a vtable
`CameraSourceReader` tem 14 entradas, não "15+" (a `20a4f0`, logo depois,
é a função seguinte). Os 14 métodos (`2077a0` destrutor, `20a3c0`
SetDimensions, `207d00`, `207c80` GetFormat, `207ae0` retorna `+0x38`,
`20a380`, `207c10` retorna `+0x78`, `207bf0`, `20a400` StartStreaming
(`"[VIDSRC] Start streaming"`, erro `-204`), `20a2f0` GetState,
`2079f0` StopStreaming (erro `-205`), `20a310` Disconnect, `207c60`
(`E_POINTER` se sem fonte), `20a3f0` `E_NOTIMPL`) foram decompilados na
r41c (244 linhas). O objeto interno (`+0x8`) é uma interface COM com
slot 2=Release, slot 6=Start, slot 7=Stop, slot 13=GetState, slot 14=?,
slot 22=GetFormat. **Correção: `CameraSourceReader` herda de
`IInputSource`, NÃO de `SourceReaderBase`** — por isso os slots não se
alinham com Q.
**Vtable em `0x180262038` — RESOLVIDO:** é o slot 3 da vtable
`SourceReaderBase::vftable`, que começa em `0x180262020` (COL
`0x18026df38`). A vtable é `[df0e4×3, fc130×3, df0e4×4]` (10 slots).
**P3 — PARCIAL (avanço grande):** 711 registros no total (0x2e:493,
0x36:79, 0x0e:37, 0x3e:21, 0x7e:9, 0xce:10, 0x86:7, 0xd6:5); maior corrida
60 em `0x18027ec7e`; 208 corridas. **Load Config do PE: RVA 0x0, tamanho
0 — não existe Load Config, não existe CFG neste DLL; a tabela NÃO é a
`GuardCFFunctionTable`** (CFG descartado de vez). **`adjustor thunk`
confirmado como nome oficial** (Raymond Chen, "The Old New Thing": o
stub que ajusta o `this` e pula para o método — exatamente o `sub rcx,8;
jmp` de Q). A forma `mov rcx,[rdx+X]; add rcx,imm; jmp` é a variante
vtordisp (Clang, teste `microsoft-abi-vtables-virtual-inheritance-
vtordisps.cpp`). **O nome oficial da TABELA `[tag][RVA]` continua aberto.**
Há estruturas coladas às corridas em `.rdata` (antes: `00 05 ec 27 00 06
49 03 00 12…`; depois: `62 80 62 00 00 61 09 3a 80 62 00 00…`).
**Ids internos 21/0/17 — PARCIAL (sem avanço):** nenhum enum/string/tabela
no binário dá o nome oficial. Papéis continuam: 21=VSR, 0=GreenScreen,
17=vinheta.
**Método novo:** varredura RTTI completa do Core (`rtti.py`): 240 COLs,
240 mapeamentos COL → vtable (`rtti_out.txt`). Leitura direta de bytes do
DLL (vtables, COLs, GUIDs, thunks) sem depender do Ghidra — foi isso que
desfez a fusão da r40. Scripts novos: `DecompileAddrsR41d.java` (cria a
função antes de decompilar), `DecompileContainingR41e.java` (decompila a
função que contém um endereço), `ListDisasm.java`/`ForceDisasm.java`.
**Correções:** C18 — slots 13/14/15/17/18/19 de Q não apontam para
`fa130`. C19 — slot 3 da primária de Q não é `return 120`. C20 — vtable
de `SourceReaderBase` tem 10 slots, não 26. C21 — `36cd0` não é código
morto (thread de áudio). C22 — o `-1` em sessão+0x2b48 está resolvido
(holder nasce `0x????????FFFFFFFF`). C23 — vtable `CameraSourceReader`
tem 14 entradas, não "15+".
**v0.4 (novos, itens 106–108):** 3 inicializadores separados por tipo de
fonte (dispositivo / arquivo / DShow) com erro padrão "não implementado";
checar antes de abrir (logar o motivo exato se a câmera não abrir, em
vez de falhar em silêncio — padrão do `MFRequireProtectedEnvironment`);
modo arquivo como caminho oficial de teste (o Init de arquivo do
Broadcast = o nosso teste com vídeos, v0.3.1).
Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA41.md`.
Contagem inalterada (3 resolvidos, 5 parciais, 0 desconhecidos). Abertos
para a 42: anomalia da vtable primária (`f16c0`/`f2a80`/`f2510` —
re-desmontar `f1600..f2600`, prioridade o `OnReadSample`); quem escreve a
spec do BG (fora do Core); P3-resto (nome oficial da tabela; tag ×
alvo); as filas da sessão (`90dd0`, 704 B por entrada) e o `33830`;
`6cc30` (áudio), `173f40`/`175b90`/`3fdf0` (perf), `344c0`/`3e480`/`2d9a0`;
helpers de modo (`fbc40`, `f14a0`, `f1150`, `fd6c0`, `fd4d0`, `fd750`,
`f1970`, `f2d90`, `f66c0`); o `f1610` e a árvore de build; o resto do
`1f0a0` (tabela `+0xf400`, vetores `+0x3020`, sub-objeto `+0xfc10`).
OTA offline só com decisão do Tonny.

### 10.61. Rodada 42 (2026-12-05). Anomalia da vtable primária RESOLVIDA (não existia — endereço errado na r41); OnReadSample lido por inteiro; Inits de dispositivo/arquivo; 33830/6cc30/perf/telemetria/OTA; 6 correções (C24–C29).

**Anomalia da vtable primária — RESOLVIDA (C24).** A r41 disassemblou o
endereço errado (`0x1800fXXXX` em vez de `0x1801fXXXX`). No endereço
certo: AddRef `0x1801f16c0` (`mov eax,1; lock xadd [rcx+0x120],eax; inc
eax; ret`, refcount em `this+0x120`, 16 bytes, folha sem frame, SEM
entrada no `.pdata`); Release `0x1801f2a80` (0xab bytes, `.pdata`
`0x1801f2a80..0x1801f2b2b`; em 0 loga `"Deleting source reader callback
instance"` e chama o destrutor via slot 11 da secundária, `edx=1`);
OnReadSample `0x1801f2510` (0x550 bytes, `.pdata`
`0x1801f2510..0x1801f2a60`); QueryInterface thunk `0x1801f2a60` (`mov
r9,r8; mov r8,rdx; lea rdx,[ptr]; jmp 0x18021628d`, sem `.pdata`);
thunk AddRef secundária `0x1801f16d0` (`sub rcx,8; jmp f16c0`). Vtable
primária @ `0x180262110` (COL `0x18026dfb8`, `.?AVSourceReaderCallback@@`):
`[f2a60, f16c0, f2a80, f2510, fec0, fec0]`. Secundária @ `0x180262148`
(COL `0x18026e0c8`, off 8): 26 slots. Construtor `1f16e0` escreve os
dois vptrs. Classe DShow (`0x1802630e8`) compartilha o mesmo AddRef e o
mesmo thunk. Lição: endereço curto "fXXXX" é ambíguo — sempre
`0x1801fXXXX`; folha/thunk sem frame não aparece no `.pdata`.

**OnReadSample (`0x1801f2510`) — RESOLVIDO, MAIOR PARTE.** Assinatura
COM: `OnReadSample(hrStatus, dwStreamIndex, dwStreamFlags, llTimestamp,
pSample)`. Entra em `EnterCriticalSection(this+0xf8)` e sai com
`LeaveCriticalSection` em todos os caminhos. `dwStreamFlags==2`
(ENDOFSTREAM) → log `"End of stream reached"` (205); se `+0x80==0`,
marca `+0x81=1` e retorna 0; senão monta PROPVARIANT `{vt=VT_I8,
valor=this+0x70}` e chama slot 8 do leitor (`SetCurrentPosition`,
GUID_NULL) + `PropVariantClear`; log `"Seeking back to start point for
playback"` (207) e re-arma `ReadSample(-4, 0, NULL...)` via slot 9 —
**é o loop do vídeo de fundo**. `hrStatus<0` → `"Cannot read sample
from the device."` (215); `hr==0xC00D3704` (MF_E_END_OF_STREAM) →
`"Hardware MFT failed to start streaming - device likely in use"` (218)
+ callback de erro em `+0xf0` com `(4, this+0xdc)`, retorna 1. Normal:
`pSample==NULL` → `"Received empty data."` (238); senão slot 45 do
sample (`GetTotalLength`; 0 → `"Empty data frame received."` 231) e
slot 40 (`GetBufferByIndex`; falha → `"Failed to get buffer from
sample"` 235 + `f2240`); `f2240(this)`; QI `IMF2DBuffer` (GUID
`{7DC9D5F9-9ED9-44EC-9BBF-0600BB589FBB}`) + `f1de0` (falha → `"Failed to
lock video buffer"` 256); callback de quadro em `+0xe8` com `(buffer,
totalLength, this+0x1c, this+0x18)`; libera os objetos; se `+0x188==0`,
re-arma `ReadSample(-4, 0, NULL...)`, senão `"End Capture initiated."`
(318).

**Slots MF confirmados via IDL pública do Wine (complemento).**
`IMFSourceReader`: SetCurrentPosition=8, ReadSample=9. `IMFSample`
herda `IMFAttributes` (33 slots): GetBufferByIndex=40,
GetTotalLength=45. `IMFMediaSource` herda `IMFMediaEventGenerator`:
CreatePresentationDescriptor=8. `IMF2DBuffer::Lock2D`=3,
`IMFMediaBuffer::Lock`=3. `IMFAttributes`: GetUINT32=7, GetUINT64=8,
GetGUID=10, SetUINT32=21. **QueryInterface (C27):** `0x18021628d` não é
função — bloco de 7 thunks de import; o primeiro pula para a IAT
`0x1802295b8` = ordinal 219 do **SHLWAPI.dll** = **`QISearch`**.
QITAB @ `0x1802622a8` tem 1 entrada: `{&IID_IMFSourceReaderCallback,
offset 0}` + NULL. **GUIDs:** `0x18023acc0` =
`MF_SOURCE_READER_ASYNC_CALLBACK`; `0x18023acd0` =
`MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` (=1); `0x1802622c8`
= `IID_IMFSourceReaderCallback`; `0x180261cd0` = GUID_NULL.

**`f2240` — contabilidade de quadro:** `"In FPS: X"` a cada 150
quadros (linha 1400, QueryPerformanceCounter/Frequency) + evento de
telemetria `"Frame_Ingest"` a cada quadro (via `173f40` + `176760`, 3º
arg 0/1 pela paridade do contador). **`f1de0` — trava o buffer e
normaliza para top-down:** nulls → `"Lock buffer scanline storage
pointer is null"` (83, -0x7fffbffd), `"Output stride storage pointer is
null"` (87), `"Input is invalid (0)"` (91, -0x7ff8ffa9); sem 2D:
`IMFMediaBuffer::Lock` (slot 3), stride = `this+0x60`, negativo →
última linha; com 2D: `IMF2DBuffer::Lock2D` (slot 3), stride negativo →
inverte as linhas no lugar via buffer temporário em cache (global
`0x1802dc250`, tamanho `0x1802dc258`; logs 122 e 114).

**Mapa de campos de Q — CORRIGIDO (C26):** `+0x120` refcount,
`+0x128` leitor (`IMFSourceReader`), `+0x130` fonte (`IMFMediaSource`),
`+0xf8` critical section, `+0x138` mutex, `+0x80` flag de loop, `+0x81`
flag EOS, `+0x70` posição de seek (I8), `+0x78` flag "primeiro quadro",
`+0xe8` callback de quadro, `+0xf0` callback de erro, `+0xdc` arg do
callback de erro, `+0x188` flag fim de captura, `+0x18c` contador de
quadros, `+0x198/+0x190` timestamps, `+0x60` stride padrão, `+0x1c`
altura, `+0x18` largura.

**`fc830` (Init de dispositivo, slot 5) — RESOLVIDO.** `this`=Q+8;
fonte slot 8 = `CreatePresentationDescriptor` → falha `"create present
desc failed:"` (428); `MFRequireProtectedEnvironment`==0 → erro
-0x7fffbffb `"require prot env:"` (437) — **DRM recusado**;
`MFCreateAttributes(&attr,5)`; SetUINT32(ADVANCED_VIDEO_PROCESSING,1);
SetUnknown(ASYNC_CALLBACK, callback primário em this-8); falha →
`"create cap attrib failed:"` (453); sob CS libera leitor antigo
(`+0x128`) e fonte (`+0x130`); `MFCreateSourceReaderFromMediaSource` →
falha `"create src reader from src failed:"` (464); grava a fonte em
`+0x130` (AddRef); flag==0: `"Configuring source reader"` (478), slot 8
`ConfigureSourceReader` — falha → se byte +1, `"Resolution not
supported, trying with camera's supported list"` (484), retry; senão
`"Falling back to default configuration"` (491), `f66c0` — falha →
`"config src reader failed:"` (495); flag!=0: slot 9
`EnumerateSourceReaderModes` — falha → `"enum src reader modes
failed:"` (475). Sucesso → `"Successfully initialized source reader"`
(505). **`fc140` (Init de arquivo, slot 4) — RESOLVIDO.** Seta `+0x80`
(loop)=param_3 e `+0xb4`=1; mesmos atributos;
`MFCreateSourceReaderFromURL` → falha `"file create src from file
failed:"` (531); senão `f66c0` — falha → `"config src reader failed:"`
(538); sucesso → `"Successfully initialized source reader for file
playback"` (556). Sem cheque de `MFRequireProtectedEnvironment` e sem
liberar leitor/fonte antigos.

**`f1610` — destrutor (C25, corrige r41 slot 11).** `f15b8` = `sub
rcx,8; jmp 0x1801f1610`: zera os dois vptrs, libera `+0x128` e `+0x130`
(slot 2 = Release), `DeleteCriticalSection` (`+0xf8`), destrói `+0x138`,
destrutor base em `+8` (`0x180205800`), `free` se deleting & 1
(0x1a0 = 416 bytes). O slot 11 NÃO é "ThrowTelemetryError".

**`33830` — iniciador de sessão (RESOLVIDO).** Lê a spec do BG
(`singleton+0x2a38`, como local) e escolhe 3 handlers em
`+0xfbf0/+0xfbf8/+0xfc00` por (`90f10`, `90dd0`==0): contagem==0 →
`+0xfc00=31770` se flag senão NULL, `+0xfbf8`=NULL, `+0xfbf0=32a20`;
contagem>0 → `+0xfbf8=3ce40`, `+0xfc00=31770` se flag senão NULL,
`+0xfbf0=3d0d0` se !flag senão `32a20`. Grava `2bf70` em `+0x2ba0`,
`37a90` num local; lê `+0x2f04/+0x2f08`, `+0x3058/+0x305c`, GPU
`+0xf2e0`, `+0x2f34/+0x2f38/+0x2f50/+0x2f54`; flag =
(`+0xf576!=0 && param_2==0`); config offline via `20e70`; lançador
`7d800(singleton+0x2668, config, 3fdf0, flag)`; limpeza `22260`/`23b40`.
**`90f10`:** leitura travada de `sessão+0xbd0c` (mutex `+0xbd60`).
**`90dd0`:** contador da fila da sessão, **704 B por entrada**.
**`3fdf0`:** repassa para `3fc60` via acessador `2e520()`.
**`173f40`:** acessador do singleton de telemetria (magic static,
`atexit`, `&DAT_1802c4e40`).

**Perf/telemetria — RESOLVIDO.** `175b90`: `"[PRFMON] Perf monitor Init
called"` (46); ETW via `1785b0`, sessão `"maxine_profiling_session"`
(falha → `"Failed to initialize ETW tracer instance"` 51, -4); System
Stats via `17b570` (falha → `"Failed to initialize System Stats
instance"` 56); inicia via `17cac0`. `344c0`: valida TensorCore GPU
(`4a840`/`524b0`); falha → `"Init telemetry graphic driver validation
failed | Not Tensorcore GPU."` (1843), descarta eventos (`"Discarding N
event(s) queued before telemetry init ended"` 1851), -7512; guarda
init duplo `+0xf700` (`"Telemetry already initialized"` 1856); junta
thread anterior (`+0xf708/+0xf710`, aborta se mesma thread); `+0xf798`=1;
worker `347e0` via trampolim `16610` + `_beginthreadex` (corpo do
`347e0` pendente).

**OTA/GPU — RESOLVIDO.** `3e480`: candidatos = GPU atual (`+0xf2e0`) +
enumeração `106a80` (sem duplicatas); vazia → `"No tensor-core GPU
candidate available for OTA validation."` (4520), -7512; por candidata
`"Validating the Video OTA for GPU index = N"` (4525),
`7e110(singleton+0x2668)`; falha → `"Video OTA validation failed for
GPU index = N. Trying next tensor-core GPU if available."` (4527);
passou mas `2db00` falhou → `"Video OTA validation passed but GPU info
refresh failed for GPU index = N..."` (4534); passou → copia info da
GPU (0x120 B) para `+0xf2e0` e `+0xf400`, `"Selected GPU index = N
after successful Video OTA validation."` (4540), 0; todas falharam →
`"Video OTA validation failed for every tensor-core GPU candidate."`
(4544), -7513. `2d9a0`: `"Finding best GPU device"` (4480); `105ec0`
falha → `"Unable to select a CUDA GPU device | returning err code:
-7512"` (4487), `*param_2=-1`; senão `2db00`.

**Áudio `6cc30` — RESOLVIDO, MAIOR PARTE (578 linhas).**
`"Initializing Core Audio IO"` (94), `"Force-cleaning NVVAD"` (99),
`NvAFXPLUGIN_StopPipeline(0)`, `"Calling Map Dispatch Table"` (103),
`NvAFXPLUGIN_MapDispatchTable(param_1)`, enumera endpoints por tipo
(`NvAFXPLUGIN_EnumAudioEndpoints`, 4 tipos; logs 111/112/113), vetor
de entradas 0x404 B (via `6ad90`), `NvAFXPLUGIN_GetDefaultAudioEndpoint`,
`NvAFXPLUGIN_RegisterEventCallback`,
`NvAFXPLUGIN_RegisterTelemetryCallback`, `NvAFXPLUGIN_StartPipeline`.
Meio do fluxo (quadro a quadro) pendente.

**Helpers de modo — RESOLVIDO.** `fbc40` = fourcc→nome (ARGB32, AYUV,
DV25/50, DVH1/DVHD/DVSD/DVSL, I420, IYUV, M4S2, MP43/MP4S/MP4V, MPG1,
MSS1/2, NV11/12, P010/16, P210/16, RGB24/32/555/565, UYVY, WMV1/2/3,
WVC1, Y210/16, Y410/16, Y41P/T, Y42T, YUY2, YV12, YVU9, YVYU, v210/16,
v410). `f14a0` = copia descritor de modo (0x2c B + vetor de 8 B).
`f1150` = busca de string em mapa. `fd6c0` = formata float (fps) em
string. `fd4d0` = contagem de modos `(fim-início)/0x30` (entradas 0x30
B). `f1970` = pega/calcula stride padrão (`MF_MT_DEFAULT_STRIDE` slot
7, ou `MF_MT_FRAME_SIZE` slot 10 + `MF_MT_SUBTYPE` slot 8 +
`MFGetStrideForBitmapInfoHeader`, SetUINT32 slot 21; logs 169/194,
falhas 164/196). `f66c0` = `ConfigureSourceReaderDefaults` (escreve
`+0x18/+0x1c/+0x20/+0x24/+0x28/+0x30/+0x60/+0xa8/+0xac/+0xb0/+0xd0/+0xe0/+0x128`;
mapa campo a campo pendente). `fd750`/`f2d90` = verificação/configuração
de modo (logs `"Frame rate mismatch..."`, `"Frame size mismatch..."`,
`"subtype mismatch..."`, `"Found decodable mode with MediaType:"`).

**Quem escreve a spec do BG — FORA DO CORE (RESOLVIDO, PARCIALMENTE).**
Nenhum endereço no Core escreve `sessão+0x2a38`; o Core só a lê
(`33830`, `1f0a0` lê `global_config.bin`). Quem escreve é a camada de
aplicação/UI (`NvBroadcast.exe` ou preset) — verificar nos outros DLLs
na r43.

**P3 — nome oficial SEGUE ABERTO.** 684 registros, 183 corridas, 141
alvos; thunks 16 B (324) ou 19 B (360), `mov rcx,[rdx+disp]; add
rcx,imm; jmp alvo`; disp múltiplo de 8 (32–400), imm múltiplo de 8
(8–61648); tag (3 bits baixos = 6): `0x2e` (493), `0x36` (79), `0x0e`
(37), `0x3e`, `0x7e`, `0x86`, `0xce`, `0xd6`; 1º registro da corrida
geralmente `0x36`, resto `0x2e`. Tag NÃO se correlaciona com disp, imm,
alvo, posição, tamanho ou região (~0 em todos os testes). Corridas
soltas no `.rdata` (perto de RTTI/strings), nada no DLL referencia a
tabela; thunks em região densa de funções pequenas do `.pdata`
(`0x180217000–0x180219000`).

**`1f0a0` — resto lido.** Construtor global (907 linhas, lido por
inteiro): monta `.wav` com timestamp + `"audio_no_effect"`, lê
`global_config.bin`; strings `"DisplayAdaptorNotiWindow"`,
`"OPENCV_IO_ENABLE_OPENEXR=1"`. Mapa campo a campo pendente.

**Ids 21/0/17 — sem avanço** (sem enum no binário; 21=VSR,
0=GreenScreen, 17=vinheta).

**Correções desta rodada:** C24 (anomalia não existe, endereço errado
na r41), C25 (slot 11 = destrutor, não "ThrowTelemetryError"), C26
(`+0x128`=leitor, `+0x130`=fonte), C27 (ordinal 219 = `QISearch` do
SHLWAPI), C28 (`IID_IMFMediaSource` =
`{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`, confirma C9 da r32), C29
(slots 40/45 do sample = `GetBufferByIndex`/`GetTotalLength`; slot 8
da fonte = `CreatePresentationDescriptor`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2,
3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 43:** P42a (quem escreve a spec do BG — outros DLLs);
P42b (nome oficial da P3); P42c (corpo do worker `347e0`); P42d
(interior de `7e110` e `106a80`); P42e (`f66c0` campo a campo); P42f
(meio do `6cc30`); P42g (`1f0a0` campo a campo); P42h (OTA offline —
só com decisão do Tonny). Itens novos v0.4: v0.4-42a (ADVANCED_VIDEO_
PROCESSING=1 no Source Reader), v0.4-42b (loop de vídeo com seek I8 +
re-armar ReadSample), v0.4-42c (inversão de stride negativo com buffer
temporário em cache), v0.4-42d (guarda de DRM com log claro),
v0.4-42e (log "In FPS: X" a cada 150 quadros).

### 10.62. Rodada 43 (2026-12-05). Validador OTA e enumerador de GPU fechados por dentro; worker de telemetria 347e0 lido por inteiro; f66c0, meio do 6cc30 e 1f0a0 mapeados campo a campo; P3 em 6 binários do pacote; escritor da spec do BG segue sem existir no Core (prova negativa completa); 4 correções (C30–C33).

**Spec do BG — RESOLVIDO EM PARTE (prova negativa completa).** A spec
está em **singleton+0x2a38**, 0x190 bytes (C30: o mapa da r41 dizia
sessão+0x2a38 = singleton+0x5c38 — errado; sessão+0x2a38 nunca é
acessada no Core). Layout: +0x00 type (int; 1=arquivo, 3/4=dados em
memória), +0x08 path/data (ptr), +0x10 size (int), +0x110 holder
(`1e0bd0`), +0x168 data_callback (`2bf70`, escrito por 33830).
Varredura disp32 de **todo o `.text`**: +0x2a38 tem exatamente 7
ocorrências (6 em `31780`, 1 em `33830`); +0x5c38 tem 1 (movups em
0x1800832f7 dentro de `7fce0`, base=sessão → sessão+0x5c38).
**Única escrita na spec em todo o Core: 33830 escreve +0x168.**
Type/path/size nunca são escritos por nenhum código do Core.
**C31:** "7fce0 zera param_1+0x2a38" era leitura errada do Ghidra —
7fce0 (0x18007fce0..0x180086462) não contém nenhum deslocamento
0x2a38; seus writes são em sessão+0x5bd0..0xacd8. **Segundo site
`lea 37a90` — RESOLVIDO:** é o `39f20` (0x180039f20..0x18003cb04,
1.653 linhas), o corredor da execução offline (ProcessMediaFile):
registra `37a90` como callback de carregamento de BG na config da
execução (contexto singleton+0x2bf8) e `2bff0` em singleton+0x2d60;
logs `"ProcessMediaFile: engaging live-pipeline passthrough for the
offline run -- live_video_effects_active=... live_mic_effects_active=...
live_spkr_effects_active=..."`, `"face zoom effect id="`, `"bg effect
id="`, `"relight effect id="`, `"frame-gen effect id="`, params
`"specular"`, `"qualityLevel"`, `"quality"`/`"performance"`,
`"outputWidth"`, `"bnr_strength"`, `"rec="`, `"studio_voice="`.
`31770` = stub que retorna 1 (handler "não faz nada" da tabela de
33830; case 0x26 do SetObject). `5fdf0` (case 0x1c) = ligar o efeito
CamBkgreplace (chama `5a640`). `NVMXNCLT_GetObject` (92f0) =
despachante por ID numérico (IDs 0xb–0xd, 0x1b, 0x1f, 0x30, 0x31, 0x35,
0x3f, 0x4c, 0x4e, 0x4f, 0x53, 0x54, 0x55; tamanhos 0x18/0x10/0x20/
0x4b8/8/0x88/3/0x40/0x58) — copia PARA FORA via `59190`/`592b0`;
nenhum ID tem tamanho 0x190 e nenhum devolve ponteiro interior.
`SetObject` (9ab0 → `5b170`): nenhum ID tem tamanho 0x190; o switch
não escreve +0x2a38. **6ede0/a3920 — HIPÓTESE, NÃO RESOLVIDO:**
`6ede0` ("backgroundSourceUpdate") despacha por type em +4 ∈ {0,1}
para `a3920`, mas `a3920` loga
`"GINAPI_PushAudioSamplesToDeviceS16: Invalid parameter handle"`
(áudio) e retorna -405; `6ede0` tem 0 call sites diretos e 0 xrefs —
só via ponteiro/vtable ou outro DLL. Conclusão: o escritor de
type/path/size **não está no Core**; pendência R44: MCP exe / UI
(IPC) / exportação não documentada / utilitário OTA.

**P3 nos outros DLLs — RESOLVIDO EM PARTE.** Script
`~/.cache/bc43/p3_other_dlls.py` (mesma detecção da r40) em todos os
DLLs/EXEs do pacote: Core **572** (0x2e 493 / 0x36 79); `NVPrxy64.dll`
**225** (132/93); `dxil.dll` (Microsoft) **151** (121/30); utilitário
OTA **150** (123/27); câmera virtual x64 **29** (19/10); MCP exe
**26** (19/7); **0** em NVI2.dll, NvTelemetry64.dll, NvMaxineVAD,
MSVCRTExt, NVI2UI, NVPrxy32, NvInstallerUtil, MaxineThinClientExt,
libcrypto, libcurl, libssl, opencv_world4100, psl, d3dcompiler_47,
dxcompiler, ffmpeg, libEGL, libGLESv2, vk_swiftshader,
NvVirtualCameraFilter_x86, Electron exe, setup.exe, vc_redist.
Prova: o padrão **não é coisa da NVIDIA** — existe no dxil.dll da
Microsoft e em outros binários C++ MSVC, e não existe em nenhuma
biblioteca C. O thunk já é oficialmente "adjustor thunk" (Raymond
Chen). O nome oficial da "tabela" segue aberto — e provavelmente não
é uma tabela: os registros estão soltos no `.rdata`, sem referência.
**C32:** opencv tem **0** registros na validação estrita; o "1.340"
da r36 contava padrão mais largo (tag+RVA sem validar o thunk).

**Worker de telemetria `347e0` — RESOLVIDO.** 0x1800347e0..0x180036cc1
(0x24e1 B), thread de **uma só passada** criada por `344c0` (trampolim
`16610` + `_beginthreadex`): inicializa o SDK, dispara a thread de
eventos da sessão, drena a fila, marca +0xf700=1, retorna. Se +0xf718
ligado na entrada: `"Telemetry initialization aborted"`, `"Discarding
N event(s) queued before telemetry init ended"`, se +0xf700==0:
`"Telemetry did not initialize; further events this session will be
dropped"`, se +0xf84c: `"Requested telemetry consent N never reached
the SDK"`. Senão: `GetModuleFileNameW` → nome base → app
**`"NVIDIA Broadcast 2.3"`** (0x18022bdd8, 0x14 B); trava mutex
+0xf7a8; `1ad00` (fábrica do objeto SDK, via `ef0e0`) guarda o objeto
em +0xf7a0; `292e0` (consentimento: `"Telemetry consent has been set
to: N"`, N=+0xf848); `49570` (passo de init — corpo pendente R44);
zera +0xfba0; dispara 2ª thread via `_beginthreadex(16610,
{param_1, 32380})`, handle +0xfb18, tid +0xfb20 (se !=0 →
`terminate()`); `41d10`; `44260`; drena a fila via `2a520` (mutex
+0xf748): `"Draining N event(s) queued during telemetry init"`,
despacha por slot 0x10 da vtable do evento, limpa por slot 0x20;
marca +0xf700=1. Tag `[CRMAIN] `. **C33:** `32380` **não** é a thread
de envio de telemetria — é o **handler de eventos da sessão**
(0x180032380..0x180032750): loop em +0xfb48/+0xfba0, despacha
`39240`, `39100`, `29f80`, `29dc0`, `2ba40`, `45a50`; logs `"Spkr
Session Start called"`, `"Session Event handler has exited!!"`.
`41d10` = relator de crash (486 linhas): `"Previous session crashed
| time: ... | exception: ... | module: ... | offset: ... | app
version: ..."`, JSON `"windows-error-reporting"`, `"faultingModule"`,
`"moduleVersion"`, `"faultOffset"`, `"crash_summary.json"`,
`"application/json"`, envio via `4f0f0`/`15270`. `44260` = coletor de
info do sistema (558 linhas): GPU via `2e070` (+0xf2e4),
`RtlGetVersion` do ntdll.dll, JSON via `bac0`/`55e10`.

**Validador OTA `7e110` e enumerador `106a80` — RESOLVIDO.**
Cadeia: `7e110(obj)` = thunk (`add $0x40,%rcx; jmp 1152f0`) →
`1152f0(obj+0x40)` (se `*(obj+0x40)==0` → 0, senão `jmp 12b040`) →
`12b040` (`add $0x3b8,%rcx; jmp 122230`) → `122230(*(obj+0x40)+0x3b8,
device_index)`: `"Starting OTA initialization for device N"` →
`130a30()` + `130aa0(ota, device_index)`; sucesso `"OTA
initialization completed successfully for device N"`, falha `"OTA
validation failed for device N"`; retorna (status==0). `130a30` =
acessor magic-static do singleton OTA em 0x1802ac400 (guarda
0x1802c4978, atexit thunk 0x180227990). `130aa0(ota)`: se `*ota==0`
chama `130ad0()`; se 0, marca `*ota=1`. **`130ad0`**
(0x180130ad0..0x1801316d1, 0x1001 B): monta 6 descritores de feature
OTA (0x28 B, flag 0x71 em +0x20): `NVIDIA_MaxineThinClient` ("NVIDIA
MaxineThinClient Dependency DLLs"), `nvbcast_vfx_gs` ("Green Screen
Models"), `nvbcast_ar_fd` ("Face Detection Models"),
`nvbcast_vfx_lld`, **`nvbcast_ar_gw`** (AR Gaze Warp — OS OLHOS),
**`nvbcast_vfx_rl`** (relighting). Log: `"Using OTA Updates to fetch
SDK files. Please ensure you have installed the latest 572.61 or
later drivers"` — **572.61 embutido como double** em 0x180246c90
(confirmado). Chama `11c000` (getOTAPaths); sucesso → `"VFX Ver: X
AR Ver: Y Nvcv: Z"`, retorno 0; falha → `"NvMaxineLocalProcessor::
getOTAPaths failed"`, retorno **0x13 (19)**. **Resolve a pergunta
antiga ("por que `nvbcast_vfx_rl` falta no manifesto OTA"): não
falta — o Core adiciona `nvbcast_vfx_rl` (e `nvbcast_ar_gw`)
explicitamente em tempo de execução; o manifesto só lista o que o
instalador conhece.** `106a80`: guarda buffer/capacidade → `"Invalid
output buffer while getting tensor-core CUDA GPU candidates."`;
`106080` lista dispositivos CUDA (entradas de 16 B); por entrada
`1063d0`; filtro `arch+0x04 > 0x15f` (351) E `gpuinfo+0x14 != 0`
(tensorCores) — mesmo teste do `isTensorCoreGPU` (r3); ordena por
`105bb0` (std::sort) com `106dd0`; copia até a capacidade; retorna a
contagem. `106df0(index, &entry)`: `{index; ccMajor (attr 0x4b=75);
ccMinor (attr 0x4c=76); smCount (attr 0x10=16)}`; tag `[OFEFCT]`;
erros `"Error in get CUDA device attribute (Multiprocessor count /
Compute capability major / minor). Error = "`. `106dd0` (0x1a B, sem
`.pdata`): "maior que" lexicográfico em +4/+8/+0xc → **decrescente
por (ccMajor, ccMinor, smCount)** — melhor GPU primeiro. `106080`:
init `104ce0(0)`, contagem `1049e0`, `104850`, `104a90` (nome, log
`" CUDA device GPU name =... at index = "`). `1063d0`: PCI bus ID
(attr 0x21) e device ID (0x22) via `104910`; GPUs do sistema via
`19a380` (até 64); match bus+device → arch `19a450`
(NvAPI_GPU_GetArchInfo, versão 0x20010), gpuinfo `19a790`
(NvAPI_GPU_GetGPUInfo, versão 0x20050). Erros: `"Error to get the
devices with comupte capability greater than or equal to 2. Error
Code = "` [sic], `"No Nvidia GPU found."`, `"Failed to get the GPU
info."`, `"Failed to get the GPU architecture info."`; códigos
0xffffe250 (-7088), 0xffffd11f (-12001), 0xffffd120 (-12000).

**`f66c0` campo a campo — RESOLVIDO.** `ConfigureSourceReaderDefaults`
(0x1801f66c0, 1.165 linhas). Q+0x128 = IMFSourceReader; slot 5 =
`GetCurrentMediaType(-4 /* FIRST_VIDEO_STREAM */)`; media type slot
10 = `GetGUID` (`MF_MT_MAJOR_TYPE` {F7E34C9A-42E8-4714-B74B-
CB29D72C35E5}), slot 8 = `GetUINT64` (`MF_MT_FRAME_SIZE`
{1652C33D-D6B2-4012-B834-72030849A37D}, `MF_MT_FRAME_RATE`
{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}). Q+0x18 = largura (FRAME_SIZE
alto), +0x1c = altura (FRAME_SIZE baixo), +0x20 = numerador do fps
(FRAME_RATE alto), +0x24 = denominador do fps (FRAME_RATE baixo;
padrão 1 se 0), +0x28 = cópia de +0x20, +0x30 = cópia de +0x24
(padrão 1 se 0), +0x60 = chave do modo {largura (baixo 32),
denominador do fps (alto 32)} para `f1970` (FindModeIndex, tabela de
12 modos), +0xa8/+0xac/+0xb0 = três dwords logados (provável Data1/2/3
do GUID do subtipo — não confirmado), +0xd0 = 1 (byte, "configurado
com os padrões"), +0xe0 = 1º dword guardado do modo escolhido
(tabela+0x20). Se o modo for achado, aplica com slot 7 =
`SetCurrentMediaType`. Logs: `"[VIDSRC] Attempting to configure
source reader using defaults"`, `"Found native mode with MediaType:
"`, `"Found decodable mode with MediaType: "`, `" | Width: "`,
`" | Height: "`, `" | FPS: "` (%f), `" | Default Stride: "`,
`" | Nominal Range: "`, `" | Color Space: "`, `" | Chroma Siting:
"`, `" | Target subtype: "`. `MEDIASUBTYPE_I420`
{30323449-0000-0010-8000-00AA00389B71} em 0x18025d988.

**Meio do `6cc30` (áudio) — RESOLVIDO.** Loop de enumeração de
endpoints por tipo: 0=`"(Spk)"`, 1=`"(Mic)"`; `NvAFXPLUGIN_
EnumAudioEndpoints` para contagem e depois para preencher o array
(entradas de 0x404 B, type no deslocamento 0); erro **-407
(0xfffffe69)** → `"status is : -407 trying one more time"` e tenta de
novo **uma vez**; sucesso guarda contagem em `puVar14[1]` e array em
`puVar14[3]`; log `"Endpoint Info N [nome] Type: T"`. Fim:
`"Calling Register Event Callback"`, `"Calling Start Pipeline for
pipeline: N"`, caminhos de `param_1+0x198`/`+0x1b8`, falha `"Failed
to initialize pipeline: N"`.

**`1f0a0` campo a campo — RESOLVIDO.** Construtor do objeto global
(0x18001f0a0..0x180020a72, 907 linhas; deslocamentos do decompile em
unidades de 4 bytes — valores abaixo já convertidos). Não-zero:
+0x8b0 objeto de áudio (`20aa0` em +8); +0xb10 = -100; **+0xc20..
+0xc34 = {1, 1280, 720, 32, 30, 1} — config padrão de captura
1280×720, 32 bpp, 30 fps, 1 ativo**; +0x2f50..+0x2fa8 = {21, 0.5f, ?,
2, 1, 0x1000101, 0x1000001, 1, …} (não identificado — o 21 é só um
número, sem prova de ligação com o id 21); +0x3090 = 0x10000;
+0xf558 = `"DisplayAdaptorNotiWindow"`, +0xf560 = -1 (HWND inválido);
+0xfc10 flag "audio dump", +0xfc18 caminho base. Mutexes: +0x958,
+0x9e0, +0xac0, +0xbc8, +0x24a8, +0xf060, +0xf070, +0xf108, +0xf1b0,
+0xf200, +0xf5d8. Chama `7fce0(sessão)` (0x18001f6e7). Nome do .wav:
timestamp `AAAA-MM-DD_HH-MM-SS` + `"audio_no_effect"`; sample rate
48000; writer `74fb0(..., 2 canais, 48000)` se +0xfc10 != 0; caminho
por `13420(..., +0xfc18, "audio_no_effect")`. `"global_config.bin"`.
`"OPENCV_IO_ENABLE_OPENEXR=1"` (`"Error setting EXR env : "`).
`6eda0(+0x8b0, 29410, 294a0, 29460)` — 3 callbacks no objeto de áudio.

**Ids 21/0/17 — sem avanço** (como esperado). Pista nova sem prova:
o 21 em singleton+0x2f50 (§7 da rodada 43).

**Correções desta rodada:** C30 (spec do BG é singleton+0x2a38, não
sessão+0x2a38 — mapa da r41 errado), C31 ("7fce0 zera param_1+0x2a38"
era leitura errada do Ghidra — sem deslocamento 0x2a38 em 7fce0),
C32 (opencv tem 0 registros P3 na validação estrita — o "1.340" da
r36 era padrão mais largo), C33 (`32380` é o handler de eventos da
sessão, não a thread de envio de telemetria).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2,
3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 44:** P43a (quem escreve a spec do BG — MCP exe /
UI / exportação / utilitário OTA); P43b (6ede0/a3920 por inteiro —
fundo ou áudio?); P43c (despacho do 32380: 39240, 39100, 29f80, 29dc0,
2ba40, 45a50); P43d (49570 e 1ad00/ef0e0); P43e (11c000 getOTAPaths por
dentro); P43f (nome oficial da tabela P3 — docs do MSVC/linker);
P43g (ids 21/0/17 — pista do 21 em +0x2f50); P43h (OTA offline — só
com decisão do Tonny). Itens novos v0.4: v0.4-43a
(ConfigureSourceReaderDefaults equivalente + logs Width/Height/FPS/
Stride), v0.4-43b (enumeração de áudio com retry uma vez), v0.4-43c
(captura padrão 1280×720@30 como fallback), v0.4-43d (nome de debug
com timestamp + sufixo, 48000 Hz, 2 canais), v0.4-43e (ranking de
backends por ms/quadro, melhor primeiro), v0.4-43f (lista de features
por nome + log de versões após o init), v0.4-43g (relator de crash no
reinício: time/exception/module/offset/app version).

### 10.63. Rodada 44 (2026-12-05). 6ede0/a3920 é ÁUDIO (não fundo); despacho do 32380, telemetria (49570/1ad00/ef0e0) e getOTAPaths fechados por dentro; id 21 é o qualityLevel do VSR ("performance"); P3 com a hipótese UNWIND_INFO morta e a tabela caracterizada por inteiro; backfill da §5 (rodadas 39–41); 3 correções (C34–C36).

**Spec do BG — RESOLVIDO EM PARTE (o escritor final é o IPC).** A cadeia
de aplicação de efeitos foi fechada por dentro: `8f270` funde TRÊS
vetores de entradas de 0x2c0 B (`obj+0xbc00`, `+0xbbe8`, `+0xbc30`) e
chama `7b770(*(obj+0xbc48), &vetor, parameterUpdate,
backgroundSourceUpdate)`; `7b770` aplica via `7ba20` se `*(obj+0x289)
== 0`, senão copia o vetor para o pendente em `obj+0x190`, põe
`*(obj+0x28a) = 0x0101` e loga `"Live video effect update deferred
while offline resources are active | effects=N parameterUpdate=X
backgroundSourceUpdate=Y"` — `" backgroundSourceUpdate="` é um campo
de log, não uma função. `7ba20` = **BackgroundSourceSwap**: só troca
o BG se parameterUpdate E backgroundSourceUpdate forem verdadeiros e
`*(obj+0x28b) == 0`; portão 1: procura entrada com id 2 no vetor, se
não achar loga `"BackgroundSourceSwap | missing enabled background
replacement effect"` e retorna -0x28 (-40); portão 2: se o "live
background loader" (`*(obj+0x228)`) não existir, loga `"BackgroundSourceSwap
| live background loader is unavailable"` e retorna -0x1d4f (-7503);
chama o loader pela vtable (`(*loader)(novo_BG, &out, 1,
*(obj+0x230))`), depois `115500(obj+0x40, vetor, &generation)` (commit
estrutural); em falha antes do primeiro quadro loga `"BackgroundSourceSwap
| source failed before first-frame commit | generation=... state=...
status=... rollbackState=... rollbackStatus=... elapsedMs=..."`; em
sucesso loga `"BackgroundSourceSwap | committed | generation=... media=...
effectCount=... elapsedMs=..."` e retorna 0. `33830` confirmado por
dentro: escolhe 3 callbacks por `90f10`/`90dd0` em `obj+0x3200`
(`*(obj+0xfc00) = 31770`, `*(obj+0xfbf0) = 32a20` ou `3d0d0`,
`*(obj+0xfbf8) = 3ce40`), registra `37a90` como callback de BG com a
spec (`obj+0x2a38`) como contexto, escreve `*(obj+0x2ba0) = 2bf70`
(spec+0x168 = data_callback), lê o bloco do VSR (`+0x2f04/+0x2f08/
+0x2f34/+0x2f38/+0x2f50/+0x2f54`) e chama `7d800(obj+0x2668, ...,
3fdf0, flag)`. **Conclusão:** type/path/size da spec não são escritos
por ninguém no Core — a spec é só o contexto do callback `37a90`; o
type/path/size do BG vivem na **entrada de efeito** (0x2c0 B, id 2),
criada a partir do `imagePath` que a UI manda por IPC
(`EffectsEnable` → `SetObject` → listas → `8f270` → `7b770` →
`7ba20`). Resta aberto: em qual case do `SetObject`/`5b170` a entrada
id 2 é criada com o path.

**6ede0/a3920 — RESOLVIDO (áudio).** `6ede0` = `NvAFXPLUGIN_StartAudioDump`
(dump de áudio .wav, 48000 Hz, 2 canais, com timestamp; -405 em handle
ruim). `a3920` = despachante de áudio (loga o push, -405 em handle
ruim; 0 call sites diretos). **C34:** a hipótese da r43 ("6ede0 =
backgroundSourceUpdate") estava errada — a string pertence ao log do
`7b770`.

**Despacho do `32380` — RESOLVIDO.** `39240` = MicSessionStart, `39100` =
MicSessionEnd, `29f80` = CamSessionStart, `29dc0` = CamSessionEnd,
`2ba40` = EnableGpuCpuPerfAvgFlag, `45a50` = SpkrSessionEnd. Não há
`SpkrSessionStart` na lista (pendente para a 45).

**Telemetria — RESOLVIDO.** `49570` = "Update Telemetry Endpoint": busca
JSON por libcurl em `https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`,
extrai `eventsUrl`, `feedbacksUrl`, `feedbackAttachmentsUrl` (o binário
tem o typo `"Mising feedbackAttachmentsUrl"`), grava via slot 0x58.
`1ad00` = fábrica, `ef0e0` = construtor (vtable
`NvTelemetry::Maxine::Telemetry`; `InitializeTelemetryStandalone_2` por
`GetProcAddress`; fonte `nv_maxine_client_telemetry.cpp` linhas 2131/
2135; subscribe via `f1cd0`).

**getOTAPaths — RESOLVIDO EM PARTE.** `11c000` não é função no Ghidra;
lido em assembly (0x171 B): valida args, retorna -3 em falha, tag
`[OTAU]`, erro `"OTA Updates Helper: Error, out path list was NULL"`.
`11b760` = o resolvedor: cria o evento `Global\OTA_Utility_Verify_%u`,
para cada feature (0x28 B) loga `[OTAU] Validating <nome>`, resolve
`NVSDK_NGX_OTA_UPDATES_GetPath` por `GetProcAddress` com
`_Init_thread_header` (só uma vez) e a chama — **a resolução do caminho
OTA vive na DLL NGX, não no Core**. `11b6e0`/`11b3c0` = cópia/assign de
`std::vector<FeatureDesc0x28>`.

**P3 — PARCIAL (UNWIND_INFO morta, tabela caracterizada).** O DLL não tem
`.xdata`: os 3.052 `UNWIND_INFO` vivem no `.rdata` (0x27c008..0x2a68d8).
Testes: slots de handler (2.845 UIs verdadeiros, 3.587 slots) — **0/661**
registros; caminhada para trás — 7/661 (coincidência); início de UI/RF
encadeado — 0. **C35:** hipótese UNWIND_INFO morta. IP2State — 0/661
thunks dentro da função do UI mais próximo. FuncInfo: magic
`0x19930520` aparece 1 vez no arquivo, no `.text`. Vtable: 0/551 thunks
com VA de 8 B no `.rdata`. Xrefs: 0 referências à base das tabelas no
`.text` (objdump inteiro, 600.310 linhas). Caracterização: entradas de
**5 B** `[tag][RVA → thunk]`, corridas contíguas (maior: 61 entradas,
0x27ec7e..0x27edaf; 172 corridas; 661 registros / 551 thunks distintos);
thunks sequenciais no `.text` (0x10 B), forma `mov rcx,[rdx+disp]; add
rcx,imm; jmp alvo` = adjustor thunk do MSVC (PMF de base virtual);
tag majoritário 0x2e, 0x36 no início de cada grupo, um 0xfe isolado.
**Nome oficial segue aberto** (candidato: tabela de virtual call stubs
de PMF do MSVC).

**Id 21 — RESOLVIDO.** `64cc0` = `enableVSR` (log `"enableVSR | enable=...
input=WxH output=WxH ..."`, linha 0x5ac): `+0x2f50` é o parâmetro
**`"qualityLevel"`**, `+0x2f48` é `"outputHeight"`. Despacho: 2 ou
**0x15 (21)** → tabela `"performance"` (0x22bb00); 4, 0x13 ou 0x17 →
`"quality"` (0x22bb10). `1f0a0` escreve `*(obj+0x2f50)` e
`*(float *)(obj+0x2f54)` após sucesso de `577a0`/`88c80`. Bloco VSR:
`+0x2f30` enable, `+0x2f34/+0x2f38` input, `+0x2f3c/+0x2f40` input
(cópia), `+0x2f44/+0x2f48` output, `+0x2f4c` flag, `+0x2f50`
qualityLevel, `+0x2f54` float (nome sem prova). Ids 0 (GreenScreen?) e
17 (vinheta?) seguem sem prova.

**Backfill §5 do MAPEAMENTO — FEITO.** Itens 110–122 (r39–r41, 13 itens);
itens da r43 renumerados 110–116 → 123–129. **C36:** a §4.44 rotulava
os itens v0.4 da r42 como "itens 197–201"; são os itens 109–113 do
PLANO §7.3. Restam para a 45: os itens da r42 na §5.

**Correções desta rodada:** C34 (6ede0 é áudio, não backgroundSourceUpdate),
C35 (hipótese UNWIND_INFO da P3 morta), C36 (§4.44: itens da r42 são
109–113 do PLANO §7.3, não "197–201").

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2,
3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 45:** P44a (case do `SetObject`/`5b170` que cria a entrada
id 2 com o path); P44b (nome oficial da P3 — outro ângulo); P44c
(`SpkrSessionStart`); P44d (nome do float em `+0x2f54`); P44e (ids 0 e
17); P44f (backfill §5 com os itens da r42); P44g (OTA offline — só com
decisão do Tonny); P44h (`115500` e `2bf70` por dentro). Itens novos
v0.4: v0.4-44a (BackgroundSourceSwap: prepare/commit/rollback + logs
generation/elapsedMs), v0.4-44b (update adiado com vetor pendente + log
"deferred"), v0.4-44c (fundir 3 listas de efeitos antes de aplicar),
v0.4-44d (presets performance/quality por qualityLevel), v0.4-44e
(endpoints de config por JSON, não fixos), v0.4-44f (carregamento
preguiçoso por GetProcAddress + evento nomeado).

### 10.64. Rodada 45 (2026-12-05). Case 0x1c do SetObject → 5fdf0 fecha o caminho do BG até a sessão (mensagem tipo 12) e até a telemetria; SpkrSessionStart é o case 4 do 32380; o float +0x2f54 é o "strength" do VSR; id 0 (entrada) é o VSR e 17 (interno) é a vinheta; P3 existe em 8 binários MSVC/C++ do pacote e em zero binário C; 115500 é um thunk para o 12e750 e 2bf70 é o data_callback do BG; backfill §5 (rodada 42); 5 correções (C37–C41).

**P44a — case 0x1c → `5fdf0` (RESOLVIDO EM PARTE).** O descritor de 0x38 B que chega por IPC: +0x00 enable, +0x08 int type (1=arquivo local, 2=dados brutos, 3/4=JPG/PNG), +0x10 path/size, +0x18/+0x20 números, +0x28/+0x30 qwords. **O `type` é escrito pela UI/MCP por IPC** — nenhuma função do Core o escreve (o `5b170` copia o descritor verbatim; o `5fdf0` só lê +0x08); o nome `"CamBkgreplace"` é fixo no código. Portão do tipo 2: type==2 com qualquer qword em +0x10/+0x18/+0x20/+0x30 zerado → -42. O `5fdf0`: `cVar15`=1 só se o BG já estava ligado e continua; serializa a **mensagem tipo 12** (`[0]=(12<<32)|enable`, `[1]=3`) via `577a0`+`88c80` para a sessão (`param_1+0x3200`); em falha na transição, retenta com enable=0. O `588d0` traduz (type, path/size) em string: tipo 1 → `"image_type: local_file, file_path: <path>"`; tipo 2 → `"image_type: raw_data, size: <n>, channels: <n>..."`; tipo 3/4 → `"image_type: JPG/PNG, size: <n>"`. O struct de combinação de 176 B: nome (+0x00), modo (+0x20), timestamp (+0x28), vetor de itens 0x40 B (+0x30), descrição (+0x48), flag (+0x68), string do param_6 (+0x70), string (+0x90). O `5a640` posta o lambda (`563c0`) na fila `3db10` (ou chama o `5a390` direto se offline); o corpo do lambda é o `5d590` (achado pela vftable em `0x180233218`, `_Do_call` = `0x18005d590`); o `5a390` finaliza o struct e chama o **slot 0x80 do cliente de telemetria em +0xf7a0 com (struct, &"undefined", 0)** — é telemetria, não aplicação (C39). A aplicação é a mensagem tipo 12: sessão → `130100` → `12f330` (2 chamadas: `0x180130388`, `0x180130531`) → `128fb0` → mapa → `7ba20` (entrada id 2). **Pendente:** o ponto exato no `130100` onde a entrada de 0x2c0 B com id=2 é carimbada.

**P44b — P3 (PARCIAL, avançou).** Varredura em 21 binários com a forma completa do thunk: P3 existe em 8 (Core 572, MCP 26, Telemetry 379, OpenCV 14.659, OTA Utility 150, NVPrxy64 225, dxil 151, câmera virtual x64 29) e em zero binário C. É tabela do compilador MSVC para thunks de PMF com base virtual. Contagem real no Core: **711 registros** (qualquer tag); tags todos ≡ 6 (mod 8) (0x2e=493, 0x36=79, 0x0e=37, 0x3e=21...); 0x36 sempre no início da corrida (79/79); 208 corridas, RVAs não ordenados, 491/771 thunks referenciados. O tag NÃO é o imediato do `add rcx` (0/711) nem o disp32 do `mov`. Internet (complemento): mecanismo dos adjustor thunks confirmado (Raymond Chen 2004; cfe-dev 2013), mas nenhuma fonte nomeia a tabela. Teste da DLL MSVC impossível nesta VM (só `g++`, ABI Itanium). **Nome oficial segue ABERTO.**

**P44c — `SpkrSessionStart` (RESOLVIDO).** Case 4 do `32380`: flag `+0xf9b8`==0 → log `"Spkr Session Start called"` (0x4b9), timestamp (perf counter → ns) em `+0xf868`, chama `2ba40`, registra `"Audio Buffer Speaker Local"` (26 chars) via `173a40`, põe `+0xf9b8`=1. Case 5 = End (chama `45a50` se a flag==1). Simétrico.

**P44d — float +0x2f54 (RESOLVIDO).** É o **`strength`** do VSR: o log do `enableVSR` imprime `" strength="` com o float de +0x2f54; o `1f0a0` compara `*(float*)(param_2+0x38)` com `*(float*)(obj+0x2f54)` e escreve; a string `"strength"` aparece 3 vezes no `64cc0`. Padrão 0.5f. Bloco VSR completo: +0x2f30 enable, +0x2f34/+0x2f38 input, +0x2f3c/+0x2f40 input (cópia), +0x2f44/+0x2f48 output, +0x2f4c flag, +0x2f50 qualityLevel, +0x2f54 strength.

**P44e — ids 0 e 17 (RESOLVIDO).** Switch do `123c50` (entrada → interno): 0→22 (VSR, com 0x15+0.5f), 1→0, 2→2 (BG), 3→0, 4→1, 5→6, 6→6, 7→5, 8→7 (olhos), 15→17 (vinheta), 18→19, 20→frame generation (só flag; log `"Frame generation unavailable; rejecting effect combination before output mode changes"` se `14dd90` falha); default (9–14, 16, 17, 19, 21+) → `"Invalid Effect in JSON"`. **Id 0 (entrada) = VSR** — a hipótese "0 = GreenScreen" está refutada (C37). **Id 17 (entrada) não existe; id 17 (interno) = vinheta** — hipótese confirmada no espaço interno. O 0 do GreenScreen é só o campo +0x188 do nó (fábrica `13bbc0`: AIGS +0x188=0, VSR +0x188=0x15 e +0x18c=0.5f; base `121610` não escreve +0x188; `139980` (FaceBoxDetection) também não). Três espaços de id: entrada, interno, campo +0x188.

**P44h — `115500` e `2bf70` (RESOLVIDO).** `115500` = portão de nulo (`*param_1==0` → -7503) + tail-jump para o `12e750` (o commit de verdade, r14). `2bf70` = data_callback da spec do BG: se a flag em singleton+0xf572 for 0, encaminha para o `79e80(singleton+0x2668, args, 0, 1)`; o `79e80` tem o seu próprio portão (holder+0x28b==0 e contador em holder+0x48 > 0) e chama o `115300(holder+0x40)`, senão -7510.

**Backfill §5 do MAPEAMENTO — FEITO.** Itens 136–140 (r42, v0.4-42a..42e), anexados no fim para não renumerar a §5.

**Correções desta rodada:** C37 (id 0 (entrada) = VSR, não GreenScreen; 17 = vinheta só no espaço interno), C38 (P3 completa tem 711 registros, não 572), C39 (o caminho `5a640`/lambda/`5a390` é telemetria, não aplicação — a aplicação é a mensagem tipo 12), C40 (`115500` não é o corpo do commit — é um portão + salto para o `12e750`), C41 (a C32 da r43 está errada — o OpenCV **tem** P3: 14.659 registros na forma completa).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 46:** P45a (o carimbo do id 2 dentro do `130100`); P45b (nome oficial da P3 — DLL de teste MSVC/clang-cl; significado do tag ≡ 6 mod 8); P45c (o `115300` por dentro); P45d (nomes dos ids de entrada 1, 3, 4, 5, 6, 7 e 18; o flag `+0x108` do tradutor); P45e (o `12e750` por dentro); P45f (o `2ba40` por dentro — nome já conhecido: `EnableGpuCpuPerfAvgFlag`); P45g (OTA offline — só com decisão do Tonny). Itens novos v0.4: v0.4-45a (mensagem tipo 12 para trocar o BG), v0.4-45b (struct de combinação de 176 B), v0.4-45c (telemetria da troca de efeito com tag "undefined"), v0.4-45d (tradutor entrada→interno por switch), v0.4-45e (par qualityLevel + strength com presets), v0.4-45f (data_callback com portão + forward em cadeia).

## RODADA 46 (2026-12-05)

**P45a — o carimbo do id 2 (RESOLVIDO).** O id 2 **não é carimbado dentro do `130100`**: o `130100` é um despachante que copia as entradas de 0x2c0 B verbatim (o laço de cópia copia os 0x2c0 bytes inteiros, inclusive `+0x00` = id) e move o vetor para a lista retida (`12ade0` em `+0x888`); se `graph+0x100==0` ou `graph+0x4b8==0` → log `"NodeGraphRetention | update params requires full reconcile | reason=processor-idle"` e chama o `12f330`; senão tenta o `129510(graph+0x3b8, &copia)` e, se falhar, log `"reason=parameter-update-failed"` e cai no `12f330`. O id 2 nasce **do lado da sessão**: a mensagem tipo 12 (`5fdf0`) faz a sessão montar o vetor com o id de entrada como primeiro int (2 = `CamBkgreplace`). Dois mundos separados: o vetor carrega ids de **entrada** (1–8, 12, 15, 18, 20) e o mapa de presets (`+0x60`, via `123c50`) carrega ids **internos** (0/2/13/…). `7ba20`, `12e750` e `12f330` leem o id de entrada 2 no vetor; `123c50` escreve o id interno no mapa. **O `7ba20` completo:** `(param_3=1, param_4=1)` = live swap (procura id 2; loader probe; `115500` commit; -7505 = recuperação estrutural, não erro; status 0 → espera o primeiro quadro via `1155f0` com 5000 ms se vídeo; falha → `1e0bd0` + `1155f0(...,0)` + `115380` rollback); `(1,0)` = update via `115590` → `130100`; `(0,x)` = caminho local via `115520` (se -7512 → `115580` para tudo). Chamadores do `7ba20`: `0x18007a132` (função `79f80–7a33a`) e `0x18007b967` (função `7b770–7ba16`), ambos sem nome. Ajudantes do vetor: `77b30` = assign do `std::vector<Entrada>`; `76430` = copy ctor; `12ade0` = move (24 B).

**P45b — o tag da P3 (PARCIAL, avançou).** Layout `[tag 1 B][RVA 4 B]` **confirmado** pelo teste de borda: para as 119 corridas com ≥2 registros, o dword 4 B antes do início é RVA→thunk em **0/119** e o dword no fim em 0 — o agrupamento `[RVA][tag]` está refutado. O tag é **por registro**: 111/208 corridas têm >1 tag dentro; 20/567 alvos têm tags diferentes em corridas diferentes. Distribuição de `tag>>3`: 5 → 493 (69%), 6 → 79, 1 → 44, 7 → 21, 0 → 18, resto 1–10. Tags `0xce`/`0xd6` sempre em grupos de exatamente 3 registros; `0x36` em corridas longas (até 60). Refutado: tag não é slot de vtable (0/711 thunks em qualquer vtable) e não correlaciona com o imediato do thunk. **Nome oficial da P3 continua desconhecido — pendência de toolchain Windows** (MSVC/clang-cl; MinGW-w64 cross como teste barato na 47). Hipótese nova: bits altos = categoria da entrada.

**P45c — o `115300` por dentro (RESOLVIDO).** `115300(holder_ptr, frame, tamanho, largura, altura, callback, camada)` = **PushFrame**: `param_1` é ponteiro para o ponteiro do grafo. Chega por dois caminhos: stub em `0x180079e80` (tail-jump, checa `holder+0x28b` e `holder+0x48`, `rcx+=0x40`, `jmp 115300` — o caminho ao vivo; sem entrada no `.pdata`) e call de `0x180079ee8` dentro do `79ea0` (offline). Se `graph+0x4b8==0` (FG não inicializado): vetor retido vazio ou reconciliando ou `camada!=0` → contador rolante global 1..1000, log `"Queue is not created. Not pushing the frame."` só quando o contador == 1 (1 em cada 1000 quadros) → retorna -1; senão clona o vetor retido e chama `12f220` (aplica a combinação) e, se BG pendente e buffer em cache e BG não é vídeo, empurra a imagem de fundo em cache via `12b5b0` (log `"Failing to push cached BG image: "` se falhar; `"Set effect combinations successful during push frame"` no sucesso) → retorna -1. Se FG inicializado: `215ae0()` (HPCtx); `camada==0` → `12caa0` (push real do quadro de vídeo, após `114280()` se o objeto ocioso existe); `camada==1` → gerencia o **buffer de BG em cache** em `graph+0x3b0` (largura `+0x8f8`, altura `+0x8fc`, tamanho `+0x900`; realoca se mudar; `memcpy` do frame) e chama `12b5b0`; outro valor → log `"Unsupported Input layer for push video frame"` → -40. O `79ea0` = PushVideoFrameOffline (`*(holder+0x338)==0` → `"PushVideoFrameOffline: offline video processor not initialized; dropping frame"` → -4).

**P45d — nomes dos ids de entrada + flag `+0x108` (RESOLVIDO).** Tabela do `39f20` (jump table `0x18002ab10`): 1=`CamBkgblur`, 2=`CamBkgreplace`, 3=`CamBkgremoval`, 4=`CamAutoframe`, 5=`CamSuperres`, 6=`CamDenoise`, **7=`CamEffect7` (sem nome oficial — cai no default; o `123c50` o traduz para o nó interno 5 = VSR)**, **8=`CamEyecontact`** (nó interno 7), 12=`CamRelighting`, 15=`CamVignette` (nó 17), 18=`CamVirtualdesklight` (nó 19), 20=`CamFrameGen`; 0, 9–11, 13, 14, 16, 17, 19, 21+ = `CamEffect<N>`. **O `+0x108` do tradutor é o contador de camadas do processador FG** (`graph+0x3b8`): o `143190` termina com `*(param_1+0x108) = nº_de_camadas + 1`; `+0x108==0` = nenhuma camada ainda → cases 1–3 inserem o nó interno 0 (GreenScreen); `+0x108!=0` = já há camadas → case 2 insere o nó interno 13. **Dois `+0x108` diferentes:** no grafo, `+0x108..+0x114` é o handle + id da **thread FG** (o `12f330` grava o handle do `_beginthreadex` ali); no processador FG, `+0x108` é o contador de camadas (= `graph+0x4c0`). Pendente fino: confirmar que `*r13` no `126460` (param_1 do `143190`) é `graph+0x3b8`. **C46 (47ª rodada — CORREÇÃO: a frase "o `+0x108` do tradutor é o contador de camadas do processador FG" é só METADE da verdade):** o `*r13` no `126460` é `*(graph+0x58)` = **o manager** (criado pelo `13ee20`, destruído pelo `13f270`), não `graph+0x3b8` — provado pelo descompilado (`plVar21 = param_1+0x58`) e pelo assembly (`0x180126fc1: lea 0x58(%r15),%r13`). O `+0x108` que o `143190` escreve no fim é, portanto, o contador de camadas **do manager**. E o `+0x108` lido pelo tradutor `123c50` é **dois campos diferentes conforme o chamador**: do `126460` ele recebe o grafo e lê **grafo+0x108 = handle da thread FG** (0 = thread ainda não criada); do `129510` ele recebe o processador FG e lê **FG+0x108 = contador de camadas** (= grafo+0x4c0). Os dois são 0 no init fresco, então o comportamento é idêntico — mas a leitura da 46ª só valia para o caminho do `129510`.

**P45e — o `12e750` por dentro (RESOLVIDO).** `12e750(graph, vetor, &geração)` = **prepare** da troca de fonte de fundo (chamado pelo `115500`, cujo único call site é `0x18007bdeb` no `7ba20`). Se `&geração==nulo` → -41; sem entrada id 2 no vetor → -40; `graph+0x904!=0` (offline pull-mode) → `"BackgroundSourceSwap | rejected for offline pull-mode processor"` → -40; processador ocioso (`+0x100==0` ou `+0x4b8==0` ou `+0x718==0`) → `"BackgroundSourceSwap | structural reconcile required | reason=processor-idle | foregroundStreaming=… foregroundInitialized=… backgroundInitialized=… media=image/video"` → **-7505**; outra troca pendente (`+0x27a!=0`) → `"BackgroundSourceSwap | prepare rejected because another swap is pending | generation=…"` → **-7506**. No caminho bom: snapshot do estado em `+0x390..+0x3a0`; `+0x27b = entry+0x49` (is-video); `+0x280..+0x28c = entry+0x298..0x2a4` (quad de vídeo); `77b30(+0x290, vetor)`; `+0x279=0`, `+0x27a=1` (troca pendente); **geração = ++`+0x2a8`** (se 0 → 1); `+0x2b0=1`, `+0x2b4=-7506`, `+0x2b8=geração`, `+0x2c0=+0x27b`; `_Cnd_broadcast(+0x2c8)`; notifica o BG (`1286a0` se `128450` != 0); join da thread BG (`+0x118..+0x124`); log `"BackgroundSourceSwap | prepared | generation=… media=image/video"` → 0. O `12e750` só **registra** a troca; quem aplica é o `12f330`/`129510` depois.

**P45f — o `2ba40` por dentro (RESOLVIDO).** `2ba40(config)` = `EnableGpuCpuPerfAvgFlag`, **one-shot**: trava o mutex em `+0xf9f0`; se `+0xf9e9==0` (ainda não chamado), loga `"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: "` + `+0xf9e8` como `"true"`/`"false"`; se `+0xf9e8==0` → põe 1 e chama o `45cb0(config)` (quem liga o monitor de média de perf GPU/CPU). `+0xf9e8` = flag `monitor_gpuPerfAvg`; `+0xf9e9` = guarda "já chamado". O `45cb0` não foi descompilado (ângulo da 47).

**Ajudantes resolvidos de brinde:** `115590` = wrapper fino do `130100` (clona o vetor via `76430`, chama o `130100`, libera o vetor passado); `115520` = aplica a combinação retida via `12f220` (wrapper do `12f330`); `115580` = **stop total** do grafo (destrói o objeto ocioso `+0x8a0`, `streaming=0`, join da thread FG com log `"Stopping frame processing thread."`, `122eb0` no FG, se BG ativo → estado=4/status=-7505/broadcast + join da thread BG com log `"Stopping BG frame processing thread."` + `122eb0` no BG, libera `+0x878/+0x880`, zera o estado da troca); `1155f0` = espera do primeiro quadro (se grafo nulo → `{state=3, status=-7503, generation}`; senão `130600()`); `115130` = **destrutor do grafo** (`~NodeGraphRetention`: libera o buffer de BG em cache `+0x3b0`, destrói mutexes, libera vetores `+0x888`/`+0x290`, `121bd0` em `+0x618` e `+0x3b8`, `terminate()` se threads vivas).

**Correções desta rodada:** C42 (o id 2 não é carimbado no `130100` — o `130100` só transporta; o carimbo é do lado da sessão; o `123c50` carimba ids internos no mapa, não no vetor), C43 (o `+0x108` do tradutor é o contador de camadas do processador FG, não o handle da thread FG do grafo — são dois campos diferentes), C44 (o `115300` é o PushFrame com portão por camada, não só o alvo do `2bf70`; o log de fila não criada é limitado a 1/1000 quadros), C45 (o id 7 de entrada não tem nome oficial — `CamEffect7` é o default; ele é o VSR).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 47:** P46a (os dois chamadores do `7ba20`: `79f80` e `7b770`); P46b (`12f220` e `130600` — a condition variable `+0x2c8` e o timeout); P46c (`*r13` no `126460` — confirmar que o `param_1` do `143190` é `graph+0x3b8`); P46d (`45cb0`, o corpo do monitor GPU/CPU); P46e (tag da P3: correlação dos bits altos com a seção de destino; teste MinGW-w64 cross); P46f (OTA offline — só com decisão do Tonny). Itens novos v0.4: v0.4-46a (despachante update-params vs. reconciliação completa com fallback por log), v0.4-46b (live swap com prepare/commit/rollback + espera de primeiro quadro com timeout por mídia), v0.4-46c (push do quadro com portão por camada + cache de fundo com realocação por tamanho), v0.4-46d (log limitado a 1/1000 quadros para não inundar), v0.4-46e (stop total com broadcast de estado 4/status -7505).

## RODADA 47 (2026-12-05)

**P46a — os dois chamadores do `7ba20` (RESOLVIDO).** `7b770` = portão "aplica-agora-ou-adia": se `holder+0x289 == 0` chama `7ba20(holder, &local, param_3, param_4)`; senão move o vetor para o pendente em `holder+0x190`, escreve `*(u16*)(holder+0x28a) = 0x0101` (+0x28a=1 update adiado, +0x28b=1 sujo), loga `"Live video effect update deferred while offline resources are active | effects=N parameterUpdate=… backgroundSourceUpdate=…"` e retorna 0. `79f80` = **ResumeLiveProcessors**: dispara o reload assíncrono de áudio; se `holder+0x28a != 0`, clona o vetor pendente (`+0x190/+0x198`) e chama `7ba20(holder, &clone, 0, 0)` (os dois booleanos 0, caminho local); no sucesso zera `+0x28a` e loga `"deferred live video effect update applied"`; na falha loga o status e mantém a flag (a próxima retomada tenta de novo). Também libera dois `shared_ptr` do holder.

**P46b — `12f220` e `130600` (RESOLVIDO).** `12f220` é só o wrapper público do `12f330`: trava o mutex em `graph+0x8a8`, rouba o vetor, chama o `12f330`, destrava, libera e devolve o status — confirma a hipótese da 46ª. `130600` é a espera real do primeiro quadro: trava `graph+0x8a8`; se geração == 0 ou != `graph+0x2a8` → estado {3, -40, geração, 0}; senão, se `graph+0x2b0 == 1` e timeout != 0, calcula um deadline absoluto em ns (QueryPerformanceCounter + timeout_ms×1.000.000, com clamp em INT64_MAX) e chama `12a870(graph+0x2c8, &guard, &deadline, &{graph, geração})` — espera com timeout na condition variable em `graph+0x2c8` (a que o `12e750` acorda com `_Cnd_broadcast`); depois da espera, se a geração mudou → {3, -40, geração, 0}; senão lê o estado = {`graph+0x2b0` (state), `graph+0x2b4` (status), `graph+0x2b8` (generation), `graph+0x2bc`, `graph+0x2c0` (is-video, 8 B)} — um struct de 0x18 B. O `1155f0` passa timeout = vídeo ? 5000 : 0.

**P46c — `*r13` no `126460` (RESOLVIDO, COM CORREÇÃO C46).** O `*r13` na chamada do `143190` é `*(graph+0x58)` = **o manager** (criado pelo `13ee20`, destruído pelo `13f270`), NÃO `graph+0x3b8` — provado duas vezes: descompilado (`143190(*plVar21, …)` com `plVar21 = param_1+0x58`) e assembly (`0x180126fc1: lea 0x58(%r15),%r13` + `0x18012717b: mov 0x0(%r13),%rcx; call 143190`). O `+0x108` que o `143190` escreve no fim é, portanto, o contador de camadas **do manager**. E o `+0x108` lido pelo tradutor `123c50` é **dois campos diferentes conforme o chamador**: do `126460` ele recebe o grafo (`0x180126532: mov %r15,%rcx; call 123c50`, r15 = param_1) e lê **grafo+0x108 = handle da thread FG** (0 = thread ainda não criada); do `129510` ele recebe o processador FG (`0x1801298b7: mov %rdi,%rcx; call 123c50`, rdi = param_1 = grafo+0x3b8) e lê **FG+0x108 = contador de camadas** (= grafo+0x4c0). Os dois são 0 no init fresco, então o comportamento é idêntico — mas a afirmação da 46ª ("a flag do tradutor é o contador de camadas do processador FG") só vale para o caminho do `129510`. **C46.**

**Cauda do `126460` (orquestrador, lido por inteiro, 1.239 linhas descompiladas).** `125b70()` = acessador do singleton TLS (`0x1802c4620`), dono do vetor de bindings (+0x1b0/+0x1b8, entradas de 6 dwords copiadas para `local_1478` antes do `143190`); ramo de frame-gen (se `graph+0xe1` e `graph+0x70 == 0`, procura o id 5 no mapa de entradas `+0x148`); retorno antecipado "no-effect" se alguma entrada tem id 22 (0x16) — log `"NodeGraphRetention | reconcile no-effect | presets=… effectMapSize=… elapsedMs=…"`, `graph+0xe0 = 1`, `singleton+0x1d8 = 1`, retorna 0; despacho dos 3 modos no fim: `param_2 == 0` e manager nulo → `146450` (fresh); `param_2 == 0` e manager existia → `149230` (incremental); `param_2 != 0` → `14b770()` (resolution-retarget — sem argumentos visíveis no descompilado; o protótipo do Ghidra veio sem parâmetros; pendência fina); epílogo `13f850(manager, graph+0x1d0)`, `129d00(graph)`, log final `"NodeGraphRetention | reconcile done | mode=fresh|incremental|resolution-retarget requestedPresets=… missingPresets=… effectMapSize=… vsrEnabled=… postProcessInit=… postProcessDeactivate=… fgxEnabled=… fgxMultiplier=… elapsedMs=…"`; log de pós-processo VSR `"VSR post-process output size | requested=… init=… selected=…"` com `singleton+0x2c0/0x2c4`, `graph+0x11c/0x120`; lookups `121000` com chaves 5 (VSR), 3 e 15 (sem nome) e valores 7/5/2 escritos via `1055e0`.

**P46d — `45cb0` (RESOLVIDO).** `45cb0(config)` lança a thread do monitor de performance GPU/CPU: `config+0xf9d0 = 0` (flag de parada, 0 = rodando) sob lock; `2e520()` (acessador do singleton global); aloca struct de 0x10 B `{singleton, 2a620}`; `_beginthreadex(NULL, 0, 16610, arglist, 0, &threadId)` com worker **`2a620`** (o corpo do loop do monitor ainda não foi descompilado — ângulo para a 48); na falha → `1bb3ac(6)` (fatal); se `*(config+0xf9e0) != 0` → `terminate()` (o slot do id da thread tem que estar vazio; lançar duas vezes é erro fatal do programador); guarda o handle em `config+0xf9d8` e o id em `config+0xf9e0`. O `45cb0` é o lançador; o `2ba40` é o portão one-shot que decide se lança. O trio `+0xf9d0` (parada) / `+0xf9d8` (handle) / `+0xf9e0` (id) espelha os trios de threads FG/BG do grafo.

**P46e — tag da P3 (PARCIAL, avançou).** Teste cross MinGW-w64 FEITO: `gcc-mingw-w64-x86-64` 13.2.0 + `g++-mingw-w64-x86-64` instalados via apt; DLL de teste compilada (`~/.cache/bc47/mingw/test.cpp` → `test.dll`, 98 KB) com **herança múltipla virtual** (mesmo padrão do `SourceReaderCallback`: duas bases virtuais com métodos virtuais + derivada sobrescrevendo) e um caso controle de herança simples. **Resultado: 0 registros `[tag][RVA]` no `.rdata` da DLL MinGW** (mesmo critério: `tag & 7 == 6` + RVA para dentro da imagem). **O teste é válido:** o MinGW EMITE adjustor thunks — um foi achado no `.text` (`mov (%rcx),%rax; add -0x18(%rax),%rcx; jmp _ZdlPvy`, thunk de destrutor ajustando `this` pela base virtual). Ou seja, o GCC tem os thunks mas NÃO emite a tabela `[tag][RVA]` — ele referencia os thunks direto nas vtables. **Conclusão: o padrão P3 é emissão específica do MSVC** (ou clang-cl em modo MSVC, ainda não testado — não há clang-cl neste computador). A hipótese "padrão universal de ABI" morre; a hipótese "MSVC/clang-cl" ganha força. Nome oficial da tabela segue aberto. Nova análise do tag (684 registros válidos com o critério estrito `tag & 7 == 6` + RVA decodificando como thunk `mov rcx,[rdx+X]; add; jmp`, em 183 corridas; a 46ª contou 711 com critério mais largo — a diferença são 27 registros cujo alvo não casa com o molde do thunk): **tags diferentes de 5 (0x2e) aparecem quase só na posição 0 de uma corrida** (tag 1 → 37× só na posição 0; tag 6 → 79× só na posição 0; tag 7 → 21× só na posição 0; tags 25/26 → só na posição 0), enquanto o tag 5 aparece em todas as posições (pos 0: 14, pos 1: 112, pos 2: 69, pos 3: 43, pos 4: 31, …); 72/183 corridas têm um só tag do início ao fim; tags 0xCE (25) e 0xD6 (26) sempre em corridas de exatamente 3, e os 3 thunks da corrida compartilham o mesmo `thisoff` (ex.: 72, 72, 72) com `addimm` 48/72/112. Hipótese refinada (sem prova): **o primeiro registro de cada corrida carrega um tag de grupo** (talvez o tipo/categoria do grupo de thunks) e os registros seguintes são continuações marcadas `0x2e`. **Novas refutações:** seção de destino — sem correlação (os 684 alvos de jmp caem todos no `.text`; as páginas se repetem entre tags: tag 5 em 41 páginas, tag 1 em 16, tag 6 em 16); `thisoff` e `addimm` — sem correlação (tag 5 tem `thisoff` 64/48/96 misturados e `addimm` 24/72/8 misturados); alinhamento — sem tabela uniforme (varrendo a região do primeiro cluster RVA 0x27c000–0x27e000 e todo o `.rdata` como registros de 5 B em cada um dos 5 alinhamentos, nenhum alinhamento domina; ~220–270 acertos por alinhamento na região, ~7.700–7.900 em todo o `.rdata`, tag 0 dominando por ruído) — os registros são **ilhas esparsas num fluxo denso e empacotado**, não uma tabela contínua; vizinhança — 0/183 corridas têm uma vtable (≥1 VA para o `.text`) imediatamente antes ou depois; os 8 bytes antes do início de uma corrida nunca são um VA para o `.rdata`/`.text`; o dword antes do início é um RVA→thunk em só 2/183 casos (ruído). Fontes consultadas (complemento): Raymond Chen / Old New Thing ("adjustor thunks", `CSample::QueryInterface`); Microsoft Learn ("Thunk", `SymTagThunk`, `THUNK_ORDINAL`); Lukasz Lipski ("RTTI Internals in MSVC"); teste do Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp` (thunks vtordisp: `sub ecx,[ecx+x]; sub ecx,y; jmp`). Nenhuma fonte nomeia uma tabela `[tag][RVA]` — o nome oficial segue aberto.

**Correções desta rodada:** C46 (o `+0x108` do tradutor lê dois campos diferentes conforme o chamador — ver P46c; a leitura da 46ª só valia para o caminho do `129510`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 48:** P47a (`2a620` — o worker do loop do monitor GPU/CPU, por dentro); P47b (`14b770()` — confirmar a assinatura no assembly do call site no `126460`); P47c (`13ff80()` — o que ele testa antes de desativar o pós-processo); P47d (chaves 3 e 15 do `121000` no `126460` + valores 7/5/2 escritos via `1055e0`); P47e (`129d00` e `13f850` por dentro); P47f (nome oficial da P3 — outro binário MSVC com símbolos, ou clang-cl); P47g (OTA offline — só com decisão do Tonny). Itens novos v0.4: v0.4-47a (aplica-ou-adia a troca de efeitos, com aplicação na retomada), v0.4-47b (wrapper público = lock + move + call + free), v0.4-47c (espera do primeiro quadro com condition variable + deadline absoluto em ns), v0.4-47d (struct de estado da troca {state, status, generation, +0x2bc, is-video}), v0.4-47e (monitor de performance em thread separada com portão one-shot), v0.4-47f (o tradutor lê campos diferentes conforme quem chama). Backfill: itens 147–151 da §5 do MAPEAMENTO (itens da 46ª que não tinham sido lançados) + itens 133–137 da §7.3 do PLANO_MESTRE (idem).

## RODADA 48 (2026-12-05)

**P47a — `2a620`, o worker do monitor GPU/CPU (RESOLVIDO).** `void 2a620(config)`: loop `while (*(config+0xf9d0) == 0)` (flag de parada); a cada 10 voltas (`contador % 10 == 0`) chama `173f40()` e `1764b0(resultado)` — o único trabalho do loop, 1 vez a cada 500 ms; o período é alvo absoluto `agora + 50.000.000 ns` (50 ms), com clamp em INT64_MAX, dormindo com `_Thrd_sleep(&timespec)` até o alvo; a conversão QPC→ns usa `1b4e88()` (frequência) e `1b4e6c()` (contador) — se freq == 10.000.000, `ns = ticks × 100`, senão `ns = ((ticks % freq) × 1e9)/freq + (ticks/freq) × 1e9`; o teto do sono é `DAT_180232080 = 864000000000000.0` (10 dias em ns). **Não há média/cálculo de GPU/CPU dentro do loop** — o `2a620` é só um relógio (acorda a cada 50 ms, trabalha a cada 500 ms); a amostragem vive dentro de `173f40`/`1764b0` (não descompilados — ângulo 49).

**P47b — `14b770()`, assinatura confirmada (RESOLVIDO).** `int 14b770(manager, &presets, &map)`: prova dupla — o descompilado mostra os 3 parâmetros (`param_2` copiado campo a campo para uma cópia local de 0x30 B e passado ao `14c1b0`; `param_3` passado direto) e o call site 0x180127ea2 já tinha `rcx`/`rdx`/`r8` setados em 0x180127e5f–0x180127e77 antes do branch (mesmo padrão do `146450`). O corpo = **RetargetNodeManager** (o modo "resolution-retarget" do `126460`): trava mutex (`1bad18`) e destrava no fim (`_Mtx_unlock(param_1)`); chama `14c1b0(manager, &presets-cópia, map)` — se falhar, loga `"Failed to retarget Node Manager - Could not set some parameters"` (0x180248610) via `13f3f0(código, msg, 0, 0)`; se ok, percorre a lista em `manager+0xc0` e chama `149c80(manager, nó[3])` por nó (se falhar, `"Could not retarget node graph buffers"`, 0x180248650); depois, se `*(manager+0xb0) == 0` OU `149c80(manager)` retornar 0 → `14d110(manager)` (se falhar, loga via `13f3f0`); senão loga `"Could not retarget post-processing node graph buffers"` (0x35) e retorna o erro.

**P47c — `13ff80()`, o teste antes de desativar o pós-processo (RESOLVIDO).** `int 13ff80(manager)`: teste duplo — `*(manager+0xb0)` NULL → retorna 0 (nada a fazer); `*obj != 0` (ativo) → chama `19e4f0()` (a parada real, não descompilada — ângulo 49) e relê `*(manager+0xb0)`; depois limpa cada nó da lista (`plVar9[1]`..`plVar9[2]`) com `143f00(nó, "Clearing")` (o "Clearing" vai como string — o `143f00` é um despachante genérico por nó; first-error-wins); esvazia a lista (`plVar9[2] = plVar9[1]`); reseta os campos (`*(obj+0xb0) = *(obj+0xa8)`, `*(obj+200) = *(obj+0xc0)`, `*(obj+0xe0) = *(obj+0xd8)`, `*(obj+0xf0/0xf8/0x100/0x108) = 0`, destrói o vetor em `+0x110` via `234f0` e zera `+0x110..0x120`, `*(obj+0x140) = 0`); se algum clear falhou, loga `"Could not clear post-processing node graph"` (0x180247e78) via `13f3f0` e retorna o código, senão 0.

**P47d — chaves 3 e 15 do `121000` + valores 7/5/2 do `1055e0` (RESOLVIDO, COM CORREÇÃO C47).** `121000` = `unordered_map<int,...>::find` (FNV-1a 64 bits sobre os 4 B da chave, base `0xcbf29ce484222325`, primo `0x100000001b3`; balde = `hash & *(mapa+0x30)`; cadeia com a chave em `nó+0x10`). `128380(mapa, uint chave)` = o mesmo `find` por valor, devolvendo (achou?, nó) — é o que o `126460` usa em `128380(mapa+0x130, 0xf) != 0`. `1055e0` = o crescimento do `std::vector` de entradas de 16 B (capacidade nova = `max(n+1, cap + cap/2)`, teto 2^60−1, aloca com `1b2e48`, copia de 16 em 16 B, libera o antigo). Chave 3 = CamBkgremoval (monta a lista se o init é fresco E o byte `+0x18` da entrada != 0); chave 15 = CamVignette (acrescenta o 4º elemento). A lista é `{7,1,0x00,0x01,1}` (se Bkgremoval) + `{5,1,0x00,0x01,1}` + `{2,1,0x00,0x01,1}` + `{2,1,0x00,0x01,1}` (se Vignette) — os ids são os nós internos 7 = GazeRedirection, 5 = nó da entrada 7, 2 = Blur. **C47:** o nó 5 NÃO é o VSR; o VSR (entrada 5, CamSuperres) é a **chave 21 no mapa** (provado pelo `129d00`, §P47e); a etiqueta "VSR node 5" da 46ª está corrigida.

**P47e — `129d00` e `13f850` por dentro (RESOLVIDO).** `129d00(grafo)` = **ApplyPresetsToNodes**: percorre a lista em `grafo+0x138` (tipo em `+0x10`); por tipo, procura a config no mapa (`grafo+0x68/0x78/0x90`) e copia **696 B** (5×128 + 56) do valor (`+0x18`) para a entrada (`+0x18`); o `switch` usa o hash FNV-1a pré-calculado — **verificado hash por hash**: 1→2 (`0x8d1ace904a398d17`), 4→1 (`0xad2aca7747985764`), 5→21 (`0x2ceadadb521d2e30`), 6→6 (`0xd301e6ef1629ad3`), 8→7 (`0x6d3572669b2cde42`), 15→17 (`0xacd58afcaaf42074`), 18→19 (`0xeccae30d575f9996`). Tabela entrada→interno (união com o tradutor `123c50`): 0→22, 1→2, 2→2, 4→1, 5→21, 6→6, 7→5, 8→7, 15→17, 18→19. `1285a0(dst, tipo, src, largura, altura)` = a mesma cópia de 696 B fora de linha + o default do VSR: se tipo == 5 e a resolução está zerada (`*(int*)(dst+0x55)==0` ou `*(int*)(dst+0x2ac)==0`), escreve largura em `+0x55` e altura em `+0x2ac`, com default **3840×2160** (0xf00 × 0x870 = 4K). `13f850(manager, mapa)` = **LinkFaceTrackNodes**: procura a chave 1 (FNV `0xad2aca7747985764`) no mapa do manager (`+0xc0`) e no mapa passado; se achar nos dois, copia os vetores de nós de cada valor e procura o nó chamado `"NvMaxine_FACE_TRACK"` (via `13cad0`); se achar os dois, chama a virtual nº 8 (`*(vtable+0x40)`) do segundo passando o primeiro — é o divisor do FaceTrack (16ª). `123b90` = o `clear()` da lista do mapa (libera nó por nó, reseta head/tail, `18c30` reequilibra os baldes). `134a90(manager, largura, altura, &lista)` = **RebuildPostProcessChain**: trava dois mutexes (`+0x1e0`, `+0x230`); se ativo (`+0x1c8 != 0`) chama `19e4f0()`; garante os buffers GPU (`+0xb8`) e CPU (`+0xf8`) via `11d440(ptr, w, h, 7)` — erros `"Error allocating GPU post-processing output image at target size"` (0x1802472a0) e `"Error allocating CPU post-processing output image at target size"` (0x1802472f0), código 2 via `1223a0`; se o tamanho mudou, libera (`11d6f0`) e realoca; compara a lista pedida com a guardada e monta um bitset (1 = reutiliza o nó velho, 0 = cria novo); para cada entrada nova chama `11d600(largura, altura, id, campo1)` — na falha, `"Error allocating post-processing intermediate image N"` (0x180247338, com o índice) e retorna 2; instala o vetor final em `manager+0x138/0x140/0x148` e a lista de entradas em `manager+0x150/0x158/0x160`; destrava `+0x1e0` e retorna 0.

**P47f — nome oficial da P3 (PARCIAL, avançou).** Teste **clang-cl FEITO**: `clang++-18` + `lld-18` instalados via apt; 3 casos (`--target=x86_64-pc-windows-msvc -c`, linkados com `lld-link /DLL /NOENTRY /FORCE:UNRESOLVED`) — herança virtual, múltipla sem virtual, simples — **0 registros `[tag][RVA]` nos 3 DLLs** (mesmo critério; só 2 registros de 5 B "qualquer tag" no caso virtual — ruído). Ressalva: o clang NÃO emite os thunks no estilo MSVC (`mov [rdx+X],%rcx; add; jmp`) — só ajustes inline de `this` e vtables apontando direto para as funções — então a ausência da tabela no clang é esperada e sozinha não prova MSVC-only; mas somada ao MinGW (47ª: tem os thunks, não tem a tabela), a conclusão se mantém: **a tabela é emissão específica do MSVC**. **PDB do `dxil.dll` lido por dentro** (Microsoft Symbol Server, GUID `f52cf00a2b095815f7b4ee6ad77fd920`, 2.633.728 B, guardado em `~/.cache/bc48/pdb/`; `llvm-pdbutil-18 dump --publics/--symbols/--section-contribs/--section-map` — o `pretty` precisa de DIA, só Windows): os registros caem num **vão de ~57 KB sem nenhum símbolo público** (último antes: `_tls_end` @200208; próximo: `_TI2?AVbad_exception@std@@` @257624) — vivem em dados anônimos do compilador. A contribution do registro mais longo (corrida de 23, RVA 0x18014dd4e) é do módulo 295 = `LLVMHLSL.dir\Release\DxilValidation.obj`, offset 204109, 138 B. O cluster: contribution de 9 B em 204100 = `[0x28][início=0x14dd4d][fim=0x14ddd7]` (descritor que abraça exatamente a tabela de 138 B); contribution de 9 B em 204000 = `[0x28][0x14dce9][0x14dd1d]` (mesmo formato); contribution de 32 B em 204068 termina com o RVA `0x14dd44` (→ o descritor). Cadeia: struct de 32 B → descritor → tabela. **Nenhum código referencia a tabela** (0 referências RIP-relativas a `# 0x18014dd4*` no disassembly inteiro do dxil.dll) — só é alcançável por dados. Os thunks são vtordisp (`mov [rdx+0xa0/0xa8],%rcx; add imm; jmp`); os alvos são stubs `jmp` de 5 B (ICF: 0xcd3c → `jmp 0xcbac`; 0x11a30 → `jmp 0x11a60`) ou funções reais (0xd194, 0x25e08 — inícios no `.pdata`); os thunks vivem nos vãos entre funções (sem entrada no `.pdata`). A contribution de 52 B (204009) mistura registros de 6 B `[tag1][tag2][RVA32]` e de 5 B — estruturas adjacentes empacotadas. **Nome oficial segue aberto** — hipótese principal (sem prova): tabela de thunks vtordisp. O `pdbparse` (Python) NÃO pode ser usado (usa o `imp`, removido no Python 3.12+; o tarball da 47ª falhou na checagem de risco e foi apagado). Fontes (complemento): Lukasz Lipski (RTTI MSVC); OpenRCE (COL/CHD/BCD); LLVM `MicrosoftCXXABI.cpp` / `VTableBuilder.cpp` (vtordisp: `VtordispOffset`, `VBPtrOffset`, `VBOffsetOffset`); commit LLVM r194132 (vtordisp thunks no `-cxx-abi microsoft`). Nenhuma nomeia a tabela `[tag][RVA]`.

**Correções desta rodada:** C47 (o nó interno 5 NÃO é o VSR; o VSR é a chave 21 no mapa — ver P47d; a etiqueta "VSR node 5" da 46ª está corrigida).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 49:** P48a (`14c1b0`, `149c80`, `14d110` — o retarget real por dentro); P48b (`19e4f0` — a parada do pós-processo); P48c (`143f00(nó, "Clearing")` — o despachante por nó); P48d (`173f40`/`1764b0` — o trabalho de 500 ms do monitor); P48e (`11d440`/`11d600`/`11d780`/`11d6f0` — os buffers e as imagens intermediárias, o modo 7); P48f (nome oficial da P3 — documentação MSVC/LLVM ou um PDB onde a tabela caia dentro de um símbolo nomeado); P48g (OTA offline — só com decisão do Tonny). Itens novos v0.4: v0.4-48a (monitor em thread separada: sono absoluto de 50 ms + trabalho a cada 500 ms + flag de parada), v0.4-48b (retarget em camadas — grafo, nó por nó, pós-processo — cada camada com a sua mensagem de erro), v0.4-48c (desativar o pós-processo: testar objeto E flag ativo, parar, limpar nó por nó, zerar os campos), v0.4-48d (reconstruir o pós-processo por comparação: bitset reutiliza o que não mudou, recria o que mudou, instala de uma vez), v0.4-48e (preset do VSR sem resolução sobe para 3840×2160), v0.4-48f (ligar o FaceTrack de um grafo ao do outro pela virtual nº 8, em vez de rastrear duas vezes).

## RODADA 49 (2026-12-05)

**P48a — `14c1b0`, `149c80`, `14d110` — o retarget real por dentro (RESOLVIDO).** `14c1b0(manager, &presets, mapa)` = aplicador de presets: percorre o mapa de presets, busca o grupo de nós no mapa do manager por hash FNV-1a, aplica o preset por nó via slots 3/4; FaceTrack (`strcmp "NvMaxine_FACE_TRACK"`) recebe slot 14 com fps = `(double)presets+0x18 / (double)presets+0x20` (guarda den != 0; presets = struct de 0x30 B copiada no `14b770`); depois aplica o mesmo aos nós de pós-processo (`manager+0xb0`) com guarda de contagem — `"Post-process parameter preset count does not match node count"` (`0x1802484a8`) → -1. Falha de slot 3/4 loga via `13f3f0` com **mensagem vazia** (string global vazia em `0x18022a7f8`, 1º byte 0x00). `13f3f0` por dentro: 2º arg é `const char*`; se NULL, usa `0x18022a7f8`; monta prefixo via `18fc60(..., 0x18022a7f8, 0x67, 2)` — 0x67=103 provável nº de linha no fonte. `149c80(manager, descritor)` = retarget dos buffers (1.137 linhas): guardas `param_2==0` → -12, tail nulo ou `*(tail+8)==0` → -6; struct de dimensões de 24 B guardada em `+0x128` (16 B) + `+0x138` (8 B), alvo lido do tail (dwords [0],[1],[3],[4], bytes `+0x17`,`+0x18`); **C48: o log `"Retargeted"` (via `1472c0("Retargeted", *(int*)(desc+0x144), "retained-graph")`) dispara SÓ quando a dimensão realmente mudou** — o caminho só-flag-força (`+0x140`) atualiza as dims e seta `local_1c8=1` mas NÃO loga; `+0x144` = id do preset; se `*desc != 0` → `19e4f0(*desc)` — **`desc+0x00` é o CUDA stream**; desaloca `11d6f0(desc+0x20)` e `11d6f0(desc+0x60)`; ramo pós-processo (`desc == manager+0xb0`): bindings vazios → ramo principal; contagem `(fim-início)/0x18 != nº de nós` → `"Post-process graph binding count does not match node count"` (`0x180248088`, 58 chars), -1; `1444e0(desc)` sincroniza bindings; binding inválido (nulo, `binding[1]==0`, `*(binding[1]+0x20)==0`, (`binding[0]!=0` E `*(binding[0]+0x20)==0`), ou byte `+0x10!=0` E (prev==0 OU `binding[0]==0`)) → `"Post-process graph binding is invalid while initializing"` (`0x1802480c8`, 55 chars), -6; reset slot `+0x48` → `"Could not reset post-process node state while retargeting"` (57); `13ca00`, `nó+0x28=nó+0x20`, `+0x11=1`, `+0x13=0`, `+0x50=binding[0]`, `+0x58=binding[1]`; **binding = 0x18 B `{+0x00 prev, +0x08 next, +0x10 flag}`**; se `local_1c8` e slot `+0x50` true → log `"[OFEFCT] Initializing post-process node after output retarget"` (0x48f=1167), trava mutex `DAT_1802c4990` via `13d560`, **destroy (slot `+0x28`) + recreate (slot `+0x08`) SÓ se `bVar6` (dimensão mudou) E flag por nó (`desc+0x1b8+i`)!=0** (destroy → `"Could not destroy post-process node while retargeting"` 53; recreate → `"Could not recreate post-process node while retargeting"` 54; roteador `144d80(manager, nó, *param_2)` → `"Could not reinitialize post-process node while retargeting"` 58); senão só o roteador; ramo principal (`LAB_18014ae29`): se nº de nós > 1 → `11d440(&desc+0x20, tail[0], tail[1], tail[3], tail[0x10], tail[0x17], tail[0x18], 1)` — falha → `"Error reallocating node graph temporary buffer during resolution retarget"` (73); por nó: reset slot `+0x48` → `"Could not reset resolution-owned node state while retargeting"` (61); `nó+0x50` = saída anterior, `+0x58` = `&desc+0x20` (não-último) ou tail (último); se `local_1c8` e slot `+0x50` true → log `"[OFEFCT] Reinitializing resolution-sensitive node after output retarget | preset=<N>"` (0x4bf=1215, N=`*(int*)(desc+0x144)` via `1475c0`), destroy → 61, recreate → 62, roteador `144d80(manager, nó, *grafo)` (3 args — **C80, rodada 55: não existe a forma de 2 args**) → erro; **sem a condição `bVar6`/flag (diferente do pós-processo)**; sucesso destrava via `13eff0` (pós-processo usa `ReleaseMutex`); epílogo: sucesso zera o flag `desc+0x140`, erro não (tenta de novo no próximo retarget). Prefixos: `"[ERR] ["` (`0x180244fa0`), `"] "` (`0x18022b1d8`), `"[NM] "` (`0x180247d68`), `"[OFEFCT] "` (`0x18022af28`). `14d110(manager)` = executor (557 linhas): reseta todos os nós (`13c9c0`); busca o resize pelo hash FNV-1a da chave 0 = `0x4d25767f9dce13f5` (constante dobrada) e pelo nome `"NvMaxine_NPP_RESIZE"`; tabela de estágios (7×16 B): {6 Denoising}, {0xc Transfer}, {7 GazeRedirection}, {1 NvMaxine_FACE_TRACK}, {0x13 NvMaxine_EFFECT_STUDIO_RELIGHTING}, {0 GreenScreen}, {2 NvMaxine_NPP_BLUR}; por id: lookup FNV-1a dos 4 bytes LE do id (hashes 0→`0x4d25767f9dce13f5`, 6→`0xd301e6ef1629ad3`, 7→`0x6d3572669b2cde42` — **provado em Python: o hash é sobre o int, não string**); flags FaceTrack (`local_178`) e Relighting (`local_198`); amarração: `lVar21` = FaceTrack, `lVar20` = máscara AIGS (de `GreenScreen+0x58` sem Relighting, ou de `Relighting+0xb0`); sem FaceTrack → `GreenScreen+0x58 = *(grupo_chave0[3]+0xa0)` (campo `+0xa0` sem nome — pendente), `resize+0x11=0`; com FaceTrack → `resize+0x11=1`; AIGS inválida → 3× `"AIGS mask is invalid"` (`"[NM] "`, linhas 1682/1695/1708); GreenScreen→Relighting/Blur e Relighting→Blur: slot `+0x58` (máscara) + slot `+0x60` (enable=1); Gaze→Relighting/FaceTrack: `resize+0x60 = 160d20(FaceTrack)`, `resize+0x12=1`, `lVar20 = *(resize+0x58)`; **NOVO: ao amarrar, empilha o `+0x18` do nó anterior (holder, se !=0) no vetor do nó atual em `+0x20` (begin `+0x20`, end `+0x28`, cap `+0x30`, cresce via `0eeba0`)** — `nó+0x18` = holder (0x148 B, liberado por `13f100` no `143cc0`); **C51: o erro do `14cad0` (o NvCVImage de encadeamento, chamado no avanço db88 para Denoising/Gaze com FaceTrack) é zerado a cada passagem — só a falha do ÚLTIMO nó é retornada/logada.**

**P48b — `19e4f0` — a parada do pós-processo (RESOLVIDO).** `19e4f0(stream)`: `1a1b40()` = objeto do profiler; se 0 → 4; `1a1c50(obj)` != 0 → retorna; se `*(int *)(*(obj+0xa8)+0x20c)==0` → `19f290(stream)` direto; senão (tracing ligado) emite o evento de trace 0x83 (`"cudaStreamSynchronize"`) antes e depois via `(vtable(*(obj+0x98))+8)(0x83, local_98)`, com o sync real no meio. `19f290` trava via `1b2280`, chama o ponteiro global `*0x1802d9b58`, destrava via `1b2660`/`1b2650`. O global guarda a função local `19ff30` (escrita por `0x1801a56fd` e `0x1801ab586`) = despachante do driver (chama `1a0130`, `19fff0`); nomes resolvidos: `'cuStreamSynchronize'` (`0x1802547a8`) e `'cuStreamSynchronize_ptsz'` (`0x1802547c0`, variante per-thread default stream, escolhida por `cmove`). **O Core NÃO importa cudart estaticamente — carrega a API do driver CUDA (`nvcuda.dll`) dinamicamente.** **C81 (rodada 55): são 25 call sites, não 3** — `13ff80` (`0x18013ffcd`), `137c10` (retarget do compositor, `0x180137cbc` — chamado por `122460` = Resolution retarget) e `149c80` (com `*desc` = o stream) são só 3 dos 25 (lista completa na RODADA 55). **C53: o terceiro chamador é o `137c10`, não o `134a90`.** Nota de método: diretórios de dados PE32+ ficam em `opt+112` (não `opt+96`).

**P48c — `143f00(nó, "Clearing")` — o despachante por nó (CONFIRMADO — já estava RESOLVIDO, linha 6636).** Re-descompilação idêntica: log `"[OFEFCT] <verbo> post-process node: <nome>"` (nome = `+0x08`), `13c9c0`, slot 5 (destroy), slot 0 com arg 1 (deleting dtor sempre roda), log de erro via `13f3f0` se slot 5 falhou. Micro-detalhe novo: constante `18fc10` 0x2ce=718 (provável linha do fonte). 3 call sites: `0x18013fffa` em `13ff80` ("Clearing"), `0x180148cfb` e `0x180148faa` em `1484b0` ("Removed", "Discarding"). Nenhum outro verbo no binário.

**P48d — `173f40`/`1764b0` — o trabalho de 500 ms do monitor (RESOLVIDO).** `173f40` confirmado (linha 9484): acessador do singleton de telemetria (magic static, `173060` + `atexit(LAB_1802279e0)`, `&DAT_1802c4e40`), 44 callers. **`1764b0(stats)` — NOVO:** se `*(stats+0x98)==0` → -4; trava mutex `+0x1f8` via `1bad18` (falha → `1bb370`, throw); lê 5 doubles via getters no objeto `*(stats+0x98)`: `17c5d0` → `*(obj+0x230)`, `17c570` → `*(obj+0x258)`, `17c5a0` → `*(obj+0x248)`, `17c520` → `*(obj+0x18)`, `17c480` → tempo do processo (`GetCurrentProcessId` + `OpenProcess(0x410, 0, pid)` + `1b428c` + `CloseHandle`; `0x410` = PROCESS_QUERY_INFORMATION|PROCESS_VM_READ; a métrica exata — user vs kernel vs total — não foi cravada, pendente); 5 blocos de 4 campos (min, max, média, count) com stride 0x20 a partir de `+0x158`: B(`17c5d0`) min `+0x158`/max `+0x160`/média `+0x168`/count `+0x170`; A(`17c570`) `+0x178`/`+0x180`/`+0x188`/`+0x190`; C(`17c5a0`) `+0x198`/`+0x1a0`/`+0x1a8`/`+0x1b0`; D(`17c520`) `+0x1b8`/`+0x1c0`/`+0x1c8`/`+0x1d0`; E(`17c480`) `+0x1d8`/`+0x1e0`/`+0x1e8`/`+0x1f0`; mutex em `+0x1f8`, fonte em `+0x98`; destrava e retorna 0. **C50: a "média" é média ACUMULADA (α = 1/(n+1), constante `DAT_180232038` = 1.0f), não EMA.** Único caller: `0x18002a6ac`, na função `0x18002a64d`. **C54: `2a620` é a entrada do loop (45 B: lê o flag de parada em `rcx+0xf9d0`, `jne 0x18002a7fe` = saída; senão cai no corpo) e `2a64d` é o corpo (calls `173f40` em `0x18002a6a4` e `1764b0` em `0x18002a6ac`)** — a 47ª estava certa; o corpo vive numa entrada `.pdata` separada. Os nomes das 5 métricas seguem sem identificação (offsets conhecidos, nomes não).

**P48e — `11d440`/`11d600`/`11d780`/`11d6f0` — os buffers e o modo 7 (RESOLVIDO).** Família de 4 wrappers lazy `GetProcAddress` da DLL retornada por `11c650()`, cada um com seu static thread-safe (guarda + FARPROC): `11d440` NvCVImage_Alloc (guarda `DAT_1802c4490`, ptr `DAT_1802c4488`, nulo → -11); `11d600` NvCVImage_Create (guarda `DAT_1802c44c0`, ptr `DAT_1802c44b8`, nulo → -11); `11d780` NvCVImage_Destroy (guarda `DAT_1802c44d0`, ptr `DAT_1802c44c8`, void, silencioso); `11d6f0` NvCVImage_Dealloc (guarda `DAT_1802c44b0`, ptr `DAT_1802c44a8`, void, silencioso). `11d440`/`11d6f0` já estavam no mestre (rodada 7); `11d600`/`11d780` novos. Assinaturas (doc oficial NvCVImage): `Alloc(im, w, h, format, type, layout, memSpace, alignment)`; `Create(w, h, format, type, layout, memSpace, alignment, out NvCVImage**)` — construtor C (`new NvCVImage`); `Dealloc` libera o buffer e zera o struct; `Destroy` libera descritor + buffer. Alignment 0=padrão, 1=sem gap entre scan lines (exigido por buffers GPU dos filtros), 2+ potência de 2. **Modo 7 RESOLVIDO: 7 = o formato de pixel (4º arg), e 7 = NVCV_BGRA** — em quase todos os call sites do `11d440`, `r9d`=7 (sites: `0x180134baa`, `0x180134e83`, `0x180136c93`, `0x180136f77`, `0x1801371d6`, `0x180137d03`, `0x180138362`, `0x18015bd11`); args típicos `(out, w, h, 7, 1/NVCV_U8, 0/NVCV_CHUNKY, 1/NVCV_GPU, 1)`; um site (`0x1801371d6`) tem memSpace=2; Create em `12c7a0`: `(w, h, 7, 1, 0, 0/CPU, 1, out=&obj+0x880)`. Prova: a doc oficial lista o enum `NvCVImage_PixelFormat` na ordem de declaração (UNKNOWN, Y, A, YA, RGB, BGR, RGBA, BGRA...) e o exemplo canônico do SDK é `NvCVImage_Alloc(&BGRA_frame, w, h, NVCV_BGRA, NVCV_U8, NVCV_CHUNKY, NVCV_GPU, 1)` — casa 1:1 com os args do Core `(7, 1, 0, 1, 1)`. **Os buffers intermediários/temporários do grafo são BGRA, U8, chunky, em GPU, alignment 1.** Ressalva: o header `NvCVImage.h` não foi localizado (GitHub API 401/404) — a confirmação direta no header fica como micro-pendência. Exceção: o call site do `149c80` lê os 8 args do tail (o buffer temporário do grafo herda o formato do alvo). `11d600` tem 9 call sites: `0x18012bd04`, `0x18012c7a0` (em `12b5b0` = executor da troca de fundo), `0x18012cb31` (em `12caa0`), `0x18012ee23` (em `12ec50`), `0x180132026`, `0x180132110` (em `131e40`), `0x180133437`, `0x180133498` (em `133300`), `0x180135498` (em `134a90` = RebuildPostProcessChain, args de um descritor r8: `param_3=*(r8)`, `param_4=*(r8+4)`, `param_7=*(r8+0xc)`, out = temp na pilha). Em `12bd04`: `param_3 = *(obj+0x880)+7` — o que esse campo é e o que o +7 significa ficou pendente. `11d440` tem 20+ call sites. **O `11d600` aloca a imagem intermediária como objeto novo (descritor + buffer); o `11d440` inicializa um NvCVImage já existente.**

**P48f — nome oficial da P3 (PARCIAL, via PDB esgotada).** PDB oficial do OpenCV 4.10.0 (pacote `opencv-4.10.0-windows.exe`, 182.898.530 B; DLL 64.653.312 B + PDB 38.555.648 B em `~/.cache/bc49/opencv/`): GUID `577edde08369f5439416dc7e3562be24`, age 1, casa com o DLL; PDB não-stripped, com Debug Info/Types/IDs/Globals/Publics; build do GitHub Actions (`C:\GHA-OCV-1\_work\...`). O padrão existe no OpenCV (MSVC vc16): 14.074 registros `[tag][RVA]`, 8.341 corridas; maior corrida 41 registros (RVA 0x38edbf1, .rdata+0x7b1bf1); continuação 0x2e em 91% (tag>>3=5). O PDB NÃO nomeia: globals 1.877 (vão em .rdata 6.461.381 → 10.284.472, ~3,8 MB, `_tls_end` → `$xdatasym`); publics 44.392 em .rdata (mesmo vão, até 10.285.680); símbolos por módulo só `S_OBJNAME` + `S_COMPILE3` — **zero símbolos de dados por módulo**; section-contribs: vão de ~477 KB sem contribution (7.979.060 → 8.455.830, módulo 153 = `opencl_kernels_imgproc.obj`). **C49: o descritor `[0x28][início][fim]` NÃO é universal — 0 ocorrências em todo o .rdata do OpenCV** (9 bytes antes da maior corrida: `03 72 0c b0 66 38 02 01 02`); era específico do layout do dxil.dll. **Via PDB esgotada (2 PDBs: dxil.dll e opencv_world4100.dll).** Hipótese principal segue "tabela de thunks vtordisp" (sem prova). Bônus: públicos incluem RTTI (`??_R0?AUIMFSourceReaderCallback@@@8`, `??_R3P3PSolverImpl@usac@cv@@8`) — a família RTTI vive na mesma região do `.rdata`, mas a tabela em si é anônima. Ferramentas: `p7zip-full` instalado via apt; `llvm-pdbutil-18` já estava instalado (48ª). Evidências: `/tmp/bc49_contribs.txt`, `/tmp/bc49_globals.txt`, `/tmp/bc49_publics.txt`, `/tmp/bc49_syms.txt`, `~/.cache/bc49/parse_syms.py`, `/tmp/bc_core_dis.txt`.

**Correções desta rodada:** C48 (log "Retargeted" só quando a dimensão muda); C49 (descritor `[0x28]` não é universal); C50 (média do monitor é acumulada, não EMA); C51 (erro do `14cad0` só retorna se for no último nó); C52 (duas guardas de contagem distintas: presets × nós no `14c1b0` vs bindings × nós no `1453e0`/`149c80`); C53 (terceiro chamador do `19e4f0` é o `137c10`, não o `134a90`); C54 (`2a620` entrada / `2a64d` corpo do loop do monitor).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 50:** P49a (grupo da chave 0 `+0xa0` + vetor `+0x20` do nó — para que serve); P49b (2º Create do `12b5b0`, `*(obj+0x880)+7`, + outros 7 call sites do `11d600`); P49c (5ª métrica do monitor `17c480`/`1b428c` + nomes das 5 métricas); P49d (`160d20` + `14cad0` por dentro); P49e (`1472c0`/`1475c0`/`18fc10` — formatador de log e as constantes `__LINE__`); P49f (P3 — só com fonte nova); P49g (OTA offline — só com decisão do Tonny). Itens novos v0.4: v0.4-49a (retarget em camadas com destroy+recreate só quando a dimensão realmente mudou — o caminho só-flag só re-roteia), v0.4-49b (parar a stream antes de realocar qualquer buffer — sync antes de tocar em buffer de GPU), v0.4-49c (buffers intermediários BGRA U8 chunky em GPU, alignment 1 — o formato de trabalho do grafo), v0.4-49d (monitor de performance: média acumulada min/max/média/count por métrica, com mutex próprio), v0.4-49e (log com linha do fonte embutida — o formato "[ERR] [<nome>] <msg>" e "[OFEFCT] <msg>"), v0.4-49f (hash FNV-1a sobre o int da chave — as constantes dobradas pelo compilador provam o esquema do mapa).

## RODADA 50 (2026-12-05)

**P49a — o grupo da chave 0 (`+0xa0`) e o vetor `+0x20` do nó (RESOLVIDO).** `grupo+0xa0` é o descritor-alvo do grupo — um `NvCVImage*` `{u32 w @0, u32 h @4, u32 pitch @8, u32 fmt @0xc, u32 type @0x10, u8? @0x14–0x16, u8 layout @0x17, u8 memSpace @0x18, pixels @0x20}`. O `14cad0` realoca a temporária `+0x60` a partir dele (`11d440(grupo+0x60, template[0], template[1], template[3], template[4], template+0x17, template+0x18, 1)`; falha → `"Error initializing node graph temporary buffer while initializing"`, 58 chars, `0x1802483d8`); o `1453e0` realoca a intermediária `+0x20` a partir dele (falha → `"Error initializing node graph temporary buffer"`, 46 chars, sem o "while initializing"). **O escritor é o `147f70`** — chamado só em 2 sites: `0x180140a14` (em `140670`, output-layer) e `0x18014161a` (em `141280`, blend-layer); escreve `desc+0xa0 = new_target` (`0x180148081: mov %rsi,0xa0(%rdi)`) e atualiza o cache `desc+0x128/+0x138`. O `146e30` compara o grafo pedido com o atual campo a campo (preset id `+0x144`, dims em cache `+0x128`, bindings de 0x18 B, ids de preset por nó no vetor de 4 B em `+0xc0`) e retorna 1 se idêntico. O vetor `+0x20` do nó é a lista de holders a montante — o "retained-graph": o `14d110` empilha o holder `+0x18` ali (via insert genérico `0x1800146f0` — **C58: o endereço certo é `0x1800146f0`, não `0x180146f0`**), e o `13f100` destrói o holder (0x148 B: `11d6f0(+0x20)`, `11d6f0(+0x60)`, `234f0(+0x110)`, libera os vetores `+0xd8/+0xe0/+0xe8` e `+0xc0/+0xc8/+0xd0`, `234f0(+0xa8)`, `11d6f0` de novo — Dealloc é idempotente). O `13ca00` limpa o vetor `+0x38` do nó chamando `19cf90()` por elemento — **C61: o vetor `+0x38` guarda eventos CUDA** (`19cf90` = `cudaEventDestroy`, evento de trace 0x88), não objetos de efeito. O `13cad0(a,b)` é um strcmp customizado (1 se igual, 0 se diferente, NULL-guarded). O `143cc0(desc, &list)` é o teardown: `19e4f0(*desc)` se `*desc != 0`; trava o mutex global `DAT_1802c4990` via `13d560`; por nó `13c9c0` + destrói o slot `+0x28`; depois `154f60()` (`NvAR_CudaStreamDestroy`) e `*desc = 0`; `11d6f0(desc+0x20)` e `11d6f0(desc+0x60)`; `ReleaseMutex`.

**P49b — o 2º Create do `12b5b0` e os outros 7 call sites do `11d600` (RESOLVIDO).** `12b5b0` = BackgroundSourceSwap (executor da troca de fundo; 2 mutexes `obj+0x8a8`/`obj+0x188`; thread de fundo `16610` via `_beginthreadex`; timing QPC com `1b4e88`/`1b4e6c`, ns = ticks×100 se freq == 10.000.000). Os 2 Creates: `12c7a0` (init) e `12bd04` (swap, "first frame wrapper") — ambos `11d600(w=param_5, h=param_4, fmt=7, type=1, layout=0, memSpace=0/CPU, alignment=1, out=&obj+0x880)`. **C55: o `*(obj+0x880)+7` NÃO é uma leitura de campo — é a constante 7 (NVCV_BGRA) materializada como `NULL + 7`** (`lea 0x7(%rcx)`, `0x18012bcf7–0x18012bd04`). `obj+0x880` é a imagem CPU de fundo; `+0x878` o 2º slot. `12caa0` = o executor irmão (alvo `obj+0x878`, mutex `obj+0x228`, Create `12cb31` com os mesmos args, fila `+0x3b8`). `12ec50` = replay do still em cache (Create `12ee23`, `*(img+0x20)=obj+0x3b0`, fila `+0x618`). `131e40` = init da fila (vetor de entradas de 0x50 B em `param_1+0x4c`; Creates `132026`/`132110` com **fmt 5 = NVCV_BGR**, out = `entry+0x30`; Create final `param_1+0x6c`; `timeBeginPeriod(5)` no fim). `133300` = retarget da fila (Creates `133437`/`133498` com fmt 5; o "GPU pop buffer" em `param_1+0x1b0`). **Os 9 call sites do `11d600` fechados:** fundo = BGRA/7 (`12bd04`, `12c7a0`, `12cb31`, `12ee23`); fila = BGR/5 (`132026`, `132110`, `133437`, `133498`); pós-processo = args de descritor (`135498`). `11d8e0` = `NvCVImage_Realloc` (wrapper lazy, guarda `DAT_1802c44a0`, nulo → -11; preserva layout/memSpace/type, muda só w/h/fmt).

**P49c — a 5ª métrica do monitor e os nomes das 5 métricas (RESOLVIDO).** **C56: a 5ª métrica NÃO é tempo — é o WorkingSetSize do processo** (`17c480`: `GetCurrentProcessId` + `OpenProcess(0x410, 0, pid)` + `K32GetProcessMemoryInfo(h, &counters, 0x48)` + `CloseHandle`; retorna o campo em `+0x10` do `PROCESS_MEMORY_COUNTERS` = WorkingSetSize, em bytes). **C59: os 5 nomes usam hífen, não espaço** — `"Frame-Ingest"` (`0x18022c520`, em `1f2240`), `"Frame-Output"` (`0x18022c510`, em `20c2d0`), `"Audio-Buffer-Mic-Local"` (`0x18022c450`, em `1092a0`), `"Audio-Buffer-Speaker-Local"` (`0x18022c4a0`, em `1092a0`), `"Video-Frame-Local"` (`0x18022c4f8`, em `1286a0`) — os 10 call sites do `176760` formam 5 pares start/stop. O `176760(monitor, nome, kind, nº_do_quadro)` é o registrador `[PRFMON]`: se `*(lVar2+400) == 0` → evento ETW (`EventWrite`, buffer de 0x114 B com nome + kind + ticks/10000 + nº do quadro; falha → `"[PRFMON] Writing events failed with error: "`); senão em memória — FNV-1a sobre a string do nome, mapa em `lVar2+0x138`, kind 0 = START (insere nome → tick, apaga o mais antigo se >100), kind 1 = STOP (duração = (agora − start)/10000, ring buffer na entrada, agregados min/max/média acumulada/count — a mesma fórmula do `1764b0`). O `173f40()` é o acessador do singleton (`&DAT_1802c4e40`). **Pendente (micro):** o mapa nome→slot do `1764b0` (`+0x18`/`+0x230`/`+0x248`/`+0x258`) — 5 nomes para 4 slots de float + memória, sem mapeamento 1:1 provado.

**P49d — o `160d20` e o `14cad0` por dentro (RESOLVIDO).** `160d20` = uma linha: `return param_1 + 0x838`. **C60: o `FaceTrack+0x838` NÃO é a saída do rastreamento — é o retângulo de recorte do próprio nó, 4 floats `{center_x @+0x838, center_y @+0x83c, crop_w @+0x840, crop_h @+0x844}`** (centro + tamanho em pixels do quadro de entrada), calculado por quadro no `160ed0`, suavizado no `161b00` e preso no quadro. O `160ed0` (execute por quadro): guarda `nó+0x50 == NULL` ou `nó+0x58 == 0` → -15 com `"Must set source and destination before..."`; roda o rastreio (slot `+0x30` em `+0x170`); `15f230` devolve a caixa `{x, y, w, h}` (flag `+0x1d8`, ponteiro `+0x1d0`); centro = `(x + w*0.5, y + h*0.5)` (ou o centro do quadro se não há rosto e o flag `+0x834` está setado); `crop_w = (float)w / escala + 0.5`, `crop_h = (float)h / escala + 0.5`; `161b00` suaviza; prende no quadro; `11d810` monta a vista de recorte; dims de saída via lookup FNV-1a (w,h) + bucket de aspecto, ou via `160a30`; se o recorte mudou → resize (slot `+0x30` em `+0x350`, NPP_RESIZE); se a saída casa → caminho direto (slot `+0x30` em `+0x4c8`); senão realoca a temporária `+0x750` (`11d8e0`) e `NvCVImage::copyFrom(saída, temp, 0,0,0,0, w, h, stream=nó+0x18)`. O `161b00` (suavizador): alfa = 1.0 / `+0x7d8` (20 → **0,05**); dist = `hypotf(|Δx|/crop_w, |Δy|/crop_h)`; ring buffer de distâncias em `+0x7e8` (janela 30); **salto** se ((contador `+0x828` % 25 == 0) E dist ≥ 0,2) OU desvio ≥ 0,08 — aí lerp com alfa acumulado (`+0x810 = alfa*novo + (1−alfa)*velho`); saída = centro − tamanho/2 (o canto do recorte). Constantes do suavizador: `+0x7d0=30`, `+0x7d4=25`, `+0x7d8=20`, `+0x7dc=30`, `+0x7e0=0.2f`, `+0x7e4=0.08f` (`.rdata` `0x1802476d0`/`0x1802476e0`). O `161990` (set-parameters, slot 3 da vtable): `escala = (clamp(Zoom,0,100)+100) × 0.01` → `+0x850` (Zoom 0 → 1,0; Zoom 100 → 2,0); bucket de aspecto por limiares 1,42 / 1,76 / 2,5 → 4:3 / 3:2 / 2:1 / 3:1 (→ `+0x848` e `+0x700`, invalida `+0x4d8`); Strength (`params+4`, −1 → 0,5) → `+0x704` e empurrado ao SDK como `"Strength"` (`0x180249710`). A vtable do `NvMaxineFaceTrack` (`.rdata`, base `0x180247708`): 0=`13b680`, 1=`160c50`, 2=`160d30`, **3=`161990`**, 4=`160d00`, 5=`160cb0` (destrutor), **6=`160ed0`** (execute), 7=`160b40`, 8=`160a20`, **9=`160e30`** (reset), 10=`11030`, 11=`fec0`, 12=`fec0`, 13=`ff20`, 14=`161920`. O `160a30` (dims por aspecto): bucket 0 → 4:3 par, 1 → 3:2 par, 2 → 2:1, 3 → 3:1, default → 1:1; `out = ceil(in × den/num)`, ímpar + flag par → +1. O `139a30` (construtor, 896 linhas): tabelas de presets 16:9 (`{id, out_w, out_h, in_w, in_h}` — ex. 480×270 ← 640×360, 428×240 ← 642×360), sub-construtores `139980(+0x170)`/`13ada0(+0x350)`/`13ae00(+0x4c8)`, `11d440(+0x750)`/`11d440(+0x790)`, constantes do suavizador, `+0x834=1`, `+0x850=1.0f`. O `13d790` (construtor do "Upscale") tem a mesma forma. Micro-pendente: o bucket 3 (≥2,5) não é alcançável pelo Zoom com clamp [0,100] (escala máx. 2,0).

**P49e — o formatador de log e as constantes `__LINE__` (RESOLVIDO).** O `1475c0` é a tabela preset→código de 3 letras: 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 ARF, 6 DNO, **7 EC**, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK (preset 7 = EC confirma o contato visual como preset 7 / nó interno 7). **C87 (rodada 56): existe um gêmeo `128460`, idêntico exceto idx 5 (`"AR"` em vez de `"ARF"`) e idx 6 (`"VDN"` em vez de `"DNO"`).** O `1472c0(msg, preset_id, kind, old_output, new_output, cached_desc, new_desc, allocation_changed)` monta: `"[OFEFCT] <msg> node graph output | preset: <CODE>(<id>) | kind: <kind|unknown> | old_output: <ptr> | new_output: <ptr> | cached_valid: <bool> | cached_size: <w>x<h> | cached_format: <n> | cached_type: <n> | cached_planar: <n> | cached_gpu_mem: <n> | new_valid: … | new_size: … | new_format: … | new_type: … | new_planar: … | new_gpu_mem: … | allocation_changed: <bool>"` — o descritor de log tem 22 B e é exatamente o cache de dims do `149c80` (`desc+0x128`). O `18fc10(out, str, line)` zera um builder de 80 B e chama `191760(out, str, line, 0, FUN_180194110)` (nível 0 = info); o `18fc60(out, str, line, level)` é a variante com nível explícito (1 = warn, 2 = erro — casa com a tabela `.rdata` `0x18022b0b8`: `"[INFO]"`, `"[WARN]"`, `"[ERR]"`, `"[FATL]"`). O `191760` é o miolo do prefixo: registro por-thread de 0x7668 B via TLS (ou heap), stream de 30000 B em `record+4`, timestamp + hora local + microssegundos (`DAT_180232068` = 1.000.000,0), tag = 1º char de "INFO"/"WARNING"/"ERROR"/"FATAL" por severity → **o prefixo é o clássico do glog: `<I|W|E|F><AAAA>-<MM>-<DD> <HH>:<MM>:<SS>.<uuuuuu> <threadid> <arquivo>:<linha>] `**. O `194110` é o Flush do `LogMessage` do glog: se não inicializado, imprime `"WARNING: Logging before InitGoogleLogging() is written to STDERR\n"` uma vez no stderr — **prova definitiva de que o log é o Google glog, linkado estaticamente**; FATAL → copia para `DAT_1802d42b0` (truncado em 0xff), flush nos 4 LogFileObjects, `"*** Check failure stack trace: ***\n"`, `abort()`. O `1962b0(severity)` é o acessador do LogFileObject (`&DAT_1802c5310`); o `196410` devolve `&record->stream` (record+0x7538); o `196420` devolve `builder+0x28`. Os 3 logadores de erro: `13f3f0` (linha 103, `" | NvCV_Status=<código> (<texto>)"`), `13c630` (linha 107, `" | (propagated) NvCV_Status="`), `1223a0` (linha 110, `" | RTXCameraErrorStatus="` — o enum próprio da camada de câmera do Broadcast, sem o texto do erro). **As constantes SÃO `__LINE__` — confirmado:** crescem por call site dentro de cada função (`12b5b0`: 467, 523, 542, 570, 588, 627, 644, 648, 665, 676; `14d110`: 1682, 1695, 1708; `149c80`: 1167, 1215; `1472c0`: 227; `13f3f0`: 103; `131e40`: 82, 85, 103; `133300`: 95, 129, 142, 150). Prefixos exatos: `"[ERR] ["` (`0x180244fa0`, tag de 7 chars), `"[NM] "` (`0x180247d68`), `"[OFEFCT] "` (`0x18022af28`), `"] "` (`0x18022b1d8`).

**P49f — nome oficial da P3 (PARCIAL, nada novo).** Nenhuma fonte nova nesta rodada; via PDB esgotada (dxil.dll e opencv_world4100.dll). Hipótese principal segue "tabela de thunks vtordisp" (sem prova).

**P49g — OTA offline (PENDENTE — só com decisão do Tonny).** Nada instalado, rodado ou baixado por OTA nesta rodada.

**Outros achados da 50ª (fora dos ângulos, registrados):** `146450` (fresh: presets → init de TODOS os grupos → init do pós-processo → `14d110`) e `149230` (incremental: presets → init só dos grupos NOVOS → pós-processo se flag → `14d110`) — os 3 modos de reconciliação agora fechados com o resolution-retarget `14b770` da 48ª. `1453e0` (inicializador do grupo, 719 linhas): caminho A (pós-processo — guarda de contagem bindings×nós, `1444e0`, bindings prev/next com imagem em `+0x20`, init por nó via `144d80(manager, nó, *desc)` com o stream, flag `desc+0x1b8+i`); caminho B (grupo comum — copia o vetor de nós para `std::vector<CHN*>`, realoca a intermediária `+0x20` a partir do template `+0xa0`, amarra `nó+0x50`/`+0x58` em cadeia, último nó → `desc+0xa0`). `122370`/`132ec0` (push da fila: cheia + sem espera → descarta o mais antigo e loga "Dropping frame"; cheia + com espera → espera 300 ms; o push converte BGRA→BGR via `11d9d0` com escala 1,0); `132280` (notify do pop). `1286a0` (Process Next frame: notificação de latência alta — evento 25, média vs orçamento + 10% — e `"The frame queue is empty."`). `122460` (Resolution retarget do produtor de fundo: queue retarget `133300` → compositor retarget `137c10` → node graph rebind `126460`; caminho metadata-only quando só metadados mudam). `137c10` (retarget do compositor: 4 imagens BGRA em `+0x38`/`+0x78`/`+0xB8`/`+0xF8`, preenche o fundo com preto opaco `0xff000000` via `1052e0`). `126460` (rebind do grafo — cabeça lida, 1.239 linhas; o corpo por efeito fica para a 51ª). `13d560` (lock do mutex global com timeout de 5000 ms), `154f60` (`NvAR_CudaStreamDestroy`), `121d30` (cópia de descritor de 0x70 B), `12ade0` (move-assign de vetor), `133790` (reset da fila: geração++), `234f0` (clear de vetor de 0x18 B), `146f0` (insert de vetor com posição, crescimento `max(n+1, cap+cap/2)`), `1b4208` (stub vazio do CRT). `11c650`/`11c6c0` (localizador do `NVCVImage.dll`: `NV_VIDEO_EFFECTS_PATH` / `USE_APP_PATH` / ProgramFiles + `'\NVIDIA Corporation\NVIDIA Video Effects\NVCVImage.dll'` — a DLL não está no pacote extraído, então o `NvCVImage_Alloc` em si não foi descompilado).

**Notas de método da 50ª:** Ghidra 12.2 + JDK 25, projetos `~/workspace/ghidra_proj_r50/ghidra_proj61` (CoreR50, CoreR50b, CoreR50d — o CoreR50c foi descartado após um run morto por SIGTERM aos 254 s); o batch 50e reutilizou o projeto CoreR50d com `-process -noanalysis` (29 s) — o caminho rápido para os próximos batches. O `/tmp` foi limpo entre as sessões e o disassembly completo foi regenerado (`/tmp/bc_core_dis.txt`, 19 MB, sem bytes brutos). Endereços completos têm 9 dígitos hex (`0x1800146f0`); a forma de 8 dígitos (`0x180146f0`) fica abaixo da base `0x180000000` e é inválida. Constantes lidas direto do arquivo: 0.5f em `0x18023e34c`, 1.0f em `DAT_180232038`, máscara fabs em `DAT_18023d9e0`, suavizador `{30,25,20,30}` em `0x1802476d0` e `{0.2f,0.08f}` em `0x1802476e0`, setter `{100.0f, 0.01f, 1.42f, 1.76f, 2.5f, -1.0f}` em `0x180232078`/`0x180232020`/`0x180249a60`/`0x180249a64`/`0x180249a68`/`0x18023208c`, `"Strength"` em `0x180249710`.

**Correções desta rodada:** C55 (`*(obj+0x880)+7` é a constante 7, não leitura de campo); C56 (5ª métrica é WorkingSetSize, não tempo); C57 (args do Alloc no `14cad0`: type `+0x10`, layout byte `+0x17`, memSpace byte `+0x18`); C58 (endereço certo do insert é `0x1800146f0`, não `0x180146f0`); C59 (nomes das métricas com hífen, não espaço); C60 (`+0x838` é o retângulo de recorte `{centro, tamanho}`, não a saída do rastreador); C61 (vetor `+0x38` guarda eventos CUDA, não objetos de efeito).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 51:** P50a (`126460` por inteiro + `123c50` + `136910`); P50b (mapa nome→slot das 5 métricas); P50c (`144d80` + `1444e0` + cabeça do `140670`/`141280`); P50d (`11d810` + `11d9d0` + `NvCVImage::copyFrom`); P50e (`160b40` + outros slots da vtable do FaceTrack); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: v0.4-50a (retângulo de recorte do rosto com EMA + detecção de salto), v0.4-50b (zoom→escala com buckets de aspecto e dims pares), v0.4-50c (fila ring buffer BGR com drop-oldest vs espera de 300 ms), v0.4-50d (monitor com 5 métricas nomeadas + WorkingSetSize), v0.4-50e (3 logadores de erro irmãos + prefixo glog), v0.4-50f (camadas retidas com rebind + comparador de grafo).

## RODADA 51 (2026-12-05)

**P50a — o reconciliador `126460` por inteiro (RESOLVIDO).** `int 126460(manager, char isRetarget)` — 1.239 linhas. `param_2` é o flag resolution-retarget (`local_14c3`). Relógio QPC (`1b4e88`/`1b4e6c`, tempo em ns) para o `elapsedMs=` do log. `125b70()` = o compositor (singleton); se `*(manager+0x108)==0` → `136910` + `1377c0`. `123c50` converte; falha → `"Failed to convert effect parameters while initializing node graph, status="` e retorna. **Bloco VSR padrão só com frame-gen ligado e mapa convertido vazio** (`*(manager+0xe1)!=0` e `*(manager+0x70)==0`): procura a chave 5 no mapa de entrada; se não achar, monta `{preset interno 21, 0.5f, 0, 2, 1}` e insere — **C62: a chave do mapa é 12 (0xc)**, 21 é o campo interno. A lista de presets pedidos (nós de 24 B, chave em `+0x10`) é montada varrendo o mapa convertido com `120ca0`. Despacho por id: `0x16` (22, no-effect) → seta `manager+0xe0` e `compositor+0x1d8`, loga `"NodeGraphRetention | reconcile no-effect | ..."` e retorna 0; máscara `0x810d2` → ids **{1=AF, 4=VSR, 6=DNO, 7=EC, 12=?, 19=?}** vão pelo `1206f0`; `0xd` (13) ou `2` (BLR) → caminho "2"; `0` (MSK) → caminho "0"; `0x11` (17, vinheta) → anexa `{7, ?, 2, 1, 0x11}` ao vetor de pós-processo (20 B/registro); outro id → `"Effect not yet implemented"` e retorna 2. Depois: `135e30(compositor, local_1418)` e, se `*(manager+0x108)==0`, `1376b0` (lista vazia) ou `137460` (com lista). Grafo: se `*(manager+0x58)==0` → aloca com `13ee20` (0x1068 B); `123300`; se `*(manager+0x1c8)!=0` → `memcpy` da config de 0xf3c B para `grafo+0x128` (flag `+0x128=1`); se há presets → `143190` cria o grafo (falha → `"Node graph creation failed with error "` + destrói o grafo); `123b90(manager+0xa0)` limpa os "presets faltando". Flags: chave 5 presente+habilitada → vsrEnabled; chave 3 + `*(manager+0x108)==0` → `local_14c8`; chave 0xf → `local_14c7` e `local_14c8`. Apply sem VSR: `146450` (fresh, grafo==0), `149230` (incremental, grafo existe), `14b770` (resolution-retarget, `local_14c3!=0`); depois `13f850` (estado em cache) + `129d00` + log `"NodeGraphRetention | reconcile done | mode=fresh|incremental|resolution-retarget | requestedPresets=... | missingPresets=... | effectMapSize=... | vsrEnabled=... | postProcessInit=... | postProcessDeactivate=... | fgxEnabled=... | fgxMultiplier=... | elapsedMs=..."` e retorna 0. Se o grafo existe com `*(grafo+0xb0)!=0` → `13ff80()` desativa; se 0 → apaga o preset 21 do mapa convertido (busca FNV-1a `0x2ceadadb521d2e30`) e vai para o apply; senão `"Post-processing node graph deactivate failed with error "` e retorna 2. Ramo VSR: `136910` se `*(manager+0x108)!=0`; `1285a0(&local_f78, 5, compositor+0x18, *(manager+0x11c))`; log `"VSR post-process output size | requested=<w>x<h> init=<w>x<h> selected=<w>x<h>"` (requested `compositor+0x2c0/0x2c4`, init `manager+0x11c/0x120`, selected `local_10f0`); lista de camadas via `1055e0` (`{7,1,0x100,1}`, `{5,1,0x100,1}`, `{2,1,0x100,1}` + `{2,...}` se vinheta); `134a90` garante o tamanho (falha → `"Failed to ensure post-process output size for VSR"`); `121df0` registra `"VideoSuperRes"` (id 0x15), `"GreenScreen"` (id 0) e `"NvMaxine_EFFECT_VIGNETTE"` (id 0x11); se `*(grafo+0xb0)==0` ou `146e30` diz que difere → `142390` cria o grafo de pós-processo (falha → `"Post-processing node graph creation failed with error "`, sucesso → postProcessInit=1); senão `"Post-processing output buffer not allocated or node manager not available"` e retorna 2. O `else` final: `144300` destrói o grafo velho; se 0, marca cada preset como velho (`144cd0` + `120490`) e volta para a recriação. Limpeza: `09c430`, `free`, `1217c0`, retorna `iVar8`.

**P50a — o conversor `123c50` (RESOLVIDO).** `int 123c50(manager)` — 1.038 linhas. Percorre o mapa de entrada (`manager+0x130`) e insere no mapa convertido (`manager+0x60`) com `1209d0`. **C63: o `1209d0` é find-or-insert** (FNV-1a de 32 bits sobre a chave de 4 B, constantes `0xcbf29ce484222325`/`0x100000001b3`); o nó tem 0x2d0 B e o struct tem **704 B = `{int preset_id @+0, byte[696] params @+8}`** — a chave é o primeiro dword do struct; a cópia de parâmetros é sempre 5×16 qwords + cauda de 7 qwords = 696 B, de `nó_de_entrada+0x18` para `struct+8`. Tabela entrada→preset: 0→22 (no-effect, com o bloco VSR padrão); 1→0 (só se `*(manager+0x108)==0`) e depois 2; 2→0 (só se `*(manager+0x108)==0`) ou 13 (só se `!=0`, com o bloco VSR padrão); 3 (GreenScreen)→0 (só se `*(manager+0x108)==0` E `!bVar6`); 4→1; **5 (VSR)→nada (`break` seco)**; 6→6; 7→5; 8 (CamEyecontact)→7; 15 (CamVignette)→17 (só se `!bVar9`); 18→19; 20 (frame-gen)→nenhum preset, só flags; outro→`"Invalid Effect in JSON"` (log nível 6) e retorna 6. `bVar6` = VSR+GS presentes e habilitados com compositor não inicializado; `bVar9` = `bVar6` + chave 15 presente. **O caso 5 é o achado:** o VSR não vira preset no mapa convertido — ele é tratado à parte, como pós-processo. Caso 20: lê o byte de habilitado do nó; se habilitado e `*(manager+0xe2)==0`, chama `14dd90()` — se != 0 → `"Frame generation unavailable; rejecting effect combination before output mode changes"` e retorna 2; se 0 → `*(manager+0xe2)=1`; depois `*(manager+0xe1)=habilitado`, `*(manager+0xe4)=*(nó+0x59)`, `*(manager+0xe8)=*(nó+0x2cc)` (o `fgxMultiplier` do log do `126460`).

**P50a — o init do compositor `136910` (RESOLVIDO).** `int 136910(compositor, desc)` — 548 linhas. Guarda: `*(compositor+0x1d0)!=0` E `*(compositor+0x1c8)!=0` → já inicializado, retorna 0; senão `11dd90()` e aloca 4 imagens BGRA (fmt 7, U8, chunky, alignment 1) via `11d440(img, w, h, 7, 1, 0, memSpace, 1)`: `+0x38` (memSpace 1, falha → `"Error allocating CPU output composite image"`, `0x180247080`), `+0x78` (memSpace 1, falha → `"Error allocating GPU output composite image"`, `0x180247048`), `+0xb8` (memSpace 1, falha → `"Error allocating GPU post-processing output image"`, `0x1802470b0`), `+0xf8` (memSpace 2, falha → `"Error allocating CPU post-processing output image"`, e desaloca a `+0xb8`). **C67: os rótulos CPU/GPU das mensagens nomeiam o papel da imagem, não o memSpace** — a `+0x38` (memSpace 1) é "CPU" e a `+0xf8` (memSpace 2) é "CPU"; a variação é no 7º arg (1,1,1,2), não em type/layout. Depois da 1ª alocação, se `*(compositor+0x58)!=0` → `1052e0(..., 0xff000000, (pitch*h)>>2, *(compositor+0x1c8))` — preenche a `+0x38` de **preto opaco BGRA** por inteiro, na stream `*(compositor+0x1c8)`. Fim: `*(compositor+0x1d0)=1`, retorna 0. O `11d440` repassa os 8 args intactos ao `NvCVImage_Init` real (conferido no disassembly do wrapper).

**P50b — o mapa nome→slot das métricas (PARCIAL).** Getters fechados (cluster `0x18017c480–0x18017c5e0`, todos sobre `stats+0x98` em `rcx`): `17c520`→`+0x18` (u64), `17c540`→`+0x210` (u32), `17c550`→`+0x238` (double), `17c570`→`+0x258` (double), `17c590`→`+0x250` (u32), `17c5a0`→`+0x248` (double), `17c5c0`→`+0x260` (double), `17c5d0`→`+0x230` (double); `17c480` tem corpo maior (não é getter de campo). Os campos `+0x230/+0x238/+0x248/+0x250/+0x258/+0x260` são 6 slots consecutivos de 8 B. Dois repórteres PRFMON chamam os getters: a função em `0x180173xxx` (com `"[PRFMON] "`, `"MB"`, `"Event tracer is not initialized"`, chama `17c5d0`/`17c550`/`17c590`/`17c520`/`17c480` e o formatador `1773b0` 2×) e a função em `0x180176xxx` (loga `"[PRFMON] Image is invalid"` e retorna -41, chama `17c5d0`/`17c570`/`17c5a0`/`17c520`/`17c480`). Nomes (VA exata por file-offset→seção): `Audio-Buffer-Mic-Local` `0x18022c450`, `Audio-Buffer-Speaker-Local` `0x18022c4a0`, `Video-Frame-Local` `0x18022c4f8`, `Frame-Output` `0x18022c510`, `Frame-Ingest` `0x18022c520`; referenciadas em `0x180029e16`, `0x18002a088–0x18002a18d`, `0x1800325eb`, `0x180036de3–0x180036f68`, `0x180037967`, `0x180039151`, `0x18003942b`, `0x180039509`, `0x18003de...` (lado de registro). **C64: o literal `"WorkingSetSize"` NÃO existe no DLL** (busca por bytes no arquivo inteiro) — o nome da 5ª métrica (C56) é inferência nossa (via `K32GetProcessMemoryInfo`, campo `WorkingSetSize` do `PROCESS_MEMORY_COUNTERS`), não um literal. **Qual nome escreve em qual slot segue aberto** — o lado de registro não foi descompilado.

**P50c — `144d80` + `1444e0` + `140670`/`141280` (RESOLVIDO).** `144d80(manager, nó**, param_3)` — 265 linhas: roteia pelo NOME do efeito (`13cad0`, strcmp próprio, 0 quando igual) antes de chamar o slot 2 da vtable do nó (`*(nó+0x10)`). NULL → -12 via `13f3f0`; `*(manager+0x128)==0` → slot 2 direto com string vazia. Mapa nome→caminho (buffers de string no struct de config): `"NvMaxine_FACE_TRACK"`/`"FaceBoxDetection"`→`+0x539`; `"GreenScreen"`→`+0x22d` (um só `13c720`, com `"GreenScreen"` — **C82, rodada 55: o registro duplo é do Relighting, não do GreenScreen**); `"GazeRedirection"`→`+0x949`; `"Denoising"`→`+0x845`; `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`→bloco duplo (dois `13c720`: `"GreenScreen"` com `+0x22d` e `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com `+0xf61`; caminho final `+0xf61`); `"NvMaxine_EFFECT_VIGNETTE"`→`+0x539`; `"VideoSuperRes"`→`+0x949`; nenhum→string vazia. **GreenScreen e Studio Relighting são o mesmo nó com dois nomes; GazeRedirection e VSR compartilham o caminho `+0x949`.** `1444e0(obj)` — 17 linhas: `count = (*(obj+0x10)-*(obj+8))>>3`; se o vetor em `+0xd8` não tem `count` elementos → `13fb40(obj+0xd8, count, ...)` (resize). `140670` e `141280` — gêmeos de 548 linhas, mesma assinatura, diferem só na palavra ("output-layer" vs "blend-layer") e na criação (`142050` vs `141e80`): guarda `*(desc+8)==0` → `"Invalid output layer used for creating node graph"` / `"Invalid blend layer used for creating node graph"`, retorna -1; busca FNV-1a do `layer_id` no mapa `manager+0xc0` (máscara `+0xe8`); não achou → `154ec0` (stream; falha → `"Could not initialize CUDA stream for node graph"`), cria o grafo (falha → `"Could not create node graph"`), `*(nó+0x144)=layer_id`, `13d1a0(manager+0xb8, ...)` (mapa de retidas), `13d470(manager+0xf8, ...)` (mapa composto, chave 64 bits `(param_3<<32)|layer_id`), `1472c0("Created", ...)`; achou → `nó=*(achado+0x18)`, `147f70` rebind (falha → `"Could not rebind retained node graph output"` / `"Could not rebind retained blend node graph output"`), re-registra em `+0xf8`. Detalhe: o `140670` passa o descritor inteiro ao `142050`; o `141280` passa só `*(desc+8)` ao `141e80`.

**P50d — `11d810` + `11d9d0` (RESOLVIDO, com pendência).** `11d810(dst, src, x, y, w, h)` = wrapper lazy do `NvCVImage_InitView` (guarda `DAT_1802c4480`, ponteiro `DAT_1802c4478`; x e y truncados para 32 bits) — a vista de recorte sem cópia, usada pelo `160ed0`. `11d9d0(dst, src, a, b, c)` = wrapper lazy do `NvCVImage_Transfer` (guarda `DAT_1802c44e0`, ponteiro `DAT_1802c44d8`) — **o único wrapper que devolve erro: -11 (`0xfffffff5`) se a função não existe**. O `NvCVImage::copyFrom` de imagem segue pendente (vive no `NVCVImage.dll` ou é um método do Core ainda não descompilado); o que se resolveu foi o `copyFrom` do FaceTrack (`160a20` → `160b40`, ver P50e).

**P50e — os slots da vtable do FaceTrack (RESOLVIDO).** Vtable base `0x180247708`, 15 slots: 0=`13b680` (destrutor deleting), 1=`160c50` (liga os sub-objetos `+0x170` e `+0x4c8` pelo slot 1), 2=`160d30` (setInput em cadeia: guarda `*(obj+0x18)=img` e chama o slot 2 de `+0x170`, `+0x4c8`, `+0x350` nesta ordem), 3=`161990` (set-parameters, 50), 4=`160d00` (getter: `*(out+8)=*(obj+0x84c)`, `*(out+4)=*(obj+0x704)`), 5=`160cb0` (corpo do destrutor), 6=`160ed0` (execute, 50), 7=`160b40` (cópia de estado), 8=`160a20` (copyFrom → slot 7), 9=`160e30` (reset, 50), 10=`11030`, 11=`0fec0`, 12=`0fec0`, 13=`0ff20`, 14=`161920` (seletor por fps). Depois do slot 14: a string `"NvMaxineFACE_TRACK"`, o ponteiro `0x18026b518`, `13ba50` e `161f80` (fora da vtable). **C65: o `160b40` NÃO é "a cauda comum dos construtores"** — é o slot 7 (cópia de estado: `+0x7d0`, `+0x7d8`, `+0x7e0`, vetor `+0x7e8` via `160870`, `+0x810`, `+0x818`, `+0x820`, `+0x828`, `+0x82c`, `+0x830`; NULL → `0xffffffff`; não copia `+0x834..+0x850`). `13b680` revela a herança múltipla: `NvMaxineFaceTrack @+0x0`, `NvMaxineResize @+0x350`, `NvMaxineUpscaler @+0x4c8`, mais sub-objetos em `+0x170` (`13b230`) e `+0x130` (`13af20`); destrói o vetor `+0x7e8` (`022530`), as imagens `+0x790`/`+0x750`/`+0x710`/`+0x690`/`+0x650` (`11d6f0`) e o mutex `+0x5f8` (`_Mtx_destroy_in_situ`). **`161920` (slot 14):** escolhe a entrada mais próxima de `{30, 60}` por `|(uint)(chave - input)|` e grava `{chave, a, b, c, 0.2f, 0.08f}` em `+0x7d0..+0x7e4`, com `*(obj+0x14)=input`; tabela em `0x180249a30`: 30 fps → `{30,25,20,30,0.2f,0.08f}`, 60 fps → `{60,50,40,60,0.2f,0.08f}`. **C66: as constantes do suavizador dobram a 60 fps** (a 50 listou só os valores de 30 fps) — o alfa vira 1/40 = 0,025 a 60 fps, mesma constante de tempo em segundos.

**Correções desta rodada:** C62 (chave do bloco VSR padrão é 12, não 21); C63 (`1209d0` é find-or-insert, nó 0x2d0 B, struct 704 B com a chave dentro); C64 (literal `"WorkingSetSize"` não existe no DLL — nome inferido via API); C65 (`160b40` é o slot 7 da vtable, não a cauda comum dos construtores); C66 (constantes do suavizador dobram a 60 fps); C67 (rótulos CPU/GPU do `136910` nomeiam o papel, não o memSpace; a variação é no 7º arg).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 52:** P51a (cadeia de criação/apply: `143190` + `146450`/`149230`/`14b770` + `13f850` + `142390` + `134a90`); P51b (nome→slot das métricas: repórteres PRFMON por inteiro + funções de registro + `17c480`); P51c (`1206f0` + `120ca0` + `121df0` + `1285a0` + `125b70` + `1377c0`/`137460`/`1376b0` + `135e30`); P51d (slots 10–13 da vtable + `13ba50` + `161f80` + `161b00` por inteiro); P51e (`NvCVImage::copyFrom` de imagem + enum memSpace contra o `NvCVImage.h` + quem preenche os buffers de caminho do `144d80`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: v0.4-51a (reconciliador: converter → despachar por id → fresh/incremental/resolution-retarget, com o VSR como pós-processo separado); v0.4-51b (conversor entrada→preset com o VSR fora do caminho normal e o frame-gen como flags + portão de rejeição); v0.4-51c (roteador por nome: o Relighting registra os dois nomes (**C82, rodada 55**), olhos e VSR compartilham o caminho); v0.4-51d (compositor: 4 imagens BGRA + preto opaco inicial); v0.4-51e (FaceTrack: herança múltipla de 3 bases + constantes do suavizador por fps); v0.4-51f (métricas: getters por campo + repórteres PRFMON, nome→slot pendente).

## RODADA 52 (2026-12-05)

**P51a — a cadeia de criação/apply do grafo (RESOLVIDO).** `143190(manager, presets, ..., modo, grafos)` — 1.300 linhas: cria os nós em ordem fixa por 9 chaves FNV-1a 64-bit (verificadas uma a uma em Python: 1=FaceTrack, 0=GreenScreen, 12=Transfer, 13=Transfer, 2=Blur, 6=Denoising, 7=GazeRedirection, 19=Relighting, 17=Vignette); ordem de criação: Denoising(6, só se a chave 6 E a 1 estiverem no mapa_2) → GazeRedirection(7, olhos) → FaceTrack(1) → Relighting(19, `NvMaxine_EFFECT_STUDIO_RELIGHTING`) → GreenScreen(0) → Transfer(12) → Transfer(13, mesma string) → Blur(2) → Vignette(17, via `141280`); cada nó é criado por `13bbc0` + `140410` (fábrica) e ligado por `144d80`; termina com `*(grafo+0x108)=count+1` (o contador de camadas). `146450` (fresh), `149230` (incremental) e `14b770` (retarget): mesma cabeça (`14c1b0`) com verbos de erro distintos ("Failed to initialize/reconfigure/retarget Node Manager..."), `1453e0` (fresh: todos os nós; incremental: só os nós novos da lista param_4) vs `149c80` (retarget) para o pós-processo, executor `14d110`; o retarget segura o mutex do grafo até o fim. `13f850` LinkFaceTrackNodes: acha a chave 1 nos dois grafos, acha `NvMaxine_FACE_TRACK` em cada vetor de sub-nós, chama o slot 8 da vtable (`160a20`, thunk que encaminha para o slot 7 = `160b40`, cópia de estado do suavizador — C75 corrige a 52, que dizia que o slot 8 era o `160b40`). `142390` criador do pós-processo: valida via `14cf60`, cria stream CUDA `154ec0` + holder de 0x148 B em `grafo+0xb0` (mapa completo de offsets: +0xa0 desc ptr, +0xa8/+0xc0 vetores, +0x128/+0x130/+0x138 cópia do descritor, +0x140 flag sujo, +0x144 preset id; logs "Created"/"Rebound" via `1472c0`); chama o reconciliador `1484b0` (não lido — P52a). `134a90` RebuildPostProcessChain: portão de reuso (ptr do buffer GPU em `+0xd8` + dims iguais → pula a realocação), aloca imagem GPU `11d440(...,7/BGRA,1/U8,0/CHUNKY,memSpace=1,align=1)` e imagem CPU com memSpace=2, reuso por bitset das entradas da cadeia, `11d600` só para os intermediários que mudaram.

**P51b — nome→slot das métricas (RESOLVIDO).** Duas famílias. (A) 5 nomes ETW de latência: `Frame-Ingest`, `Frame-Output`, `Video-Frame-Local` (registrados por `29f80` CamSessionStart), `Audio-Buffer-Mic-Local` (`39240` MicSessionStart), `Audio-Buffer-Speaker-Local` (`32380` case 4 SpkrSessionStart); todos removidos por `3de50`; registrar `173a40` (guarda "Event tracer is not initialized" → -3), remover `176740`, singleton do tracer `173f40` (0x1802c4e40). (B) 5 grupos de sistema (min/máx/média acumulada/contagem), atualizados a cada 500 ms por `1764b0` (média acumulada com peso `1/(n+1)`, float 1.0 em 0x180232038; retorna -4 sem instância de stats): A +0x158 (`17c5d0`, Total-GPU-Usage %), B +0x178 (`17c570`, Total-GPU-Mem MB), C +0x198 (`17c5a0`, GPU-Power W), D +0x1b8 (`17c520`, CPU-Usage %), E +0x1d8 (`17c480`, CPU-Mem MB); `17c590` (estado de energia da GPU, uint, sem grupo) exibido como `P<n>`. `173b10` snapshot+reset (min=DBL_MAX, max=-DBL_MAX; 8 dwords extras em +0x1dc..+0x1f4 sem nome — P52b). `173fc0` formatador do HUD (1.136 linhas): 6 linhas do sistema + bloco App (`17c440`/`17c460`/`17c420`/`17c400`, sentinela -1.0 em 0x180235be8 → `"NA"`), cor por limiar via chaves de config `perf_monitor_stats_threshold_*` (estados 1/5/4/0), `CoProc-GPU-Power-State:` (`17c540` → Unknown/On/GOLD/GC6), `Power-Mode:` (`175eb0` → AC/DC, DC = estado 4), `Battery-Saver-Status:` (`173890`/`1738b0` → ON/OFF), `Latency-<nome>:` via `1799c0` (log de falha limitado a 1 por 300). `175ed0` desenhador do HUD: valida a imagem (-41 "Image is invalid", -4 stats/tracer), monta `cv::Mat` BGRA, opcional `cvtColor` código 5 + `flip(0)`, `getTextSize`/`putText` em 2 colunas (x=10 / x=largura, y=i*20+30, largura mínima 250), copia de volta. `17c480` = WorkingSetSize: `OpenProcess(0x410)` + `K32GetProcessMemoryInfo`, offset 0x10; fator MB 1/2^20 = 9.5367431640625e-07 (0x180232028). Funções com inícios reais via .pdata: `29dc0` CamSessionEnd, `29f80` CamSessionStart, `32380` despachador de eventos de sessão (cases 0–5), `36d70` "Maxine Core initialization" (validação de driver, pré-seleção de GPU `2d9a0`, threads `2b450`/`36cd0` áudio/`377d0` monitor de performance, `36d50` sessão, alloc de 33 MB 0x1fa4000 em +0x2f10 — uso pendente, P52d), `377d0` init do monitor de performance (`175b90`, depois `3de50` + `176f80`), `39100` MicSessionEnd, `39240` MicSessionStart (timer de 200 ms), `3de50` remove as 5 métricas ETW. **C68: os 9 endereços da 51 (`29e16` etc.) eram call sites, não inícios de função.**

**P51c — despachador, lista, descritor, compositor (RESOLVIDO).** `1206f0` = `unordered_map::emplace` (FNV-1a 64-bit sobre chave de 4 B, nó de 0x28 B, rehash via `4c9f0`, limite "too long" 0x666666666666666). `120ca0` = append de lista com hint (nó de 0x18 B, só a chave; rehash via `7cd70`+`1234c0`; limite 0xaaaaaaaaaaaaaaa). `121df0` = registra a entrada de 0x28 B em dois mapas (mapa +0xa0 via `11ff60`, id interno em nó+0x14; mapa +0x60 via `120220`, descritor de 0x280 B em nó+0x18). `1285a0` = cópia do descritor de 0x2c0 B; só se preset==5 (VSR) E (largura==0 OU altura==0): resolução padrão 3840×2160 (0xf00×0x870). `125b70` = singleton do compositor em 0x1802c4620 (ctor `133b20`, atexit thunk 0x1802277c0). `1377c0` = limpa o bitset (byte +0x1d8=0, zera words até o bit `*(obj+0x30)`). `137460` = monta a lista de ligações: **só os ids 0, 2 e 7 passam** (outro → limpa e retorna 2); id 7 exige `entrada+8==2` E `entrada+0xc==1`; cada entrada ganha uma imagem via `11d440(img, w, h, entrada+8, entrada+0xc, 0, 1, 1)` (memSpace 1). `1376b0` = limpa a lista (libera imagens com `11d6f0`, zera ptrs). `135e30` = aplicador de saída: portão `grafo[0x3a]==0` → retorna 2; tipo de camada em `camada+0x18`; **tipo > 3 → log `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` e retorna 1 — prova que `NvMaxine_NUM_LAYERS = 4`**; aloca a imagem da camada via `11d440` (modo 2 se tipo==0, senão 5); marca o bit do tipo no bitset em `grafo+0x18`. Os 8 args do `11d440` nesta chamada seguem pendentes no assembly (P52e).

**P51d — FaceTrack: slots 10–13, destructor, setter, suavizador (RESOLVIDO).** Slots 10–13 da vtable: 10=`11030` (return 0), 11=`0fec0` (return 0), 12=`0fec0` (mesmo stub), 13=`0ff20` (`_guard_check_icall`, guarda do CFG — slot não implementado). `13ba50` = destructor do NvMaxineTransfer (restaura vtable, `161f60`, Resize embutido em +0x178 via `13b2d0`, imagem em +0x138 via `11d6f0`, free se flag&1). `161f80` = setInput (guarda em +0x18, chama slot 2 do sub-objeto +0x178, erro NvCV com `" | (propagated) NvCV_Status=" + NvCV_GetErrorStringFromCode`). `161b00` = suavizador por inteiro: distância normalizada via `_hypotf` (centro atual vs suavizado anterior, dividido pelo tamanho do recorte); anel de doubles em +0x7e8 (cabeça +0x800, contagem +0x808, capacidade +0x7f8); média + desvio padrão quando a contagem chega à janela (+0x7dc); salto se `(contador % período == 0 E dist ≥ limiar_dist)` OU `(desvio ≥ limiar_std)` → alfa = 1/divisor, blend por (divisor-1) quadros com alfa acumulado (+0x830); saída = centro suavizado − tamanho×0.5 (0.5f em 0x18023e34c). Registro de config +0x7d0..+0x7e7: {fps, período, divisor, janela, limiar_dist, limiar_std} — 30 fps: {30,25,20,30,0.2f,0.08f}; 60 fps: {60,50,40,60,0.2f,0.08f} (tabela em 0x180249a30; resolve o `+0x7d0` = fps, pendência da 51). `160b40` = slot 7, cópia de estado (+0x7d0 16 B + +0x7e0 8 B + anel +0x7e8) — o que o `13f850` chama via o slot 8 (`160a20`, thunk — C75 corrige a 52, que dizia que o `160b40` era o slot 8).

**P51e — copyFrom, memSpace, buffers do `144d80` (RESOLVIDO).** `160ed0` Run do FaceTrack por inteiro: portão Src(+0x50)/Dst(+0x58) nulo → `"[ERR] [NvMaxine_FACE_TRACK] Must set source and destination buffers"`, retorna -15; guarda Src +0x1c0, Dst +0x1c8; slot 6 do sub-objeto +0x170; `15f230` lê o retângulo (4 floats em +0x1d0) ou (0,0,0,0); sem rosto → centro (w/2,h/2) se +0x834 senão último tamanho; tamanho do recorte +0x840/+0x844 = srcW/H ÷ divisor(+0x850) + 0.5; `161b00` suavizador; clamps ao quadro; `11d810` = `NvCVImage_InitView` (vista do recorte); cache de escala FNV-1a (mapa +0x138/+0x148, sub-mapa por bucket de zoom +0x848); se o tamanho mudou: `11d8e0` realoca a temporária em +0x750, depois `NvCVImage::copyFrom(Dst, scratch, 0,0,0,0, w, h, stream+0x18)` — a cópia final é sempre via temporária, no stream CUDA. **memSpace provado dentro da DLL (não só pelo header):** no `134a90`, a imagem em +0xb8 com memSpace=1 → erro "GPU", a imagem em +0xf8 com memSpace=2 → erro "CPU"; logo **1=GPU, 2=CPU_PINNED, 0=CPU** (por eliminação + ordem do header público NvCVImage.h, que lista os nomes sem os números). Os 8 args do `NvCVImage_Alloc` (`11d440`): (img, largura, altura, formato, tipo, layout, memSpace, alinhamento); exemplo `134a90`: (img, w, h, 7/BGRA, 1/U8, 0/CHUNKY, 1 ou 2, 1). `160a30` = conta da escala: buckets 0→3/4, 1→2/3, 2→1/2, 3→1/3, outro→1/1, com arredondamento para par nos fracionários. `161990` = zoom→divisor: clamp [0,100], divisor = (zoom+100)×0.01, buckets por 1.42/1.76/2.5 (0x180249a60/64/68), mudança de bucket → +0x848/+0x700 + sujo +0x4d8=0; força: sentinela -1.0 → 0.5, clamp [0,1.0], `11e390` SetF32 "Strength". `160a20` = slot 8, thunk que encaminha para o slot 7 (`160b40`) do objeto em `*param_1` (alvo resolvido na 53 — P52f: é o FaceTrack do grafo destino; C75 corrige a 52, que dizia que o `160a20` era o slot 7). `15f230` = lê o retângulo rastreado. **Quem preenche Src/Dst do `144d80`: o `1453e0`** (call site 0x180145922: binding[0]→nó+0x50 Src, binding[1]→nó+0x58 Dst, antes de chamar o `144d80`); o roteador só roteia por nome; o preset (+0x130 ModelDir) vem da fábrica (`13bbc0` → `140410`).

**P3 — sem fonte nova.** Nenhum dos 5 runs tocou o assunto. Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C68 (endereços da 51 eram call sites, não inícios de função — inícios reais via .pdata: `29dc0`, `29f80`, `32380`, `36d70`, `377d0`, `39100`, `39240`, `3de50`); C69 (`17c480` é WorkingSetSize por offset 0x10 de `PROCESS_MEMORY_COUNTERS`, não por nome); C70 (as 5 métricas da 50 são duas famílias: 5 nomes ETW de latência + 5 grupos de sistema); C71 (o esqueleto da 52 errou o projeto Ghidra: o certo é `~/workspace/ghidra_proj_r50/ghidra_proj61`, projeto `CoreR50d`); C72 (as strings usam hífen: `"CPU-Usage:"`, `"CPU-Mem:"`, `"Total-GPU-Usage:"`, etc.); C73 (`36d70` é a "Maxine Core initialization", não o worker de áudio — o áudio é `36cd0`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 53:** P52a (`1484b0` reconciliador do pós-processo); P52b (8 dwords extras do snapshot `173b10` + cor do `putText` no `175ed0`, constante em 0x18024b420); P52c (`176740` remover métrica + `176f80` ligar o tracer); P52d (buffer de 31,75 MiB em `singleton+0x2f10`); P52e (8 args do `11d440` no `135e30` no assembly); P52f (alvo do `160a20`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 182–191 (§5 do MAPEAMENTO) / 168–177 (§7.3 do PLANO): HUD de performance sobre o quadro; limiares de cor configuráveis; mín/máx/média por métrica com reset por snapshot; latência por fase nomeada; suavizador com detecção de salto (receita do `161b00`); escala com arredondamento para par; temporária realocada só quando o tamanho muda; portão de reuso antes de realocar; staging CPU↔GPU pinned; erro por fase com verbo distinto.

## RODADA 53 (2026-12-05)

**P52a — o reconciliador do pós-processo `1484b0` (RESOLVIDO).** `int 1484b0(grafo, descritor)` — 0x77c bytes, chamado só pelo `142390` (call site 0x180142c54, rcx=grafo, rdx=descritor). Portão: `*(grafo+0xb0)==0` → `13f3f0`(-12) e retorna -12. Resize do vetor de flags por nó (`holder+0xd8` via `13fb40`, 1 byte por nó — **estende o mapa do holder da 52: `+0xd8`/`+0xe0`/`+0xe8` é o terceiro vetor**). Tabela LCS (N+1)×(M+1) de u64 entre os nós atuais e as entradas pedidas (descritor+0x10..+0x18, entradas de 0x28 B), nomes comparados com `13cad0` (C76: 1=igual): igual → `dp[i+1][j+1]+1`; diferente → `max(dp[i][j+1], dp[i+1][j])`. Caminhada de reconstrução: nomes iguais → reusa o nó (copia o flag de `holder+0xd8`, marca used=1); diferentes → `dp[i+1][j] < dp[i][j+1]` avança só j, senão só i. Criação dos que faltam via fábrica `140410(grafo, nome, &novo)`, log `"[OFEFCT] Added post-process node: <nome>"` (tag `"[OFEFCT] "` 0x18022af28); falha → destrói os já criados com `143f00(nó, "Discarding")` e retorna o erro. Destruição dos que sobraram com `143f00(nó, "Removed")` (guarda o 1º erro). Commit por `memmove` dos vetores de nós (`holder+8`) e flags (`holder+0xd8`); erro de destruição → log `"Could not destroy removed post-process node"` (43 chars) com tag `"[NM]   "` (7 chars, 0x180247d68) e retorna o erro; senão 0. É o último buraco da cadeia de criação/apply — agora fechada por inteiro. Pendente: o significado do flag por nó (P53a).

**P52b — os 8 dwords do snapshot + a cor do HUD (RESOLVIDO).** Os 8 dwords do `173b10` **são o grupo E (CPU-Mem)**, copiados como pares low/high dos 3 doubles + contagem + padding: saída+0x80/0x84 = mín E (`+0x1d8`/`+0x1dc`), +0x88/0x8c = máx E (`+0x1e0`/`+0x1e4`), +0x90/0x94 = média E (`+0x1e8`/`+0x1ec`), +0x98 = contagem E (`+0x1f0`), +0x9c = padding (`+0x1f4`, nunca escrito pelo worker `1764b0` nem resetado — só copiado). Cada grupo tem 0x20 B `{double mín, máx, média; uint32 contagem; uint32 padding}`; a struct de saída tem 0xA0 B. A cor do `putText` no `175ed0` é **verde puro opaco RGBA (0, 255, 0, 255)**: a constante em 0x18024b420 é 2 doubles (0.0, 255.0), duplicada nas duas metades do `cv::Scalar` de 32 B (`movaps` + 2× `movups`, 0x180176170/0x1801761ea). `putText`: fonte 2 (FONT_HERSHEY_DUPLEX), espessura 1, LINE_8, bottomLeftOrigin=false, escala = param_3.

**P52c — `176740` e `176f80` (RESOLVIDO).** `176740(prfmon_obj, nome)`: tracer = `*(obj+0x90)`; se nulo → retorna em silêncio (sem log); senão lock do mutex do tracer (`+0x40`), `1780e0(tracer+0x138, stack, nome)` (o insert do nome no mapa de eventos — **C77 corrige a 53: não é remoção, é registro; o `3de50` registra as 5 métricas na init**), unlock. `176f80(prfmon_obj)`: se o tracer existe, `17a5d0()` (abrir a sessão ETW — a 53 dizia "teste de já ligado") == 0 → `17a130(tracer)` (abrir a thread consumidora; erro retorna na hora); se as stats existem (`*(obj+0x98)`), `17f110()` (inicia o coletor). Retorna o código do tracer ou 0. Os 4 chamados internos (`1780e0`, `17a5d0`, `17a130`, `17f110`) não foram lidos por dentro (P53b).

**P52d — o buffer de 31,64 MiB (RESOLVIDO).** `0x1fa4000` = **33.177.600 bytes = 31,64 MiB = exatamente 3840×2160×4** (um quadro 4K BGRA) — C74 corrige a 52 (33.292.288 / 31,75 MiB). Ciclo de vida: construtor `1f0a0` zera `+0x2f10` (com os vizinhos `+0x2f00`..`+0x2f3c`); `36d70` aloca via `1b3814` (= salto para `1b2e48`/malloc) e guarda em `singleton(2e520())+0x2f10` (0x1800376af–0x1800376c1); destrutor `24290` e limpeza `469d0` liberam com guarda de nulo. Escritor: `97e90` (só chamado por `32a20` e `3d0d0`, as variantes de processamento de quadro do `33830` via `+0xfbf0`) — `resize(src,w1,h1,cap1, scratch,w2,h2,cap2)`: valida ponteiros/dims ≤ 0x8000/capacidades ≥ w*h*4 (-41 nulo, -42 capacidade, -44 dims); `cv::Mat src(h1,w1,CV_8UC4,src)` + `cv::resize(src,dst,Size(w2,h2),0,0,INTER_LINEAR=1)` (imports `opencv_world4100.dll`); verifica dst (tipo 0x18, w2×h2, contínuo); `memcpy(scratch, dst.data, w2*h2*4)` (thunk `1df108` = `memcpy` do `VCRUNTIME140.dll`). Leitores: `32a20`/`3d0d0` passam o buffer ao `952e0` (adota o ponteiro no struct de quadro em `singleton+0x3190`: ptr/tamanho/flag=1/w/h, sem cópia) e ao `297d0` (valida buf/tamanho, trava o mutex `+0x3140`, chama o `95440` — **C78 corrige a 53: o `95440` é o destroy do struct de quadro, o publish é o `297d0`**). Guarda de corrida: as variantes fotografam o ponteiro antes do `97e90` e re-conferem depois (`cmp 0x2f10(%rbx),%r14`, 3× na `32a20`, 5× na `3d0d0`); se mudou, usam a imagem de origem. Excluído: o `movups %xmm0,0x2f10(%rcx)` do `7fce0` é outro campo (base = `singleton+0x3200` → absoluto `+0x6110`).

**P52e — os 8 args do `11d440` no `135e30` (RESOLVIDO).** Dois call sites, lidos no assembly: 0x180135f27 = init com zeros `11d440(img,0,0,0,0,0,0,0)`; 0x180135f89 = o Alloc real: `(img, *(grafo+0x38), *(grafo+0x3c), formato=(tipo==0?2:5), tipo=1/U8, layout=0/CHUNKY, memSpace=1/GPU, alinhamento=1)`. O 4º arg é mesmo o formato (`cmove`, 0x180135f4d–0x180135f5a): **2 = NVCV_A (camada tipo 0) e 5 = NVCV_BGR (tipos 1–3)** — confirma a hipótese da 52. A camada tipo 0 é só-alfa; as outras são BGR; todas em GPU, U8, chunky, alinhamento 1.

**P52f — o alvo do `160a20` (RESOLVIDO).** O qword `0x180160a20` ocorre 1× no arquivo (VA 0x180247748) → vtable base 0x180247708: **slot 7 = `160b40`, slot 8 = `160a20`** (C75 — a 52 os trocou). `160b40(this, dst, src)`: `this` ignorado; copia de src para dst o registro `+0x7d0`/`+0x7d8`/`+0x7e0`, o anel `+0x7e8` (via `160870`) e `+0x810`/`+0x818`/`+0x820`/`+0x828`/`+0x82c`/`+0x830`; -1 se dst ou src nulo. `160a20(dst, src)` = thunk do slot 8: `vtable[7](this, this, src)` ≡ `160b40(dst, dst, src)`. Sem call sites diretos (o `lea` em 0x1800db285 era falso positivo — deslocamento RIP-relativo para 0x18023bcac). Único call site do slot 8 num FaceTrack: `13f850` em 0x18013fa96 (`call *0x40(%rax)`, rcx=nó_B, rdx=nó_A — os dois achados pelo nome `"NvMaxine_FACE_TRACK"` em 0x180247780). Logo **`*param_1` = o FaceTrack do grafo destino (B), `param_2` = o FaceTrack do grafo origem (A)**.

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C74 (tamanho do buffer: 33.177.600 B = 31,64 MiB, não 33.292.288 / 31,75 MiB); C75 (slots 7 e 8 trocados na 52: `160a20` é o 8, `160b40` é o 7); C76 (`13cad0` é igualdade booleana 1=igual, não strcmp 0=igual — corrige a 50 P50c).

**Correções posteriores (rodada 54): C77, C78** — C77: o `176740` é registrar (insert no mapa de eventos), não remover; o `3de50` registra as 5 métricas na init. C78: o `95440` é o destroy do struct de quadro, não o publish; o publish é o `297d0` (6º arg é índice PIP, não flag). Ver ## RODADA 54.

**Reparo de numeração:** os itens v0.4 da 52 (182–191 / 168–177) nunca tinham virado entradas numeradas nas listas — foram escritos agora (MAP §5 182–191, PLANO §7.3 168–177), junto com os itens 192–201 / 178–187 desta rodada; equivalência MAP = PLANO + 14 registrada como regra permanente.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 54:** P53a (significado do flag por nó em `holder+0xd8` — candidatos `1453e0`/`149c80`); P53b (os 4 chamados do tracer por dentro: `1780e0`, `17a5d0`, `17a130`, `17f110`); P53c (o `95440` e o struct de quadro em `singleton+0x3190`); P53d (a fábrica `140410` e o destruidor `143f00` por dentro); P53e (o `1444e0` e o vetor `+0xd8` do grupo); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 192–201 (§5 do MAPEAMENTO) / 178–187 (§7.3 do PLANO): reconciliar por LCS; o "extra" do snapshot era o 5º grupo; cor do HUD verde puro opaco; registrar medidor é silencioso (C77 corrige a 53: não é "remover"); ligar só se ainda não estiver ligado; scratch de um quadro 4K pré-alocado; formato vem do tipo da camada; copiar o estado do suavizador na remontagem; igualdade booleana, não strcmp; flag por nó que sobrevive à reconciliação.

## RODADA 54 (2026-12-05)

**P53a — o flag por nó em `holder+0xd8` (RESOLVIDO).** É **"já inicializado"** — 1 = o nó já foi roteado pelo `144d80` (com as ligações atuais), 0 = pendente. Quem escreve 1: o init `1453e0` e o retarget `149c80`, sempre depois de um `144d80` bem-sucedido; quem escreve 0: a criação (o reconciliador `1484b0` zera o flag do nó novo) e o resize (`13fb40` via `1444e0`); quem lê: o `1453e0` (pula o `144d80` se já for 1) e o `149c80` (só destrói — slot 5 — e recria — slot 1 — se for 1; se for 0, vai direto ao re-route). Mapa do grafo estendido: `+0x20`/`+0x60` imagens temporárias, `+0xa0` descritor de saída, `+0xa8`/`+0xb0` bindings de 0x18 B `{Src, Dst, flag}` com validação `*(obj+0x20) != 0` (senão -6 `"Post-process graph binding is invalid while initializing"`), contagem diferente → -1 (`"Post-process graph binding count does not match node count"`). `nó+0x11 = 1; nó+0x13 = 0` no init e no retarget. Retarget `149c80`: portões -12 (grafo nulo) e -6 (descritor inválido); comparação da spec de saída (`local_1c8` = "a saída mudou", log `"Retargeted"` via `1472c0`); `144d80` sempre com 3 args `(manager, nó, *grafo)` (**C80, rodada 55: não existe a forma de 2 args**); logs `"Initializing post-process node after output retarget"`, `"Could not recreate/destroy/reinitialize post-process node while retargeting"`, `"Reinitializing resolution-sensitive node after output retarget | preset="` (preset via `1475c0`). O ramo principal não consulta o flag.

**P53b — os 4 chamados do tracer por dentro (RESOLVIDO).** `1780e0` = `unordered_map::insert` (hash FNV-1a, nó de 0x30 B, rehash via `17b2f0`); `17a5d0` = abrir a sessão ETW (`ControlTrace` para a velha + `StartTrace` + `EnableTrace`, flag `+0x178`, erros -10009 já ativa / -10008 falha); `17a130` = abrir a thread consumidora (`OpenTrace`/`ProcessTrace` via `177900`, flag `+0x179` limpo, -41 sem sessão); `17f110` = ligar o coletor com **duas threads** — CPU via PDH (`\Processor(_Total)\% Processor Time`, 500 ms) + bateria (`GetSystemPowerStatus` → `+0xf9`..`+0xfd`), e GPU via NVML dinâmico (`GetProcAddress`: `nvmlDeviceGetUtilizationRates`, `nvmlDeviceGetClockInfo`/`GetMaxClockInfo`, `nvmlDeviceGetPowerUsage`, `nvmlDeviceGetPerformanceState`, `nvmlDeviceGetMemoryInfo`, 1–2 s, estados GOLD/GC6). Bônus: `173a40` lê-e-reseta (`179e50` + `17a2f0`, mín=+inf/máx=-inf, -3 sem tracer ou sem estatísticas, `"Event not received yet"` com log 1 a cada 300); `176f80` revisado com os args certos (assembly: `rcx = *(obj+0x90)` para `17a5d0`/`17a130`, `rcx = *(obj+0x98)` para `17f110`); mapa do tracer (`+0x10` nome da sessão, `+0x30` handle, `+0x40` mutex, `+0x90` props, `+0xf8` recebidos, `+0x138` registrados, `+0x178` ativa, `+0x179` parar, `+0x180` thread, `+0x190` falha).

**P53c — o `95440` e o struct de quadro (RESOLVIDO).** **C78: o `95440` não é o publish, é o destroy** (free só se `owns != 0`, zera `ptr`/`tamanho`/`owns`/`w`/`h`, não zera `+0x0c`, -41 se nulo; 10 call sites: 2× no `297d0`, 2× no `2a220`, 2× no `2a3c0`, 1× no `2b290`, `3dca0`, `46570`, `5b170`). O publish é o `297d0(singleton, w, h, src, tamanho, idx)`: o 6º arg é o **índice** do PIP buffer (0/1), não flag; valida-ou-recria o PIP buffer (`+0x3190`/`+0x31b0`) e a saída temporária (`+0x31d0`) sob o mutex `+0x3140`, tag `"[CRMAIN] "`, e copia com o `952a0` (erros -40 idx, -41 nulo, -42 tamanho). Struct de 0x20 B: `{ptr, tamanho, +0x0c sempre 1, w, h, w2, owns}`. O `952e0` aloca (zerado), aloca+copia ou adota (`owns = 0` — o scratch nunca é liberado pelo `95440`); o `2c060` limpa o buffer com `0xFF000000` (preto opaco).

**P53d — a fábrica `140410` e o destruidor `143f00` (RESOLVIDO).** `140410(grafo_ignorado, nome, &saída)`: `13bbc0(nome)` + slot 1 (init); se der 0, `*saída = objeto`; senão deleta (slot 0) e loga `"Failed to create node <nome>"` via `13f3f0`. `143f00(nó, verbo)`: nulo → 0; loga `"[OFEFCT] <verbo> post-process node: <nome>"`; `13c9c0(nó)`; slot 5 (destroy de recursos); slot 0 (delete); loga o código se != 0.

**P53e — o `1444e0` e o vetor `+0xd8` do grupo (RESOLVIDO).** `void 1444e0(grupo)`: `n_nós = (fim-início)/8` do vetor em `+0x8`; se `(fim-início)` do vetor em `+0xd8` != `n_nós`, `13fb40(grupo+0xd8, n_nós, ...)` — o mesmo padrão do `1484b0` no holder. O vetor `+0xd8` é um só padrão em qualquer grupo.

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C77 (`176740` é registrar, não remover — corrige a 53 §3.1/§12 e o item 195/181); C78 (`95440` é o destroy, não o publish — corrige a 53 §4.4/§12; o 6º arg do `297d0` é índice, não flag); C79 (endereços com zero caído: `0x180095440`/`0x1800297d0`/`0x1800952e0` têm 9 dígitos; e o Ghidra perde args no decompilado do `176f80` — conferir no assembly).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 55:** P54a (os outros publicadores do `95440`: `2a220`, `2a3c0`, `2b290`, `3dca0`, `5b170`); P54b (o roteador `144d80` por dentro + `13ca00` + bytes `+0x11`/`+0x13`); P54c (o descritor de saída e os logs do retarget: `1472c0`, `1475c0`); P54d (o `19e4f0` e o `11d6f0`); P54e (o callback do `ProcessTrace` `LAB_180177560` e o `177ac0`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 202–211 (§5 do MAPEAMENTO) / 188–197 (§7.3 do PLANO): flag "já inicializado" por nó; registrar no mapa é insert e silencioso; ETW em duas fases; coletor em duas threads (CPU PDH + GPU NVML); publish é validar-ou-recriar + copiar; struct de quadro com "owns"; fábrica cria por nome e destrói no erro; destruidor loga com verbo; mesmo vetor de flags em qualquer grupo; ler-e-resetar as estatísticas.

## RODADA 55 (2026-12-05)

**P54a — os outros publicadores do `95440` (RESOLVIDO — novo).** Dois despachantes de mensagens: o `5b170` (payload, ~35 casos, 0x18005b170–0x18005cf4c; chamado de um só lugar, `0x18000a105` no `9ab0`, com um 4º arg `r9 = 0x58` perdido pelo Ghidra) e o `5d000` (valor inteiro, 15 casos, 0x18005d000–0x18005d457; chamado de `0x18000a29c` no `a1f0`). O reset de PIP existe em gêmeos: `2a220` (com trava do mutex `+0x3140) e `2a3c0` (sem trava — para quem já tem o mutex); os dois destroem o PIP 0 (`+0x3190`) e recriam o PIP 1 (`+0x31b0`) com as dims atuais (`+0x2f08`/`+0x2f04`) ou as dims-alvo do PIP (`+0x2f34`/`+0x2f38`, quando `+0x2f30 != 0` e o modo `+0x2fa8 == 4`), via `952e0`, limpando em linha com `0xFF000000`; falha → `"Failed to recreate PIP buffer image "`. O `2b290` destrói só o PIP 1 (chamado pelo `5d000` caso 100, ao trocar o modo de preview para 1). O `3dca0` copia as dims pedidas (`+0x3050`/`+0x3054`) para as dims-alvo do PIP e recria a saída temporária (`+0x31d0`) se as dims divergirem. O `58030` (`ApplyFrameGenOutputState`: multiplicador travado em [2,4], `modelType` em [0,1], caminho de compositing ingestão/saída, reset via `2a3c0` ao trocar) e os quatro irmãos de toggle `60650`/`5e6c0`/`5f120`/`5d690`/`5f790` (flags `+0x2f6c` EC / `+0x2f6d` BGBlur / `+0x2f6e` ASL / `+0x2f6f` BGRem, comandos 8/9/10/11 para a ponte em `+0x3200` via `88c80`, erro -901 ao ligar o que já está ligado **ou** enquanto o flag `+0x2f6b` está ligado, reset via `2a220` antes de reconfigurar) **[C83–C85, rodada 56: a config é `{enable, tipo, 3}`, não `tag|enable`; são quatro irmãos, não três — o EC é o `60650` (tipo 8) — e o BGBlur tem duas portas (`5e6c0`/`5f120`); o `-901` tem dois sentidos]**. **C88 (rodada 56): o flag `+0x2f6b` não tem escritor no Core — só 3 leituras.** completam o mapa. Casos do `5b170` lidos: 8 (liga/desliga efeito), `0x1c` (BG, `5fdf0`), `0x24` (config VSR — `"Dimensions of temporary output image mismatch -- destroy and recreate"` → `95440(+0x31d0)` + `952e0` + `2c060` + `379a0`), `0x3d` (`"Received Crash event from UI"`), `0x49`/`0x4a` (dump de áudio), `0x50`/`0x51`/`0x52` (`2aec0`/`2a820`/`2b280`, não lidos por dentro). Casos do `5d000`: 2 (índice do dispositivo + retarget), 0x19 (espera de 1 s na condvar `+0x30f8`), 0x1a (modo 2/4), 100 (modo de preview 1..7; fora → `"Recieved invalid video preview configuration | "` [sic] + `-0x2714`). Mapa dos 10 call sites do `95440` confirmado (2× `297d0`, 2× `2a220`, 2× `2a3c0`, 1× `2b290`, 1× `3dca0`, 1× `46570` shutdown, 1× `5b170` caso `0x24`).

**P54b — o roteador `144d80` por dentro (RESOLVIDO — releitura com correções).** A tabela nome→fonte era da 50 (P50c); a releitura linha por linha com o assembly ao lado confirma quase tudo e corrige dois pontos. **C80: o `144d80` sempre recebe 3 args `(manager, nó, *grafo)`** — os 4 call sites (`0x180145922`, `0x180146156` no `1453e0`; `0x18014a413`, `0x18014b144` no `149c80`) carregam `r8 = *grafo`; o "2 args no principal" da 54 (e de rodadas mais antigas) era o Ghidra perdendo o `r8` (C79). O 3º arg é o `CUstream` (o 1º qword do grafo, provado na 48/49 pelo `19e4f0(*grafo)` → `cuStreamSynchronize_ptsz`), e o slot 2 do nó é chamado como `(nó, stream, nome_da_fonte)`. **C82: o registro duplo é do Relighting, não do GreenScreen** — o GreenScreen faz um só `13c720` (com `"GreenScreen"` e `manager+0x22d`, slot 2 com `manager+0x22d`); quem registra os dois nomes é o Relighting (primeiro `"GreenScreen"` com `manager+0x22d`, depois `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com `manager+0xf61`, slot 2 com `manager+0xf61`). Os olhos (`GazeRedirection`) usam `manager+0x949`; sem o flag `manager+0x128`, a rota é direta com string vazia. O `13ca00` foi confirmado (varre o vetor `nó+0x38`..`+0x40`, `19cf90` por entrada não-nula, esvazia com fim = início; chamadores `13b2d0`, `13c9c0`, `149c80` 2×). Os bytes `nó+0x11`/`+0x13` continuam sem leitor localizado — todas as leituras de `+0x11`/`+0x13` no disassembly são loops FNV-1a sobre structs-chave de 0x20 B (ex.: `"NvAFX_DestroyEffect"`, `"60478382012326133"`), e os `movb $0,0x11`/`+0x13` espalhados são terminadores NUL dessas strings, não escritas no nó.

**P54c — o descritor de saída e os logs do retarget (RESOLVIDO — confirmação da 49, com detalhes novos).** O `1472c0` e o `1475c0` já estavam resolvidos na 49 (P49e); a releitura por descompilação direta confirma tudo e acrescenta: os offsets exatos do descritor (0x16 B: `+0x00` valid, `+0x04` w, `+0x08` h, `+0x0c` format, `+0x10` type, `+0x14` planar, `+0x15` gpu_mem), o `26300` como inserter genérico de 64 bits do `ostream` (**C86, rodada 56: não existe `operator<<` do descritor — `old_output`/`new_output` imprimem o endereço do descritor, não os campos**), a estrutura de tabela de salto do `1475c0` (sem entrada no `.pdata`, criada no Ghidra como o `95440` da 54) e os 7 call sites do `1472c0` (`140670`, `141280`, `142390` 2×, `144000`, `147f70`, `149c80` com `"Retargeted"`, preset `*(grafo+0x144)`, kind `"retained-graph"`). A tabela de 23 códigos de 3 letras + `UNK` está confirmada: 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 ARF, 6 DNO, **7 EC**, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK.

**P54d — o `19e4f0` e o `11d6f0` (RESOLVIDO — aprofundamento da 48/49, com 1 correção).** O `19e4f0` já era "sincronizar o stream CUDA" desde a 48/49 (P48b); esta rodada leu o `19f290` por dentro (`1b2280` como portão, `(*DAT_1802d9b58)(stream)` com fallback `19ff30`, erro via `1b2660`/`1b2650`; o slot guarda o `cuStreamSynchronize_ptsz` resolvido no `1a1c90`, nome em `0x1802547c0`; o slot vizinho `0x1802d9b80` é o `cuStreamQuery`) e a estrutura da tarefa assíncrona (id `0x83`, nome `"cudaStreamSynchronize"`, função `1b0960`, struct de 0x78 B, despachada duas vezes). **C81: são 25 call sites do `19e4f0`, não 3** — a 48/49 listou só `13ff80`, `137c10` e `149c80`; os 25 são `122460`, `122eb0`, `1286a0`, `1322e0`, `134290`, `134470`, `134969`, `134a54`, `134a90`, `137c10`, `1389b0`, `13cdf0`, `13ce19`, `13ff80`, `142390`, `143cc0`, `149c80`, `14cad0` (2×), `150740`, `151a70`, `153ca0`, `15bbd0`, `16c6e0` (2×). O `11d6f0` já era o wrapper preguiçoso do `NvCVImage_Dealloc` desde a 7/49 (guarda `DAT_1802c44b0`, ponteiro em cache `DAT_1802c44a8`, silencioso se nulo); esta rodada confirmou e contou **148 call sites** (mais um, `0x180115270`, sem entrada no `.pdata`).

**P54e — o consumidor ETW por dentro (RESOLVIDO — novo).** O thunk `LAB_180177560` (12 B: `179170(*(record+0x68), record)`); o `179170(tracer, record)` (0x180179170–0x1801799bd): portão (record nulo, `UserData` nulo ou `UserDataLength < 0x114` → `"[PRFMON] Event data is too small."`); payload `{+0x00: nome (até 0x100), +0x100: kind (0 = start, 1 = stop), +0x104: timestamp, +0x10c: frame}`; ignora eventos não registrados (mapa `+0x138`); start: grava o timestamp (×10000) no mapa de starts (`+0xa8`, árvore, chave `{nome, qword}`) via `178fb0`, cortando acima de 100 entradas (`1783d0`, erase do mais antigo); stop: procura o start (`177630`/`1790b0`); sem start → `"[PRFMON] Stop event without matching start: <nome> frame number: <quadro>"`; com start → `duração = (stop - start) / 10000` ms, empurra no ring de 20 do mapa `+0xb8` (via `177dd0`; na criação da entrada o ring recebe um 0 antes da duração — **rodada 56: o 0 é empurrado exatamente uma vez por nome de evento, na criação da entrada do ring; o motivo do 0 continua sem prova**), atualiza os agregados no mapa de recebidos (`+0xf8`, via `177ac0`: contagem++, mín, máx, média corrente) e apaga o start (`1783d0`). Ajudantes lidos: `177ac0` (get-or-create do mapa `+0xf8`, nó de 0x50 B, `{+0x30: 0, +0x38: +inf, +0x40: -inf, +0x48: 0}`), `177dd0` (get-or-create do mapa `+0xb8`, nó de 0x60 B, 6 qwords zerados), `178fb0` (get-or-create do mapa `+0xa8`, nó de 0x50 B, valor em `+0x48`), `177630` (find da árvore), `1790b0` (comparador da chave composta — string, depois o qword em `+0x20`; **C, rodada 56: a chave é `{nome, quadro}` — o qword é o número do quadro, `payload+0x10c`, cravado pelo log de órfão**), `1783d0` (erase da árvore), `178ee0` (move-assign do vetor do ring; o array de 20 doubles é `malloc(0xa0)`). Mapa do tracer estendido: `+0xa8` starts (árvore), `+0xb0` tamanho (corta > 100), `+0xb8` rings (20 durações), `+0xf8` recebidos (contagem/mín/máx/média), `+0x138` registrados.

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C80 (`144d80` sempre com 3 args — corrige a 54 e as ocorrências mais antigas); C81 (`19e4f0` tem 25 call sites, não 3 — corrige a 48/49); C82 (o registro duplo é do Relighting, não do GreenScreen — corrige a 50, P50c).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 56:** P55a (os três toggles por dentro: `88c80`, `577a0`, `2aec0`/`2a820`/`2b280`); P55b (o flag `manager+0x128`, as strings-fonte do roteador, o `13c720`, o vetor `nó+0x38`/`+0x40`); P55c (o leitor dos bytes `nó+0x11`/`+0x13` — slot 2 ou slot 10); P55d (o `operator<<` do descritor e os códigos de preset sem significado); P55e (o `1a1b40`/`1a1c50`, o `11c650`, o `1b0960`); P55f (a chave do mapa de starts e o 0 do ring); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 212–222 (§5 do MAPEAMENTO) / 198–208 (§7.3 do PLANO): reset de PIP com e sem trava; três toggles com comando numerado; destruir só o PIP 1 ao trocar o modo; aplicar estado do frame-gen com trava de valores; roteador por nome; reset curto do nó; log de retarget com descritor completo; tabela de preset por código de 3 letras; sincronizar o stream resolvido na hora; liberar imagem via biblioteca carregada na hora; consumidor de eventos casa start/stop por (nome, quadro).

## RODADA 56 (2026-12-05)

**P55a — os três toggles por dentro (RESOLVIDO — com 3 correções à 55).** São quatro irmãos, não três — e o quarto é o próprio contato visual. O `88c80` (0x180088c80–0x18008d055, 0x4ad5 bytes, 36 call sites) é o aplicador de efeitos da ponte (`singleton+0x3200`): portão de tipo (`*(config+4) > 0x19` → -47), portão global `88370`, portão `8d060(ponte, tipo, enable)`, primeiro switch por família (0/1/2 → `caseD_0`; 3/4/5/7 → `7fc50` + `8f150`, com checagem de GPU `90f60` para o tipo 7 ao ligar; 8/9/0xb/0xc/0xd/0xe/0xf/0x11/0x12/0x14/0x15 → `8f100`, com `90f60` para 0xd/0xe/0x14/0x15 ao ligar; 6, 0x10, 0x16, 0x17, 0x18 com ramos próprios), trava "already in flight" (byte em `ponte + tipo*0x268`; log `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"`), cópia da config para o slot (`876c0(ponte + tipo*0x268 + 0x138, config)`) e `87ec0` (varre os 26 tipos via `88290`), segundo switch de consolidação sobre os slots em `ponte+0x1348` (índice `tipo-8`, 0x268 B cada; tipo 9 → `+0x15b0`, 10 → `+0x1818`, 8 → `+0x1348`, 0xc → `+0x1ce8`, 0xf → `+0x2420`, 0xd/0xe → `+0x1f50`/`+0x21b8`), com o log `"[CLDCFG] Update video effect secure "` quando algum slot está ligado e `90d70` ao ligar. **C83: a config é `{+0x00: enable, +0x04: tipo, +0x08: 3, ...}`** — provado no assembly (`5f120`: `movl $0x9,0x3d4(%rbp)` / `movl $0x3,0x3d8(%rbp)`; `5d690`: `+0x04 = 0xa`; `5f790`: `+0x04 = 0xb`; `60650`: `+0x04 = 0x8`); o `+0x128 = 0xffffffff` é uma sentinela. O `8d060` traduz o tipo no bit (4 call sites, todos no `88c80`; sem bit → `"Effect not mapped: <tipo>"` + -45; depois `173f40()` + `176780(bit, enable)`): **8 → 0x2 EC, 9 → 0x4 BGBlur, 10 → 0x400 ASL, 11 → 0x200 BGRem**, 0 → SpkBNR, 1 → SpkREC, 3 → MicBNR, 4 → MicREC, 7 → MicSV, 12 → BGRep, 13 → RLG, 14 → VKL, 15 → AF, 17 → VIG, 18 → VDN, 20 → VSR, 21 → FGX; sem bit: 2, 5, 6, 0x10, 0x13, 0x16–0x19. **C85: os quatro irmãos** — `60650` (flag `+0x2f6c`, tipo 8 = **EC, o contato visual**, chamado pelo `5b170` caso 8 e pelo `5d000` casos 6/8), `5e6c0`/`5f120` (flag `+0x2f6d`, tipo 9 = BGBlur — duas portas de entrada para o mesmo efeito: `5e6c0` pelo `5b170` caso `0x21`, `5f120` pelo `5d000` caso `0x38`), `5d690` (flag `+0x2f6e`, tipo 10 = ASL, `5d000` caso `0x36`), `5f790` (flag `+0x2f6f`, tipo 11 = BGRem, `5d000` caso `0x34`). Todos com o mesmo esqueleto (no-op por `{enable, byte em +0x01, float em +0x04}` vs `{flag, +0x2fa0, +0x2fa4}`; `0fec0(1)`; `2a220`; config; `577a0` + `88c80`; na falha, flag = 0 e repete com enable 0; `90f10`/`90dd0`/`45790`; `470c0`; `52430` → `+0x308a`; `0fec0(0)`; `5a640`) e o preâmbulo `if (*(+0xf700) != 0) 3d9e0(singleton, 3)` no `5e6c0`/`5f120`. **C84: o -901 tem dois sentidos** — no `5d690`/`5f790` é "ligar o que já está ligado" (flag próprio); no `5e6c0`/`5f120`/`60650` é "ligar enquanto o flag `+0x2f6b` está ligado". **C88: o `+0x2f6b` não tem escritor no Core** — só 3 leituras (`0x18005e857`, `0x18005f284`, `0x180060828`), nenhuma escrita (nem no `5a7b0`, nem no loop bit→flag). O `577a0` (0x1800577a0–0x1800579cc, 63 call sites) é o copy-assign da config (0x12c B, strings em `+0x70`/`+0x90`); o `876c0` é a mesma cópia duplicada (para os slots). Os vizinhos `2aec0`/`2a820`/`2b280` (casos `0x50`/`0x51`/`0x52` do `5b170`) são thunks para o objeto em `singleton+0x2660`: `2aec0` escreve `max(0, *(+0xf2e0))` em `payload+8` e chama `73790` (thunk → `0x1800ba390`); `2a820` chama `736d0` (thunk → `0x1800ba190`); `2b280` chama `73840` (thunk → `0x1800ba4c0`); payload nulo → -41. O que os métodos `ba190`/`ba390`/`ba4c0` fazem e o que é o objeto `+0x2660` não foi lido (P56a). De passagem: o `5a7b0` tem um loop bit→flag (entradas de 0x18 B, `switch` com tabela de salto) que restaura os flags do payload: `0x10000` → `+0x2f68` (MicSV), `0x20000` → `+0x2f69` (SpkBNR), `0x40000` → `+0x2f6a` (SpkREC), e os demais bits para `+0x2f65`, `+0x2f6c` (EC), `+0x2f6d` (BGBlur), `+0x2f6f` (BGRem), `+0x2f70`/`+0x2f71`/`+0x2f72`, `+0x2f8c`/`+0x2f8d`/`+0x2f8e` (com os floats `+0x2f90`/`+0x2f94`/`+0x2f98`/`+0x2f9c` e os params `+0x2fa0`/`+0x2fa4`). O `90f60` (0x180090f60–..., 377 linhas) é a checagem de restrição de GPU por efeito: tabela em `DAT_1802c2d28`..`DAT_1802c2d30` (entradas de 8 ints: `[2]` id, `[4]` código de ação, `[5]` arch mínima, `[7]` tensorCores mínimos) vs `ponte+0xbdb8` (arch), `+0xbddc` (tensorCores), `+0xbe18`/`+0xbe19` (flags de Tensor Core); loga `"GPU constraint check | effect=<id> arch=<arch> tensorCores=<n> recommended=<bool>"` e `"No Tensor core GPU found!"` se `+0xbe19 == 0`; no `88c80`, falhar com ação 3 → `-0x1d5a` (-7514) depois de `"Action required : <código>"`.

**P55b — o roteador, parte 2 (PARCIAL — 1 de 4 resolvido).** O `13c720(nó, nome, fonte)` (0x18013c720–0x18013c765, 3 call sites no `144d80`): `138a00(nó+0xf0, &iter, nome)` — get-or-create do `unordered_map` (FNV-1a; nó de 0x50 B; chave string em `+0x10`, valor string em `+0x30`, zerado na criação; rehash; fatal `"unordered_map/set too long"`) — e, se o valor diferir de `fonte`, copia `fonte` para `entrada+0x30` via `7f00`. É o registro nome→fonte no mapa do nó (GreenScreen registra `"GreenScreen"` → `manager+0x22d`; Relighting registra os dois nomes; os outros 6 ramos não registram). O flag `manager+0x128` continua sem escritor localizado (a cadeia `144d80` ← `1453e0`/`149c80` ← `146450`/`149230` ← `126460`, 3 call sites, para no `126460`). As strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) só têm `lea` dentro do `144d80` (com os `strlen` ao lado); a única outra leitura é o `8f610` (`movzbl 0x949(%rdi),%eax`, `0x18008fdd2` — o 1º byte da fonte do GazeRedirection, mais o float em `+0x930` dividido pela constante em `0x180232078`). Descartados como escritores: o `0fc8b0` (telemetria JSON — `"Trying to send non-anonymous telemetry anonymized."`) e o `134a90` (trava mutexes em `+0x1e0`/`+0x230`). Pista forte, não cravada: o manager é a própria ponte (`singleton+0x3200`), porque o `8f610` (arg1 = ponte, vindo do `88c80`) lê os mesmos offsets `+0x930`/`+0x949`. O vetor `nó+0x38`/`+0x40` continua sem conteúdo identificado (só o `13ca00` o toca).

**P55c — os bytes `nó+0x11`/`+0x13` (PARCIAL — escritas cravadas, leitor não achado).** Escritas: no `1453e0` (`0x18014588c`/`0x180145890`): `+0x11 = 1`, `+0x13 = 0`, com cópias para `nó+0x50`/`+0x58` logo depois; no `149c80` (`0x18014a326`): depois do slot 9 (`call *0x48(%rax)`) e do `13ca00`, com `nó+0x20` → `nó+0x28`: `+0x11 = 1`, `+0x13 = byte baixo do retorno do slot 9` (`dil`), e comparação desse byte com o `+0x10` do descritor; no segundo loop do `149c80` (`0x18014b058`): só `+0x13 = 0`. O campo é um int em `nó+0x10` (`+0x11` sempre 1 quando escrito; `+0x12` nunca tocado; `+0x13` = 0 ou o retorno do slot 9). Nenhum leitor do campo do nó existe no Core — as leituras de `+0x10` são sobre o descritor (entrada de 0x28 B), não sobre o nó. Candidatos: o slot 2 (alvo do roteador) ou o slot 9 da vtable do nó (camada NvAFX); a vtable não foi localizada (a fábrica `140410`, 0x180140410–0x180140661, monta strings de nome e não instala a vtable visível).

**P55d — o descritor e os códigos de preset (RESOLVIDO — com 2 correções).** **C86: não existe `operator<<` do descritor** — o `26300` (0x180026300–..., sem `.pdata`, 24 call sites) é o inserter genérico de 64 bits do `ostream` (sentry + faceta `num_put` + `throw` de `"ios_base::failbit/eofbit/badbit set"`), e o `1472c0` passa o **endereço** do descritor (no `149c80`, `0x180149e3f`: `r9 = lea -0x78(%rbp)`, stack `lea -0x58(%rbp)`) — `old_output`/`new_output` imprimem o endereço, não os campos; o detalhamento campo a campo existe só para `cached_*`/`new_*`. **C87: o `128460(idx)` é o gêmeo do `1475c0`, exceto idx 5 (`"AR"` vs `"ARF"`) e idx 6 (`"VDN"` vs `"DNO"`)** — os outros 21 casos + `UNK` são idênticos; chamado pelo `124fb0` (itera um mapa de entradas com `kind` em `+0x10` e imprime `"<nome>, <kind>"`). A tabela de nomes longos (montada no `86xxx`, entradas `{string (0x20 B), tipo (+0x20)}`) prova 16 dos 17 tipos da ponte: 0 `spk_bnr` → SpkBNR, 1 `spk_rec` → SpkREC, 3 `mic_bnr` → MicBNR, 4 `mic_rec` → MicREC, 7 `studio_voice` → MicSV, 8 `eye_contact` → **EC**, 9 `bg_blur` → BGBlur, 11 `bg_remove` → BGRem, 12 `bg_replace` → BGRep, 13 `relighting` → RLG, 14 `virtualDeskLight` → VKL, 15 `auto_frame` → AF, 17 `vignette` → VIG, 18 `video_denoise` → VDN, 20 `videoSuperResolution` → VSR, 21 `videoFrameGeneration` → FGX; o tipo 10 (ASL) é o único sem nome longo na tabela. As três tabelas: (1) o tipo da ponte (0..25, 17 com bit); (2) o bit da máscara (`908d0`: 0x2 EC, 0x4 BGBlur, 0x8 BGRep, 0x10 RLG, 0x20 VKL, 0x40 AF, 0x80 VIG, 0x100 VDN, 0x200 BGRem, 0x400 ASL, 0x800 3DVC, 0x1000 VSR, 0x2000 FGX, 0x4000 MicBNR, 0x8000 MicREC, 0x10000 MicSV, 0x20000 SpkBNR, 0x40000 SpkREC; o `124c40` é o outro overload do formatador `"Effect not mapped: "`, com o seu próprio `switch` kind→nome: 0 None, 1 BGBlur, 2 BGRep, 3 BGRem, 4 AF, 5 VSR, 6 VDN, 7 AR, 8 EC, 9 FAV, 10 VFX, 11 ARX, 12 RLG, 13 TRN, 14 OVL, 15 VIG, 16 EXT, 17 LP, 18 VKL, 19 BP, 20 FGX); (3) o preset do grafo (`1475c0`/`128460`, 0..22 + `UNK`). Códigos de preset com significado provado: MSK, AF, BLR, RSZ, VSR, DNO, EC, RLG, VIG, VKL, PVSR, NONE, OVL. **Sem significado provado:** ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP — e, no enum de bits, ASL e 3DVC.

**P55e — o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960` (RESOLVIDO).** `1a1b40()` (0x1801a1b40–0x1801a1b63, 47 call sites): `1b0d10(&DAT_1802d9210, 1a08c0)` (init uma só vez) e devolve o global `DAT_1802d9208` — o getter preguiçoso do objeto CUDA. `1a1c50(objeto)` (0x1801a1c50–0x1801a1c8a, 18 call sites): `1b0d10(&DAT_1802dadc0, 19fec0)`; se `*(objeto+0x70) == 2` devolve `*(objeto+0x74)`, senão `1a0230(objeto)`. `11c650()` (0x18011c650–0x18011c6bc, 9 call sites): wrapper preguiçoso com guarda de thread que devolve `DAT_1802c4458 = 11c6c0()`; o `11c6c0` fixa o diretório com `SetDllDirectoryW`, faz `PathAppendW(caminho, L"\\NVCVImage.dll")` e carrega a DLL do diretório do programa (falha → `"An error occured while loading NVCVImage dll . Error = "` [sic]). `1b0960(out, tarefa)` (0x1801b0960–0x1801b0a13): a função da tarefa `0x83` — procura a tarefa numa tabela de 3 entradas em `PTR_DAT_1802565e0` (pares `{chave, função}`); achou → `*out = função`, 0; não achou → `1a1b40()` + `1a1c50(global)`; se 0, `(*DAT_1802da608)(out, tarefa)`; senão 999.

**P55f — a chave do mapa de starts e o 0 do ring (RESOLVIDO).** A chave é `{string nome (0x20 B, +0x00), uint64 quadro (+0x20)}` (0x28 B; nó da árvore 0x50 B, timestamp em `nó+0x48`) — cravado: no start, `5a50(chave, nome)` + `chave+0x20 = *(payload+0x10c)` antes do `178fb0`; no stop, a mesma construção + o `find` (`177630`/`1790b0`), e o log de órfão imprime o quadro da mesma variável da chave (`"Stop event without matching start: <nome> frame number: <quadro>"`); a duração é `(stop - *(nó+0x48)) / 10000` ms. O 0 é empurrado exatamente uma vez por nome de evento, na criação da entrada do ring (`LAB_1801794ab`: `177dd0` cria a entrada, `malloc(0xa0)` + `178ee0` instalam o array de 20 doubles, empurra o 0, e o código comum empurra a duração logo depois) — o ring nasce `[0, duração]`; o motivo do 0 continua sem prova no Core.

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C83 (a config dos toggles é `{enable, tipo, 3}` — corrige a 55); C84 (o -901 tem dois sentidos — corrige a 55); C85 (são quatro irmãos, não três; o BGBlur tem duas portas — corrige a 55); C86 (não existe `operator<<` do descritor — corrige a 55); C87 (o `128460` difere do `1475c0` em 5/6 — completa a 49/55); C88 (o `+0x2f6b` não tem escritor no Core — novo).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Correção da 57 (C89):** o manager NÃO é a ponte — a "pista forte" desta rodada caiu: o segundo arg do `8f610` é o estado mesclado do `86ea0`, não a ponte, e o `+0x140` conflita (effectMapSize vs o 3 constante do slot 0). **Correção da 57 (C91):** o slot 9 retorna sempre 0, então o `+0x13` escrito no `149c80` é sempre 0 (o `+0x11 = 1` fica como o único bit que varia no int em `nó+0x10`).

**Abertos para a 57:** P56a (o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`); P56b (o flag `+0x2f6b` e os significados de ASL e 3DVC); P56c (o leitor dos bytes `nó+0x11`/`+0x13` — vtable do nó — e o vetor `nó+0x38`/`+0x40`); P56d (o flag `manager+0x128`, as strings-fonte e o manager==ponte); P56e (o resto do caminho CUDA — `1a08c0`/`19fec0`/`1a0230`, `173f40`/`176780`, `88290`); P56f (os códigos de preset sem significado — ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 223–233 (§5 do MAPEAMENTO) / 209–219 (§7.3 do PLANO): toggle com tipo numerado e porta dupla; portão tipo→bit; o contato visual como toggle numerado; -901 com dois sentidos; config copiada antes de aplicar; checagem de GPU por efeito; nomes longos de efeito; log imprime endereço, não conteúdo; mapa nome→fonte no nó; carregador de biblioteca com diretório próprio; chave `{nome, quadro}` cravada e seed no ring.

## RODADA 57 (2026-12-05)

**P56a — o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0` (RESOLVIDO).** Os casos `0x50`/`0x51`/`0x52` do `5b170` são CreatePreview (`ba390` → `b9f60` → `bbe80`), ControlPreview (`ba190` → `ba040` → `bbba0`) e DestroyPreview (`ba4c0` → `b9fd0` → `bc410`) — a prévia como objeto de interface em `singleton+0x2660`, com thunks em `0x1800736xx`–`0x1800739xx` que desreferenciam o primeiro qword e saltam para os métodos `ba*`. O `bbe80` (CreatePreview) dá id sequencial à prévia nova (`*(obj+0x128)++` via `baee0`, guardado em `args[2]`); o `bc410` (DestroyPreview) procura o id num mapa (hash FNV-1a, buckets em `+0x100`, tamanho em `+0x118`) e destrói a prévia; o `bbba0` (ControlPreview) tem contagem de referência. O ponteiro em `+0x2660` só é zerado no Core (o construtor/reset `1f0a0` e o reset `7fce0` zeram a região `+0x25c0`..`+0x26f0`), nunca preenchido com valor não-nulo — é preenchido fora do Core. **C92: o `+0xf2e0` (o índice da prévia, -1 = sem prévia) também não tem escritor no Core** — 8 leituras, nenhum `mov` com destino `0xf2e0(%reg)`; o `2aec0` grava `max(0, valor)` em `payload+8` antes do CreatePreview.

**P56b — o flag `+0x2f6b` e os nomes ASL e 3DVC (PARCIAL — 2 de 3 avançaram).** O `5a7b0` (o restaurador em lote) foi lido por dentro: o loop bit→flag cobre `0x2` → `+0x2f6c` (EC), `0x4` → `+0x2f6d` (BGBlur), `0x8` → `+0x2f70`, `0x10` → `+0x2f71`, `0x20` → `+0x2f72`, `0x40` → `+0x2f8c`, `0x80` → `+0x2f8d`, `0x100` → `+0x2f8e`, `0x200` → `+0x2f6f` (BGRem), `0x1000` → `+0x2f30` (VSR, com reconcile de geometria e o log `"Batch VSR output bridge commit "`), `0x2000` → params do FGX (clamp 2–4, depois `58030`), `0x4000` → `+0x2f64` (MicBNR), `0x8000` → `+0x2f65` (MicREC), `0x10000` → `+0x2f68` (MicSV), `0x20000` → `+0x2f69` (SpkBNR), `0x40000` → `+0x2f6a` (SpkREC) — **sem caso para o `+0x2f6b`, para ASL (`0x400`) e para 3DVC (`0x800`)**: o `+0x2f6b` não é um flag de efeito da máscara e não é restaurável por batch. **ASL = `CamAsl`** — a string em `0x180232724`, usada só no toggle `5d690` (`0x18005d9b0`, montada byte a byte e passada ao relatório `5a640`); a expansão continua sem prova. **3DVC = o nome do bit `0x800`** — a string em `0x1802351bc`, usada só no switch bit→nome do `908d0` (`0x180090af8`); o significado continua sem prova.

**P56c — a vtable do nó e o vetor `nó+0x38`/`+0x40` (RESOLVIDO).** A fábrica é o `13bbc0` (0x18013bbc0–0x18013c52c, cadeia de `strcmp`: GreenScreen 0x1f0, FaceTrack 0x858, Upscale 0x288, NPP_RESIZE 0x178, Transfer 0x2f0, NPP_BLUR 0x480, Denoising 0x220, **GazeRedirection 0x1b0**, Vignette 0x358, VideoSuperRes 0x220, VideoFrameGeneration 0x2d8, Relighting 0x358); o criador `140410` chama o slot 1 (init) e, na falha, loga `"Failed to create node "` e chama o slot 0 (destruidor). A vtable do GazeWarp está em `0x1802478c0` (15 slots, lidos direto do arquivo): 0 `13b790` destruir, 1 `166f00` init (`154e10("GazeRedirection")`, falha → `"Error creating Gaze Redirection effect..."`), **2 `1672a0` configurar/carregar**, 3 `13cd00` set de params, 4 `13caa0` get, 5 `167230` descarregar (`155000` = `NvAR_Destroy`), **6 `168a60` rodar por quadro**, 7/8/11/12 `0fec0`, **9 `128680` liberar imagem e retornar 0**, 10 `31770` (retorna 1), 13 `0ff20`, 14 `129ce0` (escreve `+0x14`). O slot 2 (`1672a0`, 888 linhas): copia a fonte para `nó+0x130`; se não vazia (`*(nó+0x140) != 0` — **C90: `+0x140` é o `_Size` da string em `+0x130`**, não um flag), `1555b0(ModelDir)`; `nó+0x18 = stream`; `155290(CUDAStream)`; `155670(UseCudaGraph, 0)`; `155670(Landmarks_Size, *(nó+0x158) = 68)`; `155670(EyeSizeSensitivity, *(nó+0x1a8) = 3)`; `155670(EnableLookAway, *(nó+0x1ad) = 0)`; `155140` = `NvAR_Load`; liga as saídas (OutputGazeVector ← `+0x160` ×2, OutputHeadTranslation ← `+0x178` ×3, Output_GazeDirection ← `+0x190` 12 B). O slot 6 (`168a60`, 811 linhas): handle nulo → `"Effect handle is nullptr"` (-1); `+0x50`/`+0x58` nulos → `"Must set source and destination before running"` (-15); liga Input/Output_Image (0x40 B) + Width/Height (2 primeiros ints da origem); se `*(nó+0x1ac) != 0`, reaplica a sensibilidade, recarrega (`"Error re-loading Gaze Redirection effect"`) e zera o flag; `1551f0` = `NvAR_Run` (falha → `"An error occured while running the effect"`). O slot 3 (`13cd00`): sensibilidade = clamp 2..6 de `*(params+0x3c)`, -1 → 3; `*(nó+0x1ac) = 1` (o flag "params sujos"); `*(nó+0x1ad) = *(params+0x40)` (LookAway); `*(int*)(nó+0x10) = 0`. O slot 4 (`13caa0`): `*(params+0x3c) = *(nó+0x1a8)`. **C91: o slot 9 retorna sempre 0** (`11d6f0(nó+0x70); return 0;`), então o `+0x13` do `149c80` é sempre 0. O leitor do int `nó+0x10` continua sem prova no Core. O vetor `nó+0x38`/`+0x40` guarda eventos CUDA — o `19cf90` destrói cada entrada via `"cudaEventDestroy"` (tarefa `0x88`, função `1b0960`) ou `19e880` direto; quem empilha não foi localizado.

**P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte (RESOLVIDO — com 1 correção).** **C89: o manager NÃO é a ponte** — o segundo arg do `8f610` é o estado mesclado do `86ea0` (não a ponte), e o `+0x140` conflita (effectMapSize vs o 3 constante do slot 0). O flag `+0x128` é do grafo (`*(manager+0x58)`, 0x1068 B via `13ee20`): o `126460` (1.239 linhas), na criação do grafo e se `*(manager+0x1c8) != 0`, escreve `*(grafo+0x128) = 1` e copia um blob de 0xf3c B (do `130a30`) em `+0x129`..`+0x1065` — e as 5 strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) estão todas dentro do blob. Os 3 modos: `126390` (init se `effectMapSize != 0`, modo 0), `122460` (retarget de resolução, modo 1, com `"ResolutionRetarget | done | ..."` e `"Resolution retarget failed during ..."`), `128fb0` (EffectCombinationUpdate, modo 0, com `"EffectCombinationUpdate | begin/end | ..."` e `"Previous node manager state cache not cleared - destroying now"`). O `125b70()` é o terceiro getter TLS (`&DAT_1802c4620`, com `+0x1d8`/`+0x1e0`); os outros dois são `73ec0()` → `&DAT_1802c2ca8` (máscara) e `173f40()` → `&DAT_1802c4e40` (conjunto de bits). Quem aloca o manager continua sem ser alcançado (a cadeia para em `12b5b0`/`12cd70`/`12ec50`/`12f330`).

**P56e — o resto do caminho CUDA e do bit (RESOLVIDO).** O `88290` (sem `.pdata`) é a segunda tabela tipo→bit — diverge do `8d060` em 8 tipos (6 → `0x400000`, 0x10 → `0x80000`, 0x16 → `0x100000`; 0xb/0x11/0x12/0x14/0x15 → 0). O `87ec0` monta a máscara atual (OR dos bits dos 26 slots via `88290`, passo 0x268 a partir de `+0x08`, mais o bit do tipo pedido) e chama `74ba0(73ec0(), máscara)` — 3 = ok, senão -901. O `74ba0` desmonta a máscara num vetor e chama o `74030` (cadeia de portões por grupo de bits via `23060`/`746b0`/`747d0`, devolve 3). O `176780(obj, bit, enable)` (via `173f40()`): conjunto de bits em `+0xd0` (FNV-1a) com refcount em `+0xc0`; ao ligar, pode notificar `"Warning: GPU load very high..."` / `"Warning: GPU memory usage very high..."` (monitor em `+0x98`); ao desligar, se o refcount zera, para o monitor; sempre reseta as médias ponderadas (`"[PRFMON] Resetting the weighted average values for GPU utilization and memory"`). O `1a08c0` constrói o objeto CUDA (0xd0 B via `19f890`: 2 SRW locks, `+0xbc` = -1); o `19fec0` verifica em 3 passos (`adda0`: `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → `+0x78`, versão do driver em `+0xb8`, `+0xbc = ver*0x565+0x55d`, env `CUDA_ENABLE_MODULE_LAZY_LOADING`; `adb60`: contexto 0x208 B; `adf70`: impressão da máquina — 3 consultas `0x2f30`/`0x2f31`/`0x2f32` + comparação de 0x30 bytes, erro `0x67` se divergir); `+0x70` = 0/1/2 com o código em `+0x74` (o que o `1a1c50` lê); o `1a0230` limpa as 2 tabelas hash sob SRW (`+0x48`). O `155140`/`1551f0` são `NvAR_Load`/`NvAR_Run` via `GetProcAddress` com cache TLS (falta → -11), com `SetDllDirectoryW` antes — toda a API do AR SDK é resolvida por nome.

**P56f — os códigos de preset sem significado (PARCIAL).** Referências contadas no disassembly: os 10 códigos só existem nas 3 tabelas (`124c40`, `128460`, `1475c0`) — nenhum outro uso no Core, então o significado não está no executável. A divergência do `128460` é deriva de cópia-e-cola: ele reutiliza `"AR"` (`0x180244c50`, pool do kind) no idx 5 e `"VDN"` (`0x1802351ac`, pool do bit) no idx 6, enquanto o `1475c0` usa o próprio pool (`"ARF"` `0x180247bc0`, `"DNO"` `0x180247bc4`, referenciadas só por ele). Os call sites confirmam dois impressores de logs diferentes: `128460` ← `124fb0` (`0x1801250dd`) e `129510` (`0x180129c6f`); `1475c0` ← `1472c0` (`0x180147352`) e `149c80` (`0x18014b0e7`).

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C89 (o manager NÃO é a ponte — corrige a 56, §2.3); C90 (o `+0x140` do nó é o `_Size` da string-fonte — novo esclarecimento); C91 (o slot 9 retorna sempre 0, então o `+0x13` é sempre 0 — completa a 56, §3); C92 (o `+0xf2e0` não tem escritor no Core — novo, mesmo padrão do `+0x2f6b`).

**Correção da 58 (C93–C98):** C93 — o `+0x2f6b` TEM escritor (só a inicialização a 0 no construtor `1f0a0`) — corrige C88; C94 — o `+0xf2e0` é um descritor de GPU de 0x120 bytes (gêmeo em `+0xf400`), não um índice de prévia — refuta C92; C95 — o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57; C96 — o `DAT_180252fb0` é um CUuuid, não um nome — corrige a §5.5.2/§5.5.4 da 57; C97 — o blob de padrões é zeros, as fontes chegam vazias — corrige a §4.3 da 57; C98 — o escritor do -1 é o `2d9a0` (na falha) — completa C94.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 58:** P57a (quem escreve o `+0x2f6b` e o `+0xf2e0` — cópias em bloco? o `8d200`? as funções `0x180030e50`/`0x1800333f0`/`0x180036d70`/`0x180039f20`/`0x18003e480`); P57b (a expansão de ASL e o significado de 3DVC — fora do Core, sem OTA); P57c (o leitor do int `nó+0x10` e quem empilha o vetor de eventos — `13b2d0`, `13c9c0`, o `push_back` `005250`); P57d (a alocação do manager e o conteúdo do blob de padrões — `130a30`, `13ee20`); P57e (o `746b0`/`747d0`, o `1a0490`/os 3 identificadores da impressão, o `8d200`); P57f (o enum de entrada de cada impressor de preset); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 234–247 (§5 do MAPEAMENTO) / 220–233 (§7.3 do PLANO): a prévia como objeto de interface; fábrica de nós por nome; vtable do GazeWarp com 15 slots; ordem fixa da configuração; run por quadro com portões; o gêmeo leitor tipo→bit; o aplicador do bit como contador com monitor; o mapa bit→flag da restauração em lote; o grafo com flag de padrões e blob; o objeto CUDA preguiçoso em 3 passos; `NvAR_Load`/`NvAR_Run` por nome; ASL = `CamAsl` e 3DVC = bit `0x800`; os códigos de preset só nas 3 tabelas; o vetor do nó com eventos CUDA.

## RODADA 58 (2026-12-05)

**P57a — quem escreve o `+0x2f6b` e o `+0xf2e0` (RESOLVIDO — com 2 correções).** **C93: o `+0x2f6b` TEM escritor** — o construtor do singleton `1f0a0` escreve 8 bytes zerados em `+0x2f68` (`mov %r15,0x2f68(%r14)`, com `r15 = 0` por `xor %r15d,%r15d` em `0x18001f0d4`), o que inclui o `+0x2f6b` = 0; nenhum caminho do Core escreve 1 nele (a outra escrita vizinha, `movw $0x0,0x2f68(%r14)` em `0x18001fcf3`, tem só 2 bytes e não alcança o `+0x2f6b`). Os defaults da região: `+0x2f60` qword = 1, `+0x2f68` qword = 0 (EC/BGBlur/ASL/BGRem = 0), `+0x2f70` = 0, `+0x2f74` = `0x1000101`, `+0x2f78` = `0x1000001`, `+0x2f7c` qword = 1. **C94: o `+0xf2e0` NÃO é um índice de prévia** — é o primeiro int de um **descritor de GPU de 0x120 bytes** (índice CUDA, -1 = nenhuma), com cópia gêmea em `+0xf400`. Escritores: o `333f0` (copia os 0x120 bytes de `local_158` para `+0xf2e0` E `+0xf400` quando o índice é < 0) e o `2d9a0` ("Finding best GPU device": `105ec0` escolhe o índice; na falha escreve `*param_2 = -1` e devolve `-0x1d58` (-7512) com o log `"Unable to select a CUDA GPU device"`; no sucesso o `2db00` preenche o descritor). Leitores: `2aec0` (caso `0x50`: `payload+8 = max(0, índice da GPU)`, depois o thunk `73790` em `+0x2660`); `30e50` (hot-plug via `2e070`: se casa com `DAT_1802c2478` e o índice é -1 → `"Previous gpu device is reconnected"`); `36d70` ("Entering Maxine Core initialization": chama `2d9a0(singleton, singleton+0xf2e0)`; na falha → `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."`); `39f20` (3×, como índice da GPU em payloads); `3e480` (semeia a lista de candidatos com o índice se ≥ 0). O `2e070` enumera as GPUs via NvAPI (nome via `19a6c0`, índice CUDA via `106950`, serial via `19a950`, um descritor de 0x120 B por dispositivo). O singleton é um static de função em `DAT_1802b2f70` (getter `2e520`, guarda magic-static `DAT_1802c2bc8`) — nasce zerado, então o índice inicial é 0 (device 0). O construtor pula `+0xf2e0`..`+0xf51f` (os dois descritores, preenchidos preguiçosamente) e o reset `7fce0` não alcança o `+0xf2e0`. O `8d200` é o **BatchEffectUpdate** (~1.750 linhas): valida o array (nulo → -41), loga `"BatchEffectUpdate | begin | local-only | ..."`, monta 26 slots de 0x268 B com o estado atual da ponte (via `876c0`), percorre entradas de 0x18 B com switch (caso 2, caso `0x200`, default → `"unsupported-effect"` -47 via `87a00`), chama o `87b20` (códigos `0x14`, `0x15`, 7), atualiza mic/speaker via `7a7d0(*(param_1+0xbc48))` e termina com `86ea0` + `8f610` (camera-update). **Não escreve no `+0x2f6b`** (nenhuma referência a `0x2f6` no arquivo).

**P57b — a expansão de ASL e o significado de 3DVC (PARCIAL — 1 de 2 avançou).** As strings `"CamAsl"` e `"3DVC"` só existem no `NvBroadcastCore.dll`: zero em `NvTelemetry64.dll`, `libcrypto-3-x64.dll`, `libcurl.dll` (só `SASL`, falso positivo), `libssl-3-x64.dll`, `opencv_world4100.dll` (só `ONE_CLASL9`, falso positivo), `psl.dll`, `NvBroadcastMCP.exe`, `MaxineThinClientExt.dll` e no `app.asar` da UI (0 ocorrências de ambas). **3DVC avançou por complemento da internet (não pelo executável): é o projeto de pesquisa da NVIDIA "AI-Mediated 3D Video Conferencing"** — levantamento 2D → NeRF triplanar a partir de uma webcam, exibição autostereoscópica, com contato visual mútuo em videoconferência multidirecional (`research.nvidia.com/labs/nxp/3dvc-siggraph-etech`, SIGGRAPH 2023). O executável só prova o nome `"3DVC"` como rótulo do bit `0x800`. **ASL continua sem expansão** — não está no pacote nem na busca pública desta rodada. Nota lateral (complemento, não correção): um artigo sobre o Eye Contact diz que o recorte é de "256 by 65 pixel" — o `PIPELINE_BROADCAST.md` registra 256×64; o executável não contém o tamanho do recorte (vive no modelo).

**P57c — o leitor do int `nó+0x10` e quem empilha o vetor de eventos (PARCIAL).** O `13b2d0` (destrutor-base) reseta a vtable, chama `13ca00()`, `13af80(+0xf0)`, `11d6f0(+0xb0)`, `11d6f0(+0x70)` e libera **dois** vetores: `+0x38` (eventos CUDA) e `+0x20` (liberado direto, sem destruidor por elemento — conteúdo não identificado). O `13c9c0` (reset) chama `13ca00()`, põe end = begin, zera `+0x60`/`+0x68` e **2 bytes em `+0x12`** (3º/4º byte do int em `+0x10`), e chama o slot 13. O `13ca00` percorre `+0x38`..`+0x40` chamando `19cf90()` por elemento não-nulo. **O `005250` NÃO é o `push_back` — é o helper de crescimento de `std::string` do MSVC** (beco sem saída). A destruição de eventos tem dois caminhos: o `19e880` (wrapper direto de `cuEventDestroy` via `DAT_1802d9700`, nome em `0x1802562a8`) quando `*(global+0xa8)+0x220 == 0`, e a tarefa `"cudaEventDestroy"` (id `0x88`, função `1b0960`) quando o despachante está ligado. O `1b0960` (função da tarefa `0x83`) percorre uma tabela de 3 entradas em `0x1802565e0` (`{key_ptr, value}` com chaves UUID de 16 bytes) e, no miss, salta para `*DAT_1802da608` = `cuGetExportTable` — **as "tarefas" são consultas de tabela de exportação CUDA por UUID**. A tabela de runtime em `0x18025ab60` tem **358 entradas `{nome, 0, versão}`** (`cudaStreamDestroy`, `cudaEventCreate` idx 3, `cudaEventDestroy`, `cudaMalloc3D`… `cudaMemcpyBatchAsync`, versões 3020 = CUDA 3.2 até 12080 = CUDA 12.8; a entrada 357 é o terminador). O leitor do `+0x10` continua sem prova no Core; o `push_back` dos eventos continua sem ser localizado (pista nova: quem resolve o `cudaEventCreate` da tabela e empilha o handle).

**P57d — a alocação do manager e o conteúdo do blob de padrões (PARCIAL).** **C97: o blob de padrões é zeros** — o `130a30` devolve `&DAT_1802ac400` (guarda magic-static `DAT_1802c4978`, stub de `atexit` em `0x180227990` = `ret`); o `04cbc0` é só `return param_1 + 8`; o conteúdo estático do blob é quase todo zero (só um int -1 em blob+4, dentro do cabeçalho de 8 bytes que a cópia pula) — **as 5 strings-fonte chegam VAZIAS** e o slot 2 pula o `ModelDir` quando a fonte está vazia (C90). Um contador global em `DAT_1802ac3fc` é usado pelo `12b5b0` como contador de quadro/geração (`DAT_1802ac3fc++`). O `13ee20` (construtor do grafo, 0x1068 B): 2 mutexes (`+0x0`, `+0x50`), lista em `+0xc0` (nó 0x20 B), `+0xe8 = 7`, `+0xf0 = 8`, `+0xb8` float = 1.0f, segunda lista em `+0xf8` (nó 0x28 B, `+0x18 = 0x0101`), `+0x108 = 0`, **`+0x128 = 0` (nasce 0, só o `126460` põe 1)**, `*(+0x1065) = 0x0101`; o grafo é `malloc(0x1068)` + `13ee20` dentro do próprio `126460`. O `13f270` é o destruidor do grafo. **O manager é EMBUTIDO: `+0x3b8` no objeto de sessão (`12f330` SetEffectCombinations, `12cd70` retarget entry) e `+0x618` no objeto de fundo (`12b5b0` BackgroundSourceSwap, `12ec50` retarget do fundo).** O `12f330`: rejeita FGX (tipo `0x14`) se o `14dd90` disser que não há frame generation; combinação vazia → para (junta a thread `+0x108`/`+0x110`, `12de20`, limpa `+0x100`/`+0x278`/`+0x3a8`); `125f20(manager)`; `215ae0` (Set HPCtx active); thread worker `16610` via `_beginthreadex`; `128fb0(manager, ...)`; cria um objeto de quadro de 0xd0 B (callback `12e570`, thread `16820`, timeout 30000 ms, guardado em `+0x8a0`); log `"SetEffectCombinations | waited for frame processing lock | ..."`. O `12cd70`: valida dims, trava 4 mutexes, `+0x101 = 1`, `122460(manager, dims)`, depois `12ec50` se ok, log `"Resolution retarget entry completed | ..."`. O `12ec50`: retorna 0 se `+0x718 == 0`; `122460(manager+0x618, ...)` + repete a imagem estática em cache. Chamadores: `122460` ← `12bb32`/`12ce91`/`12ed2d`; `126390` ← `12c637`; `128fb0` ← `12f98f`; `12cd70` ← `115344` (região NvCVImage); `12b5b0` ← `12b070` (2×); `12ec50` ← `12ceb6`/`12db69`; `12f330` ← `12f297` e `130388`/`130531`; acima: `12f220` ← `115557`/`12b34f`/`12e67b`, `130100` ← `1155c1`, `115310` ← `7dca0`; `12b070` sem callers diretos. A sessão NÃO é o singleton (o `1f0a0` nunca escreve os offsets do manager). **Quem aloca a sessão não foi alcançado** (cadeia para no thin-client/NvCVImage). As 38 exportações da DLL: métodos `NvCVImage` + API `NVMXNCLT_*` (`GetObject` 0x92f0, `InitializeMaxineThinClientCore` 0x9820, `SetObject` 0x9ab0 — que chama o `5b170` em `0x18000a105` — `SetString`, `SetUint32`/`SetUint64`, `UninitializeMaxineThinClientCore`, `FreeMemory`) + `NVAFXPLUGINAPI_*`; `12b5b0`/`12cd70`/`12ec50`/`12f330` NÃO são exports.

**P57e — `746b0`/`747d0`, `1a0490`/os 3 identificadores, `8d200` (RESOLVIDO — com 2 correções).** O `746b0(obj, vetor, grupo)` testa um **grupo** de bits: algum bit da faixa presente → limpa o vetor (`23060`) e devolve 1; senão limpa e devolve 0. Grupos: 1 = `[2, 0x2000)` vídeo-baixo, 2 = `[0x4000, 0x10000)` áudio-baixo, 3 = `[0x20000, 0x40000)`, 4 = `[0x80000, 0x200000)`, 5 = `[0x400000, 0x1000000)`. O `747d0(obj, vetor, bit)` testa um **bit exato** (presente → limpa + 1; ausente → limpa + 0). O `23060` é o clear do vetor (libera o buffer, zera begin/end/cap). O `74030` sobrevive ao consumo porque **re-copia a máscara de `param_2` depois de cada clear**. O `1a0490` é um HMAC: chave de 16 bytes de 4 tabelas XOR (`0x1802530c0`–`0x180253100`, nibble-walking, semente `0x8b`), ipad `0x36`/opad `0x5c`, hash próprio de S-box (`19ffb0` init, `1a0130` update com a S-box `DAT_180252fc0`, 18 rounds, `19ff40` final com padding PKCS#7 até 16 bytes), mensagem de 0x30 bytes (constante `0x2f32`, PID, TID, ponteiro da tabela, `*(tabela+8)`, `*(global+0x90)`, por dispositivo 12 B em `+0x298`/`+0x29c`/`+0x2a0` e 16 B em `+0x150`/`+0x158`). **C95: o `1adf70` compara só os 16 bytes do TERCEIRO identificador** (`mem+0x20`..`+0x2f`, código `0x2f32`) com o HMAC — os valores dos dois primeiros (`0x2f30`/`0x2f31`) são descartados (só os retornos são checados); divergência → `0x67`. **C96: o `DAT_180252fb0` é um CUuuid** (`d4 08 20 55 bd e6 70 4b 8d 34 ba 12 3c 66 e1 f2`), não um nome; o `DAT_1802da608` é o **`cuGetExportTable`** (nome em `0x180255180`); qual tabela o UUID identifica é interno ao driver e não está nomeado no Core. O `1a1c90` (o resolvedor gigante de CUDA, 0x1801a1c90–0x1801adb5c) **não descompilou no Ghidra**; pelo disassembly, resolve tudo por nome via `cuGetProcAddress_v2` (`DAT_1802d9840`, fallback para `GetProcAddress` simples, IAT `0x1802291e8`), com o 3º arg = a versão de introdução do símbolo (2000/3000/3020/4000/7000…), guardando ponteiros em `DAT_1802da3xx` e stub-ou-valor (`19ff30`) em `DAT_1802d96xx`–`9dxx`. Nomes resolvidos: `cuInit`, `cuGetProcAddress`, `cuDeviceGet`, `cuDeviceGetCount`, `cuGetExportTable`, os `cuD3D9*` (`0x1802550e8`–`0x180255170`), `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`, `cuOccupancyAvailableDynamicSMemPerBlock`, `cuEventDestroy` (→ `DAT_1802d9700`), `cuEventSynchronize` (→ `DAT_1802d96f0`), `cuEventElapsedTime` (→ `DAT_1802d9728`), `cuEventDestroy_v2`. Chamadas diretas usam nomes de DRIVER (`cuEventDestroy`); a tabela de tarefas usa nomes de RUNTIME (`cudaEventCreate`). O `87b20` (portão da GPU recomendada, usado pelo `8d200`): código `0x14` → `[1] = 1`, `0x15` → `[1] = 2`, senão 0; `90f60` checa a GPU; falha → `"Action required: "` + callback em `(*param_1+0x7d50)` (código `0xe`) ou `"Skipping recommended GPU notification because callback is null"`; `[0] == 3` → -7514.

**P57f — o enum de entrada de cada impressor de preset (RESOLVIDO).** Os dois recebem o **índice do preset (0..22)**. O `124fb0` (formatador de retenção) percorre o mapa (`*(entry+0x10)` = índice), chama `128460` e formata `"<nome>, <kind>"` em `"["... "]"` (via `0e2e40`). O `1472c0` (logador do retarget) loga `"<name> node graph output | preset: <1475c0(param_2)> | <param_2 como int> | kind: <param_3 ou 'unknown'> | ... | allocation_changed: <bool>"` — o kind viaja como arg separado (`param_3`). O `129510` ("Setting effect parameters for N effects") procura o preset retido via `11fce0(manager+0x130)` e `120220(manager+0x60)` e, se faltar, loga `"NodeGraphRetention | update params requires full reconcile | reason=missing-preset | preset=<128460(*(entry+2))>"`. O mapa completo do `128460` (jump table em `0x180128540`, `cmp $0x16` / `ja` default): 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, **5 AR**, **6 VDN**, 7 EC, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK. O `1475c0` (jump table em `0x1801476a0`) é idêntico exceto **5 = ARF** e **6 = DNO** — a divergência é só a mistura de pools, confirmada nos dois lados. (Os idx 1/2/3/4 — AF/BLR/RSZ/VSR — foram inferidos das strings do pool, não re-verificados caso a caso.) Lateral: o `1285a0` usa as dims padrão 3840×2160 para o preset 5 quando as dims copiadas são 0 (o quadro 4K da C74).

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C93 (o `+0x2f6b` TEM escritor — só a inicialização a 0 — corrige C88); C94 (o `+0xf2e0` é um descritor de GPU, não um índice de prévia — refuta C92); C95 (o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57); C96 (o `DAT_180252fb0` é um CUuuid, não um nome; o `DAT_1802da608` é o `cuGetExportTable` — corrige a §5.5.2/§5.5.4 da 57); C97 (o blob de padrões é zeros — as fontes chegam vazias — corrige a §4.3 da 57); C98 (o escritor do -1 é o `2d9a0`, na falha — completa C94).

**Correção da 59 (C99–C100):** C99 — o `cuGetExportTable` é resolvido com versão 3000 (`0xbb8`), não 7000 — corrige a §5.4 da 58; C100 — a tabela de runtime `cuda*` é dado morto no Core (nenhuma referência a `0x18025ab60` no arquivo) — a criação de eventos passa pelo `cuEventCreate` de driver (v2000, slot `DAT_1802d9648`), não pela tabela — corrige a §3.5/§9 da 58.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 59:** P58a (o escritor do -1 na perda de dispositivo ao vivo — hot-plug `30e50`); P58b (a expansão de ASL — 3DVC avançou por complemento da internet, falta cravar pelo binário); P58c (o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20`); P58d (quem aloca o objeto de sessão que embute o manager; a função `2e5a0`); P58e (o `1a1c90` não descompilou; a identidade da tabela do CUuuid `d4082055bde6704b8d34ba123c66e1f2`; o layout exato do HMAC no `1a0490`); P58f — FECHADO (o enum de preset foi confirmado); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 248–259 (§5 do MAPEAMENTO) / 234–245 (§7.3 do PLANO): o descritor de GPU com gêmeo; a escolha preguiçosa da GPU com fallback; o flag que só o construtor escreve; o BatchEffectUpdate com ordem fixa; o aplicador por grupo que consome o vetor; a impressão por UUID de tabela CUDA; o resolvedor CUDA por nome com versão e stub; o grafo que nasce vazio de padrões; o manager embutido; os dois impressores com o mesmo enum; o destruidor-base com dois vetores; os dois caminhos de destruição de eventos.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA58.md`.**

## RODADA 59 (2026-12-05)

**P58a — quem escreve -1 no `+0xf2e0` quando a GPU some ao vivo (RESOLVIDO).** A janela oculta `DisplayAdaptorNotiWindow` (classe registrada pelo `2b450`, WndProc `4aad0`, filtro `DEV_BROADCAST_DEVICEINTERFACE` com o `GUID_DEVINTERFACE_DISPLAY_ADAPTER` `{5B45201D-F2F2-4F3B-85BB-30FF1F953599}`, HDEVNOTIFY em `+0xf550`, HWND em `+0xf548`) despacha `WM_DEVICECHANGE` (`0x219`): `DBT_DEVICEARRIVAL` (`0x8000`) → `"New display adaptor added to machine"` → `30e50`; `DBT_DEVICEREMOVECOMPLETE` (`0x8004`) → `"Some display adaptor removed from machine"` → `31180`. O `4aad0` também trata `WM_POWERBROADCAST` (`0x218`): suspender (4) → `"System is suspending - running proactive mic-volume restore"`; retomar (7 ou `0x12`) → `"System is resuming from suspend - invalidating cached mic session handles"`. O `31180` (único caller: `4aad0`) enumera as GPUs via `2e070`; sem match do serial com `DAT_1802c2358` → `"GPU device in use is being removed. Sending notification to UI to request restart of the app."` e escreve **-1 em `+0xf2e0`** (`DAT_1802c2250`) e **0 no serial `+0xf3e8`** (`DAT_1802c2358` = descritor1+`0x108`), depois `3fc60(singleton, 0x10, ...)`. Os seriais guardados são os campos `+0x108` dos dois descritores (atual `+0xf3e8`, gêmeo `+0xf508`); o `30e50` não restaura o índice — só loga a reconexão, e a re-seleção é no próximo `333f0`/`2d9a0`. O `3fc60` (notificador genérico, 14 call sites) aceita os códigos 1–`0x12` e `0x16`–`0x1a` (faltam `0x13`–`0x15`); sem callback → -65313; código inválido → -65314; chama o callback com `{0x1000, param_5, código, param_4}`. O `408d0` só telemetria os códigos `0x11`/`0x12`/`0x19` (`HighLoadNotifGpuCompute/Memory Sustained/Immediate`); o `0x10` (restart) não gera telemetria.

**P58b — a expansão de ASL (PARCIAL — o mecanismo fechou, a expansão não).** O toggle `5d690` aplica o tipo 10 com config `{enable, 10, 3}` pelo caminho genérico (`577a0` + `88c80`) e **só liga o flag `+0x2f6e` se o apply retornar 0** (senão zera o flag e reaplica com enable=0); depois recomputa o cache `+0x308a = 52430()` e notifica os observadores com o nome `"CamAsl"`. Os quatro predicados sem `.pdata`: `52380` (algum áudio), `523d0` (algum mic), `52410` (algum speaker), `52430` (algum vídeo — 12 flags, incluindo o `+0x2f6e`). O `52430` é o **único leitor do flag ASL fora do próprio toggle** (callers: `470c0` e `5d690`). O `470c0` (refresh de telemetria, chamado por todo toggle) recria/zera os contadores conforme os grupos ligados: vídeo → `"Frame-Ingest"`, `"Frame-Output"`, `"Video-Frame-Local"`; mic → `"Audio-Buffer-Mic-Local"`; speaker → `"Audio-Buffer-Speaker-Local"`; nenhum → `4e3c0` (limpa). O `2e5a0` (construtor da lista de efeitos ativos, ~834 linhas) **não tem caso para o `+0x2f6e` nem string `"CamAsl"`** — mapa lido: MicBNR→`MicDenoise`, MicREC→`MicEchocan`, MicSV→`MicStudiovoice`, SpkBNR→`SpkrDenoise`, EC→`CamEyecontact`, BGBlur→`CamBgblur`+strength, BGRem→`CamBkgremoval`, `+0x2f70`→`CamBkgreplace`, `+0x2f71`→`CamRelighting`, `+0x2f72`→`CamVirtualdesklight`, AutoFrame→`CamAutoframe`, `+0x2f8d`→`CamVignette`, `+0x2f8e`→`CamDenoise`, `+0x2f58`/`+0x2f60`→`CamFrameGen`, `+0x2f30`→`CamSuperres`. A expansão continua sem prova: zero ocorrências reais de `ASL`/`Asl`/`asl` nos dois `MaxineThinClientExt.dll`, no `NvBroadcastMCP.exe` e no `app.asar` (só falsos positivos: base64 de sourcemap, `haslisteners`, entidades HTML); nada nas páginas da NVIDIA (o "Active Speaker Detection" do NIM é outro produto, não a expansão).

**P58c — o empilhamento dos eventos CUDA e o conteúdo do vetor `+0x20` (RESOLVIDO, com 1 correção).** O `13ce60` (ensure+sync do nó; o Ghidra funde `13ce60`+`13ce88`): enquanto `count(eventos) < count(streams)`, cria via `19ce30(&ev, 2)` e empilha **inline** (`*end = ev; end += 8`, crescimento via `eeba0`); depois, por par, `19d0d0(eventos[i], streams[i])` (record) e `19e650(*(nó+0x18), eventos[i], 0)` (a stream do nó espera). O `+0x20` é o vetor de **`CUstream`** e o `+0x38` o de **`CUevent`** (provado pelo uso no `cuEventRecord(evento, stream)`). Os 4 call sites do `13ce60`: `15a21d` (`159af0`), `15cc22` (`15bbd0`), `168d74` (`168a60`, slot 6 do GazeWarp), `16a27f` (`16a26c`). O quarteto segue o mesmo molde (direto ou tarefa, com a chamada direta acontecendo nos dois caminhos): criar `19ce30` → `19e7e0` → `cuEventCreate` v2000 (slot `d9648`) / tarefa `"cudaEventCreateWithFlags"` id `0x86` flag `+0x218`; gravar `19d0d0` → `19e8f0` → `cuEventRecord` v2000 (`d9660`) / `"cudaEventRecord"` `0x87` `+0x21c`; esperar `19e650` → `19f300` → `cuStreamWaitEvent` v3020 (`d9aa8`) / `"cudaStreamWaitEvent"` `0x93` `+0x24c`; destruir `19cf90` → `19e880` → `cuEventDestroy` v4000 (`d9700`) / `"cudaEventDestroy"` `0x88` `+0x220`. **C100: a tabela de runtime `cuda*` (`0x18025ab60`, 358 entradas) é dado morto — nenhuma referência a ela no arquivo inteiro; a criação passa pelo `cuEventCreate` de driver, não pela tabela.** O leitor do int `nó+0x10` continua sem prova; quem preenche o vetor de streams `+0x20` continua sem ser localizado (nenhum push inline no Core).

**P58d — quem aloca o objeto de sessão que embute o manager (PARCIAL).** O processador de vídeo ao vivo é **embutido em `singleton+0x2668`** (logo após o ponteiro de prévia em `+0x2660`) e a sessão é `*(processador+0x40)` = `singleton+0x26a8`. O setup `33830` (callers: `36d5f` na init do MTC Core, `3e1c6`, toggles `5820c`/`5c164`/`5d202`) escolhe 3 callbacks de quadro por `90f10`/`90dd0` (`31770`/`32a20`/`3ce40`/`3d0d0` → `+0xfc00`/`+0xfbf0`/`+0xfbf8`), grava `2bf70` em `+0x2ba0`, monta o config **incluindo `*(+0xf2e0)` (o índice da GPU)** e as dims, e chama `7d800(singleton+0x2668, config, 3fdf0, deferred)`. O `7d800` (orquestrador do retarget) compara aspect ratios e dims de entrada/saída, marca `+0x28b = 1` se mudou, reconstrói as entradas de efeito, detecta BG replacement (tipo 2) e VSR (tipo 5); deferred → `"Live video processor reconfiguration deferred while offline resources are active"`; sem efeitos ou pausado → refresh de metadados via `1154a0` (→ `12e2c0`); dims antigas 0 ou BG replacement → `"ResolutionRetarget | skipped"`; senão tenta via `115310` (→ `12cd70`) e na falha `115580` + `1154a0` (erro `-0x1d59` fica, outro vira `-0x1d4f`). `115310`/`115590`/`1154a0` são só encaminhadores (`12cd70`/`130100`/`12e2c0`); `115580` não está no `.pdata`. **Quem aloca a sessão e escreve em `+0x26a8` continua sem ser alcançado** (pistas: o escritor de processador+`0x40`, os helpers `72470`/`20f90`, o construtor do objeto em `+0x2668`).

**P58e — o `1a1c90`, a identidade da tabela do CUuuid e o layout exato do HMAC (RESOLVIDO, com 1 correção).** O `1a1c90` (0x1801a1c90–0x1801adb5c, 9.376 instruções) continua sem descompilar no Ghidra — foi lido **inteiro por disassembly** (lista completa salva em `~/.cache/bc59/resolver_1a1c90.txt` e `resolver_tail.txt`): prólogo (`LoadLibraryExA("nvcuda.dll")` → `GetProcAddress("cuGetProcAddress_v2")` → `DAT_1802d9840`; falha → fallback em `0x1801a8d18`); probe inicial (nome vazio, retorno `0x22` → fallback — não cravado); **loop principal: 444 resoluções por `cuGetProcAddress_v2`** (nome, versão, out-ptr, slot; valor-ou-stub `19ff30` em cada slot), **361 nomes distintos**, só `cu*`, zero `cuda*`; **loop de fallback: 445 resoluções por `GetProcAddress` puro** (mesmos nomes/ordem, sufixo `_v2` onde existe); o loop principal não tem `cuDeviceGet` (0 ocorrências) mas o fallback tem (1, out `0x1802da670`); auto-atualização: o `cuGetProcAddress` v12000 sobrescreve o próprio ponteiro `d9840`. Histograma de versões: 2000:39, 2010:8, 2020:4, 2030:3, 3000:13, 3010:2, 3020:52, 4000:21, 4010:8, 4020:3, 5000:13, 5050:9, 6000:4, 6050:2, 7000:40, 8000:12, 9000:8, 9020:2, 10000:48, 10010:5, 10020:4, 11000:13, 11010:16, 11020:29, 11030:12, 11040:8, 11060:6, 11070:3, 12000:23, 12020:6, 12030:15, 12040:6, 12080:7. Slots-chave: `cuInit` 2000→`d97e0`; `cuGetProcAddress` 11030→`d9808`, 12000→`d9840`; `cuDeviceGetCount` 2000→`d9880`; `cuDeviceGetUuid` 11010→`d99d8`; `cuEventCreate` 2000→`d9648`; `cuEventRecord` 2000→`d9660`, 7000→`d9688`; `cuEventDestroy` 4000→`d9700`; `cuStreamWaitEvent` 3020→`d9aa8`, 7000→`d9ad0`; `cuGetExportTable` **3000**→`da608` (**C99** — corrige a §5.4 da 58, que dizia 7000). O layout do HMAC `1a0490` foi cravado pelo disassembly: mensagem de 0x30 bytes — `+0x00` `*(global+0xb8)` (versão do driver, 4 B), `+0x04` `0x2f32` (4 B), `+0x08` PID (4 B), `+0x0c` TID (4 B), `+0x10` `*(global+0x90)` (8 B), `+0x18` ponteiro da tabela `param_3` (8 B), `+0x20` `*(tabela+8)` (8 B), `+0x28` tempo `param_2` (8 B); por dispositivo, 28 bytes — `+0x00` entrada+`0x150` (16 B), `+0x10` entrada+`0x2a0` (4 B), `+0x14` entrada+`0x298` (4 B), `+0x18` entrada+`0x29c` (4 B). A chave vem do nibble-walking nas 4 tabelas (semente `0x8b`); o update é o `19ffe0` (`1a0130` é thunk, sem `.pdata`); init `19ffb0`, final `19ff40`; guarda init-once `1b0d10(&DAT_1802d9210, 1a08c0)`. **O CUuuid é dado do cudart estático**: os mesmos 16 bytes (`d4082055bde6704b8d34ba123c66e1f2`) existem no `NvBroadcastInstallerOTAUtility.exe` (offset de arquivo `0x1ec470`), no mesmo bloco de dados do cudart, logo depois da tabela de nomes `cuda*` — sem nome em nenhum dos dois binários; os códigos de consulta `0x2f30`/`0x2f31`/`0x2f32` são 12080/12081/12082.

**P3 — sem fonte nova.** Continua aberto.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C99 (o `cuGetExportTable` é resolvido com versão 3000 — corrige a §5.4 da 58); C100 (a tabela de runtime `cuda*` é dado morto no Core; a criação de eventos passa pelo `cuEventCreate` de driver v2000 — corrige a §3.5/§9 da 58 e o item 259 da v0.4).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 60:** P59a (o leitor do int `nó+0x10`; quem preenche o vetor de streams `+0x20`; o `eeba0` por dentro); P59b (a expansão de ASL — esgotada no pacote; só restaria a documentação do Maxine SDK, sem baixar nada novo); P59c (quem aloca a sessão `*(singleton+0x26a8)` — o escritor de processador+`0x40`, os helpers `72470`/`20f90`, o construtor em `+0x2668`; o `408d0` código `0x19`; os códigos `0x13`–`0x15` do `3fc60`); P59d (o `1a1c90` sem decompile no Ghidra; o probe inicial; a identidade da tabela do CUuuid); P59e (os callbacks de quadro do `33830` e o quinto predicado `52310`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 260–270 (§5 do MAPEAMENTO) / 246–256 (§7.3 do PLANO): o hot-plug por janela oculta e o -1 ao vivo; a invalidação do descritor com o gêmeo guardado; a notificação genérica com telemetria separada; 1 evento por stream; os dois caminhos de cada operação CUDA; o resolvedor por nome com versão e fallback; o layout fixo do HMAC; o efeito que só existe como flag + predicado; o processador embutido e a sessão por ponteiro; os predicados por grupo alimentando os contadores; o CUuuid como dado do runtime.
- **Correção da 60 (C101–C107):** C101 — o `push_back` no vetor de streams existe (`addq $0x8,0x8(%rcx)`, `rcx = nó+0x20`, no `14d110`) — corrige a §3.1/§9.1 da 59; C102 — o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59; C103 — o `115300` é o push de quadro, não um encaminhador, e o `1154a0` não checa sessão nula — corrige a §4.2 da 59; C104 — o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59; C105 — o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59; C106 — o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100; C107 — os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA59.md`.**

## RODADA 60 (2026-12-05)

**P59a — o leitor do `nó+0x10`, quem preenche o vetor de streams `+0x20` e o `eeba0` (RESOLVIDO — com 1 correção).** Os 4 callers do `13ce60` são os 4 runs de nó (slot 6): `159af0` GreenScreen (`"GreenScreen"`, `11e450` `"SrcImage0"`/`"DstImage0"`, `11e5d0` `"State"`, `11e220(..., 1)`, `11d9d0(..., *(nó+0x18))`), `15bbd0` BGBlur (`"NvMaxine_NPP_BLUR"`), `168a60` GazeWarp (params `"NvAR_Parameter_Input_Image"`/`"NvAR_Parameter_Output_Image"`/`"NvAR_Parameter_Input_Width"`/`"NvAR_Parameter_Input_Height"`, `"NvAR_Parameter_Config_EyeSizeSensitivity"`, `"Error re-loading Gaze Redirection effect"`) e `16a1f0` AutoFrame (por comportamento: posição do rosto via `15f230` + deslocamento via `1725a0`). O **`+0x10` é o flag "inicializado"** (byte baixo do int): o `15bbd0` lê e faz a init de uma vez (`15b4d0`, `11d440`, `19e4f0(*(nó+0x478))`) antes de pôr 1; o `160ed0` (FaceTrack) e o `16a1f0` leem e põem 1 direto; o `168a60` e o `159af0` não leem (os `0x10(%reg)` do `168a60` são cópias de structs na pilha). O lado da escrita: slot 3 zera o int; `13c9c0` zera só `+0x12`/`+0x13`; `14d110` escreve `+0x11`/`+0x12` no resize; os runs põem `+0x10 = 1`; `+0x13` = "ligado na cadeia" (posto pelo `14d110`). O run do BGBlur: **kernel ímpar `(int)(ceilf(*(float*)(nó+0x130)) + 0.5f) * 2 + 1`**, dois caminhos (`+0x440 == 0` → `171f60` direto; senão máscara `156660` + blur + compósito `156540`). O run do GazeWarp: guardas (`+0x150` nulo → -1, `+0x50`/`+0x58` nulos → -15), `13ce60`, params NvAR, **mutex global `DAT_1802c4990` com `WaitForSingleObject(..., 5000)`** ("Wait for mutex failed " + código, e continua mesmo assim), se `+0x1ac` sujo → `155670` EyeSizeSensitivity (`+0x1a8`) + `155140` (reload), `1551f0` = NvAR_Run ("An error occured while running the effect"), `ReleaseMutex` no fim. O run do AutoFrame: `+0x310` → `+0x180 = src`, `+0x188 = dst`, slot `0x30` do objeto em `+0x130`, `15f230`, offsets `+0x320`/`+0x324` = (centro escalado − metade da dimensão), `1725a0(src, dst, offx, offy)`. **C101: o `push_back` no vetor de streams EXISTE** — `addq $0x8,0x8(%rcx)` com `rcx = nó+0x20` (`0x18014db70`, no `14d110`); a 59 errou a forma do grep. O **ligador do grafo `14d110`** (0x18014d110–0x18014dd8a): reseta cada nó via `13c9c0`; acha o resize (`"NvMaxine_NPP_RESIZE"` → `local_170`); **tabela de ordem de 7 entradas `{6, "Denoising"}`, `{12, "Transfer"}`, `{7, "GazeRedirection"}`, `{1, "NvMaxine_FACE_TRACK"}`, `{19, "NvMaxine_EFFECT_STUDIO_RELIGHTING"}`, `{0, "GreenScreen"}`, `{2, "NvMaxine_NPP_BLUR"}`**, busca por hash **FNV-1a 64-bit** (`0xcbf29ce484222325` / `0x100000001b3`); encadeia `src = dst do anterior` e **empilha a stream do anterior (`+0x18`) no `+0x20` do atual** (inline, cresce via `eeba0`), `+0x13 = 1`; casos especiais: FaceTrack+Denoise → `14cad0`; Gaze+Relighting/FaceTrack → não encadeia; GreenScreen/Blur após Relighting (ou Blur após GreenScreen) → slots `0x58`/`0x60` com a máscara (`lVar20`) ou `"AIGS mask is invalid"` (linhas `0x692`/`0x69f`/`0x6ac`); resize `+0x11 = 0/1` (sem/com FaceTrack), `+0x58 = *(local_148[3]+0xa0)` sem FaceTrack, `+0x60 = 160d20(faceTrack)` e `+0x12 = 1` com FaceTrack+GreenScreen sem Relighting. O `eeba0` é o `std::vector<T>::insert` genérico de 8 bytes: **cresce 1,5×** (`max(count+1, cap + cap/2)`), `malloc`/`memmove`, libera o antigo. **C106: o `cuStreamCreate` é resolvido mas NUNCA chamado** (slot `DAT_1802d9908` só escrito pelo resolvedor, nunca lido) — as streams vêm dos nós (`+0x18`).

**P59b — ASL (SEM AVANÇO).** Zero ocorrências de `asl`/`ASL` nos `.md` de referência do `NvMaxineClient/skills/nvidia-broadcast/`; nenhum documento do Maxine SDK no disco; a busca pública (complemento) lista os efeitos Maxine (Eye Contact, Background, Relighting, VSR, Frame Generation, LipSync, Studio Voice, **Active Speaker Detection**) e nenhum "ASL" — a sigla de Active Speaker Detection seria ASD, não ASL. Nada baixado.

**P59c — quem aloca a sessão, o `408d0` código `0x19` e os códigos `0x13`–`0x15` (RESOLVIDO — com 4 correções).** **A sessão é alocada na construção: `1150f0(holder)`** (0x1801150f0–0x180115122): `malloc(0x928)` + construtor `114da0`, `*holder = sessão`. **A sessão tem 0x928 bytes (2.344 B).** Quem chama: só o construtor do processador `76840` (0x180076840–0x180076bb7), via `1150f0(param_1+8)` = `+0x40` — e o `76840` é chamado uma só vez pelo construtor do singleton `1f0a0` (`lea 0x2668(%r14),%rcx; call 76840` em `0x18001f466`). Ou seja: a sessão nasce junto com o singleton, sem alocação preguiçosa — por isso nenhum `mov %r..,0x26a8(%r..)` existe no Core. O `76840` por dentro: zera `+0x00..+0x38`; `1150f0(+0x40)`; `*(+0x48) = 0`; 4 mutexes (`+0x50/+0xa0/+0xf0` com flag 2, `+0x140` sem); `20f90` duas vezes (`+0x1a8` e `+0x340`); `762e0` duas vezes (`+0x318`/`+0x328` — dois `shared_ptr` de `NvMxnLpAudioDumpExternalRequest`, 0xd0 B cada); `memset(+0x3d0, 0, 0x110)` e `memset(+0x590, 0, 0x110)`; `*(+0x7f8) = -1`. O processador tem ~0x890 bytes. **C104: o `20f90` NÃO inicializa a sessão** — é um struct de config (`*(+0x1c) = 0x15`, `+0x04 = 0.5f`, `+0x14 = 1.0f`, `+0x58 = 7`, `+0x60 = 8`, `*(+0x68) = -1`, lista de 0x2d0 B em `+0x30`); no `33830` ele inicializa o struct na pilha (`local_218`) para o `20e70`. **C105: o `72470` NÃO é um helper da sessão** — é `1e0c70(*(param_1+0x58)); return param_2;`. O run do processador `79e80`: `if ((*(proc+0x28b) == 0) && (0 < *(int*)(proc+0x48))) return 115300(proc+0x40, ...); return 0xffffe2ab;` (-7511). **C103: o `115300` NÃO é um encaminhador de retarget — é o push de quadro** (sem entrada no `.pdata`, corpo até ~`0x18012b57a`): sessão nula → 0; `*(sessão+0x4b8) == 0` → "Queue is not created. Not pushing the frame." (contadores `DAT_1802c4970`/`DAT_1802c4974`, 1..1000) ou tenta `12f220` (set effect combinations) + repete o BG em cache (`12b5b0`, "Failing to push cached BG image: "); rodando: camada 1 → BG em cache (buffer em `+0x3b0`, dims em `+0x8f8`/`+0x8fc`/`+0x900`, realoca se mudar) + `12b5b0`; camada 0 → `12caa0` (push do quadro de vídeo; antes, se `+0x102 == 0` e `+0x8a0 != 0`, `114280()`); outra → "Unsupported Input layer for push video frame" (-40). Campos da sessão que aparecem: `+0x101`/`+0x102`, `+0x279`/`+0x27a`, `+0x3a8`/`+0x3b0`, `+0x4b8`, `+0x888`/`+0x890` (vetor de efeitos de 0x2c0 B), `+0x8a0` (objeto de quadro 0xd0 B), `+0x8f8`/`+0x8fc`/`+0x900`. Os encaminhadores continuam `115310` (`12cd70`), `115590` (`130100`) e `1154a0` (`12e2c0` — **este sem checar sessão nula**, diferente dos outros dois). O **`408d0` código `0x19`** (ramo `else`): `param_3 = {len, str, ..., double* em +0x20}`; compara a string com **`"video-effects-quality-drop-lowend-GPU"`** (37 chars, `0x180230250`, `memcmp(..., 0x25)`): igual → `"HighLoadNotifVideoEffectLatency"`, senão `"HighLoadNotifAudioEffectLatency"`; valor `(uint)(*double + DAT_180232040)`, unidade `"percent"` (ou 0/`"none"`); telemetria via lambda `NvTelemetry::Maxine::ITelemetry` (`41b30`) + log "High load notification telemetry | ...". **C107: os códigos `0x13`–`0x15` não têm nenhum chamador de constante** — os 14 call sites do `3fc60` passam como constante só 2, 3, 5, 8, 9, 0xe e 0x10 (e o 6, via variáveis); os 5 códigos variáveis (`rdi+1` em `2fe55`, `r14+4` em `300c2`, `edi` em `32d68`, `r14d` em `3d8c9`, `ebp` encaminhado em `3fe24`) não foram rastreados até o valor (ressalva: um deles poderia, em tese, cair no buraco — não provado). Os códigos `0x11`/`0x12`/`0x19` também não têm chamador direto — só chegam via o `3fdf0` (callback passado ao `7d800`, repassado ao `1154a0` → `12e2c0`, a camada da sessão).

**P59d — o probe do `1a1c90` (PARCIAL — o probe cravado).** O probe, instrução por instrução: `1b0d10(&DAT_1802d9210, 1a08c0)`; `GetProcAddress(*(obj+0x78), "cuGetProcAddress_v2")` → slot `DAT_1802d9840` (nulo → fallback); **`cuGetProcAddress_v2("", &out=0x1802da628, versão 0, 0, 0)`** — o nome em `0x180253214` é string vazia (padding de zeros depois de `"cuGetProcAddress_v2"` em `0x180253200`); retorno `0x22` (34 = **`CUDA_ERROR_STUB_LIBRARY`**) → fallback (`0x1801a8d18`); qualquer outro → loop principal (1ª resolução: `cuInit`). O sentido: com nome vazio, um driver real devolve um erro qualquer, mas nunca 34 — **34 só existe quando o `nvcuda.dll` é o stub sem driver; o probe testa se há driver de verdade atrás do handle**. O `out` do probe é o mesmo slot temporário da resolução do `cuGetProcAddress` v12000. O fallback resolve os mesmos nomes com sufixo `_v2` onde existe e **TEM `cuDeviceGet`** (o principal não tem) — a 4ª resolução do fallback é `cuDeviceGet` → out `0x1802da670` (nome em `0x180253238`, confirmado por leitura direta do arquivo). O guarda **`1a1c50`** (chamado por todo wrapper `cu*`): init-once (`1b0d10(&DAT_1802dadc0, 19fec0)`), `*(obj+0x70) == 2` → devolve `*(obj+0x74)`, senão salta para `1a0230` (o caminho lento, não lido). O objeto CUDA (`DAT_1802d9208`): `+0x70` = estado (2 = pronto), `+0x74` = resultado, `+0x78` = handle do `nvcuda.dll`. O `1a1c90` **continua sem descompilar no Ghidra** (9.376 instruções); a lista da 59 continua valendo. O CUuuid continua só no driver.

**P59e — os callbacks de quadro do `33830` e o quinto predicado `52310` (RESOLVIDO — com 1 correção).** A tabela exata do `33830` por `90dd0`/`90f10`: sem efeitos e `90f10 == 0` → tudo 0; sem efeitos e `90f10 != 0` → `+0xfc00 = 31770`; com efeitos e `90f10 == 0` → `+0xfbf0 = 3d0d0`, `+0xfbf8 = 3ce40`; com efeitos e `90f10 != 0` → `+0xfc00 = 31770`, `+0xfbf0 = 32a20`, `+0xfbf8 = 3ce40`. E ainda `*(singleton+0x2ba0) = 2bf70`, `local_198 = 37a90`, `local_190 = singleton+0x2a38`, `local_1a8 = 38700`, `local_1b0 = *(singleton+0xf2e0)`, `20e70(local_180, local_218)` e `7d800(singleton+0x2668, config, 3fdf0, deferred)`. O **`90f10`** trava o mutex em `+0xbd60` e devolve `*(int*)(obj+0xbd0c)`; o **`90dd0`** devolve `(bc08-bc00)/0x2c0 + (bc38-bc30)/0x2c0` — o número de entradas de efeito nos dois vetores de `singleton+0x3200`. O **`31770` devolve sempre 1** (stub). O **`32a20` é o `VideoSourceOnDataCallback`**: contadores `DAT_1802c2c64++` e `DAT_1802c2c68` (1..300, cíclico), `"VideoSourceOnDataCallback received"` no primeiro quadro, `*(+0x2f04) = largura`, `*(+0x2f08) = altura`, VSR split-screen (`97e90` para o buffer `+0x2f10`, "PrepareSplitScreenUnprocessedForVsr: resize failed"), screenshot (`+0x3091` → cópia para `+0x30a0`, BGRA→RGBA via `95210`, "Failed to convert BGRA image to RGBA. Output image will be faded.", notificação **6** via `3fc60`), roteamento por flags (`+0x308d` → 2, `+0x308c` → 3, `+0x308b` → 1, `+0x308a` → 0, `+0x308e` → 4, `+0x3090` → 5, nenhum → 6; nenhum ligado → `33300(param_1, -1, 0)` e "Unsupported pip mode selected | No effect is enabled | pip mode | "), `fec0(singleton+8, rota, dados, tamanho)`, pip 1 → `33300(..., DAT_18023208c)`, pip 4 → `33300(..., DAT_180232038)` + `952e0` + `398f0` (fallback `3cb80`), `fec0(*(singleton+0xf0c0))` no fim. O **`3d0d0` é a entrada do processador local**: `param_6 == 1` → heartbeat (contadores `DAT_1802c2c5c`/`DAT_1802c2c60`, "Local processor is not handling heartbeat data"); com efeitos → mesmo roteamento, VSR split, pré-buffer PIP via `297d0`, **`79e80(singleton+0x2668, dados, tamanho, largura)`** (retorno -4 → `3cb80`), pós-processo (`398f0`/`3cb80`/`46570`); sem efeitos → screenshot, `90f10` + `45790(singleton, 0, 90f10!=0, *(+0x2f00))`, e se `*(+0xf572) == 0` chama o callback em **`+0xfbf0`** (o `32a20`), senão `72930(singleton+0xc18, ...)`. O **`3ce40` é o callback de quadro processado**: `param_3` nulo ou `*param_3 == 0` → 0; `38dc0` + `45810`; `45810 == 0` → buffer (dims de `+0x2f04`/`+0x2f08` ou dims-alvo de VSR; `+0x3093` e pip 2..7 → `297d0`, senão `3cb80` — "Pushing local processed data to output bridge is failing."); retorna 1. Bônus: o run do FaceTrack **`160ed0`** (`"NvMaxine_FACE_TRACK"`, `0x180247780`): `+0x10`, `+0x1c0 = +0x50`, `+0x1c8 = +0x58`, slot `0x30` do objeto em `+0x170`, posição do rosto via `15f230`, suavização (`+0x834` sujo → `+0x838`/`+0x83c`, escala `+0x850`, via `161b00`), `NvCVImage::copyFrom(dst, tmp, 0,0,0,0, w, h, *(CUstream*)(nó+0x18))` — mais uma prova de que `+0x18` é a stream do nó. O **`15f230`** (getter da posição do rosto): `*(obj+0x1d8) == 0` → saída `{0,0}` e 0; senão copia os 16 bytes de `+0x1d0` e devolve 1 — **`+0x1d8` = "tem rosto", `+0x1d0` = posição em cache**. **C102: o `52310` NÃO é um quinto predicado — é um formatador byte→hex** (`"0123456789ABCDEF"`, nibble alto e baixo, `std::string` de 2 chars, ex. `"A3"`); chamado só de `0x18004ff8d`/`0x180050001` (dentro do `4fbf0`). Os predicados continuam sendo só os quatro da 59.

**Correções desta rodada:** C101 (o `push_back` no vetor de streams existe — corrige a §3.1/§9.1 da 59); C102 (o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59); C103 (o `115300` é o push de quadro, não um encaminhador — corrige a §4.2 da 59; o `1154a0` não checa sessão nula); C104 (o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59); C105 (o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59); C106 (o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100); C107 (os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 61:** P60a (o resto do ligador `14d110` — `14cad0`, `146f0`, `160d20`, os slots 11/12, por que o FaceTrack vem depois do Gaze); P60b (a expansão de ASL — esgotada); P60c (a sessão `0x928` por dentro — `114da0`, `12caa0`, `12f220`, `1a0230` — e os 5 códigos variáveis do `3fc60` rastreados até o valor); P60d (o `1a1c90` sem decompile; o CUuuid só no driver); P60e (os runs que faltam — `161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 271–285 (§5 do MAPEAMENTO) / 257–271 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (285 = 271 + 14).

**Atualização da rodada 61:** **C108** — o `160d20` é o caso Relighting→GreenScreen, não GreenScreen+FaceTrack sem Relighting (corrige o trecho acima sobre o `+0x60 = 160d20(faceTrack)`); a ressalva da **C107** foi fechada — os 5 códigos variáveis do `3fc60` foram rastreados (1/2, 7/8, 6, 6, encaminhado) e nenhum cai em `0x13`–`0x15`. Detalhe em `## RODADA 61`.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA60.md`.**

## RODADA 61 (2026-12-05)

**P60a — o resto do ligador `14d110` (RESOLVIDO — com 1 correção).** O **`14cad0(grafo, X, nó)`** (0x18014cad0–0x18014cec1): `puVar1 = *(X+0xa0)` (struct de dims `{w, h, ?, tipo}`); `11d6f0(X+0x60)` (`NvCVImage_Dealloc` — libera o buffer anterior); `11d440(X+0x60, *puVar1, puVar1[1], puVar1[3])` (aloca w/h/tipo); ok → `*(nó+0x58) = X+0x60` (dst = &buffer temporário); erro → **`"Error initializing node graph temporary destination buffer"`** + `13f3f0`. Roda só no laço principal, só para o PRIMEIRO nó (`lVar11 == 0`), só com FaceTrack no grafo (`local_178 != 0`): primeiro nó Denoising → busca no mapa (hash `0xd301e6ef1629ad3`) a entrada de kind 6; primeiro nó GazeRedirection → busca (hash `0x6d3572669b2cde42`) a entrada de kind 7; outro primeiro nó, ou busca sem achar (volta até a cabeça do bucket, ou `lVar13 == 0`) → pula (`dc74`). O valor do mapa é `{kind:int, nó*}` (o reset passa o ponteiro ao `13c9c0(nó)`; o `+0x10` da entrada é o kind) — como o primeiro nó JÁ É o nó daquele kind, o `14cad0` é uma auto-inicialização do primeiro nó. Os dois hashes continuam sem identificação (FNV-1a, FNV-1, FNV-1a UTF-16, FNV-1a com NUL, xxHash64, FNV 32-bit testados sobre 15 nomes — nenhum bate); a posição do rótulo `dc74` no decompile é ambígua (salto no disassembly em `0x18014dc60`–`0x18014dc98`), e a leitura adotada é "não achou → pula o `14cad0`". O **`146f0`** (0x180146f0–0x180147dd) não tem entrada no `.pdata` nem função no Ghidra — lido por disassembly: é o gêmeo do `eeba0` — `std::vector<T>::insert` de 8 bytes, **cresce 1,5×** (`max(count+1, cap + cap/2)`), trava em `count == 0x1fffffffffffffff` (`4e000`), `memmove` das metades — só muda o alocador (`4e0d0`/`4b3f0`, new/delete, vs malloc/free do `eeba0`); é o insert da lista ordenada de nós (`146f0(&local_190, plVar16, plVar10)`) e de ~19 outros sites. Bônus anotado: em `0x18014800` começa o terceiro irmão — o insert para elementos de 0x2c0 B (mágica `0x2e8ba2e8ba2e8ba3`, limite `0x5d1745d1745d17`). O **`160d20`** é 1 linha: `return param_1 + 0x838` — o ponteiro para o struct `{offX, offY, dimX, dimY}` do FaceTrack (`+0x838`/`+0x83c` offsets suavizados, `+0x840`/`+0x844` dims escaladas), guardado em `resize+0x60` com `resize+0x12 = 1`. **C108: a 60 errou o caso — a fiação roda quando anterior == Relighting E atual == GreenScreen** (o teste é `if ((anterior != Relighting) || (atual != GreenScreen)) goto cadeia-normal; else { 160d20... }`), não "GreenScreen + FaceTrack + sem Relighting". Os **slots 11/12** já estavam na 31 (11 = setar máscara, 12 = setar flag; Relighting `13cde0`, `xchg` em `+0x260`; Blur `+0x440`, AIGS `+0x190`): novos os 3 call sites no `14d110` (`0x692` GreenScreen após Relighting, `0x69f` Blur após GreenScreen, `0x6ac` Blur após Relighting) — máscara `lVar20 = *(relighting+0xb0)` ou `*(greenScreen+0x58)`; nula → `"AIGS mask is invalid"` e só o slot 12 (flag 1) é chamado. **Por que o FaceTrack vem depois do Gaze:** o teste do laço (`if ((anterior != Gaze) || (atual == Relighting) || (atual == FaceTrack)) encadeia; else recomeça`) deixa só Relighting e FaceTrack consumirem a saída do Gaze diretamente — qualquer outro nó depois do Gaze vira nova cabeça de cadeia. O FaceTrack rastreia o rosto no quadro JÁ corrigido (a posição `+0x1d0` e os offsets `+0x838`/`+0x83c` alimentam o resize via `160d20` e o AutoFrame via `15f230`); o Relighting reilumina o quadro corrigido. E quando resize presente + atual GreenScreen + FaceTrack presente + SEM Relighting, o ligador **não faz nada** com o GreenScreen — ele fica fora da cadeia e o Blur encadeia depois do FaceTrack (o GreenScreen da cadeia é o AIGS, que precisa da máscara do Relighting).

**P60b — ASL (SEM AVANÇO).** Uma busca pública na documentação do Maxine SDK (`NVIDIA Maxine SDK documentation ASL audio effect`): os SDKs listados são Audio Effects (noise removal, echo cancellation, room echo removal, audio super-resolution, speaker focus), Video Effects e AR; os NIMs (eye contact, relighting, lip sync, speech enhancement, noise removal). Nenhum "ASL" em nenhum resultado. Esgotada com os meios disponíveis (pacote + busca pública). Nada baixado. O que o executável prova continua sendo só `CamAsl`, tipo 10, bit `0x400`, flag `+0x2f6e` e o toggle (59, §2).

**P60c — a sessão `0x928` por dentro e os 5 códigos variáveis do `3fc60` (RESOLVIDO).** O construtor **`114da0`** (0x180114da0–0x18011502e): zera tudo; 4 mutexes (`+0x138`/`+0x188`/`+0x1d8`/`+0x228`, flag 2); 2 structs de fila (`+0x3b8`/`+0x618`, via `1212c0` — o `+0x4b8` fica dentro do struct do `+0x3b8`); **3 trios de config idênticos `{0, 0x15, 0.5f, lista via 114d20, -1}`** (`+0x18`, `+0x98`, `+0x328` — o mesmo molde do `20f90`); flags `+0x101`/`+0x102`/`+0x279`/`+0x3a8` zerados; `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`; vetor de efeitos em `+0x888` zerado; buffer de CPU em `+0x878` zerado; a faixa `+0x620`–`+0x877` fica dentro do `1212c0(+0x618)`. O **`12caa0(sessão, dados, tamanho, largura, altura, callback)`** (0x18012caa0–0x18012cd62; o tamanho não é usado): trava o mutex `+0x228`; buffer em `+0x878` — nulo → `11d600(largura, altura, 7, 1)` ("Failed to create CPU memory" → -7511), dims mudaram → `11d8e0(buf, largura, altura, 7)` ("Failed to allocate CPU memory" → -7511); `*(buffer+0x20) = dados`; pacote `{tipo 3, w, h, buffer, callback, seq `DAT_1802ac3f8++`, timestamp ns via QueryPerformanceCounter}`; `122370(sessão+0x3b8, &pacote, *(sessão+0x6d))` → 0 ou -1. O **`12f220(sessão, vetorCombo, flagA, flagB)`** (0x18012f220–0x18012f330): trava o mutex `+0x8a8`, troca o vetor (entradas de 0x2c0 B) para locais, `12f330(sessão, &locais, flagA, flagB)` (não descompilado — fica para a 62), destrava e libera o vetor antigo que volta pelo `param_2`. O **`1a0230(objetoCUDA)`** (0x1801a0230–0x1801a0265): SRWLock em `+0x48` (compartilhada: `*(+0x20) == 0 && *(+0x38) == 0` → 0); senão exclusiva, percorre **duas tabelas de callbacks** (`+0x40`/count `+0x30` e `+0x28`/count `+0x18`): executa via `1ae9b0`, libera via `1b0b60`, e na segunda tabela re-registra via `1b2cf0(entrada+0x14, 1ae1f0, entrada)` quando o byte em `entrada+100 != 0` ou (init-once `1a08c0` e `*(DAT_1802d9208+0xc9) == 0`); `*(int*)(entrada+0x10) != 0` → retorno 2. É a maquinaria onexit do CRT no objeto CUDA. Os **5 códigos variáveis do `3fc60` — todos rastreados**: `rdi+1` (`0x18002fe55`) → **1 (mic) / 2 (speaker)**; `r14+4` (`0x1800300c2`) → **7 (mic) / 8 (speaker)**; `edi` (`0x180032d68`) → **6** (`mov $0x4,%ecx; lea 0x2(%rcx),%edi` em `0x180032bff`–`0x180032c04`); `r14d` (`0x18003d8c9`) → **6** (o código de rota 0..6; no caminho sem efeitos o cálculo é pulado e o `r14d` fica no valor inicial 6); `ebp` (`0x18003fe24`) → **encaminhado da camada da sessão** (`3fdf0` = `3fc60(2e520(), ...)` — por aqui chegam `0x11`/`0x12`/`0x19`). **Nenhum cai em `0x13`–`0x15` — a ressalva da C107 está fechada.** (E o decompile da 60 perdeu 2 call sites do `3fc60` no `32a20`: o disassembly tem 3 — `0x18003286d` → 9, `0x18003297f` → 3, `0x180032d68` → 6.) Bônus: o **`2fd10` é o `AudioIOEventCallback`** (0x18002fd10–0x180030541): loga `"AudioIOEventCallback called with event: <código>"`; 0 → mic 1 / speaker 2; 3 → `"Mic/Speaker endpoint loop condition -- open cancelled"` + `6cae0(..., 1/0, ...)` + 7/8; 5 → só loga (`"Mic/Speaker pipeline init succeeded"`, handles em `+0x938`/`+0x8f8`); 8 → `"Virtual Mic/Speaker client connected"` + `450b0("Mic"/"Spkr")` + `*(+0xf850) = 1` (mic) ou `6b0c0` (speaker); 9 → `"Virtual Mic/Speaker client disconnected"` + `*(+0xf850) = 0` (mic). As strings "Mic" (`0x18022e0c0`) e "Spkr" (`0x726b7053`) foram confirmadas por leitura direta do arquivo. O **`+0xf850` é o flag "cliente do mic virtual conectado"**.

**P60d — o `1a1c90` sem decompile e o CUuuid (SEM AVANÇO).** Nova tentativa nesta rodada (`decompiled_r61e.txt`): **`DECOMPILE FAILED FUN_1801a1c90 @ 1801a1c90`** — 3ª confirmação. A lista da 59 continua valendo. O CUuuid (`DAT_180252fb0`, `d4082055bde6704b8d34ba123c66e1f2`) continua só no driver. Ao redor: o guarda `1a1c50` agora tem o caminho lento lido (§P60c — `1a0230`), e o `19f290` mostra o wrapper sobre o ponteiro resolvido (`DAT_1802d9b58`).

**P60e — os runs que faltam (RESOLVIDO).** O **`161b00(nó, &saída, &novaPos, nó+0x838)`** (0x180161b00–0x180161f51): `delta = hypot(|novaX-suavX|/dimX, |novaY-suavY|/dimY)` (dims em `param_4+8`/`+0xc` = `nó+0x840`/`+0x844`; constantes `1.0f`/`0.5f`/`0x7fffffff` confirmadas no arquivo); empurra o delta (double) num `std::deque<double>` em `+0x7e8` (cresce via `98fc0`, limite `*(uint*)(+0x7dc)`); cheio → média + desvio-padrão (`sqrt(variância)`); salto se `(contador % *(uint*)(+0x7d4) == 0 && limiar1 <= delta && delta != limiar1) || (limiar2 <= desvio)` (limiares `+0x7e0`/`+0x7e4`): `alfa = 1.0f / *(uint*)(+0x7d8)`, `suav = alfa*nova + (1-alfa)*anterior`, alvo em `+0x820`, anterior em `+0x818`, alfa em `+0x830`, contador `+0x828 = 0`, passos `+0x82c = N`; senão interpola (alfa cresce `1/N` por quadro, passos--); 1ª amostra → `suav = nova`; saída `suav - dim*0.5f` (o `160ed0` trava em `>= 0` e nos limites e escreve em `+0x838`/`+0x83c`). O **`1725a0(src, dst, offx, offy, stream?, ?, escala1, escala2)`** (0x1801725a0–0x1801725ea): guarda (`dst+0x17 != 0` → -1); grade 16×16; raios elípticos (`w*escala1*0.5f`, `(escala1+escala2)*w*0.5f` e os quadrados); `19f460` + kernel **`172810`** (centro `w/2+offx`, `h/2+offy`, raios²); `19e3c0()` → -1209 ou 0. O **`171f60(imgA, imgB, imgC, imgD, ...)`** (0x180171f60–0x18017206a): validação (mesmo `[3]`, `[4] == 1`, mesmo byte `+0x16` ∈ {3,4}, dims transpostas `hA == wC` e `wA == hC`, `[6] == 1`, `+0x17 == 0` — senão -9); `19f460` + `172370` (transposição); blur por formato (`+0x16 == 4` → **`171dd0`**, `== 3` → **`171cd0`**); erro de kernel → -1255, de contexto → -1209; dois passos. O **`156660(src, máscara, dst)`** (0x180156660–0x1801567be): pares de formato (4→6 ou 5→7), `[4] == 1`, `+0x16` src 3 / dst 4, mesmas dims, `[5]`/`[6] == 1`, `+0x17 == 0` — senão -9; `19f460` + kernel **`1580c0`**; contexto → -1209. O **`156540(img, dst, stream)`** (0x180156540–0x180156659): pares espelhados (6→4 ou 7→5), `+0x16` 4/3, mesmas dims, `[6] == 1`, `+0x17 == 0` — senão -9; `19f460` + kernel **`157d60`**; contexto → -1209. O **`19e4f0(stream)`** (0x18019e4f0–0x18019e64f, 25 call sites): `1a1b40()` → 0 retorna 4; `1a1c50()` → erro; se `*(int*)(*(obj+0xa8)+0x20c) == 0` → `19f290(stream)` direto; senão envolve num **range de profiling id `0x83`** (nome `"cudaStreamSynchronize"`, callback `1b0960`, tabelas `obj+0x98`/`obj+0xa0`) antes e depois do `19f290`. Bônus: **`19f460`** (prólogo de contexto de todo kernel: `1b2660` + `1b2540`, erro via `1b2650`); **`19f290`** (wrapper fino: `(*DAT_1802d9b58)(stream)` — o `cuStreamSynchronize` resolvido); **`11d6f0`** (`NvCVImage_Dealloc` — `GetProcAddress` lazy no módulo de `11c650()`, cache `DAT_1802c44a8` com `_Init_thread_header/footer`).

**Correções desta rodada:** C108 (o `160d20` é o caso Relighting→GreenScreen, não GreenScreen+FaceTrack sem Relighting — corrige a §1.6 e a `## RODADA 60` da 60); C107 FECHADA (os 5 códigos variáveis rastreados; nenhum cai em `0x13`–`0x15` — fecha a ressalva da 60).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 62:** P61a (os kernels CUDA — `172810`, `171cd0`/`171dd0`, `172370`, `1580c0`, `157d60`, `19e3c0`, `14800`); P61b (o resto da sessão — `12f330`, `12b5b0`, `114280`, `11c650`); P61c (os dois hashes de bucket do `14d110`); P61d (`1a1c90` sem decompile — só com ideia nova — e o CUuuid); P61e (a expansão de ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 286–300 (§5 do MAPEAMENTO) / 272–286 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (300 = 286 + 14).

**Atualização da rodada 62:** **C109** — os `171cd0`/`171dd0` são wrappers NPP de transposição, não kernels de blur (o kernel de blur é o `172370`); inverte a P60e acima e o item 297 do §5 do MAPEAMENTO. **C110** — o `+0x880` é o buffer de CPU do BG; o objeto 0xd0 (watchdog) está em `+0x8a0` (corrige a §3.1 da 61). **C111** — o `dc74` NÃO pula o `14cad0`: a chamada em `dc77` é incondicional após a busca no mapa (a leitura adotada na P60a acima estava errada; o caminho `dc74` é morto na prática). **C112** — o `0x18014800` não é um insert de vetor: é meio da função de rebind `147f70` ("Rebound" / "Error rebinding node graph temporary buffer"); o código de crescimento do vetor de 0x2c0 B vive na função que começa perto de `0x1801484b0`. **C113** — o `115300` é um thunk de 14 bytes (deref + checa nulo); o corpo do push de quadro é o `12b070` (refina a C103). **C114** — o `1a1c90` não falha por timeout: a tentativa com 600 s também deu `DECOMPILE FAILED` (4ª confirmação). **P61c RESOLVIDO:** os hashes são FNV-1a 64-bit sobre o int do kind (4 bytes LE) — kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42`. Detalhe em `## RODADA 62`.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA61.md`.**

## RODADA 62 (2026-12-05)

**P61a — os kernels CUDA que faltam (RESOLVIDO — com 3 correções).** Os `172810`/`172370`/`1580c0`/`157d60` são **stubs de lançamento host (nvcc), não o SASS** — montam o array de args, pegam a config via `19f390` e lançam via `19da70` → `19ecd0` → `19ed30` → `cuLaunchKernel` (range de profiling id `0xd3` "cudaLaunchKernel" quando o flag `*(obj+0xa8)+0x34c` está ligado; slots: `172810`→`DAT_1802c4e30`, `172370`→`DAT_1802c4e08`, `1580c0`→`DAT_1802c4d58`, `157d60`→`DAT_1802c4d60`). **C109: os `171cd0`/`171dd0` NÃO são kernels de blur — são wrappers NPP de transposição** (`nppiTranspose_8u_C3R_Ctx` / `nppiTranspose_8u_C4R_Ctx`, lazy via `GetProcAddress` do módulo de `170f50()`, cache `DAT_1802c4de0`/`DAT_1802c4dd0`, nulo → -8); o kernel de blur é o `172370` — inverte a P60e da 61 e o item 297 do §5 do MAPEAMENTO. O `171f60` é blur separável: blur (`172370`, grade `{(wB+15)>>4,(hB+15)>>4,1}`, bloco `{16,16,1}`) → transpose NPP (ROI `{wA,hA}` empacotado, provado pelo disassembly em `0x180172183`) → blur (grade transposta) → transpose NPP; erro de transposição → -1255. O `172370` leva 11 params (srcPtr, srcStep, dstPtr, dstStep, w, h, kernelSize = 2·raio+1, `*(nó+0x138)` — provavelmente o sigma como double, **inferência não confirmada** — 0, 0, canais). O `1725a0` (deslocamento elíptico): guarda `dst+0x17 != 0` → -1; raios `rx1=(int)(w*escala1*0.5)`, `rx2=(int)((escala1+escala2)*w*0.5)` e os quadrados; kernel `172810` com 12 params (só UM ponteiro — in-place no dst); chamador `16a1f0` (em `0x18016a415`) com offsets `nó+0x320`/`+0x324` via `15f230` e param_6 = `0x3f800000` (1.0f). O `156660` (máscara, kernel `1580c0`, 8 params; stream em r9, do chamador, de `nó+0x448` = NppStreamContext, 1º qword = hStream) e o `156540` (compósito, kernel `157d60`, 6 params; stream = param_3). O `19e3c0` = `cudaPeekAtLastError` + range id `0xb` (flag `*(obj+0xa8)+0x2c`); o par `19f390`/`19f460` = `__cudaPopCallConfiguration`/`__cudaPushCallConfiguration` (pilha de config por contexto: `+0x00` topo, `+0x08` array inline de 7 qwords, `+0x78` contador; `1b24a0` desempilha); o `19da70` é o wrapper de lançamento (flag `+0x34c` → range `0xd3`, nome do kernel via `1a19b0`/`1af6a0`); o `19f260` é o helper de limpar-erro; o `19f290` chama `1b2280()` antes do `cuStreamSynchronize` resolvido. O `170f50`/`170fc0` carrega **`nppidei64_12.dll`** (fallback `11.dll`) do caminho do SDK — CUDA major 12 implícito. **C112: o `0x18014800` NÃO é um insert de vetor** — é meio da função de rebind `147f70` (compara a config nova com a guardada; se mudou e o vetor de efeitos tem >1 entrada, libera a imagem em `nó+0x20` via `11d6f0` e realoca via `11d440`; falha → "Error rebinding node graph temporary buffer" + tag "Rebound"); a cauda de realocação do vetor de 0x2c0 B está em ~`0x180149e2`–`0x18014a53`, na função que começa perto de `0x1801484b0` (início não confirmado; insert vs realocação fica aberto).

**P61b — o resto da sessão (RESOLVIDO — com 2 correções).** O **`12f330`** (0x18012f330–0x18012fc8b): portão FGX kind 20 via `14dd90` (falha → "Frame generation unavailable; rejecting setEffectCombinations before stream/cache update" + -7518); `*(+0x101)=1`; param_3==0 → `77b30(+0x888, combo)`; combo vazio e `*(+0x100)!=0` → limpa `+0x100`/`+0x3a8`/`+0x278`, join da thread `+0x108`, `12de20(sessão,0)`; combo vazio OU `125f20(+0x3b8)==0` → `215ae0()` HPCtx (falha "Failed to set HPCtx active", não-fatal); combo não-vazio e `*(+0x100)==0` → join, `*(+0x100)=1`, `_beginthreadex(16610)` com `{sessão, &LAB_18012b060}` → +0x108/+0x110; por entrada copia 0x2c0 B; kind==2 → `*(+0x3a8)` = entry+0x49; trava `+0x228` e `+0x138`; espera > 25 ms → log "SetEffectCombinations | waited for frame processing lock | …"; `128fb0(+0x3b8, cópia)`; se 0 → `12df60(sessão, cópia)`; se combo vazio e param_4==0 e `*(+0x8a0)!=0` → `29050()` destrói o 0xd0; senão se `*(+0x102)==0` → cria o 0xd0 (mutex +0x50, callback +0xb0 = `12e570`, sessão +0xb8, timeout +0xc0 = 30000, última atividade +0xc8) + thread `16820` com `{1, obj, 558f0}` → +0xa0/+0xa8, instala em `+0x8a0`, `114280(novo)`; `128fb0 != 0` → "setEffectCombinations failed" + -7518; ramo `125f20 != 0` → "Basic initialization is failing: Status= X" + `0x2e`→-7528, `0x13`→-7529, senão -7519. O **`14dd90`** (sonda FGX): lazy once-flag + mutex, `11dce0("VideoFrameGeneration", &handle)`, sucesso → flag = 1 + "Frame generation availability probe succeeded | elapsedMs=", falha → "Frame generation availability probe failed with NvCV status X"; **kind 20 = VideoFrameGeneration (FGX)**. O **`125f20`** (Basic init da fila 0x260 B): `*(q+0x1bc) < 0` → "No Nvidia RTX GPU found in active mode. Device ID: X" + `0x2e` (46) — **o portão de GPU vive dentro da init da fila**; `215900(device, 0)` cria o contexto de alta prioridade; `11dd90(q+0x1c0)` cria a stream CUDA; malloc do estado 0x1e0 (`*p = 3`, `*(p+0x52) = -1`, `*(p+0x56) = -1`, `*(p+0x6f) = 0x1e`); `131e40(*q+0x50, q+0x188..0x1b4, device, stream)`; `*(q+0x100)=1` + "Basic initialization completed successfully". O **`12b5b0`** BackgroundSourceSwap (0x18012b5b0–0x18012ca93): trava +0x8a8 e +0x188; `*(+0x27a)==0` → init do stream de fundo (`7d0c0(+0xa8)`, `*(+0x80)=1`, `*(+0x84)=altura`, `*(+0x88)=largura`, config-molde de trio, `76000(+0xa8, …)`, `76bc0`, `125c70(+0x618, …, 0)`, `125f20(+0x618)`, `126390()`, LOCK `*(+0x278)=1`, spawn da thread `16610` `{sessão, &LAB_18012b050}` → +0x118/+0x120, LOCK `*(+0x279)=0`; push do BG no buffer **+0x880** (`11d600(w, h, 7, 1)` ou `11d8e0`; falha → -7521), pacote {tipo 3, w, h, buffer, callback, seq `DAT_1802ac3fc++`, timestamp ns}, `122370(+0x618, pacote, 1)`; `*(+0x27a)!=0` (BG em vídeo) → validação do primeiro quadro (inválido → status {3, -40} + broadcast `+0x2c8`), cópia dos dados, retarget do produtor ({1, h, w, fps 30 ou `*(+0xc)`, denom 1 ou `*(+0x10)`} via `76bc0`, `122460(+0x618, …)`, `121d30(+0x80, …)`), pacote tipo 3 + `1286a0(+0x618, pacote2)`; se 0 → commit (imagem: `*(+0x3b0)` = cópia, `*(+0x900)` = tamanho, `*(+0x8fc)` = h, `*(+0x8f8)` = w, `*(+0x3a8)=0`; vídeo: `*(+0x3a8)=1`, `*(+0x908)=*(+0x288)`, `*(+0x910)=*(+0x28c)`), `12ade0(+0x888)`, `*(+0x918)=0`, `*(+0x920)=-1`, LOCK `*(+0x27a)=0`/`*(+0x27c)=0`, LOCK `*(+0x278)=1`, status {2, 0, geração, mídia} + `_Cnd_broadcast(+0x2c8)`, log "BackgroundSourceSwap | committed first frame | …". Flags: `+0x27b` mídia (0 imagem, 1 vídeo), `+0x279` BG em cache, `+0x278` stream de BG pronta, `+0x27c` retarget do produtor feito. O **`114280`** é o heartbeat do 0xd0 (trava +0x50, timestamp ns → `*(obj+0xc8)`, destrava). O **`11c650`/`11c6c0`** carrega **NVCVImage.dll** (env `NV_VIDEO_EFFECTS_PATH`, `USE_APP_PATH`, fallback `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`). O **`12de20`** limpa os buffers de CPU (+0x878 vídeo, +0x880 BG). O **`12df60`** reseta o BG (status {4, -7521} se `*(+0x27a)!=0`, drena via `1286a0(+0x618, pacoteVazio)`, join da thread +0x118/+0x120, `122eb0(+0x618)` se `*(+0x718)!=0`, libera +0x880, varre o combo por kind==2 → +0x8c/+0x90 e +0x908/+0x910, `*(+0x279)=1`). O **`128fb0`** EffectCombinationUpdate: log "EffectCombinationUpdate | begin | count= N effects=<nomes>"; trava; `*(q+0x1b8)=0`, memset `*(q+0x218)`, `*(q+0x238)=0`; `14ced0()` + `14cf40()` se `*(q+0x58)!=0`; `125550(q)` se `*(q+0x1e0)!=0` ("Previous node manager state cache not cleared - destroying now"); `13fc00(*(q+0x58), q+0x1d0)`; `7d0c0(q+0x130)`; por entrada copia 0x2c0 B + `76000(q+0x130, …)`; vazio → `134290` + `125550` + `122eb0`; senão `126460(q, 0)` (falha → "Skipping frame-gen eager load because node graph initialization failed | status=") + `125550` + `125970`; log "EffectCombinationUpdate | end | status= X count= N effects=… elapsedMs=…". O **`1286a0`** Process Next Frame: dequeue `1322e0(*(q+0x50), 300, &pacote)`; manager nulo → `0x22`; `144520(nodeManager, pacote)` roda o grafo; latência se `*(q+0x1b8)!=0`: média no ring `q+0x218`/`0x220` (soma `+0x238`), fps via `122200`, limiar = `DAT_180232058 / fps`, × fator `DAT_180245be0` (provavelmente 1.1); média > limiar e > 60 s desde a última notificação (`q+0x248`) → notificação com a string **`"video-effects-quality-drop-lowend-GPU"`** (lida direto da DLL em `0x180230250` — os mesmos 37 caracteres da 60) e callback `q+0x240` como `(0x19, 0, &evento, 0x30)` — **evento `0x19` = 25, confirma o sentido da 60 (vídeo vs áudio)**; `19e4f0(stream)`; `*(q+0x1b8)++`; fila vazia → contadores `DAT_1802c48f4`/`DAT_1802c48f8` (1..100), == 1 loga "The frame queue is empty."; retorno `0x22`. O **`122460`** retarget de resolução: dims zero → `0x14`; join da thread `q+0x250`/`+0x258`; não-inicializado → 2; `215ae0()` HPCtx; `121d30(q+0x108, newDims)`; janela de latência = fps × `DAT_180245be8`; cheque VSR (kind **5** no mapa, hash `0x2d401a55eec16520`, `*(nó+0x18)!=0`, saída +0x11c/+0x120, match do pós-processo) → rebind total (`133300` + `137c10` + `126460(q, 1)`, log "ResolutionRetarget | done | …") ou só-metadados ("ResolutionRetarget | metadata-only output update | …"). O **`215ae0`** = `{216060(); 2160f0(x);}` — HPCtx singleton em `DAT_1802dca70` (mutex +0x10, `atexit(LAB_1802287d0)`); `2160f0` faz `cuCtxGetCurrent`/`cuCtxPushCurrent` (`1045a0`/`104700`), falha → `0xffffe250` (-7600), não-fatal em todo lugar. O **`12e570`** é o callback de timeout do watchdog 0xd0: "Timeout. Idling camera effects down to save resources" + `12e600(param_1)`. As threads: **`12d180`** "BG Start Streaming" (HPCtx; repete enquanto `*(+0x278)!=0 && *(+0x27a)==0`: pacote vazio tipo 3 + `1286a0(+0x618, &pacote)` sob +0x1d8; `1286a0==0 && *(+0x3a8)==0` → retorno 0); **`12d360`** "FG Start Streaming" (HPCtx; repete enquanto `*(+0x100)!=0`: pacote tipo 3 com dims/fps de sessão+0x04..+0x10 + `1286a0(+0x3b8, &pacote)` sob +0x138; catch-up do BG se `*(+0x904)!=0 && *(+0x278)!=0 && *(+0x3a8)!=0` — alvo `lVar6 = (*(sessão+0x918) * *(sessão+0x908) * *(sessão+0x10)) / (*(sessão+0x910) * *(sessão+0xc))`, repete `1286a0(+0x618, &pacoteVazio)` enquanto `*(+0x920) < alvo`, >99 falhas → "BG pull stalled: current_bg_idx_pull_= X target= Y last_status= Z; abandoning catch-up for this FG frame"; `*(+0x918)++`; pós-processo (`125670`, `129cf0`, `134a10`, erros "post-process-transfer"/"post-process-execute" via `12ae30`); entrega via callback `*(sessão+0x128)` (buffer, w*h*4, timestamp) se `*(+0x499)==0`, senão via `125b10`/`125690`; notificação por quadro via `*(sessão+0x130)` se `*(+0x6d)!=0`; erro da fila → `callback(0, 0, status)`); **`16610`** = proc do `_beginthreadex` para {sessão, callback} (`callback(sessão); _Cnd_do_broadcast_at_thread_exit(); free`); **`16820`** = proc para o watchdog (`(**(arg+0x10))(*(arg+8), *arg)` = `558f0(obj, 1)` — **o `558f0` ainda não foi descompilado**); **`12b050`/`12b060`** = trampolins de 2 linhas (`test %rcx,%rcx; jne 0x18012d180` / `jne 0x18012d360`; `ret`). **C110: o `+0x880` é o buffer de CPU do BG, não o objeto 0xd0 — o 0xd0 é o `+0x8a0`** (corrige a §3.1 da 61). **C113: o `115300` é um thunk de 14 bytes** (`mov (%rcx),%rcx; test; jne 0x18012b070; xor %eax,%eax; ret`) e o corpo do push de quadro é o **`12b070`** (`0x18012b070..0x18012b5a1`) — refina a C103. O `7d0c0` limpa o config de lista/mapa; o `12ade0` é o move-assign de `std::vector` — no commit do `12b5b0`: `12ade0(sessão+0x888, sessão+0x290)` (confirmado pelo disassembly); **quem preenche o vetor em sessão+0x290 não foi identificado**.

**P61c — os dois hashes de bucket (RESOLVIDO).** **FNV-1a 64-bit sobre o inteiro de 4 bytes (little-endian) do kind, NÃO sobre o nome** — verificado em Python: kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42`. Prova: o insert `76000` mostra o laço (`^ 0xcbf29ce484222325`, `* 0x100000001b3`, sobre `param_3[0..3]`), a igualdade `*(int*)param_3 ==` kind em +0x10, o índice `(hash & máscara)` (máscara em mapa+0x30, buckets de 16 bytes em mapa+0x18, sentinela em mapa+0x08, tamanho em mapa+0x10, nº de buckets em mapa+0x38); o mapa no `14d110` começa em local_168+0xb8; o mapa no `122460` começa em fila+0x130; o `76000` é o insert-or-assign do unordered_map (nó 0x2d0, cópia de 0x2c0 B, rehash via `7cd70`/`4c9f0`, "unordered_map/set too long" se tamanho == `0x5b05b05b05b05b`); o disassembly do `14d110` confirma a ordem dos operandos. As strings "Denoising"/"GazeRedirection" servem só para o teste de nome `13cad0` antes da busca. **C111: o `dc74` NÃO pula o `14cad0`** — o disassembly prova que a chamada em `dc77` é incondicional após a busca (`dc74` só troca rax pela sentinela); a leitura adotada pela 61 estava errada (o caminho é morto na prática, porque a busca sempre acha).

**P61d — o `1a1c90` (SEM AVANÇO — ideia nova testada e refutada).** Nova ideia: o script usa timeout de 60 s — tentei com **600 s** (`DecompileAddrsR62.java`, batch `r62g`): **`DECOMPILE FAILED` de novo (4ª confirmação)**. **C114: não é timeout** — o descompilador genuinamente não descompila o `1a1c90`. O CUuuid continua só no driver.

**P61e — ASL (SEM AVANÇO).** Esgotada; nada novo.

**P3 — sem fonte nova.** Nada feito.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C109 (os `171cd0`/`171dd0` são transposição NPP, não blur — inverte a 61); C110 (o `+0x880` é o buffer de CPU do BG; o 0xd0 é o `+0x8a0`); C111 (o `dc74` não pula o `14cad0` — a 61 errou a leitura); C112 (o `0x18014800` não é insert — é meio da função de rebind `147f70`); C113 (o `115300` é um thunk de 14 bytes; o corpo do push é o `12b070`); C114 (o `1a1c90` não falha por timeout — 600 s também falhou).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 63:** P62a (o watchdog por dentro — `558f0`, `12e600`, `29050`); P62b (o resto do vetor de 0x2c0 e da sessão — a função em `~0x1801484b0`, quem preenche o vetor em sessão+0x290, o sentido de +0x908/+0x910 e de +0x288/+0x28c, o terceiro call site do `12ade0` em `0x1801303fd`); P62c (o `1a1c90` por disassembly, cruzando com `~/.cache/bc59/resolver_1a1c90.txt`; o CUuuid só com ideia nova); P62d (o pós-processo do FG — `125670`, `129cf0`, `134a10`, `125bf0`, `125b10`/`125690`, `12ae30`); P62e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 301–315 (§5 do MAPEAMENTO) / 287–301 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (315 = 301 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA62.md`.**

## RODADA 63 (2026-12-05)

**P62a — o watchdog por dentro (RESOLVIDO — com 2 correções):** o `558f0` (`0x1800558f0..0x180055d28`) é a thread do `NvTimer` genérico (biblioteca AUDAPI; logs `"[AUDAPI] "`, `"NvTimer: Timer thread started"`, `"NvTimer: Thread exiting"`): espera na condvar até o deadline (agora + timeout em ms de +0xc0); ao acordar, se (agora − última atividade em +0xc8) < timeout, recalcula o restante e espera de novo; senão dispara o callback (+0xb0) com arg (+0xb8) numa thread nova via `_beginthreadex(16610)` e sai (one-shot). Flag +0x48 = parar (setada pelo destrutor). Chamado como `558f0(obj, 1)` pelo wrapper `16820` (param_2 = 1 liga os logs). O `12e600` é o idle-down de fato: vetor de efeitos (+0x888/+0x890) vazio → log `"Already no effects enabled -- nothing to free"` (tag `[OFEFCT]`, `DAT_18022af28`); senão `12f220(sessão, &vetorVazio, 1, 1)` — reconcile com combo vazio; falha → log `"Failed to override disable all camera effects while saving resources. Error: X"`. **C117:** o 4º arg do `12f220` no idle-down é **1** — provado pelo disassembly (`mov $0x1,%r9b` em `0x18012e66c` antes do `call 12f220` em `0x18012e67b`); flagB = 1 = não destruir o watchdog (em `12f330`, param_4 == 0 destruiria o 0xd0 — suicídio, pois o idle-down roda na thread do próprio watchdog). O `29050` (`0x180029050..0x180029132`) é o destrutor do timer 0xd0: assinatura efetiva `29050(slot, obj)` — **o objeto vai no 2º arg (RDX)**; o 1º arg (RCX = endereço do slot) não é usado no corpo; trava mutex obj+0x50, seta flag +0x48 = 1, destrava, sinaliza a condvar (`1baeb8`), dá join na thread (+0xa0/+0xa8 — aborta com 5 se for a thread atual), zera +0xa0/+0xa8, destrói mutex (`_Mtx_destroy_in_situ`) e condvar (`1bae5c`), `free(obj)`. **C118:** o objeto do `29050` vai no 2º arg; o 1º arg é o endereço do slot, ignorado no corpo. Call sites confirmados no disassembly do `12f330`: `0x18012fbc7` e `0x18012fbf9` (RCX = &slot, RDX = objeto antigo; slot zerado antes da segunda chamada).

**P62b — o vetor de 0x2c0 e a função em `~0x1801484b0` (RESOLVIDO — com 2 correções):** **C116:** a premissa da 62 estava errada — **não existe função começando perto de `0x1801484b0`**. `.pdata`: `1484b0..14922c` = reconciliador LCS (P52a); `149230..149c72` = reconcile incremental; `149c80..14b765` = retarget do pós-processo. O código em `~0x180149e2` vive dentro da `149c80`. A "cauda" em `0x180149e2`–`0x18014a53` na `149c80` NÃO é crescimento/insert: é (a) log `"Retargeted"` via `1472c0` (preset em desc+0x144, tag `"retained-graph"`); (b) sync da stream `19e4f0(*desc)`; (c) cópia de um vetor de ponteiros de 8 bytes (lista de nós em desc+8: count = (fim−início)/8, aloca via `4e0d0`, `memmove`); (d) `11d6f0` (`NvCVImage_Dealloc`) nas imagens temporárias desc+0x20 e desc+0x60; (e) cheque bindings×nós: (fim−início)/0x18 (mágica `0x2aaaaaaaaaaaaaab`, `sar 2` = ÷24) vs (fim−início)/8 — desigual → erro -1 `"Post-process graph binding count does not match node count"` (0x3a = 58 chars) + log via `13f3f0`. A `149c80(manager, desc)`: portões desc == 0 → -12; desc+0xa0 nulo ou seu +8 nulo → -6; compara a spec de saída nova (desc+0xa0) com a salva (desc+0x128..0x138) — se mudou, salva e loga `"Retargeted"`; depois `1444e0` (resize dos flags) e o laço por nó (re-rotear; destruir+recriar se flag = 1, via `144d80`). **O insert com realocação existe — inlined na cauda da `149c80`** (`0x180014939`–`0x180014a69`): cópia inline do novo elemento (0x440 B de rbx para r15 — 5×0x80 + 0x40; 0x180 B a mais que o elemento de 0x2c0; o excesso é sobrescrito pela cópia dos elementos seguintes ou fica no slack; a identidade do struct-fonte de 0x440 B em rbx fica como micro-pendência); `17090` ×2 (antes do ponto de insert r13 → novo buffer rdi; depois do ponto → r15+0x2c0, deixando o buraco de um slot); free do buffer antigo via `1b2e84` (cheque de tamanho ≥ 0x1000, header de heap 0x27); atualização de begin/end/capacity (end = rdi + count×0x2c0, cap = rdi + r14); retorno r15 (o slot do novo elemento). **C119:** o `17090` **existe** e é o helper de cópia de entradas de 0x2c0 (`17090(first, last, dest)`, stride 0x58 qwords = 0x2c0 B, padrão 5×0x80 + cauda de 0x40 por entrada — o `std::uninitialized_copy` do vetor de 0x2c0) — 3 call sites: `0x1800149c6` e `0x1800149dc` (dentro da `149c80`) e `0x18009060f` (no helper de realocação `905c0`). A afirmação da 62 ("nenhum call a `17090` em `dis_149c80.txt`") baseava-se num `dis_149c80.txt` incompleto. Outros helpers de vetor no disassembly completo: `905c0` (`0x1800905c0`, sem `.pdata`) — realocação do vetor de 0x2c0: count = (end−begin)/0x2c0, aloca via `907c0`, copia tudo via `17090`, tail-jump para `904f0` (atualiza begin/end/cap); `90640` (`0x180090640`, sem `.pdata`) — destrói um vetor de elementos de **0x0c B** (mágica `0x2aaaaaaaaaaaaaab` com `sar 1` = ÷12, verificado em Python; tamanho = count×12; free via `1b2e84`; zera begin/end/cap) — não é o vetor de bindings (0x18 B, `sar 2`); `14a80` (dentro da `149c80`) — realocação para elementos de 0x40 B (`sar 6` = ÷64; crescimento 1,5×; aloca via `4e140`; memmove via `5a50`); `14e60` (dentro da `149c80`) — crescimento para elementos de 0x18 B (o vetor de bindings: `sar 2` = ÷24; crescimento 1,5×). Operações reais sobre vetores de 0x2c0: `77b30` (copy-assign), `76430` (copy ctor), `12ade0` (move-assign), laço verbatim no `130100`, helper `17090` e o insert inlined na `149c80`. A mágica ÷0x2c0 (`0x2e8ba2e8ba2e8ba3`) aparece 48 vezes no DLL, todas contagens (fim−início)/0x2c0; o limite `0x5d1745d1745d17` aparece 9 vezes.

**P62c — quem preenche o vetor em sessão+0x290 (RESOLVIDO):** é o **`12e750`** (prepare do BackgroundSourceSwap), via `77b30(sessão+0x290, vetorCombo)` — confirmado pelo decompile da 63 (`decompiled_r63c.txt`, linhas 224–427). **Correção à pendência da 62: a resposta já estava no `BROADCAST_ANALISE.md` na P45e** (que registrava `77b30(+0x290, vetor)`); a 62 não a tinha localizado. `12e750(sessão, vetor, &geração)`: &geração nulo → -41; sem entrada kind 2 → -40; `+0x904` != 0 (offline pull-mode) → -40; processador ocioso (`+0x100`/`+0x4b8`/`+0x718` == 0) → -7505 (`0xffffe2ab`); outra troca pendente (`+0x27a` != 0) → -7506 (`0xffffe2aa`); caminho bom: snapshot `121d30(+0x310, +0x80)` + flags/fps em +0x390..+0x3a0 (`+0x390` = +0x3a8, `+0x391` = +0x278, `+0x392` = +0x279, `+0x398` = +0x908, `+0x3a0` = +0x910); `+0x27b` = entry+0x49; `+0x280..+0x28c` = entry+0x298..+0x2a4; `77b30(+0x290, vetor)`; `+0x27c` = 0, `+0x279` = 0, `+0x27a` = 1; geração = ++`+0x2a8` (se 0 → 1); `+0x2b0` = 1, `+0x2b4` = -7506, `+0x2b8` = geração, `+0x2c0` = +0x27b; `_Cnd_broadcast(+0x2c8)`; drena o BG via `1286a0(+0x618)` se `128450` != 0; join da thread BG +0x118/+0x120; log `"BackgroundSourceSwap | prepared | generation=… media=image/video"`; retorno 0. Linhas de log: 0x3f5 = 1013 (offline), 0x400 = 1024 (idle), 0x405 = 1029 (pending), 0x432 = 1074 (prepared).

**P62d — o sentido de +0x908/+0x910 (RESOLVIDO, com prova tripla):** **+0x908 = numerador do fps do vídeo de fundo, +0x910 = denominador do fps do vídeo de fundo** (ulongs); +0x288/+0x28c são os mesmos valores como ints; +0x280/+0x284 são largura/altura do vídeo de fundo (o quarteto da entrada id 2 é (largura, altura, fps_num, fps_den) em +0x298/+0x29c/+0x2a0/+0x2a4). Provas: (1) o `12b5b0` monta o config de retarget do produtor com num/den de +0x288/+0x28c quando a mídia é vídeo e ambos != 0, senão usa o fps do FG (+0xc/+0x10) ou 30/1; (2) a fórmula de catch-up no `12d360` (alvo = (+0x918 × +0x908 × +0x10) / (+0x910 × +0xc)) só é dimensionalmente correta com +0x908 = num e +0x910 = den do BG; (3) o `12df60` varre o combo por kind == 2 e, se entry+0x2a0 e +0x2a4 != 0, copia para +0x8c/+0x90 (ints) e +0x908/+0x910 (ulongs), reseta +0x918 = 0, +0x920 = -1, liga +0x279 = 1; (4) o construtor `114da0`: +0x910 = 1 (denominador padrão), +0x908 = 0. O commit do `12b5b0` zera o quad (+0x280/+0x288 como writes de 8 bytes) após o commit.

**P62e — o terceiro call site do `12ade0` (RESOLVIDO):** confirmado por disassembly em `0x1801303fd` (`lea 0x888(%r15),%rcx; mov %rbx,%rdx; call 12ade0`), dentro da função `130100` (`0x180130100..0x1801305f7`, o despachante de update de parâmetros, P45a). No caminho de sucesso do `129510` (update in-place, retorno 0): `12ade0(sessão+0x888, vetor)` — move o vetor do chamador para o vetor retido (+0x888); depois unlock e retorno 0. Os dois caminhos de falha (processador ocioso; `129510` != 0) caem no `12f330` (full reconcile). O `130100` também copia verbatim as entradas de 0x2c0 para um vetor local (laço interno 5×0x80 + cauda de 0x40) e trava o mutex sessão+0x8a8.

**P62f — o `1a1c90` por disassembly (RESOLVIDO — maior achado da rodada):** função `0x1801a1c90..0x1801adb5c` (0x1eccc bytes, 9.383 linhas de disassembly, 893 calls). Extração independente por script Python sobre `dis_1a1c90.txt`, salva em `~/.cache/bc63/resolver_extract.txt` (caminho principal) e `resolver_fallback.txt` (fallback). **C115:** o count correto do caminho principal é **445, não 444** — a 59 perdeu o `"cuDeviceGet"` (call `0x1801a1dda`, versão 2000, out = `0x1802da670`, slot = `0x1802d9860`). Diff completo: só essa entrada falta; nenhum outro diff de campo. Estrutura em 5 partes: (1) prólogo: init-once `1b0d10(&DAT_1802d9210, &1a08c0)`, `GetProcAddress(hModule = *(DAT_1802d9208+0x78), "cuGetProcAddress_v2")` → slot `0x1802d9840`; NULL → fallback; a string `"CUDA_ENABLE_MODULE_LAZY_LOADING"` está em `0x1802531e0` (env var do lazy loading do CUDA). (2) sonda: `cuGetProcAddress_v2("", out = 0x1802da628, versão = 0, flags = 0, status = NULL)` — o nome passado é a string vazia (RCX = `0x180253214` aponta para o NUL de padding logo após `"cuGetProcAddress_v2"`); retorno == 0x22 (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback; qualquer outro retorno segue adiante (a sonda só distingue driver real de stub). (3) caminho principal: **445 resoluções** via `cuGetProcAddress_v2(símbolo, out, versão, 0, NULL)`; falha (retorno != 0) ou out NULL → slot = stub `0x18019ff30`; senão slot = *out. Blocos: `cuInit` (2000, call `0x1801a1d1a`), `cuGetProcAddress` 11030 (slot `0x1802d9808`), `cuGetProcAddress` 12000 (slot `0x1802d9840` — **sobrescreve o ponteiro do v2: a partir do 4º bloco o resolvedor ativo passa a ser o v1 versão 12000**; o 4º bloco chama via `*%rax`), depois os demais (ex.: `cuDeviceGetCount` 2000, `cuDeviceTotalMem` 3020 com nome em `0x180256060`, `cuDeviceGetP2PAttribute` 8000, `cuDriverGetVersion` 2020). Versões de 2000 a 12080; histograma: 3020 (52), 10000 (48), 2000 (40), 7000 (40), 11020 (29), 12000 (23), 4000 (21), 11010 (16). 360 nomes-base únicos; 75 símbolos resolvidos em 2+ versões (ex.: `cuGetProcAddress` em 11030 e 12000; vários `cuMemcpy*`, `cuStream*`, `cuGraph*`). Sem slots ou outs duplicados. Última resolução principal: `cuDeviceUnregisterAsyncNotification` (versão 12040 = 0x2f08, call `0x1801a8ce5`). (4) fallback (`0x1801a8d18`+): **445 resoluções** via `GetProcAddress(hModule, nome)` puro (mesmo slot IAT `0x1802291e8` — confirma que é GetProcAddress); NULL → slot = stub `0x18019ff30`; primeira `cuInit` (`0x1801a8d23`), última `cuDeviceUnregisterAsyncNotification` (`0x1801adb2f`); inclui `"cuDeviceGet"` (`0x1801a8daa`) e `"cuGetProcAddress_v2"` (`0x1801a8d7d`). Os nomes do fallback usam os nomes de export exatos versionados (`_v2`, `_ptsz`, `_ptds` — ex.: `"cuDeviceTotalMem_v2"` vs `"cuDeviceTotalMem"` + versão 3020 no caminho principal); 66 nomes com sufixo `_vN`; 445 nomes únicos (sem duplicatas). (5) epílogos: sucesso do caminho principal → epílogo compartilhado em `0x1801adb4a` (store do slot, restore rbx, `add $0x30,%rsp`, `pop %rdi`, `ret` em `0x1801adb5b`); falha da última resolução principal → store do stub + restore + `pop %rdi; ret` em `0x1801a8d16-0x1801a8d17` (verificado nos bytes brutos — o dump grande do objdump omitira esses 2 bytes e parecia fall-through para o fallback, mas NÃO é: retorna). O fallback só é alcançado pelos dois `je 0x1801a8d18` do prólogo.

**P62g — o pós-processo do FG (RESOLVIDO):** o `125670` (22 bytes, sem `.pdata`): stub — `rcx = *(fila+0x58)` (node manager); se manager != 0 E rdx != 0 → tail-jump `144a90`; senão retorna -1. O `144a90` (executor real, `0x180144a90..0x180144bc6`): se holder (`manager+0xb0`) == 0 OU vetor de nós (holder+8..+0x10) vazio OU param_2 == 0 → -2; senão `1478c0(manager, holder, param_2)` (args provados pelo disassembly: RCX = manager, RDX = holder, R8 = param_2 — o decompile escondia os args); se != 0 → retorna esse valor; se modo `*(holder+0xf0)` == 0 → 0; == 1 → init-once thread-local do timer global `DAT_1802c4620` (`133b20` + `atexit`) e `134830(&DAT_1802c4620, *holder, *(holder+0xf8), *(holder+0x100), *(holder+0x108), holder+0x110)` (o commit); senão -1. O `129cf0` (stub, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `14cf40`; senão ret. O `14cf40` (stub): se holder != 0 E `*holder` != 0 → tail-jump `19e4f0(*holder)` = `cuStreamSynchronize`. Ou seja, **`129cf0(fila)` = sincronizar a stream do pós-processo**. O `125bf0` (18 bytes, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `144bd0`; senão retorna 0. O `144bd0`: retorna `*holder` (1º qword do holder) — usado como CUstream pelo `134a10` (via `19e4f0`). Ou seja, **`125bf0(fila)` = a stream CUDA do pós-processo** (`*holder`). O `134a10` (transfer, `0x180134a10..0x180134a54`): guardas `*(timer+0x1d0)` == 0 OU `*(timer+0xd8)` == 0 OU `*(timer+0x118)` == 0 OU param_2 == 0 → -1; senão `11d9d0(timer+0xb8, timer+0xf8, DAT_180232038, param_2, 0)` e, se 0, `19e4f0(param_2)` (sync da stream). O `125b10` (seletor, `0x180125b10..0x180125b63`): `timer = 125b70()`; se `*(fila+0x58)` != 0 E `146e10()` != 0 → `timer+0xb8`; senão `timer+0x38`. O `146e10(fila)`: holder = `*(fila+0xb0)`; se holder == 0 ou vetor de nós vazio → retorna end com o byte baixo zerado; senão retorna end com o byte baixo = 1 (ou seja, != 0 como char sse o pós-processo tem nós). O `125690` (despachante do frame-gen, 731 bytes, `0x180125690..0x18012596b`): stream = `*(fila+0x1c0)`; se `*(fila+0x175)` == 0: se `*(fila+0xf8)` == 0, cria o objeto FG via `1210a0`/`11e870` em +0xf8; depois `153020(*(fila+0xf8), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)` (pipeline/interpolador legado); senão (`+0x175` != 0): se `*(fila+0xf0)` == 0, malloc 0x2d8 e constrói o objeto `NvMaxineFrameGeneration` (vtable, mutex em +0x130, campos 0xf/2/1/1/6/1, 4 descritores de imagem via `11d440` em +0x1d8/+0x218/+0x258/+0x298); depois `151410(*(fila+0xf0), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)`. O `12ae30` (repórter de fallback VSR, `0x18012ae30..0x18012b017`): `134940(125b70())`; se 0: contadores `DAT_1802c4960` (total) e `DAT_1802c4964` (1..300 cíclico); == 1 → log `"VSR post-process fallback: delivering native composite frame | reason=<param_2>"` (linha 0xe0 = 224, nível 1); `*param_1 = timer+0x78`; senão: contadores `DAT_1802c4968`/`DAT_1802c496c`; == 1 → log `"VSR post-process fallback failed to copy native composite | reason=<param_2> status=<iVar2>"` (linha 0xe5 = 229, nível 2); `*param_1 = 0`. O `134940` (cópia do fallback): trava timer+0x230; guardas `*(timer+0x1d0)` == 0 OU `*(timer+0x58)` == 0 OU `*(timer+0x98)` == 0 OU `*(timer+0x1c8)` == 0 → -1; se dims iguais (`*(timer+0x38)` == `*(timer+0x78)` E `*(timer+0x3c)` == `*(timer+0x7c)`) → `11d9d0(timer+0x38, timer+0x78, DAT_180232038, *(timer+0x1c8), timer+0x168)` e, se 0, `19e4f0(stream)`; senão -8; destrava e retorna. **C120:** o `11d9d0` (`0x18011d9d0..0x18011da9b`) é o wrapper lazy do **`NvCVImage_Transfer`** (NVCVImage.dll, via `GetProcAddress`, cache `DAT_1802c44d8`, init-once `DAT_1802c44e0`; repassa os 5 args na ordem; ponteiro NULL → -11) — ordem **(dst, src, escala, stream, tmp)** (assinatura do SDK, confirmada pelos call sites `147700` — `11d9d0(encadeada, fonte, 1.0f, *nó, 0)` copia a fonte para a superfície encadeada — e `159af0` — `11d9d0(*(nó+0x188), lVar1, ...)` copia a imagem de entrada para a imagem de destino cacheada em +0x188). Com isso: o transfer `134a10` copia +0xf8 → +0xb8 e o fallback `134940` copia +0x78 → +0x38 — as cópias preparam o quadro entregue como entrada do frame-gen seguinte; a entrega em si usa +0xf8 (VSR) / +0x78 (fallback). **Corrige a seta da linha 5564 ("fallback `+0x38`→`+0x78`") — a direção é a contrária.** (Inferência da assinatura do SDK + os outros dois call sites; re-verificar se aparecer um call site decisivo em contrário.) O 5º arg (tmp) é 0 no `134a10` e timer+0x168 no `134940`. Fluxo exato no `12d360` (confirmado em `decompiled_r62f.txt`, linhas ~300–335): se a fila não está vazia, trava o mutex global `DAT_1802c4800`; `125670(fila, &DAT_1802c4658)`; se 0 → `129cf0(fila)`; se `*(sessão+0x499)` == 0 → `134a10(125b70(), 125bf0(fila))`; se != 0 → reason = `"post-process-transfer"`, goto fallback; senão `local_148 = timer+0xf8`; se `125670` != 0 → reason = `"post-process-execute"`; fallback: `12ae30(&local_140, reason)`; destrava. Depois a entrega: se `*(+0x499)` == 0 ou callback +0x128 == 0 → `callback(*(local_148+8), local_148[1] * *local_148 * 4, timestamp)`; senão (`+0x499` != 0) → `125b10(fila)` + `125690(fila, quadro, timestamp, *(sessão+0xc))`. Descritores do timer global (`DAT_1802c4620`, via `125b70()`): 4 descritores de quadro de 0x40 bytes em +0x38, +0x78, +0xb8, +0xf8. +0x38 = entrada do frame-gen (default do `125b10`) e destino da cópia do fallback; +0x78 = entrega do fallback / fila vazia (o compósito nativo); +0xb8 = entrada do frame-gen quando há nós e destino do transfer; +0xf8 = entrega do caminho VSR.

**P62h — ASL (SEM AVANÇO).** Esgotada; nada novo.

**P3 — sem fonte nova.** Nada feito.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C115 (o count do caminho principal do `1a1c90` é 445, não 444 — faltava o `cuDeviceGet`); C116 (não existe função começando perto de `0x1801484b0` — o código vive dentro da `149c80`; corrige a §4.62 do MAPEAMENTO); C117 (o 4º arg do `12f220` no idle-down é 1 — não destruir o watchdog); C118 (o objeto do `29050` vai no 2º arg; o 1º arg é o endereço do slot, ignorado no corpo); C119 (o `17090` existe e é o helper de cópia de 0x2c0 — 3 call sites; a 62 baseou-se num `dis_149c80.txt` incompleto); C120 (o `11d9d0` é o wrapper lazy do `NvCVImage_Transfer`, ordem (dst, src) — corrige a seta da linha 5564).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 64:** P63a (o `1478c0` relido com os args corretos e o `134830`); P63b (o `14cf60`/`144bf0` e o `149230`/`14b770` restantes); P63c (o `1a08c0` e o stub `19ff30`); P63d (o `153020`/`151410` e o `1210a0`/`11e870`); P63e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 316–330 (§5 do MAPEAMENTO) / 302–316 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (330 = 316 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA63.md`.**

- **P63a — o `1478c0` relido com os args corretos e o `134830` (RESOLVIDO):** `1478c0(manager, nó, quadro)`: copia o vetor de sub-nós para a pilha, valida bindings == sub-nós no pós-processo (senão -1 + `"Post-process graph binding count does not match node count"`), por sub-nó liga via `147700(nó, índice, quadro, encadeada)` (4º arg provado pelo disassembly em `0x180147cee`: R9 = encadeada, 0 no 1º e depois o `+0x58` do anterior; RCX = nó, RDX = índice, R8 = quadro), seta `+0x50 = quadro` no índice 0 fora do pós-processo, pula se `+0x11` == 0, senão virtual slot 6 + `13cdf0`; erro → `"[NM] Post-process graph node failed: selector=... err=..."` (linha 1999, nível 2); sub-nó nulo → -12. O `144520` busca o nó no mapa pela hash FNV-1a sobre 4 bytes (o mesmo padrão do `14d110`). O `134830(timer, stream, surf1, surf2, surf3, vetorBindings)`: portões (`*(timer+0x1d0)` != 0, superfícies com `+0x20` != 0, bindings ≤ 255, senão -1); vazio → `1562f0` (portões de descritor: `[4]` == 1, byte +0x16 == 3, byte +0x14 == 1, `[6]` == 1, byte +0x17 == 0; tiles `(w+0xf)>>4`; `157bf0` sem flags / `1578d0` com flags; erro CUDA → `0xfffffb47`); não-vazio → tail-jump `155db0(surf1, surf2, surf3, stream, count&0xff, begin)` (provado pelo disassembly; o 5º arg tem que ser 1 e o 1º byte do begin seleciona 2 → `1573d0` / 7 → `157230` — micro-ponto aberto).
- **P63b — o que preenche o descritor timer+0x38 (RESOLVIDO):** nasce zerado no construtor do timer global `133b20` (`11d440` com todos os args 0 nos 5 descritores +0x38/+0x78/+0xb8/+0xf8/+0x168) e é preenchido a cada quadro pelo `134470(timer, filaVazia)` — trava +0x230, lê a lista de compositores (+0x00 e +0x1b0..0x1b8, kinds 2/7), despacha `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` (todos com +0x38 como destino) ou copia `lVar11` → +0x38; na fila vazia copia +0x38 → +0x78 (entrega). O `1389b0(timer)` = sync da stream do timer (+0x1c8) sob o mutex +0x230. Micro-ponto: o escritor exato dos campos w/h do +0x38.
- **P63c — o 7º arg do `125690` (RESOLVIDO — fantasma, C121):** o despachante tem exatamente 6 args (fila, descritor, timestamp, fpsNum, fpsDen, callback — provado pelo call site no `12d360` e pelos dois encaminhamentos internos); **C121:** o `in_stack_ffffffffffffffc0` é fantasma do Ghidra — o 8º arg dos quatro `11d440` é a constante 0 (memSpace CPU; `xor %ebp,%ebp` em `0x1801257b6`). Vtable do FG em `0x180244bb8`, nome `"VideoFrameGeneration"` em `0x180244c30`.
- **P63d — os campos do objeto `NvMaxineFrameGeneration` de 0x2d8 B (RESOLVIDO):** mapa cravado — mutex +0x130; +0x180 flag de modelo OK; +0x188 campo do `5a50`; +0x198 reservado; +0x1a0 = 0xf; +0x1a8 multiplier = 2; +0x1ac modelType = 1; +0x1b0 índice corrente = 1; byte +0x1b4 interpola?; +0x1b8 timestamp-base; byte +0x1c0 pronto?; +0x1c4..+0x1d4 cópia salva do descritor (w, h, [3] = 6, [4] = 1, byte+0x17); 4 descritores +0x1d8/+0x218/+0x258/+0x298 (pixels +0x20 NULL). Base `121610` (`NvMaxineNode`): +0x10 = `0x100`, +0x14 = 30.0f, 2 descritores (+0x70/+0xb0), +0xf0 = 1.0f, lista +0xf8, array +0x108, +0x120 = 7, +0x128 = 8. O `151410`: portões (desc/pixels/callback), clamp do fator [2,4], detecção de mudança de descritor por 5 campos, recarga com log `"Frame-gen loading model on the FRAME path (expected at effect-enable)"` 1/300 (linha 316), slots virtuais 5/1/2, `14e590` (carrega o modelo), interpolação com timestamps espaçados de `nsPorQuadro/fator` e callback com `+0x2b8`. O `150740` (passthrough): `11d9d0(descEntrada, obj+0x298)` + entrega de `+0x2b8`; erro → `"Error staging frame-gen real frame"`. Descritor de imagem 0x40 B: +0x00 w, +0x04 h, +0x10 int == 1, byte +0x14, byte +0x16 == 3, byte +0x17 == 0, +0x18 int == 1, **+0x20 pixels**.
- **P63e — o struct-fonte de 0x440 B (RESOLVIDO — por refutação, C123 + C124):** **C124:** a cópia inline do insert é exatamente 0x2c0 B (5×0x80 + 0x40) — um elemento; a 63 errou a conta e o "struct de 0x440 B" não existe. **C123:** o insert é a função própria `147f0` (`0x1800147f0..0x180014a7c`), não código inlined na `149c80` — refina a C112 (`0x180147f70` é endereço interior). Args (vetor, posição, valor*): R8 = o ponteiro do novo elemento; crescimento 1,5× (max(count+1, count + cap/2)), limite `0x5d1745d1745d17`, `17090` ×2; único call site no DLL: `0x18003b951`, no `39f20`.
- **P63f — a identidade de `DAT_1802c4658` (RESOLVIDO):** é o descritor **timer+0x38** (`0x1802c4658 − 0x1802c4620 = 0x38`); única referência no DLL inteiro é o `lea` em `0x18012d740` no `12d360` (2º arg do `125670`).
- **P63g — a direção do `11d9d0` (RESOLVIDO — C120 REFUTADA, C122):** **C122: a ordem é (src, dst, escala, stream, tmp).** Decisivo: o log do dequeue `1322e0` rotula os próprios args — `" srcImage="` + arg1 (slot+0x30), `" dstImage="` + arg2 (fila+0x6c), linha 382, 1/300; concordam o staging do `150740` (descEntrada → +0x298) e o fluxo quadro→entrega do `134470`/`134940` (+0x38 → +0x78), e as strings do `159af0` (`+0x58` = `"Destination buffer"`, 2º arg). Setas corrigidas: `134a10` +0xb8→+0xf8; `134940` +0x38→+0x78 (**restaura a seta original da linha 5564**); `147700` encadeada→fonte; `159af0` +0x188→+0x58; `1322e0` slot→fila+0x6c; `134470` lVar11→+0x38. O resto da C120 segue válido (wrapper lazy, cache `DAT_1802c44d8`, NULL → -11, 1.0f em `DAT_180232038`).

**P63h — ASL (SEM AVANÇO).** Esgotada; nada novo.

**P3 — sem fonte nova.** Nada feito.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C121 (o "7º arg" do `125690` não existe — fantasma do Ghidra; o memSpace é a constante 0); C122 (a ordem do `11d9d0` é (src, dst) — REFUTA a C120; restaura a seta da linha 5564); C123 (o insert é a função própria `147f0` — refuta a §2.3 da 63; refina a C112); C124 (a cópia do insert é exatamente 0x2c0 B — o "struct de 0x440 B" não existe).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 65:** P64a (o `152800`, o `14df70` e o `14e590`); P64b (os outros destinos do `134470` e o portão "count == 1" + byte 2/7 do `155db0`); P64c (quem escreve o timer+0xb8 e os campos w/h do timer+0x38); P64d (o `153020` e a trabalhadora `153310`); P64e (o `1210a0`/`11e870` e o `152e90`); P64f (o `39f20` e o call site do insert em `0x18003b951`); P64g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 331–345 (§5 do MAPEAMENTO) / 317–331 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (345 = 331 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA64.md`.**

- **P64a — o `152800`, o `14df70` e o `14e590` (RESOLVIDO):** `152800(obj, desc)`: byte +0x1c0 == 0 ou desc == 0 → `"Frame-gen uploadCurrent before init / null input"` + -12; senão `11d9d0(desc, obj+0x218, 1.0f, stream)` (entrada → "current" +0x218). `14df70(obj)`: byte +0x1c0 == 0 → `"Frame-gen advance before init"` + -12; senão `11d9d0(obj+0x218, obj+0x1d8, ...)` (current → history) e byte +0x1b4 = 1. `14e590(obj)` (carregador do modelo, 0x1b48 B): w/h salvos == 0 → `"Frame-gen allocWorkBuffers with invalid format"` + -7; aloca os 4 descritores (formato 6; work a7=1/a8=0x20, staging a7=2/a8=1); pitch do staging != byte+0x14 × w → `"Frame-gen CPU staging buffer is not tightly packed | ..."` (linha 173) + `"Frame-gen CPU staging buffer pitch mismatch"` + -9 (prova: +0x08 = pitch, byte +0x14 = pixelBytes); `SetU32` InputWidth/InputHeight/Mode (o Ghidra omitiu o 3º arg do InputWidth; o disassembly em `0x18014f1be` prova R8d = w); `NvVFX_Load`; `SetImage "DstImage0"` → +0x258; `SetU32 "FrameMultiplier"`; sucesso → byte +0x1c0 = 1 + `"Frame generation initialized: ..."`. Vtable do FG em `0x180244bb8`: slot 0 `1220d0`, 1 `150ae0` (create), 2 `150fa0` (stream+path), 3 `1527c0` (mult setter), 4 `150f90` (getter), 5 `150ee0` (cleanup), 6 `151a70` (processNode), 7/8 `00fec0`, 9 `128680`. **C125: +0x180 é o handle NvVFX, não um flag** (refina a 64). `1517c0` (eager load): clamp [2,4], modelType > 2 → 1, w/h == 0 → `"Frame-gen eager load skipped (dimensions unknown); deferring to first frame"` (linha 263) + -7; único call site `0x18015352d`, no `153310`. Wrappers lazy NvVFX (NULL → -11): CreateEffect, DestroyEffect, Load, Run, SetImage, SetU32, SetCudaStream, CudaStreamCreate (`11dd90`), CudaStreamDestroy (`11de30`). **C127: a tupla do `11d440` é (desc, w, h, format, compType, byte+0x17, memSpace, X8)** — provado pelo disassembly no `153ca0` (`0x180153ea4`–`0x180153ed3`).
- **P64b — os outros destinos do `134470` e o portão count==1 / byte 2/7 (RESOLVIDO):** `155770` (2 sup. + bindings), `155db0` (3 + bindings), `155a00` (4 + bindings), `1560e0` (4, sem bindings); diretos: `11d9d0` (2), `1562f0` (3). **count == 1: exatamente um binding** (só a 1ª entrada é checada, em begin+8). **Byte 2/7: é o kind do cabeçalho do vetor de bindings de commit** (byte 0 = kind, entradas de 0x18 a partir de begin+8 — layout diferente do vetor do grafo +0xa8); kind 2 vs 7 = dois kernels, mesma grade (tiles (w+0xf)>>4, bloco 16×16). `155db0` soma byte surf2+0x14 == 1 (máscara); `155a00` soma p1[3] == p2[3] e byte p3+0x16 == 1. Despachos: `155770` 2→`156d20`/7→`156bb0`; `155db0` 2→`1573d0`/7→`157230`; `155a00` 2→`157060`/7→`156ea0`; `1560e0` → `157580`; erro CUDA → `0xfffffb47`. Micro-ponto: as identidades dos 7 kernels.
- **P64c — quem escreve o timer+0xb8 e os w/h do +0x38 (RESOLVIDO):** **não há write direto — w/h são escritos pelo `NvCVImage_Alloc` na (re)alocação.** `136910` (primeira alocação): +0x38 com fill preto opaco `1052e0(pixels, 0xff000000, (w×h)>>2, stream)`; +0xb8, senão `"Error allocating GPU post-processing output image"` + 2; +0xf8, senão `"Error allocating CPU post-processing output image"`. `137c10` (retarget): `"Compositor retarget rejected invalid dimensions <w>x<h>"` (linha 210) + 0x14; realoca tudo, `"Compositor retargeted to <w>x<h>"` (linha 277). `134a90`: aloca +0xb8/+0xf8. Chamadores: `137c10` ← `122460` ("Resolution retarget", linha 931); `136910`/`134a90` ← `126460` (reconcile, com `123c50` e log `"NodeGraphRetention | reconcile done | mode="` linha 690). **As dims nascem no struct de formato de vídeo da sessão (+0x188..0x1b4).**
- **P64d — o `153020` e a trabalhadora `153310` (RESOLVIDO):** `153020(fila, desc, timestamp, fpsNum, fpsDen, mult, modelType, stream, callback)`: guardas → -7; byte +0x18 == 0 → `1537f0()` + `153760(fila)`; count (+0xd8) > 1 → descarta o mais antigo + `"Frame-gen pipeline: queue full (worker behind), dropping oldest queued frame"` (linha 214) + `154580`; `153ca0` clona o descritor; entrada de 0x28; **ring de capacidade 2** (base +0xc0, count +0xd8); `_Cnd_broadcast(fila+0x70)`. `153ca0(fila, &out, src, stream)`: reaproveita o último descritor do **pool** (fila+0xe0, count +0x100; 2 por nó de 0x10); se vazio, malloc 0x40 + `11d440(..., zeros)`; se (w, h, format, compType, byte+0x17) diferem ou pixels == 0 → realoca `11d440(out, srcW, srcH, srcFmt, src[4], byte src+0x17, 1, 0x20)` (falha → `"Frame-gen pipeline: failed to allocate queue buffer"`, 51 chars); `11d9d0(src, out, 1.0f, stream)` + `19e4f0(stream)` (falha → `154580` + `"Frame-gen pipeline: failed to stage frame into queue buffer"`, 59 chars). `154580(fila, &desc)`: pool < 2 → empilha (base +0xe8, máscara +0xf0, head +0xf8, count +0x100), senão libera (`11d6f0` + free). `154510(fila+0xb8)`: pop do ring. `1538d0`: crescimento do ring (dobra, mínimo 8, memmove com rotação). `153ab0`/`153ba0`: drenos do ring e do pool. `153760`: start — byte +0x18 = 1, `_beginthreadex(NULL, 0, 16610, {fila, 153310}, 0, &tid)`; 0 → terminate(6); id != 0 → terminate(). `1537f0`: stop — limpa +0x18, `_Cnd_broadcast(+0x70)`, join (mesma thread → terminate(5)), `153ab0(+0xb8)`. `153310(fila)`: `11dd90(fila+0x168)` (cria a stream via `NvVFX_CudaStreamCreate`); malloc 0x2d8 + constrói o objeto FG (mesmo que o `125690`); se byte +0x108 != 0 → `1517c0(obj, stream=fila+0x168, mult=fila+0x10c, modelType=fila+0x110, w=fila+0x114, h=fila+0x118, format=fila+0x11c, compType=fila+0x120, pixelBytes=byte fila+0x124)`; laço enquanto +0x18 != 0: espera na condvar +0x70, tira a entrada, `151410(...)`, `154580(fila, &desc)`; ao parar: destrói o FG, `11de30()` se stream != 0, `215950()`.
- **P64e — o `1210a0`/`11e870`/`152e90` (RESOLVIDO):** `1210a0()` cria a fila legada de **0x170 B**: mutex +0x20, condvar `1bae6c(+0x70)`, listas auto-ligadas +0xb8 (ring) e +0xe0 (pool), byte +0x108 = 0 (eager), mult +0x10c = 2, modelType +0x110 = 1, w/h = 0, **format +0x11c = 7**, compType +0x120 = 1, pixelBytes byte +0x124 = 0, descritor `11d440(+0x128, todos os args 0)`, stream +0x168 = 0. `11e870(dst, src)`: move-assign do ponteiro da fila (toma `*src`, zera src, destrói `*dst` via `152e90` + free). `152e90(fila)`: `1537f0()`, `153ab0(+0xb8)`, `153ba0(+0xe0)`, `11d6f0(+0x128)` (duas vezes no decompile — provável artefato do Ghidra), libera os nós, `1bae5c(+0x70)`, `_Mtx_destroy_in_situ(+0x20)`, tid (+0x10) != 0 → terminate(), destrói o objeto FG em `*param_1` via destrutor virtual (slot 0, deleting).
- **P64f — o `39f20` e o call site do insert (RESOLVIDO):** `39f20(ctx, request)` = `ProcessMediaFile` (`0x180039f20..0x18003cb04`): request {inputPath +0x00, outputPath +0x08, ? +0x10, effectsList +0x18, effectsCount +0x20, flags +0x28/+0x29/+0x2a, bnr_strength +0x2c, rec_strength +0x30}; null/vazio → `"ProcessMediaFile: null input or output file path"` (-10001); **portão de voo único** byte ctx+0xf575 → `"ProcessMediaFile: a media file processing pipeline is already in progress"` (-9106); limpa os vetores +0xfa40/+0xfa58, join da thread anterior (mesma thread → terminate(5)); log `"ProcessMediaFile: starting media file processing pipeline with input file: <in> and output file: <out>"` (linha 2092); vetor de 0x2c0 na pilha; switch sobre o id do efeito (entradas de 0x40: id +0x00, params* +0x08, size +0x10); **insert: `147f0(&local_1028, puVar36, local_b08)` — único call site, em `0x18003b951`**; senão cópia inline de 0x2c0; thread de fundo via `12b50` (entry `33a40`, callbacks `39690`/`39830`/`37a90`/`2bff0`, handle → ctx+0xf578), logs `"ProcessMediaFile: offloading model load + StartPipeline to background thread"` (linha 2600) e `"...returning after <ms>ms..."` (linha 2606); áudio: byte ctx+0xf571 = 1 quando os 3 flags são 0. Switch: 1/2/3 BG (0x10c B: perfMode, strength float +4, caminho do BG +8 para o id 2); 4 face zoom (4 B: zoomPercent); 5 VSR (0x10 B: outputWidth low32, outputHeight high32, qualityLevel byte +0xc; 2/0x15→"performance", 4/0x13/0x17→"quality") — **portão `90f60(ctx+0x3200, 0x14)`**, senão `"...Video Super Resolution is not supported on this GPU (requires Amepere or newer); aborting run"` [sic "Amepere"] + -0x1d5c + `"Media file processing - Video Super resolution requires an Ampere or newer GPU"` (0x4e); 0xc/0x12 relight (0x130 B: caminho HDRI 0x103, useHDRIasBG +0x104, rotation +0x108, vfov +0x110, intensity +0x118, specular +0x120, qualityMode +0x128); 0xf (15) params 0x10 B (float strength [0,1] + bool faceTracking) — **identidade NÃO atribuída; não é o contato visual (id 8)**; 0x14 (20) frame-gen (8 B: multiplier + modelType) — **portão `90f60(ctx+0x3200, 0x15)`**, senão `"...Video Frame Generation is not supported on this GPU (requires Ada or newer); aborting run"` + -0x1d5b + `"Media file processing - Video Frame Generation requires an Ada or newer GPU"` (0x4b); size != 8 → `"...malformed params (size=..., expected=8); using default multiplier"`; defaults mult 2, modelType 1; clamp [2,4], modelType > 2 → 1; log linha 2369. **O id 8 (olhos) não aparece no switch offline.** `90f60(gpuInfo, code, *outCode)` (`0x180090f60..0x18009183d`): mapa local com chaves 7/13/14 (vetores de triplas de u32); tabela global em heap (begin/end `DAT_1802c2d28`/`DAT_1802c2d30`, entradas de 32 B): achando, `*outCode` = entrada[4]; byte gpuInfo+0xbe18 == 0 → 0; arch (+0xbdb8) < entrada[5] ou tensorCores (+0xbddc) < entrada[7] → 0; log `"GPU constraint check | effect=<id> arch=<arch> tensorCores=<tc> recommended=<bool>"` (linha 3403); fora da tabela: byte +0xbe19 == 0 → `"No Tensor core GPU found!"` (linha 3423); senão o mapa local (tripla: out, minTensorCores, arch). Os códigos 0x14 (20) e 0x15 (21) vêm da tabela global — conteúdo só em memória em runtime.

**P64g — ASL (SEM AVANÇO).** Esgotada; nada novo.

**P3 — sem fonte nova.** Nada feito.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C125 (+0x180 é o handle NvVFX — refina a 64); C126 (`11d6f0` = `NvCVImage_Free`, só os pixels, não o struct de 0x40); C127 (a tupla do `11d440` é (desc, w, h, format, compType, byte+0x17, memSpace, X8) — provado pelo disassembly no `153ca0`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 66:** P65a (os kernels dos compositores — o que cada kind faz nos pixels); P65b (o `123c50` e o reconcile `126460`/`122460` por dentro); P65c (o `134220`/`137880`/`1377c0`); P65d (o `33a40` e o `1052e0`); P65e (o `90f60` por dentro — códigos 7/13/14 e a tabela global); P65f (o caso 0xf do `39f20` e os demais cases); P65g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 346–360 (§5 do MAPEAMENTO) / 332–346 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (360 = 346 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA65.md`.**

## RODADA 66 (2026-12-05)

- **P65a — os kernels dos compositores (RESOLVIDO, com pendência no SASS):** os 7 "kernels" são **stubs de lançamento CUDA** (padrão nvcc `__device_stub__`): guardam o próprio endereço num global (`DAT_1802c4d00..4d50`), chamam `19f390` = `__cudaPopCallConfiguration`, montam o array de args e chamam `19da70` = `cudaLaunchKernel` (literal dentro, via `19ecd0`); os dispatchers chamam antes `19f460` = `__cudaPushCallConfiguration` (grid = tiles `(w+15)>>4,(h+15)>>4,1`, block 16×16×1, shared 0, stream) e depois `19e3c0` = `cudaPeekAtLastError`. Retorno dos dispatchers: 0 ok, `0xfffffb47` (-1209) erro de lançamento, `0xfffffff7` (-9) dims ruins, `0xfffffff9` (-7) bindings ruins. **Kind 2 = Multiply, kind 7 = DarkenAlpha.** Mapeamento stub→kernel do cubin, provado por aridade + padrão de tipos: `156d20` (10) = `blendSingleLayerGPU_Multiply_kernel`; `156bb0` (9) = `blendSingleLayerGPU_DarkenAlpha_kernel`; `1573d0` (12) = `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel`; `157230` (11) = `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel`; `157060` (14) = `compositeBlendSingleLayerGPU_Multiply_kernel`; `156ea0` (13) = `compositeBlendSingleLayerGPU_DarkenAlpha_kernel`; `157580` (11) = `compositeGPU_kernel`. **5 fatbins embutidos no DLL** (magic `0xba55ed50`, PTX 8.7, sm_52): frame_rotate (`QuarterTurnKernel`), YUV→RGB (~50 kernels), compositor (15 kernels), `fastBlur_kernel`, `simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`. PTX parcialmente corrompido por registros binários intercalados; a matemática legível é `fma` + clamp 255 nos blends e divisão na vinheta — **o SASS exato exige `nvdisasm`/`cuobjdump`, ausentes na VM (pendência)**.
- **P65b — o `123c50` e o reconcile por dentro (RESOLVIDO):** `123c50` relido por inteiro (1.039 linhas) — **confirma a 50 sem correções**: limpa o mapa convertido (`7d0c0(sess+0x60)`), zera `*(u16*)(sess+0xe0)`, `bVar6` (sess+0x108==0 e kinds 5 e 3 presentes e habilitados — hashes FNV-1a `0x2d401a55eec16520` e `0xed202287f403d086`, confirmados em Python) e `bVar9` (bVar6 + chave 0xf presente via `128380(sess+0x130, 0xf)`); tabela entrada→interno: 0→22 (no-effect, blob default), 1→0 (se +0x108==0) e depois 2, 2→0 ou 13, 3→0 (se +0x108==0 e !bVar6), 4→1, **5→nada (break seco — VSR é pós-processo, não preset)**, 6→6, 7→5, **8 (CamEyecontact)→7**, 0xf→17 (só se !bVar9), 0x12→19, 0x14 (frame-gen)→só flags (+0xe1 habilitado, +0xe2, +0xe4/+0xe8 de +0x59/+0x2cc; se habilitado e +0xe2==0 chama `14dd90()` — !=0 → `"Frame generation unavailable; rejecting effect combination before output mode changes"` + retorno 2), default→`"Invalid Effect in JSON"` + retorno 6. Helpers: `1209d0` = find-or-insert (nó de 0x2d0 B), `128380` = find (FNV-1a), `7d0c0` = clear. Reconcile `126460`/`122460` já lido por inteiro na 65 (`decompiled_r65j.txt`, 1.588 linhas; §3.4 da 65).
- **P65c — o `134220`/`137880`/`1377c0` (RESOLVIDO):** `134220(timer+0x138)` = clear do vetor de `NvCVImage*` (entradas de 8 B) via `11d780` = **`NvCVImage_Destroy`** (wrapper lazy, cache `DAT_1802c44c8`; provado pelo disassembly em `0x180134240`–`0x180134248`). `137880(timer)` = limpeza completa: vetor timer+0x00 (entradas de 0x10, descritor em +8 via `11d6f0` + free), zera byte timer+0x1d8, limpa o bitset (+0x18/+0x30, com máscara na última word) e chama `1376b0(timer)` (vetor +0x1b0, entradas de 0x18, descritor em +8, flag byte em +0x10). `1377c0(timer)` = só byte +0x1d8 + bitset (reset leve do reconcile, call site `0x18012652d` no `126460`). `134290` = teardown do compositor: se ready (+0x1d0): mutexes +0x1e0/+0x230, sync da stream (`19e4f0`) se +0x1c8!=0, `"Deleting CUDA stream inside compositor"` (linha 131), `11de30` (NvVFX_CudaStreamDestroy), stream = 0, `11d6f0` em +0x38/+0x78/+0xb8/+0xf8, `134220(timer+0x138)`, `*(timer+0x158) = *(timer+0x150)`, `11d6f0(timer+0x168)`, `137880(timer)`, `*(timer+0x1a8) = 0`, byte +0x1d0 = 0, `"CUDA stream clear done"` (linha 149). Callers: `137880` ← `133b20` (construtor: vetor +0x00 com **4 entradas** de 0x10, bitset com 4 bits via `137990(timer+0x18, 4)`), `134290`, `137c10` (`0x1801387da`); `134220` ← `134290` e `137c10` (`0x18013831c`). Micro-pontos: campo +0x00 das entradas dos vetores +0x00 e +0x1b0; `137990` não lido.
- **P65d — o `33a40` e o `1052e0` (RESOLVIDO):** `33a40` = **`InitLocalProcessorOffline`**, entry da thread de fundo do `39f20` (via `12b50`): args (ctx, param_2, vetor de entradas 0x2c0, params de áudio, param_5, tem vídeo, tem áudio, timestamp ns). Relógio QPC (`1b4e88`/`1b4e6c`, ns). Vídeo: sem stream → `"...source has no video stream, skipping video processor init"`; com vídeo e byte ctx+0xf570==0 → `20e70` + `7e120(ctx+0x2668,...)` = initVideoProcessorOffline; erro → código em ctx+0xf58c (LOCK), `278c0(..., "initVideoProcessorOffline", código)`, byte ctx+0xf588=0, erro via `43280` (`"Media file processing - offline v..."`), limpa (`22260`, `23170`, `25080`) e retorna o código; sucesso → `"...video processor initialized with N effect(s)"` (N = (fim−início)/0x2c0). Sem efeitos de vídeo → `"...no video effects requested, bypassing offline video processor (decoded frames will be routed directly to encoder)"`. Áudio: sem stream → skip; byte ctx+0xf571!=0 → bypass; senão `20c50` + `7d390(ctx+0x2668,...)` = initAudioProcessorOffline — sucesso → `"...audio processor initialized"`, falha → `"...initAudioProcessorOffline failed: N -- audio will pass through unchanged"`, `7a670(ctx+0x2668)`, byte ctx+0xf571=1. Se byte ctx+0xf589==0 (não cancelado): `"...starting pipeline"`, `739f0(ctx+0x2660, *(ctx+0xf568))` = StartPipeline; falha → mesmo ritual com `"Media file processing - starting..."`; sucesso → `"Offline mode init time: Xms (videoInit=Yms audioInit=Zms startPipeline=Wms)"` e `"...pipeline started; wall-clock since ProcessMediaFile entry=Nms"`. Se cancelado → `"...cancel requested before StartPipeline -- rolling back"`, `278c0(..., "cancelled before StartPipeline", 0)`, byte ctx+0xf588=0. Epílogo sempre limpa e retorna 0. `1052e0` = wrapper lazy de **`cuMemsetD32Async`** (init-once thread-local + GetProcAddress, cache `DAT_1802c3398`, NULL → 500): `(dst, valor32, count, stream)`. **C128: o fill preto usa count = (pitch × h) >> 2, não (w×h)>>2 — corrige a 65 §3.1** (disassembly `mov 0x40(%rbx),%r8d; imul 0x3c(%rbx),%r8d; shr $0x2,%r8` em `0x180136c43` e `0x180137fd3`; +0x40 = pitch, +0x3c = h; RCX = pixels do descritor +0x38).
- **P65e — o `90f60` por dentro (RESOLVIDO):** `90f60(gpuInfo, code, *out)` retorna 1 (suportado) ou 0. **Triplas locais (chaves 7, 13, 14 — as três com as MESMAS 3 triplas): (0, 184, 400), (0, 272, 368), (0, 0, 432)** — provadas pelo disassembly (`xor %edi,%edi` em `0x180090fa6`; imediatos `0xb8`/`0x190`/`0x110`/`0x170`/`0x1b0`). **Arch = id de arquitetura NvAPI/NV2080 deslocado (gen<<4):** 0x160 = Turing, 0x170 = Ampere, 0x190 = Ada, 0x1B0 = Blackwell (Hopper 0x180 não aparece; confirmado por complemento — nova-core: Turing=0x16, Ampere=0x17, Ada=0x19). Triplas lidas: (0, 184 TC, Ada), (0, 272 TC, Ampere), (0, 0 TC, Blackwell); Turing não tem tripla → passa. Flags: +0xbe18 = "info da GPU carregada", +0xbe19 = (tensorCores!=0 E arch >= 0x160 Turing). `87d60(gpuInfo)`: se +0xbe18==0 chama `1063d0(deviceIndex +0xbdb0, &+0xbdb4, &+0xbdc8)`; falha → `"Unable to read GPU information for device N"` (linha 3334, nível 1) + 0; senão +0xbe19 = (tc!=0 && arch>=0x160), +0xbe18 = 1, `"Detected GPU arch: A | Number of tensor cores: T"` (linha 3342). `1063d0`: `104ce0(0)` init CUDA; `1049e0(&count)` (log com `"comupte capability"` [sic]); `104910(..., 0x21,...)` PCI bus ID, `104910(..., 0x22,...)` PCI device ID; `19a380` enumera GPUs NvAPI (`"Total GPU found on the system = N"`); casa por (busId, deviceId) via `19a520`/`19a5f0`; `*param_2 = 0x20010; 19a450(gpu, param_2)` = info de arquitetura (arch em +0xbdb8), `*param_3 = 0x20050; 19a790(gpu, param_3)` = info da GPU (tensorCores em +0xbddc); erros: `"Failed to get the GPU architecture info."`, `"Failed to get the GPU info."`, `"No Nvidia GPU found."`, `"Error to find the Nvidia GPUs on the system."`, `"Error in CUDA init. Error = "`. Caminho global: achando o código, `*out` = entrada[4]; +0xbe18==0 → 0; arch < entrada[5] OU tc < entrada[7] → 0; senão 1 + `"GPU constraint check | effect=<entrada[2]> arch=<arch> tensorCores=<tc> recommended=<bool>"` (linha 3403). Não achando: +0xbe19==0 → `"No Tensor core GPU found!"` (linha 3423, nível 1) e **retorna 1 (permite!)** — só log, sem zerar (disassembly `jmp 0x1800917b5`). Senão vai ao mapa local. **C129: a tabela global É recuperável estaticamente — exatamente 2 entradas, construídas de literais na pilha no inicializador estático `1250` (`0x180001250..0x180001315`, malloc 0x40, cópia via `1df10e`, destrutor atexit `226df0`): VSR {code 0x14, effect 0x1000, out 3, minArch 0x170 Ampere, [6]=30, minTC 0} e frame-gen {code 0x15, effect 0x2000, out 3, minArch 0x190 Ada, [6]=40, minTC 0} — refuta a 65 §6.3.** O dword em offset 4 de cada entrada nunca é escrito (lixo de pilha) nem lido; o campo [6] (30/40) é escrito mas nunca lido pelo `90f60`; o [7] lido como minTC é 0 nos dois — o portão de tensor cores está desligado para VSR/frame-gen, só a arch barra (hipótese não provada: se [6] era o minTC pretendido, o código lê o campo errado). `87b20(gpuInfoPtr, code, enabled)`: helper de notificação — out = {0,0,0,0} com out[1] = 1 se code==0x14, 2 se code==0x15, senão 0; chama `90f60`; se 0 → `"Action required: <out[0]>"` (linha 1179); callback em gpuInfo+0x7d50 nulo → `"Skipping recommended GPU notification because callback is null"` (linha 1184, nível 1); senão callback(0xe, 0, out, 0x10); se out[0]==3 → retorno `0xffffe2a6` (-7902). `92bc0(obj, deviceIndex)` = "Initial GPU support check": zera o struct de info da GPU (+0xbdb0..+0xbe19), chama `87d60(obj)`, itera TODA a tabela global chamando `90f60` por código; se 0 → anexa registro de 0x18 B à lista em obj+0x7d20 {effectId, out, minArch, qword [6]|[7]} e loga `"Initial GPU support check | effect=<id> supported=false action=<out>"` (linha 3360). Callers ao vivo do `90f60`: `88c80` (códigos 7 e 1/2/r12d — mesmo padrão "Action required" + callback + out==3 → `0xffffe2a6`, com log de erro 0x8d1), `92bc0` (todos os códigos globais), `39f20` (0x14/0x15 via thunk). `90460` = crescimento de vetor de triplas de 12 B.

**Correções posteriores (rodada 67): C131, C132, C133** — C131: o segundo call site do `90f60` no `88c80` passa o próprio código do efeito, restrito a {13,14,20,21} quando habilitado — a leitura acima ("códigos 7 e 1/2/r12d") confundia os valores de out[1] (1 = VSR, 2 = frame-gen) com o código. C132: o `88370` não é um "portão global" — é um find-or-insert numa árvore rubro-negra (`std::_Tree`, nó de 0x28 B, chave int +0x1c, valor int +0x20) que mapeia tipo de efeito → int, global em `DAT_1802c2ce0`. C133: o retorno do `88370` decide o caminho do `88c80` — 0 = primeiro switch (aplica agora), 1 (árvore vazia) = segunda metade (in-flight + `87ec0` + segundo switch), outro = retorno −1. Ver `## RODADA 67`.
- **P65f — o caso 0xf do `39f20` (RESOLVIDO):** caso 0xf = **CamVignette (vinheta)**, identidade já conhecida da 45 (15=`CamVignette` → nó interno 17 = `NvMaxine_EFFECT_VIGNETTE`); agora lido o corpo: params de 0x10 B (ponteiro em request+8, tamanho em +0x10 deve ser 0x10). Float strength `*params` clampado a [0, 1.0f] (`fVar7` = 1.0f em `DAT_180232038`, provado por RVA) e **quantizado para 3 casas: round(x × 1000) / 1000** (`dVar8` = 1000.0 em `DAT_180232058`, provado por RVA) → param nomeado `"strength"` (0x6874676e65727473). Bool `*(params+4)` → param nomeado `"faceTracking"` (string em `0x18022bc60`). Depois vai ao tail comum (`LAB_18003b89d`, insert). A mesma quantização (round(x*1000)/1000) aparece nos outros cases de float do `39f20` (relight: rotation/vfov/intensity/specular). No `123c50`, o caso 0xf só insere o nó 17 se !bVar9.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C128 (o count do fill preto do `1052e0` é (pitch × h) >> 2, não (w × h) >> 2 — corrige a 65 §3.1); C129 (a tabela global do `90f60` é recuperável estaticamente — 2 entradas, VSR/Ampere e frame-gen/Ada, out 3, minTC 0 — refuta a 65 §6.3).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 67:** P66a (o SASS dos kernels do compositor — a fórmula exata por pixel; precisa de `nvdisasm`/`cuobjdump` ou outra forma de ler o cubin); P66b (os slots 7/8/9 da vtable do FG — `00fec0`, `128680`); P66c (o `137990` — init do bitset — e a identidade das entradas +0x00 dos vetores timer+0x00 e +0x1b0); P66d (o `88c80` por inteiro — o aplicador ao vivo); P66e (o campo [6] (30/40) da tabela global e o ciclo de vida dela — `1df10e`/`1b31f4`/`226df0`); P66f (o `14dd90` — o cheque de frame-gen do case 20 do `123c50`); P66g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 361–375 (§5 do MAPEAMENTO) / 347–361 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (375 = 361 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA66.md`.**

## RODADA 67 (2026-12-05)

**P66a — o SASS dos kernels do compositor (RESOLVIDO):** `nvdisasm`/`cuobjdump` obtidos do pacote Debian `nvidia-cuda-toolkit` 12.0.140 (85,8 MB; só os dois binários extraídos, sem instalar nada; o wheel pip `nvidia-cuda-nvcc-cu12` só tem o `ptxas`). As 15 fórmulas por pixel do compositor decodificadas do SASS (`~/.cache/bc67/sass/composite.sass`, 1.427 linhas), mais a vinheta (`vignette.sass`, 285 linhas) e o fastBlur (`fastblur.sass`, 491 linhas). A constante central é **K = `0x3B808080` = 65793/16777216, exatamente 1 ULP abaixo de float32(1/255)** — provado pelo imediato `FFMA` com `c[0x2][0x0]` e pelo despejo das seções `.nv.constant2` do cubin (offsets 0x50c4, 0x524c, 0x53d8, 0x5554, 0x56d8, 0x5854, 0x59d8, 0x5b70, 0x5d0c). **Verificação exaustiva em Python (todos os produtos 0..65025):** `trunc(fl32(prod)·fl32(K)) == floor(prod/255)` exceto nos 255 múltiplos não-nulos de 255 (1 a menos). Fórmulas: `blendSingleLayerGPU_DarkenAlpha` (9 params) `out[c] = trunc(in[c]·mask/255)`, alfa 0xFF se bpp == 4; `blendSingleLayerGPU_Multiply` (10) igual mas máscara por canal e maskBpp morto; `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha` (11) `t = trunc(s1[c]·s2·K + 0,5) & 0xFF`, `out[c] = trunc(t·mask/255)`, alfa = `min(s2, 255−mask)`; `..._Multiply` (12) igual com máscara por canal, alfa = s2; `compositeBlendSingleLayerGPU_DarkenAlpha` (13) lerp `t_c = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5) & 0xFF`, `out[c] = trunc(t_c·mask/255)`; `..._Multiply` (14) mesmo lerp com stride = maskBpp (param vivo); `compositeOverZeroGPU_setAlphaMaskGPU` (9) `out[c] = trunc(s1[c]·s2·K + 0,5)`, alfa = s2; `compositeOverConstantGPU_setAlphaMaskGPU` (12) lerp para a constante C, alfa = s2; `compositeOverZeroGPU` (9) e `compositeOverConstantGPU` (12) iguais mas **alfa 0xFF** (C136); `compositeGPU_kernel` (11) `out[c] = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5)`, sem `& 0xFF`, sem máscara. **A leitura "clamp 255" da 66 está refutada:** não há instrução de clamp no SASS — o valor é limitado por construção (lerp). **C135: o `straightToPremultipliedColor` usa −K (`0xbb808080`, seção `.nv.constant2` em 0x4c60)** — `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)`; a máscara é uma transparência (0 = opaco); com `alfa = 255−a`: `out[c] = trunc(cor[c]·alfa/255)`, `out[3] = alfa`. O `premultipliedToStraightColor` usa `.nv.constant2` = [`0x01ffffff`, `−1.0f`, `−0.0f`] e divide por `MUFU.RCP` + Newton: `out[c] = premult[c]·255/alfa`. `setAlphaValue_kernel` só escreve o alfa; `setAlphaMask_kernel` copia `mask[x]` para o alfa. **Vinheta** (`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`, 12 params: out*, stride, h, w, S, cx, cy, A, B, C, D, E; `.nv.constant2` = [1.0f, +INF, −0.0f]): escreve uma **máscara de 1 byte/px** — `v = dx²/A + dy²/B < 1` → 0xFF; `v ≥ 1` e `u = dx²/C + dy²/D ≥ 1` → `trunc((1−S)·255)`; na faixa → `t = (u−E)/(1−E)`, `trunc((1−S·t)·255)`. Micro-pendência: o 2º param do mangling é `uchar` ('h'), mas o SASS usa o slot `c[0x0][0x148]` como stride de linha. **FastBlur** (`fastBlur_kernel`, 11 params): 1-D separável com pesos float — `out[x] = trunc(Σᵢ w[i]·in[x+i−centro])`, centro `(raio−1)·0,5`, laço desenrolado por 4, clamp nas bordas.

**P66b — os slots 7/8/9 da vtable do FG (RESOLVIDO):** vtable em `0x180244bb8` lida do arquivo — slots 7/8 = `0x18000fec0` (`xor eax,eax; ret`, retorna sempre 0), slot 9 = `0x180128680` (`NvCVImage_Free` da imagem em nó+0x70, retorna sempre 0). Slots 10/13/14 não eram ângulo desta rodada.

**P66c — o `137990` e as entradas +0x00 dos vetores do timer (RESOLVIDO, com 1 pendência):** `137990(bitset*, count, bool)` = setter de faixa estilo `std::vector<bool>` (palavras de 32 bits, cresce via `4d2f0`, encolhe via `135c40`); o construtor `133b20` chama `137990(timer+0x18, 4, 0)` — o bitset nasce com 4 bits zerados. **Vetor +0x1b0 RESOLVIDO (C137):** entradas de 0x18 = {kind int +0x00 (0/2/7), descritor +0x08, flag byte +0x10, extra int +0x14} — provado pelo `137460` (preenche, a partir de entradas de 0x14; kind 7 exige format 2 e compType 1; descritor via `11d440` com memSpace=1) e pelo `134470` (só processa kind 2/7 com flag != 0); +0x04 e +0x11..0x13 são padding. **Vetor timer+0x00 PARCIAL (C138):** 4 entradas de 0x10 {qword +0x00, descritor +0x08}; o construtor preenche as 4 com {0,0} (`xor %esi,%esi` em `0x180133b37`); o +0x00 nunca é escrito com outro valor nas funções examinadas (provável campo reservado/morto); o escritor de um descritor não-nulo em +0x08 não foi localizado — pendência (P67c). O `134470` lê os descritores das entradas 0–2 (fallback `timer+0x1a8` se o da entrada 1 é 0); `137880`/`134220` os liberam.

**P66d — o `88c80` por inteiro (RESOLVIDO):** `0x180088c80..0x18008d055`, 36 call sites, decompile completo em `decompiled_r67c.txt` (3.544 linhas). Portão de tipo: `*(msg+4) > 0x19` → −47. **C132/C133: o `88370` é um find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó 0x28 B, chave +0x1c, valor +0x20, `_Isnil` +0x19), global `DAT_1802c2ce0`, construída pelo inicializador estático `86470` e destruída pelo `226c50` (atexit); retorno 0 → primeiro switch, 1 (árvore vazia) → segunda metade, outro → −1 (`0x18008cf96`). Portão de bits `8d060`. **Primeiro switch:** 0/1/2 → `caseD_0` (`8f150(sessão, msg, 1)`, contadores `+0xbc58`/`+0xbc54`); 3/4/5/7 → `7fc50` + `8f150(sessão, msg, 0)` (tipo 7 habilitando passa pelo `90f60` com código 7; falha → "Action required: " + callback + out==3 → −0x1d5a; contadores `+0xbc58`/`+0xbc50`); 8/9/0xb/0xc/0xd/0xe/0xf/0x11/0x12/0x14/0x15 → `86ea0` + `8f610` (**C131:** tipos {13,14,20,21} habilitando passam pelo `90f60` com **o próprio código do efeito**, out[1] = 1 se 0x14, 2 se 0x15); default → `caseD_6`. **Trava in-flight:** byte em `sessão + tipo*0x268`; segunda mudança em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591) e guarda a msg em `+0x138`. `87ec0` varre os 26 tipos via `88290` (3 = ok, senão −901). **Segundo switch** (slots em `sessão+8+tipo*0x268`): 0/1/2 → `8f100` + contador `+0xbc60` sob mutex `+0xbcb8`; 3/4/5/7 → `8f100` + `90d20`/`90830`; 6 → `577a0` + `90830`/`90d20`; 8/9/0xa/0xc/0xd/0xe/0xf → log `"[CLDCFG] Update video effect secure "` + `86ea0`/`873a0` + `90880` se desligando; 0x10/0x18 → `90880`/`90d70`; 0x16 → só `577a0`; 0x17 → escreve a config "secure" (`+0xe78` = enabled, `+0xe7c` = 6, `+0xe80` = 1, `87440`, `+0xf6a`/`+0xf6b` de `msg[0xf2]`/`msg[0xf3]`, `+0xf70` de `msg+0xf8`); **default (0xb, 0x11, 0x12, 0x14, 0x15, 0x13, 0x19) → −0x28 (−40)**. Epílogo (`LAB_18008ce99`): zera o in-flight, destrói a msg (`874a0`), `23c40(msg+0x70)`, retorna iVar7. Contagem de chamadas: `876c0` ×48, `23c40` ×29, `577a0` ×10, `873a0` ×7, `7fc50` ×6, `86ea0` ×4, `8f100` ×4, `8d060` ×4, `90d70` ×4, `90880` ×5, `90f60` ×2, `8f150` ×2, `8f610` ×1, `87ec0` ×1, `874a0` ×1, `87440` ×1, `88370` ×1, auto-recursão `88c80` ×2. Estruturas: estados em `sessão+0x7d60+tipo*0x268`, requisições em `sessão+tipo*0x268` (in-flight +0x00, config atual +0x08, config anterior +0x138, tudo 0x12c B por config).

**P66e — o campo [6] (30/40) e o ciclo de vida da tabela global (RESOLVIDO):** **C130: o `1df10e` é o thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61) — corrige a 66 ("memcpy"); prova: call em `0x1800012ea` → `0x1801df10e`, bytes `ff 25 e4 a5 04 00`, slot IAT `0x1802296f8`. `1b31f4` = adaptador `atexit` (0 no sucesso, −1 na falha); `226df0` = destrutor da tabela global registrado via `atexit` (free via `1b2e84`, zera begin/end/cap `DAT_1802c2d28`/`30`/`38`); `1250` confirma os literais (VSR {0x14, 0x1000, 3, 0x170, 0x1e}, frame-gen {0x15, 0x2000, 3, 0x190, 0x28}, malloc 0x40, memmove, `atexit(226df0)`); `1b2e48` = malloc, `1b2e84` = free. **O campo [6] não tem nenhum outro leitor no Core** — só o `90f60` (lê [5] e [7]), o `92bc0` (copia o qword [6]|[7] para o registro de não-suportados em `obj+0x7d20`), o `1250` e o `226df0`. A hipótese de bug latente (minTC gravado como qword, lido só o dword alto = 0) continua não provada, mas consistente.

**P66f — o `14dd90` e os wrappers NvVFX (RESOLVIDO):** `14dd90()` = double-checked locking (flag `DAT_1802c49f0` + mutex `DAT_1802c49a0`, QPC em ns); **sucesso cacheado para sempre, falha NÃO cacheada**; `11dce0("VideoFrameGeneration", &local_78)` e, se handle != 0, `11df80(handle)`; retorno 0 / −12 / status NvCV; logs `"Frame generation availability probe succeeded | elapsedMs="` (linha 54) e `"Frame generation availability probe failed with NvCV status "` (linha 56). **C134: `11dce0`/`11df80` são os wrappers lazy de CreateEffect/DestroyEffect** (init-once `1b39a4`/`1b3944` + ponteiros cacheados `DAT_1802c4508`/`DAT_1802c4518`, estados `DAT_1802c4510`/`DAT_1802c4520`; nulo → −11 / retorno silencioso; tail-jump para o ponteiro); o `11df80` recebe o handle (o Ghidra mostra 0 args — artefato; o disassembly em `0x18014de4d` prova `mov 0x20(%rsp),%rcx`). Call sites do `11dce0`: `0x18014de46` (`14dd90`), `0x180150b3f` (`150ae0`, create do FG), `0x180158283` (com `"GreenScreen"`); strings em `.rdata`: `0x180244c30` = `"VideoFrameGeneration"`, `0x180244b80` = `"GreenScreen"`. O probe é criar + destruir imediatamente — disponibilidade pura.

**P3 — sem fonte nova.** Nada feito.

**OTA offline — não executado.** Sem decisão do Tonny.

**Correções desta rodada:** C130 (`1df10e` é o thunk do `memmove` — corrige a 66); C131 (o 2º call site do `90f60` passa o próprio código do efeito ∈ {13,14,20,21} — corrige a 66); C132 (o `88370` é um find-or-insert numa árvore rubro-negra, não um portão — refuta a 55); C133 (o retorno do `88370` decide o caminho do `88c80`: 0 = primeiro switch, 1 = segunda metade, outro = −1); C134 (`11dce0`/`11df80` são os wrappers lazy de Create/DestroyEffect; o `11df80` recebe o handle); C135 (o `straightToPremultipliedColor` usa −K — a máscara é uma transparência); C136 (as variantes plain do `compositeOverZero`/`compositeOverConstant` escrevem alfa 0xFF, só as setAlphaMask escrevem alfa = s2); C137 (as entradas do vetor +0x1b0 são {kind, descritor, flag, extra}); C138 (o vetor timer+0x00 nasce com 4 entradas {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 68:** P67a (o `91840` — a função de 0xcc4 B chamada pelo `7fc50` com a árvore — e quem escreve valores não-nulos nos nós da árvore de tipos, o `88470` e o populador `2dab0`); P67b (os lançadores da vinheta e do fastBlur: o 2º param `uchar` da vinheta vs o stride de linha, e a origem do array de pesos float + os 3 uints do fastBlur); P67c (o escritor de um descritor não-nulo no vetor timer+0x00); P67d (os helpers do segundo switch do `88c80` por dentro — `90d70`, `90880`, `90d20`, `90830` — e o `87ec0`/`74ba0`/`74030`); P67e (os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro); P67f (os casos-limite da divisão do `premultipliedToStraightColor` e a sequência exata de saturação float→uint; os slots 10/13/14 da vtable do FG); P67g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 376–390 (§5 do MAPEAMENTO) / 362–376 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (390 = 376 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA67.md`.**

## RODADA 68 (2026-12-05)

- **P67a — o `91840`, o `88470` e o populador `2dab0` (RESOLVIDO, com 1 correção à 67):** o `91840` (`0x180091840..0x180092b04`, 0x12c4 B) é o **carregador do `global_config.json`**: caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json` (+ o caminho `global_config.bin`), parse JSON (nlohmann), chave `"effect_processor_type"`, popula 3 mapas no struct global `DAT_1802c2ce0` (árvores em +0x28/+0x38 de strings, árvore 1 em +0x08 int→int, árvore 2 em +0x18 u64→int; guardas `0x38e38e38e38e38e` e `0x666666666666666` são max-size do MSVC). **C139: a 67 errou o chamador e o tamanho** — único call site `0x180086453`, dentro do **construtor da sessão `7fce0`** (`0x18007fce0..0x180086462`, ~0xbe1a B; sentinelas 0xffffffff em +0x130/+0x260/+0x398/+0x4c8/+0x600 e +0xb848/+0xb978/+0xbab0/+0xbbe0; mutexes +0xbc68/+0xbcb8/+0xbd10/+0xbd60; único call site em `0x18001f6e7`, dentro do `1f0a0` — o mesmo da C93), e NÃO do `7fc50` (copy-assign de msg, 8 B + 4×0x130 B = 0x4c8 B). O `88370` confirmado por disassembly (árvore vazia → 1 sem inserir; achou → valor em +0x20; não achou → malloc 0x28, chave +0x1c, **valor = 0**, insert, retorna 0). O `88470(tree, keys[], count)` aloca `4×count` bytes e, por chave, busca na árvore 2 (se achou → `88370(tree1, valor)`; se não achou → log `"The processor type of the effect: <key> is not declared in the config. Setting default processor type | "` e out[i] = 1). O `2dab0(obj, out)` (0x50 B): out nulo → −41; senão out = {`*(obj+0x31f0)` chaves, `*(obj+0x31f8)` count, `88470(...)`}; único chamador via tail-jump em `0x180059362`, no despachante `592b0` (switch de dois níveis, chave [27,85], 11 blocos; **chave 48 → `2dab0`**; `592b0` tem 11 call sites, todos na `92f0`). **Ninguém escreve valor não-nulo nos nós da árvore de tipos:** todos os inserts escrevem 0; o insert da árvore 1 pelo `91840` usa como valor o conteúdo da árvore 4, que é **memória malloc não-inicializada, nunca escrita** (`906c0` não zera) — o caminho "outro → −1" do `88c80` (C133) é, na prática, morto/indefinido.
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

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA68.md`.**

## RODADA 69 (2026-12-05)

- **P68a — o escritor do vetor timer+0x00 (RESOLVIDO, com 1 correção à 67):** o escritor é o **`135e30(timer, lista)`** (`0x180135e30..0x18013690c`), chamado **uma só vez, pelo reconcile `126460`** (call em `0x180126a8d`). Por nó de uma `std::list` (kind em `+0x18`, desc devolvido em `+0x20`): guarda timer não pronto (+0x1d0 == 0) → 2; kind > 3 → log `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` (base `0x1802473a7`) + 1; senão desc = `*(begin + kind*0x10 + 8)` — se vazio ou sem pixels, aloca desc novo (malloc 0x40 + `11d440` com zeros), **escreve o kind em entry+0x00 e o desc em entry+0x08**, depois `11d440(desc, w, h, formato, 1, 0, 1, 1)` com w/h do desc em timer+0x38 e **formato = 2 (NVCV_A) se kind 0, 5 (NVCV_BGR) se kind 1–3** (U8, chunky, GPU, alinhamento 1; falha → `"Failed to initialize GPU memory for output layer <kind>"` + 2); seta o bit do kind no bitset (timer+0x18: `|= 1 << (kind & 0x1f)`). Retorna 0 em sucesso. **C146: o +0x00 do vetor NÃO é morto — o `135e30` escreve o kind ali (corrige a 67, C138).** O `136910(timer, dims)` inicializa os 4 descs próprios (+0x38/+0x78/+0xb8/+0xf8, BGRA/7, fill preto `0xff000000` com count = (pitch×h)>>2 no +0x38 via `1052e0`) e cria a stream (`11dd90`); chamadores `126460` ×2 e `137c10`. O `137c10(timer, dims)` é o **retarget do compositor**: dims inválidas (w==0 ou h==0) → log `"Compositor retarget rejected invalid dimensions "` + **0x14 (20)**; se não pronto/sem stream → `136910`; senão realoca os descs próprios, limpa o vetor +0x138 (`134220`) e **chama `137880` (libera o vetor timer+0x00)** — o próximo reconcile o recria via `135e30`. O `126460(sessão, bool)` (reconcile fresh, 1.238 linhas): QPC no início; timer = `125b70()`; se +0x108==0 → `136910` + `1377c0`; `123c50`; monta a lista de camadas + o vetor de entradas de 5 qwords (`{7, …, 2, 1, 0x11}`); `135e30`; `137460` (preenche +0x1b0) ou `1376b0` (limpa); `134a90`. Chamadores do `126460` (3): `122460`, `126390`, `128fb0` (offline). **C144: o `13d790` é o segundo construtor do FaceTrack (o do caminho offline, via `13fc00` ← `128fb0`), não "o construtor do 'Upscale'" (corrige a 49)** — `121610(param_1,"NvMaxine_FACE_TRACK")` + vtable FaceTrack; o "'Upscale'" é o sub-objeto em +0x4c8 (nome `"Upscale"` em `0x180247630`); os 7× `11d440` são descs dos sub-objetos +0x170 (FaceBoxDetection)/+0x350 (Resize)/+0x4c8 (Upscale) e do nó (+0x750/+0x790). O `13cb20` é o **slot 11 da vtable do Relighting** (`NvMaxine_EFFECT_STUDIO_RELIGHTING`, base `0x1802479d0`): copia um desc para +0xb0..+0xec sob o mutex +0x2a8 (ou zera se nulo), limpa o flag +0x260. O `13ed00` é um inicializador de struct de ~0x148 B (2 descs em +0x20/+0x60, int 22 em +0x144), chamado de `13fc00`/`141e80`/`142390`.
- **P68b — os helpers do resolvedor de ordem (RESOLVIDO):** `23060(vec)` = free do vetor (begin/end/cap = 0). `746b0(ctx, vec, flag)` = "algum valor na faixa do flag?" — 1→[2, 0x2000], 2→[0x4000, 0x10000], 3→[0x20000, 0x40000], 4→[0x80000, 0x200000], 5→[0x400000, 0x1000000]; 1/0. `747d0(ctx, vec, bit)` = "o valor exato `bit` está no vetor?"; 1/0. `73ec0()` = getter do singleton de contexto `DAT_1802c2ca8` (`_Init_thread_header(&DAT_1802c2cd8)` + `atexit(226b40)`, TLS offset 0xa000). Os três helpers **consomem o vetor** (liberam sempre) e o ctx (param_1) **não é usado** por eles. Com isso a cadeia do `74030` fica legível por inteiro (portões `747d0` por bit exato na ordem 0x20, 0x10, 4, 8, 0x10, 8, 0x200, 4, 0x200000, 0x10000, 0x4000, 0x8000, 4, 0x200, 8, 0x200, 8, 0x200, 4, 0x400, 4, 8, 0x10, 0x20, 2; retorno 3 = passo completo, 1 = saída antecipada; `87ec0` mapeia 3→0, resto→−901).
- **P68c — o construtor do blur, os pesos gaussianos e o set-params da vinheta (RESOLVIDO, com 3 correções):** o construtor do nó de BG blur é o **`1397b0`** (45 linhas): `121610(param_1,"NvMaxine_NPP_BLUR")`, vtable `NvMaxineBlur` (`0x180247520`), **sigma default 10.0f (+0x130)**, +0x134 = 0.5f, **pesos +0x138 = NULL**, +0x140 = 0, 6 descs zerados (+0x148/+0x188/+0x1c8/+0x208/+0x248/+0x288) e sub-objeto Resize em +0x2c8 (vtable `0x180247488`). O set-params do blur (`13cc50`, slot 3): strength −1.0 (sentinela) → +0x134 = 0.5 e sigma fica 10.0; senão **sigma = clamp(strength, 0, 1)·14 + 1** e +0x134 = strength; invalida (+0x10 = 0) — confirma a 32. Os pesos são construídos sob demanda pelo **`15b4d0(nó, sigma)`** no primeiro quadro: **N = 2·(int)(ceilf(σ)+0.5)+1** taps; **σ_eff = 0.3·(round−1)+0.8**; **w[i] = exp(−0.5·(i/σ_eff)²)/(σ_eff·2π)**, normalizado para soma 1 (`divpd` de 8 em 8 + cauda); **cudaMalloc em +0x138 (ponteiro de DEVICE) + cudaMemcpy H2D** (`19dd30`/`19de90`); o array de host é liberado. **C145: +0x138 é um ponteiro de device, não um float* de host (corrige a 68).** O runner `15bbd0` (767 linhas): guardas −6/−3/−16; lazy-init aloca os descs de trabalho **downscaled (h' = 180, w' = w·180.0/h)** e os transpostos (+0x1c8/+0x208), e os temps de tamanho cheio +0x148/+0x188 (BGRA/7) quando o flag do Resize (+0x440) está ligado; **C143: o −12 é pesos == NULL** (`xor %esi,%esi` em `0x18015bc5b` antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1`; o `15bbd0` tem um só argumento — corrige a 68); **C147: o kernelSize usa ceilf(σ), não round(|σ|)** — `N = 2·(int)(ceilf(σ)+0.5)+1` (corrige a 68; σ=8.3 → N=19, não 17); dois caminhos (+0x440==0: `171f60` direto; !=0: `156660` + `171f60` + `156540`); o nome de exibição do blur é **"Alpha mask aware blur"** (`0x1802496b0`). O set-params da vinheta (`13cd50`, slot 3; não está no `.pdata`): +0x2c→+0x314 (default **0.6625f**), +0x30→+0x318 strength (default 1.0f), +0x34→+0x31c (default 0.75f), +0x38 byte→+0x310 faceTracking; sentinela −1.0f em todos; invalida (+0x10 = 0); a fábrica `13bbc0` já inicializa os mesmos defaults. A vtable dos nós por slot: 0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = corpo do destrutor/limpeza, 6 = execute, 9 = reset, 10 = `11030`; o slot 2 (`15b9c0` blur / `16a070` vinheta) copia o struct de stream de 48 B (+0x448 / +0x328) e mapeia erro CUDA **2→−1002, 0x65→−1003, resto→−1999**. O executor do Resize é o `15a790` (slot 6 da vtable `0x180247488`): ROIs inválidas → −8, ROIs customizadas → log `"Specifying custom ROIs is currently unsupported when maintaining aspect ratio"` + −2, dims iguais → `11d9d0`, senão NPP resize por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`); os `movss` em +0x130/+0x138 dele são os fatores de escala do resize, não do blur.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C143 (o −12 do `15bbd0` é pesos == NULL — corrige a 68); C144 (o `13d790` é o construtor do FaceTrack offline — corrige a 49); C145 (o +0x138 é um ponteiro de device — corrige a 68); C146 (o +0x00 do vetor timer+0x00 é o kind, não morto — corrige a 67, C138); C147 (o kernelSize usa ceilf(σ) — corrige a 68).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 70:** P69a (o +0x314 da vinheta: o que regula, e quem o alimenta a partir do JSON); P69b (o struct de params da vinheta: do case 0xf do `39f20` ao slot 3); P69c (os helpers `156660`/`156540` do runner do blur por dentro); P69d (os wrappers NvVFX pequenos: pares estado/cache restantes, o loader `11c6c0`, o `1b3a0c`, o import `0x180229e70`); P69e (fechar a tensão C128: +0x38 do descritor é `bufferBytes`); P69f (o `13ed00`: o que é o struct de 0x148 B e o int 22 em +0x144); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 406–420 (§5 do MAPEAMENTO) / 392–406 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (420 = 406 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA69.md`.**

## RODADA 70 (2026-12-05)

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

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`.**

## RODADA 71 (2026-12-05)

- **P70a — o call site do slot 11 do blur com o desc da máscara (RESOLVIDO: é o `14d110`, o rewire do grafo — os 5 sites `0xb0000` eram áudio):** as 5 funções `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200` são **áudio** (`[AUDCAP]`/`[AUDREN]`/`[AUDUTL]`): captura, push de render, init do dispositivo de playback, destroy. Todas chamam o slot 11 do objeto devolvido por **`09d460()`** — um singleton de registro de plugin-event (ver abaixo) — com um struct de evento de 0x20 B cujo 1º int é o código: **7** (captura, com a contagem de `b0e90`), **6** (push de render, com o delta de amostras), **0** (dispositivo criado, `b44a0`), **1** (dispositivo destruído, `b5200`). O 2º arg é `*(singleton+0x60)` (o contexto do callback). O `b44a0` também chama `09de10` com o struct {1, 8, ptr} — o outro sink (enfileirado). Nenhuma toca um nó blur, um desc de máscara ou o grafo — **a pendência da 70 estava no lugar errado: o padrão `mov 0x58(%rax),%r8/%rdi` é o callback de plugin-event, não a vtable de nó**. Censo completo do slot 11 no Core — **10 sites diretos `call *0x58(%reg)`** (a 70 só tinha procurado o `%rax`): `0x18004a233` (telemetria `49570`), `0x18009eef6` (áudio `9edd0`, `NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`), `0x1800d24be` (muxer `d0060` `[MDFLIO]`, Finalize — sem args; erro → `"mux: Finalize failed after ..."`, ok → `"mux: Finalize ok in ..."`), `0x1800dd99a` (streambuf `dd8f0`, xsputn-like, 4 args), `0x1800e3f9e` e `0x1800e5ba2` (media writers `e3e40`/`e5b30`, tag `0x7001000d`), **`0x18014d8c8` (`14d110`, slot 11 do GreenScreen — máscara do Relighting), `0x18014d962` (`14d110`, slot 11 do Blur — máscara, após GreenScreen), `0x18014da0a` (`14d110`, slot 11 do Blur — máscara, após Relighting)**, `0x180186258` (`186150` `[AUDACP]`, thread de captura, Stop sem args). Cada um é seguido, no `14d110`, por um `call *0x60(%rax)` (slot 12, com 1) em `0x18014d922`, `0x18014d9bc`, `0x18014da15` (e um 4º slot-12 isolado em `0x18014da72`). **C152 (estende a 70): o censo completo do slot 11 tem 10 sites diretos + os 5 via `mov` do áudio + 1 via campo global (`a7620`, código 2 = NVVAD init com o tempo de init em ms); só os 3 do `14d110` são o slot 11 de nó com desc de máscara.**
- **O singleton `09d460` (registro de plugin-event, dois sinks, nunca registrado pelo Core):** `0x18009d460..0x18009d4f7` retorna `&DAT_1802c2e60`, init-once (`_Init_thread_header(&DAT_1802c2ec8)`, TLS offset 0xa000, `atexit(226f20)`): mutex in-situ em +0x00 (tipo 2) e os três campos +0x50/+0x58/+0x60 **zerados no init** (3 stores em `0x18009d4c8–0x18009d4d6`). O 2º singleton `09d350()` retorna `&DAT_1802c2ed0`: `+0x00 = 1.0f` (`DAT_180232038`), lista circular em +0x08 (malloc 0x20 auto-apontado), +0x30 = 7, +0x38 = 8, registro via `4b230` — o singleton de áudio/plugin passado a `acd80`. **Sink 1 (+0x50), enfileirado:** `09de10(singleton, evento)`: trava o mutex, loga `"[AUDUTL] PluginEventCallback: Sending EVENT: <nome via a9e40(evento[1])>"` e, se `+0x50 != 0`, chama `09dd40(+0x50, &evento)`. O `09dd40` empilha o evento (nó de 0x28 B: {prev, next, 4 ints, ptr}) na lista em `+0x60` (count em +0x68, mutex em +0x70) e sinaliza via `1baeb8`. O evento tem 0x18 B: {int código, int subcódigo, int, int, void* dado}. **Sink 2 (+0x58), direto:** `(*+0x58)(&evento, *+0x60)`. **C159: os dois callbacks nunca recebem valor não-nulo dentro do Core — as únicas escritas a `DAT_1802c2eb0/2c2eb8/2c2ec0` são os zeramentos do init (em `9d460` e no ramo inline em `a7620`, onde o `mov %r14,...` guarda r14 == 0).** Na prática do Core, os 6 call sites do +0x58 e o `9de10` são no-ops guardados (`if (+0x58 != 0)` / `if (+0x50 != 0)`) — o registro, se existe, vem de fora do Core ou o hook está morto. Chamadores de `9d460`/`9de10` são todos de áudio (`9e7f5`, `a2a79`, `ad038`, `ad18f`, `ad2b6`, `ae588`, `aeb27`, `aec61`, `af0f6`, `af270`, `b0f94`, `b2114`, …). Códigos de evento vistos: 0 = dispositivo criado, 1 = destruído, 2 = NVVAD init, 6 = push de render, 7 = captura.
- **O `14d110(manager)` — o rewire do grafo e o roteador da máscara AIGS (o achado central da rodada):** `0x18014d110..0x18014dd8a` (557 linhas, `~/.cache/bc71/decompiled_r71e.txt`), chamado pelos 3 caminhos do reconcile (§6 desta seção). (1) **Reset de todos os nós:** percorre a lista de entradas do mapa (manager+0xc0) e, por entrada, copia o vetor de nós do grafo (`*(entry+0x18)`, vetor em +0x08/+0x10) e chama **`13c9c0(nó)`** em cada um — `13ca00()`; `nó+0x28 = nó+0x20` (limpa o vetor de streams); `nó+0x60 = 0; nó+0x68 = 0; *(nó+0x12) = 0` (2 bytes: flags +0x12/+0x13); slot 13 (`*(vtable+0x68)`) — o clear de dado auxiliar (blur: `13c9a0`, limpa +0x140; AIGS: `13c980`, limpa +0x188). (2) **Acha o Resize:** lookup do kind 0 no mapa (hash FNV-1a `0x4d25767f9dce13f5`, verificado em Python — é o FNV-1a do int 0) e procura o nó de nome `"NvMaxine_NPP_RESIZE"` no vetor da entrada kind 0 → `local_170`. Ou seja: **o nó Resize vive na entrada kind 0 (GreenScreen)** — é um sub-nó do efeito de fundo, não um nó da lista ordenada. (3) **Monta a lista ordenada** a partir de uma tabela local de 7 entradas {kind, nome} (16 B cada: int kind em +0, pad em +4, `char*` nome em +8 — confirmado pelo layout da pilha): **{6, "Denoising"}, {12, "Transfer"}, {7, "GazeRedirection"}, {1, "NvMaxine_FACE_TRACK"}, {19, "NvMaxine_EFFECT_STUDIO_RELIGHTING"}, {0, "GreenScreen"}, {2, "NvMaxine_NPP_BLUR"}**. Por entrada: lookup FNV do kind no mapa, copia o vetor de nós, e anexa à lista ordenada só os nós cujo nome casa com a tabela. No caminho, seta dois flags: `local_178 = 1` se achou FaceTrack, `local_198 = 1` se achou Relighting. **A ordem canônica do grafo é: Denoising → Transfer → GazeRedirection → FaceTrack → Relighting → GreenScreen → Blur.** (O kind 12 é `"Transfer"` — o PFG; nenhum case do `123c50` produz kind 12.) (4) **Caminha a lista ordenada ligando tudo** (lVar11 = nó anterior, uVar15 = stream anterior, uVar23 = dst anterior, lVar21 = FaceTrack, lVar20 = a máscara AIGS corrente): se o corrente é FaceTrack → lVar21 = ele; se o corrente é GreenScreen E não há Relighting (`local_198 == 0`) → **lVar20 = *(GreenScreen+0x58)** (o dst do GreenScreen vira a máscara); se há Resize E o corrente é GreenScreen: sem FaceTrack ainda → `*(GreenScreen+0x58) = *(grafoKind0+0xa0)` (o desc de saída do grafo, `*(entry+0x18)+0xa0` — C149) e `*(Resize+0x11) = 0` (Resize desligado); com FaceTrack → `*(Resize+0x11) = 1` (Resize ligado). **Primeiro nó** (lVar11 == 0): lVar11 = corrente, uVar15 = *(corrente+0x18) (stream); se há FaceTrack: se o corrente é **Denoising** → **`14cad0(manager, *(entryKind6+0x18), corrente)`** (ver abaixo); se é **GazeRedirection** → só um lookup do kind 7 no mapa, **sem efeito visível** (pendência §9.4). Depois uVar23 = *(corrente+0x58). **Nós seguintes** — a fiação da máscara: se o anterior é Relighting → **lVar20 = anterior+0xb0** (o ENDEREÇO do desc embutido no nó Relighting — o slot 11 do Relighting, `13cb20`, copia um desc para +0xb0..+0xec sob o mutex +0x2a8, visto na 69); se o corrente é **GreenScreen** E o anterior é **Relighting**: se lVar20 == 0 → log `"[NM]   AIGS mask is invalid"` (tag `"[NM]   "` em `0x180247d68`, linha 0x692); senão **slot 11 (GreenScreen, lVar20)** + **slot 12 (GreenScreen, 1)**; se o corrente é **Blur** E o anterior é **GreenScreen**: se lVar20 == 0 → log (linha 0x69f); senão **slot 11 (Blur, lVar20)** + **slot 12 (Blur, 1)** — **é o call site do slot 11 do blur com o desc da máscara: `13cb10(blur, maskDesc)` em `0x18014d962`, com lVar20 = *(GreenScreen+0x58)**; se o corrente é **Blur** E o anterior é **Relighting**: se lVar20 == 0 → log + slot 12 (1) mesmo assim (linha 0x6ac, o `call *0x60` em `0x18014da72`); senão **slot 11 (Blur, lVar20 = anterior+0xb0)** + slot 12 (1). Depois: `*(corrente+0x50) = uVar23` (o src do corrente = o dst do anterior — o chaining); push da stream anterior (uVar15) no vetor em corrente+0x20; `*(corrente+0x13) = 1` (o byte que, no `1478c0`, impede reatribuir o src); e o corrente vira o novo "anterior". O ramo GazeRedirection/FaceTrack/Relighting no fim: se há Resize E o corrente é GreenScreen E há FaceTrack E não há Relighting → **`*(Resize+0x60) = 160d20(FaceTrack)`** (FaceTrack+0x838), `*(Resize+0x12) = 1` (flag de ROI customizada) e **lVar20 = *(Resize+0x58)** (a máscara passa a sair do Resize). A máscara AIGS flui: **Relighting (+0xb0 embutido) → GreenScreen (slot 11 → +0x188) → GreenScreen dst (+0x58) → [Resize (ROI do FaceTrack) → Resize dst] → Blur (slot 11 → +0x140)**. **C153 (identificação nova): o `14d110` é o rewire do grafo de pós-processo e o roteador da máscara AIGS.**
- **O `14cad0(manager, entry+0x18, nó)` (aloca o temp do nó a partir da spec de saída):** `0x18014cad0..` (`decompiled_r71f.txt`, único call site `0x18014dc84`, dentro do `14d110`): `puVar1 = *(param_2+0xa0)` (o desc de saída do grafo da entrada); `11d6f0(nó+0x60)` (libera o desc temp do nó); `11d440(nó+0x60, w, h, format, compType, planar, gpuMem, ...)` com os campos lidos do desc de saída (tupla de 8 args da C127); em sucesso `*(nó+0x58) = nó+0x60` (o dst do nó aponta para o próprio temp); em falha, log `"Error initializing node graph temporary image"` (string em `0x1802483d8`, 0x3a chars) + o erro. Chamado só quando o primeiro nó é Denoising e há FaceTrack.
- **O +0x440 do blur é o modo mask-aware (prova no runner `15bbd0`):** releitura do runner (`~/.cache/bc69/decompiled_r69e.txt`, linhas 91 e 701): no lazy-init (quando +0x10 == 0): se `*(nó+0x440) != 0` E os descs +0x168/+0x1a8 são nulos → `11d440(nó+0x148, w, h, 7)` (formato 7 = BGRA) — aloca o desc de trabalho +0x148; falha → `"Unable to allocate memory for Alpha..."` (string em `0x1802496b0`, 0x33 chars — o nome de exibição `"Alpha mask aware blur"`). Por quadro: se `*(nó+0x440) == 0` → caminho direto: Resize + `171f60` (blur separável) src→dst; senão → `156660(src=nó+0x50, mask=*(nó+0x140), dst=nó+0x148, stream)` (o up-converter com a máscara) → blur → `156540` (descida). **C162: o +0x440 do blur (setado pelo slot 12 `13cdd0`, que também invalida +0x10 = 0) é o flag "alpha-mask-aware".** Sem ele o runner ignora +0x140 por completo; com ele, aloca o +0x148 e roda o caminho com máscara. Por isso o `14d110` sempre chama slot 11 + slot 12 juntos: a máscara sem o flag não seria usada, e o flag sem a máscara falharia no `156660` (mid nulo → −9). O `13ce60(nó)` também é chamado no runner antes do branch — o mesmo sync de streams do §3.3 desta seção.
- **P70b — o `123c50` por dentro: a tabela completa JSON id → kind (RESOLVIDO):** o switch é sobre `*(entrada+0x10)` (o id do efeito no JSON), com o prólogo da 70 (lookups dos kinds 5 e 3 e os flags bVar6/bVar9 — ver abaixo). Cada case copia o struct de entrada de **0x2c0 B** (`puVar17+3` → `local_340`, 5×0x80 + 0x40, C123/C124), põe o kind em `local_348[0]` e insere no mapa convertido (param_1+0x60) via `1209d0` (ver abaixo). Extraído por script do decompile (`~/.cache/bc70/decompiled_r70b.txt`, linhas 167–1040): **case 0 → 22 (NONE, entrada default sintetizada — local_6a8: 5× −1.0f, 0, −1, 0, ponteiros de `DAT_180245bf0`, `memset` 600 zeros, depois 0x15, 0.5f, 0, 2, 1)**; **case 1 → 0 (GreenScreen) se `param_1+0x108 == 0`, senão 2 (Blur)**; **case 2 → 0 se `+0x108 == 0`, senão 13 (entrada default sintetizada, igual à do case 0, com 0.5f)**; **case 3 → 0 se `+0x108 == 0` E `!bVar6`; senão nada** (a entrada é descartada); **case 4 → 1 (FaceTrack)**; **case 5 → cai no case 6; case 6 → 6 (Denoise)**; **case 7 → 5 (ARF)**; **case 8 → 7 (EC — os olhos!), cópia simples, sem guarda e sem conversão de params**; **case 0xf (15) → 17 (Vignette), cópia simples, guardada por `!bVar9`**; **case 0x12 (18) → 19 (Relighting)**; **case 0x14 (20) → frame-gen: não insere; checa o probe `14dd90` (ver abaixo) e seta os flags em param_1+0xe1/+0xe2/+0xe4/+0xe8**. **C156 (identificação nova): a tabela JSON id → kind do `123c50`.** Os olhos (id 8 → kind 7) e a vinheta (id 15 → kind 17) passam por cópia pura do struct 0x2c0 — o `123c50` não converte nenhum param deles; quem aplica os valores é o slot 3 de cada nó (o da vinheta com sentinela −1.0f, C150/70). Os ids 1/2/3 são os três modos de fundo (GreenScreen / Blur / kind 13) arbitrados pelo flag +0x108 (pendência §9.2). O case 0 sintetiza uma entrada NONE com os mesmos 5× −1.0f sentinela do case 2 — o padrão "struct default com sentinelas" se repete. O prólogo: busca a entrada kind 5 (ARF, hash `0x2d401a55eec16520`) e a kind 3 (RSZ, hash `0xed202287f403d086`) no mapa de entrada. Se `param_1+0x108 == 0` E a kind 5 existe E o byte +3 dela != 0 (habilitada) E a kind 3 existe E o byte +3 dela != 0 → `bVar6 = true`; depois `128380(param_1+0x130, 0xf)` (o "contains" do mapa retido) → `bVar9 = true` se o id 15 já está retido. Resumo: `bVar6` = (ARF habilitado E RSZ habilitado E +0x108 == 0); `bVar9` = `bVar6` E (a vinheta id 15 já está no mapa retido); o case 3 só vira kind 0 quando `+0x108 == 0 && !bVar6`; **o case 0xf só insere quando `!bVar9`** — se a vinheta já está retida, o conversor pula a entrada para não duplicar. É uma guarda de dedup, não um portão de habilidade. O case 0x14: o probe de disponibilidade do frame-gen — `14dd90()` (`0x18014dd90..`, cacheado pelo byte `DAT_1802c49f0`, mutex em `DAT_1802c49a0`): cria o efeito NvVFX `"VideoFrameGeneration"` via `11dce0` (CreateEffect) e o destrói via `11df80` (DestroyEffect). Sucesso → log `"Frame generation availability probe succeeded | elapsedMs="` (com o tempo medido por QPC) e retorna 0; falha → log `"Frame generation availability probe failed with NvCV status <código>"` e retorna o erro (ou −12 se o handle veio nulo). No case 0x14: se o byte +3 da entrada != 0 (frame-gen habilitado) E `*(param_1+0xe2) == 0` (ainda não probado): se o probe falha → `*(param_1+0xe1) = 0`, log `"Frame generation unavailable; rejecting effect combination before output mode changes"` e **o `123c50` inteiro retorna 2**; senão `*(param_1+0xe2) = 1`. Depois `*(param_1+0xe1) = byte+3`, `*(param_1+0xe4) = *(entrada+0x59)`, `*(param_1+0xe8) = *(entrada+0x2cc)` (multiplier e mais dois campos do frame-gen). É um portão dentro do conversor: sem o efeito disponível, a combinação inteira é rejeitada antes de qualquer mudança de modo de saída.
- **P70c — os slots 2/6 do NvMaxineAIGS por dentro (RESOLVIDO):** o init `158620(nó, stream, path)` (`0x180158620..0x180159756`, 683 linhas, `~/.cache/bc71/decompiled_r71b.txt`). Mutex em nó+0x130 (`plVar1 = param_1 + 0x26`, i.e. +0x130). Sequência: (1) se `nó+0x180 == 0` (sem estado NvVFX): chama o **slot 1 (`158220`)** — ver abaixo — que cria o efeito; falha → erro `"Error creating g s effect"` (o "g s" é o log com o nome espaçado) via `13f3f0`. (2) Se o path (`param_3`, um std::string) não está vazio: **`11e690(estado, "ModelDir", path)`** — SetString; falha → `"Error setting the model path"`. (3) **`11e750(estado, "Mode", (char)nó+0x1d8)`** — SetU32 com o byte de modo do slot 3 (`13cc40`: `*(nó+0x1d8) = *(params+1)`); falha → `"Error setting the mode"`. A string é `"Mode"` (`DAT_180248ab8`, lida dos bytes do DLL). (4) **`11e750(estado, "CudaGraph", 0)`** — SetU32, **CUDA Graph explicitamente desligado** (confirma a rodada 3); falha → `"Error setting CUDA graph for aigs:"`. (5) **`nó+0x18 = stream`** (param_2, `param_1[3]`); **`11e2d0(estado, "CudaStream", stream)`** — SetCudaStream; falha → `"Error setting CUDA stream"`. (6) **`11e170(estado)`** — NvVFX_Load (o wrapper da 70, com `SetDllDirectoryW`); falha → `"Error loading g s effect"`. (7) Se já havia estado (`nó+0x1e0 != 0`): `11ded0(estado)` (DeallocateState) e zera; se havia array (`nó+0x1e8`): `free` e zera. (8) **`11dc30(estado, &local_140)`** — AllocateState; `nó+0x1e0 = local_140` (o handle do estado); **`nó+0x1e8 = malloc(8)`** (o array de 1 handle); falha de malloc → −6 `"Buffer is empty"`; falha do AllocateState → `"Error allocating state"`. Todos os erros passam por `13f3f0(código, "GreenScreen", 0, 0)` — o logger de erro do nó (tag `"GreenScreen"`, string em `0x180244b80`, 0xb chars). O slot 1 `158220(nó)` (`0x180158220..`, `decompiled_r71c.txt`): mutex em nó+0x130; se `nó+0x180 == 0`: **`11dce0("GreenScreen")`** — o wrapper lazy de CreateEffect (C134); falha → `"Error creating g s effect"`; senão retorna 0. O execute `159af0(nó)` (`0x180159af0..0x18015a5a4`, 480 linhas): guardas em ordem — `nó+0x180 == 0` → −12 `"Effect is not initialized"`; `nó+0x50 == 0` ou `nó+0x58 == 0` → −6 `"Source or destination image is null"`; `*(src+0x20) == 0` → −6 `"Buffer is empty"`; `*(dst+0x20) == 0` → −6 `"Destination buffer is empty"`. Depois o branch central (confirmado no disassembly, `0x18015a186–0x18015a22c`): **passthrough (máscara presente):** se `*(char *)(nó+0x190) != 0` E `*(nó+0x188) != 0` → **`11d9d0(*(nó+0x188), *(nó+0x58), 1.0f /* DAT_180232038 */, *(nó+0x18))`** — copia o desc da máscara (+0x188) para o dst (+0x58) com escala 1.0 na stream do nó (+0x18); 0 em sucesso. Ou seja: **o +0x188 alimenta a cópia passthrough do execute — é o desc da máscara que o slot 11 (`13cb00`) guardou, vindo do `14d110`**. **Caminho NvVFX** (senão): `11e450(estado, "SrcImage0", *(nó+0x50))` — SetImage (a string está em `0x180248bf8`; o 3º arg r8 = src não aparece no decompile do Ghidra, mas o disassembly em `0x18015a1c1` confirma a chamada com rcx = estado); `11e450(estado, "DstImage0", *(nó+0x58))` (string em `0x180248b00`, r8 = dst em `0x18015a1cc`); `**(nó+0x1e8) = *(nó+0x1e0)` (guarda o handle no array mallocado) e **`11e5d0(estado, "State", *(nó+0x1e8))`** — SetStateObjectHandleArray (string `"State"` em `0x18024963c`); **`13ce60(nó)`** (o sync de streams, ver abaixo); **`11e220(estado, 1)`** — NvVFX_Run (o 2º arg é 1, `lea 0x1(%rsi),%edx` em `0x18015a222`); 0 em sucesso. Cada falha vai para o `13f3f0` com o código. **C155: o AIGS é o GreenScreen com dois modos de execute.** Com a máscara roteada (+0x190 = 1 via slot 12 e +0x188 via slot 11), o execute nem toca o modelo — só copia a máscara para o dst. Sem ela, roda o modelo GreenScreen via NvVFX. O `+0x188` é, portanto, o "auxiliar" do AIGS exatamente como o +0x140 é o do blur — e os dois são alimentados pelo mesmo `14d110`.
- **O `13ce60(nó)`: sync entre streams via eventos CUDA:** `0x18013ce60..` (`decompiled_r71c.txt`): garante que o vetor de eventos em nó+0x38 tenha o mesmo tamanho do vetor em nó+0x20 (cresce com `19ce30(&evento, 2)` por elemento novo); por índice i: **`19d0d0(evento_i, stream_i)`** e **`19e650(*(nó+0x18), evento_i, 0)`**. Os três são wrappers do runtime CUDA com o padrão de trace (`1a1b40` + tabela de dispatch, C151): `19ce30` → `19e7e0` com o nome `"cudaEventCreateWithFlags"` — cria o evento com flags = 2 (`cudaEventDisableTiming`); `19d0d0` → `19e8f0` com o nome `"cudaEventRecord"` — grava o evento na stream auxiliar; `19e650` → `19f300` com o nome `"cudaStreamWaitEvent"` — a stream principal (+0x18) espera o evento. **C158: o `13ce60` é a sincronização cross-stream do nó antes do Run/blur: por stream auxiliar, cria um evento (flags 2), grava-o nela e faz a stream principal esperar por ele.** É chamado pelo execute do AIGS (`159af0`) e pelo runner do blur (`15bbd0`) — é genérico, não específico do GreenScreen. Quem preenche o vetor +0x20 (as streams auxiliares) não é o `158620` — pendência §9.3.
- **Os wrappers NvVFX que faltavam (C157):** todos no padrão lazy da C134 (`_Init_thread_header` + `GetProcAddress` + cache; nulo → −11): `11dc30` = **`NvVFX_AllocateState`** (par `DAT_1802c45e0`/`45d8`, 2 args); `11e750` = **`NvVFX_SetU32`** (par `DAT_1802c4530`/`4528`, 3º arg truncado a 32 bits); `11e690` = **`NvVFX_SetString`** (par `DAT_1802c4570`/`4568`); `11e450` = **`NvVFX_SetImage`** (par `DAT_1802c4550`/`4548`); `11e5d0` = **`NvVFX_SetStateObjectHandleArray`** (par `DAT_1802c4600`/`45f8`); `11e220` = **`NvVFX_Run`** (par `DAT_1802c45a0`/`4598`, 2º arg truncado a 32 bits); `11e2d0` = **`NvVFX_SetCudaStream`** (par `DAT_1802c4580`/`4578`). Com isso **todos os wrappers NvVFX do Core estão identificados** (os da 68/69/70 + estes 7).
- **P70d — os helpers `04cbc0` e `11e810` do loader (RESOLVIDO):** **`04cbc0(obj)` = `return obj + 8`** (3 bytes: `lea 0x8(%rcx),%rax`). É o acessor do `char*` do path do app dentro do holder `DAT_1802ac400` (devolvido por `130a30()`). Uso no `11c6c0` (disassembly `0x18011c715–0x18011c752`): o resultado é testado (`test %rax,%rax; cmp $0,(%rax)`) — ponteiro não-nulo e string não-vazia — e passado como src (r9) ao `1df306` (cópia para o buffer wide local de 0x104 wchars). Mesma chamada nos loaders `11cb30` (`0x18011cb85`) e `127122` (`0x180127122`). O qword em +0 do holder não foi identificado (provável vtable de uma classe holder pequena, ou outro campo) — detalhe menor, pendência §9.5. **`11e810(dst, dstSize, fmt, ...)`** = wrapper de `__stdio_common_vswprintf_s(*puVar2, dst, dstSize, fmt, 0, &args)` — retorna o nº de chars ou −1. É o formatador usado pelo `11c6c0` para montar `"%s\\NVIDIA Corporation\\NVIDIA Video Effects\\"` (string em `0x180244760`) a partir do `%ProgramFiles%`. **C160: o `04cbc0` é o acessor do path narrow do app (+8 do holder) e o `11e810` é o formatador swprintf do loader.** Com isso os dois únicos helpers não lidos do `11c6c0` estão fechados.
- **P70e — o `14c1b0` ("set node parameters") por dentro (RESOLVIDO):** `0x18014c1b0..0x18014cacd` (389 linhas, `~/.cache/bc71/decompiled_r71b.txt`). Assinatura: `14c1b0(manager, formato0x30, listaParams)`. Chamadores (4): `129510` (`0x180129ba8`, o update-params ao vivo — conhecido da 70), `146450` (`0x180146498`), `149230` (`0x18014927b`), `14b770` (`0x18014b7d6`) — os 3 do reconcile (ver abaixo). **Por entrada da lista:** itera a lista ligada em `*(lista+8)` (o kind int está em entrada+0x10): **FNV-1a explícito no decompile** sobre os 4 bytes do kind (base `0xcbf29ce484222325`, primo `0x100000001b3`, bucket `& *(manager+0xe8)`, mapa em manager+0xd0) → acha a entrada do kind; o vetor de nós está em `*(entrada+0x18)` (copiado via `memmove` para um array local). Por nó do vetor: se o nome é `"NvMaxine_FACE_TRACK"` (via `13cad0`, igualdade booleana C76) E `*(formato+0x20) != 0` (h != 0): **aspect = (float)((double)*(formato+0x18) / (double)*(formato+0x20))** — w/h como double → float — e chama o **slot 14** (`*(vtable+0x70)`) com `(nó, &aspect)`; erro → `13f3f0` + retorno. O formato é o struct de 0x30 B (w em +0x18, h em +0x20) copiado de `param_1+0x188..+0x1b4` no `129510`. Depois chama o **slot 3** (`*(vtable+0x18)`, set-params) com `(nó, entrada+0x18)` e o **slot 4** (`*(vtable+0x20)`, get-params) com `(nó, entrada+0x18)` — o mesmo blob; qualquer um != 0 → `13f3f0` + retorno. Ou seja: **set seguido de get com o mesmo ponteiro** — o get devolve os params efetivos do nó no blob (read-back). **O pós-processo:** se `*(manager+0xb0) != 0` (há grafo de pós-processo): copia o vetor de nós do grafo; checa **`(grafo+0xc8 − grafo+0xc0)/4 == nº de nós`** — o vetor de ints em grafo+0xc0 (kinds/preset ids) contra o vetor de nós; se diferente → log `"Post-process parameter preset count does not match node count"` (string em `0x1802484a8`, 0x3d chars, lida dos bytes do DLL) + **retorno −1**. Por nó i: kind = `*(uint*)(*(grafo+0xc0) + i*4)`; se kind != 0x16 (22 = NONE): FNV-1a do kind no mapa de params (lista+0x18/+0x30) e, se achou, **slot 3 + slot 4** com `(nó, entrada+0x18)`. Retorna 0 em sucesso. **C154: o `14c1b0` é o "set node parameters"** — por entrada: FNV do kind → vetor de nós → FaceTrack recebe o aspect via slot 14 → slot 3 + slot 4 por nó; depois o pós-processo com a checagem de contagem de presets (erro −1 com o log acima). O slot 14 do FaceTrack (o que faz com o aspect) é pendência §9.4.
- **Os helpers do grafo lidos no caminho (C161):** **`1209d0(mapa, outPair, entrada0x2c0, ?)`** = insert-or-find do mapa convertido (`decompiled_r71f.txt`): FNV-1a do kind (primeiros 4 bytes da entrada), bucket em mapa+0x6/+0xc; se achou → `*outPair = existente`, retorna; senão aloca um **nó de mapa de 0x2d0 B** (`malloc(0x2d0)`), copia a entrada inteira de 0x2c0 B para +0x10, insere no bucket e faz rehash via `123750` se o load factor passar; guarda `*(mapa+4) == 0x5b05b05b05b05b` → `"unordered_map/set too long"`. É o insert usado por todos os cases do `123c50`. **`128380(mapa, kind)`** = o "contains": FNV-1a do kind, bucket em mapa+0x18/+0x30, retorna bool (achou != sentinela). Usado no prólogo do `123c50` para o id 0xf. **`160d20(nó)` = `return nó + 0x838`** — o acessor do campo em +0x838 do FaceTrack (o nó tem 0x858 B; +0x838 é o struct embutido de 0x20 B no fim dele), usado pelo `14d110` como a ROI de origem do Resize (`*(Resize+0x60) = 160d20(FaceTrack)`). **`13c9c0(nó)`** = reset do nó + slot 13 (ver o `14d110` acima).
- **Bônus — o reconcile `126460` termina num dispatch de 3 vias (C163):** os 3 chamadores do par `14c1b0` + `14d110` são as 3 variantes de aplicação do reconcile (`~/.cache/bc71/decompiled_r71g.txt`): **`146450(manager, formato0x30)`**: `14c1b0` → por entrada do mapa: `1453e0(manager, entry+0x18)` ("Could not initialize node graphs" em erro) → se há grafo (`+0xb0 != 0`): `1453e0(manager)` ("Could not initialize post-processing node graph") → **`14d110(manager)`**. **`149230(manager, ..., ..., ..., ...)`** (4 args + 1 extra via r9): mesma estrutura, com `1453e0(manager, *(entry+0x18))` e o `14d110` no fim. **`14b770(manager, ..., lista)`** (o retarget): `14c1b0(manager, &local, lista)` → por entrada: `149c80(manager, entry+0x18)` (o retarget, C116) → se há grafo: `149c80(manager)` ("Could not retarget post-processing node graph buffers" em erro) → **`14d110(manager)`**. O dispatch está no fim do reconcile `126460` (disassembly `0x180127e9b–0x180127ec7`): se o byte em `0x35(%rsp)` != 0 → `14b770` (retarget); senão se `*(0x400(%rbp)) != 0` → `149230` (com r9 = `lea 0x20(%rbp)`, um 5º arg); senão → `146450` (o caminho simples). Ou seja: **toda aplicação de params termina em `14c1b0` (set) → init/retarget do grafo → `14d110` (rewire + máscara)**.
- **Correções desta rodada:** C152 (o censo completo do slot 11: 10 sites diretos `call *0x58(%reg)` + 5 via `mov` do áudio + 1 via campo global — estende a 70); C153 (o `14d110` é o rewire do grafo e o roteador da máscara AIGS); C154 (o `14c1b0` é o "set node parameters" — slot 3 + slot 4, FaceTrack com aspect via slot 14, checagem de presets do pós-processo); C155 (o AIGS é o GreenScreen com passthrough por cópia — `11d9d0(+0x188, dst, 1.0, stream)`); C156 (a tabela JSON id → kind do `123c50`); C157 (os 7 wrappers NvVFX restantes: AllocateState, SetU32, SetString, SetImage, SetStateObjectHandleArray, Run, SetCudaStream); C158 (o `13ce60` é o sync cross-stream via eventos CUDA); C159 (o singleton `9d460` é o registro de plugin-event com dois sinks, nunca registrado pelo Core); C160 (o `04cbc0` é o acessor do path narrow do app e o `11e810` é o wrapper de `__stdio_common_vswprintf_s`); C161 (os helpers do grafo `14cad0` / `14dd90` / `160d20` / `128380` / `1209d0` / `13c9c0`); C162 (o +0x440 do blur é o flag "alpha-mask-aware"); C163 (o reconcile `126460` termina em 3 vias: `14b770` / `149230` / `146450`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 72:** P71a (o kind 12 "Transfer"/PFG — quem cria o nó e o que ele faz); P71b (o flag +0x108 do retention — quem o escreve e o que significa); P71c (os vetores +0x20/+0x38 do AIGS — quem os preenche; o construtor do AIGS); P71d (o slot 14 do FaceTrack — o aspect ratio por dentro); P71e (os helpers `1285a0`/`120220` do update-params ao vivo); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 436–450 (§5 do MAPEAMENTO) / 422–436 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (450 = 436 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA71.md`.**

## RODADA 72 (2026-12-05)

- **P71a — o kind 12 "Transfer"/PFG (RESOLVIDO: é um nó de cópia-ou-resize).** A fábrica `13bbc0` cria o nó por nome (`strcmp`): `"Transfer"` → malloc 0x2f0 B, vtable `NvMaxineTransfer` em `0x1802477a0`, com um **Resize embutido em +0x178** (vtable `0x180247488`, nome `"NvMaxine_NPP_RESIZE"`, string em `0x180247500`). O ramo Transfer da fábrica, disassembly `0x18013bd8a–0x18013be50`: strcmp casa → malloc(0x2f0) → ctor base `121610` → vtable `0x1802477a0` → **+0x130 = 0 (rdi == 0 — o Transfer NÃO tem mutex em +0x130, diferente do AIGS)** → desc em +0x138 via `11d440` zerado → Resize embutido: ctor base `121610` + vtable `0x180247488` + zeros em Resize+0x140..+0x174. O construtor do grafo de pós-processo `143190` (único call site `126460`, em `0x18012717f`) cria **dois** Transfers (kinds 12 e 13) entre o GreenScreen e o Blur, via `140670` (output-layer), na ordem Denoising k6, GazeRedirection k7, FaceTrack k1, Relighting k19, GreenScreen k0, Transfer k12, Transfer k13, Blur k2 — e a Vignette k17 via `141280` (blend-layer). Hashes FNV-1a verificados em Python: k12 → `0xcd1026a0f6a50639`, k13 → `0x2d157a98a06f49a8`, k19 → `0xeccae30d575f9996`, k17 → `0xacd58afcaaf42074`, k2 → `0x8d1ace904a398d17`, k1 → `0xad2aca7747985764`. O `140410(name)` = cria por nome + slot 1 init; erro → log `"Failed to create node <nome>"`. O `141e80` cria um grafo (malloc 0x148 + `13ed00`, nós via `140410`, spec em +0x128..+0x140); o `142050` embrulha o `141e80`. RTTI: `.?AVNvMaxineAIGS@@` em `0x1802b18a4`, `NvMaxineTransfer@@` em `0x1802b19a4`. A string `"TransferRect"` está em `0x18024496a` **sem nenhuma referência `lea`** no `.text` — residual (§9.2). As vtables, lidas por parse PE próprio (15 slots): **NvMaxineTransfer (`0x1802477a0`)**: 0=`13ba50`, 1=`00fec0`, 2=`161f80`, 3=`00fec0`, 4=`00fec0`, 5=`161f60`, 6=`162100`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`. **NvMaxineResize (`0x180247488`)**: 0=`13b850`, 1=`00fec0`, 2=`15a670`, 3=`00fec0`, 4=`00fec0`, 5=`00fec0`, 6=`15a790`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`. **NvMaxineAIGS (`0x180247408`, completa)**: 0=`13b440`, 1=`158220`, 2=`158620`, 3=`13cc40`, 4=`13ca70`, 5=`158570`, 6=`159af0`, 7=`00fec0`, 8=`00fec0`, 9=`159760`, 10=`011030`, 11=`13cb00`, 12=`13cdc0`, 13=`13c980`, 14=`129ce0`. Ou seja: o slot 14 é o mesmo `129ce0` nas três classes, o slot 9 é o mesmo `128680` nas três, o slot 10 é o mesmo `11030` nas três, o slot 13 é o mesmo `ff20` em Transfer/Resize. O Transfer **não tem slot 11/12** — nunca recebe máscara. O execute `162100` (slot 6, `~/.cache/bc72/decompiled_r72d.txt`): se src e dst têm as mesmas dims → **`11d9d0(src, dst, 1.0f, stream)`** (cópia direta); senão → `*(nó+0x1c8) = src` (= Resize+0x50), `*(nó+0x1d0) = dst` (= Resize+0x58), `*(nó+0x2e8) = 1`, `*(int *)(nó+0x2ec) = 0`, e chama o slot 6 do Resize embutido (`15a790` — já conhecido da 69: ROIs inválidas → −8, ROIs customizadas → log + −2, dims iguais → `11d9d0`, senão NPP por formato). Erro → log `"Error copying source to destinat..."` (string em `0x180249a70`) com a tag `"Transfer"` (qword `0x726566736e617254`). O init `161f80` (slot 2): `*(nó+0x18) = stream` + slot 2 do Resize embutido; erro → `"(propagated) NvCV_Status="`. O slot 5 `161f60`: `11d6f0(nó+0x138)`. O dtor `13ba50`: vtable do Transfer + slot 5 + vtable do Resize + `fec0` + `13b2d0(Resize)` + `11d6f0(nó+0x138)` + `13b2d0(nó)` + free se o flag. O slot 9 `128680` (compartilhado): `11d6f0(nó+0x70)`. O slot 14 `129ce0` (compartilhado): `*(float *)(nó+0x14) = *param_2` — só guarda o float, sem tabela. **O Transfer é o nó de transferência entre estágios: quando o quadro muda de tamanho entre dois estágios, ele redimensiona; quando não muda, só copia.** É por isso que ele aparece duas vezes no grafo de pós-processo e que nenhum case do `123c50` o produz: ele não é um efeito do JSON — é um nó de infraestrutura criado pelo construtor do grafo.
- **P71b — o flag +0x108 do retention (PARCIALMENTE RESOLVIDO: o do manager é um contador; o do retention continua sem escritor).** No `143190`, o contador começa em 0 (`movl $0x0,-0x49(%rbp)` em `0x1801431d5`), soma 1 por `140670`/`141280` com sucesso, e o store final é `lea 0x1(%rsi),%eax; mov %eax,0x108(%r12)` em `0x180143c9a–0x180143c9d` — **`*(manager+0x108) = (nº de grafos criados neste build) + 1`**. O manager tem 0x1068 B; o ctor `13ee20` zera manager+0x108 em `0x18013eeee`. O reconcile troca o manager do retention (+0x58) por um novo quando o antigo é NULL (malloc 0x1068 em `0x180126fe3`, ctor em `0x180126ffc`, store em `0x180127019`); se existe, chama `144300`. O **retention+0x108** (outro objeto) é lido pelo `123c50` (decide kind 0 vs 2/13 nos cases 1/2, entra em bVar6/bVar9) e pelo `126460` 3 vezes (`0x1801264e4`, `0x1801272a6`, `0x180127344`), nunca escrito. O `136910(timer, &formato)` só roda quando retention+0x108 == 0 (o portão em `0x1801264e4`), com o `1377c0`. O `125b70()` é o getter do singleton timer `DAT_1802c4620` (ctor `133b20`). **Nenhum escritor de retention+0x108 achado no `.text` rastreado.** Hipóteses: (a) zero-init na criação e fica 0 para sempre — então o `123c50` sempre usa o caminho first-build (ids 1/2/3 → kind 0 GreenScreen; kinds 2/13 nunca produzidos); (b) escrito pelo construtor do retention/camada de sessão não rastreada. Com +0x108 == 0, o `136910` (init GPU das output layers do timer) roda — o que encaixa com (a): **o +0x108 é um marcador de "já construído" do retention, e o primeiro build faz o init pesado**. Residual para a 73: achar quem aloca o NodeGraphRetention (~0x1c0+ B) e zera +0x100/+0x108.
- **P71c — os vetores +0x20/+0x38 do AIGS (RESOLVIDO).** O construtor base `121610(obj, nome)` = `NvMaxineNode::ctor` (`~/.cache/bc72/decompiled_r72b.txt`), 21 call sites em 9 funções: vtable; +0x08 nome; +0x10 int 0x100; **+0x14 float 30.0f**; +0x18 stream; **+0x20/+0x28/+0x30 vetor de streams zerado**; **+0x38/+0x40/+0x48 vetor de eventos zerado**; +0x50 src, +0x58 dst, +0x60 temp; +0x70 e +0xb0 descs (`11d440`); +0xf0 float 1.0f; +0xf8 lista circular malloc 0x50; +0x108/+0x110/+0x118 buffer 0x80 B; +0x120 = 7, +0x128 = 8. O ctor do AIGS é inline na fábrica `13bbc0` (sem função própria); vtable AIGS `0x180247408`. O `13b440` é o destrutor do AIGS. **O +0x20 é preenchido pelo rewire `14d110`** (push inline em `0x18014db5f–0x18014db7c`: a stream do nó anterior no vetor do corrente; o `13c9c0` reseta end = begin). **O +0x38 cresce lazy no `13ce60`** até igualar o +0x20 (um evento por stream, `19ce30(&evento, 2)` — flags 2 = `cudaEventDisableTiming`; depois `19d0d0(evento_i, stream_i)` e `19e650(*(nó+0x18), evento_i, 0)`). O helper de crescimento de vetor é o `eeba0` (callers: `f5390` 2×, `13ce88` 1×, `143190` 2×, `14d110` 1×). O timer: ctor `133b20` (vetor de slots 16 B {tipo, desc*} em +0x00 com 4 entradas, descs +0x38/+0x78/+0xb8/+0xf8/+0x168, mutexes +0x1e0/+0x230/+0x280, contador de quadros +0x1d4); `135e30(timer, lista)` = init GPU das output layers (tipo < 4, formato 2 se tipo 0 senão 5, dims de timer+0x38/+0x3c, bitset em +0x18); `134470(timer, byte)` = fill por quadro (mutex +0x230, stream +0x1c8, vetor de layers +0x1b0/+0x1b8, compositores `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`).
- **P71d — o slot 14 do FaceTrack (RESOLVIDO, com CORREÇÃO C164).** O `161920(nó, &valor)` (`~/.cache/bc72/decompiled_r72a.txt`): guarda o valor em nó+0x14; percorre uma tabela de 2 presets em `0x180249a30` (24 B: {chave int, int, int, int, float, float}), escolhe a chave (int → float) mais próxima do valor (fabs, o melhor inicia em FLT_MAX — `0x180249a6c`); copia os 24 B para +0x7d0..+0x7e7 (as constantes do suavizador). Presets: {30, 25, 20, 30, 0.2f, 0.08f} e {60, 50, 40, 60, 0.2f, 0.08f} — o de 60 dobra os 4 primeiros campos. **C164 (correção à R71 §5.1): o valor NÃO é aspect ratio w/h — é o FRAME RATE (fps_num/fps_den).** Provas: chaves 30/60 (valores de fps); default de +0x14 no ctor base = 30.0f; presets que dobram com o fps; o `14c1b0` divide qwords inteiros (cvtsi2sd+divsd em `0x18014c34d–0x18014c38d`); com aspect (~1,33–2,4) a entrada 60 seria código morto; e o w/h do formato está em +0x08/+0x0c (provado pelo `136910`: `11d440(param_1+0x38, *(formato+8), *(formato+0xc), 7)`), não em +0x18/+0x20. Os floats 1.42/1.76/2.5 em `0x180249a60/64/68` são os limiares de bucket de aspecto do slot 3 (`161990`), tabela diferente. O slot 14 é, portanto, **"set frame rate"**: guarda o fps em +0x14 e re-sintoniza o suavizador do FaceTrack pelo fps. Micro-residual: a identidade exata de formato+0x18/+0x20 (ints com +0x1c/+0x24 zerados ou int64 diretos) — o escritor de retention+0x1a0/+0x1a8 ainda não foi localizado (o `126460` só lê o formato, 3 cópias em `0x1801264ee`, `0x18012734e`, `0x180127e67`).
- **P71e — os helpers `1285a0`/`120220` do update-params ao vivo (RESOLVIDO).** O `1285a0(dst, kind, src, p4, p5)` (`~/.cache/bc72/decompiled_r72a.txt`): copia o struct 0x2c0 B; se kind == 5 (ARF) e +0x2a8/+0x2ac zerados → preenche com (p4, p5); se p4/p5 zero → default 3840×2160 (0xf00/0x870). Chamadores: `126460` (`0x1801273ac`) e `129510` (`0x180129a13`), ambos com p4 = *(retention+0x11c), p5 = *(retention+0x120) — os defaults provam a direção: **+0x2a8 = largura, +0x2ac = altura, logo retention+0x11c = largura, +0x120 = altura** (as dims de fallback do ARF). O `120220(map, outPair, chave, ?)` = insert-or-find FNV-1a (nó de mapa de 0x2d0 B, kind em +0x10, rehash via `123750`, flag 1 = inseriu); gêmeo do `1209d0` para outro mapa (o `120220` serve o mapa em retention+0x60). Chamadores: `121df0` e `129510` (`0x180129a9f`, args confirmados no disassembly `0x180129a92–0x180129a9f`: rcx = retention+0x60, rdx = `0x58(%rsp)`, r8 = `rbx+0x14`). O `129510` é o update-params ao vivo do NodeGraphRetention (logs "basic-not-initialized" +0x100, "null-node-manager" +0x58, "missing-preset" via `144bf0`; chama `123c50` em `0x1801298ba` e `14c1b0` com o formato de +0x188); único chamador: `130100` (`0x1801302e2`). Cadeia ao vivo: entrada 0x2c0 → mapa retido → `123c50` → `14c1b0`. Micro-residual: o FNV do mapa retido no `129510` usa o int em rbx+0x10 (`0x180129970–0x180129991`), mas o `120220` recebe a chave em rbx+0x14 — dois ints diferentes no nó da lista (id vs kind, semântica a fechar — ler o `121df0`).
- **P71f — o lookup do kind 7 no `14d110` e o holder do app-dir (RESOLVIDO / residual menor).** **C165 (correção à R71 §9.4): o lookup do kind 7 NÃO é código morto — a R71 §9.4 era artefato do decompilador.** Disassembly `0x18014db88–0x18014dc91`: se a flag FaceTrack (`0x50(%rsp)`) != 0 e o nó corrente é "Denoising" → lookup FNV kind 6 → `14cad0(manager, *(entry+0x18), nó)`; se é "GazeRedirection" → lookup FNV kind 7 (movabs `0x6d3572669b2cde42` em `0x18014dc2b`) → o mesmo `14cad0` (convergem em `0x18014dc77`; erro vai para o acumulador `0x34(%rsp)`). Ou seja: **o GazeRedirection ganha o temp desc a partir da spec do grafo kind 7, igual ao Denoising com kind 6** — só quando há FaceTrack. O `130a30()` é o getter do holder do app-dir (`&DAT_1802ac400`, init-once, 7 chamadores incl. `126460` em `0x180127122`); **o qword +0 do holder não tem escritor no `.text` do Core** (só 2 refs `lea`, ambas dentro do próprio `130a30`: `0x180130a57`, `0x180130a90`) — provável vtable/init estático do CRT; residual menor.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C164 (o valor do slot 14 é o frame rate, não o aspect ratio — corrige a R71 §5.1); C165 (o lookup do kind 7 no `14d110` não é código morto — corrige a R71 §9.4).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 73:** P72a (o construtor do NodeGraphRetention — o escritor de +0x108/+0x188/+0x11c); P72b (a string "TransferRect" e os flags +0x2e8/+0x2ec do Transfer); P72c (os dois ints de chave no nó da lista do `129510` — ler o `121df0`); P72d (as 4 output layers do timer — `135e30`/`134470` e os compositores); P72e (o qword +0 do holder — menor); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 451–465 (§5 do MAPEAMENTO) / 437–451 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (465 = 451 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA72.md`.**

## RODADA 73 (2026-12-05)

- **P72a — o construtor do NodeGraphRetention (RESOLVIDO).** A sessão tem 0x928 B (fábrica `1150f0`, ctor `114da0`) e contém dois LocalProcessors de 0x260 B (ctor `1212c0`): o #1 em +0x3b8 (a retenção) e o #2 em +0x618 (o do BG). O escritor de +0x108 é o `121d30` (cópia do request struct 0x80 B); o +0x00 do request é 0 em todos os caminhos — confirma a hipótese (a) da 72 (first-build sempre). +0x11c/+0x120 = largura/altura de SAÍDA do request. O formato +0x188 é montado pelo `122460` (ResolutionRetarget) e resolve o micro-residual da 71d (formato+0x18/+0x20 são u64 com extensão zero). O `12cd70` é a entry do retarget na sessão e o `12ec50` é o retarget do BG (com replay da still image em cache).
- **P72b — a string "TransferRect" e os flags +0x2e8/+0x2ec (RESOLVIDO, com CORREÇÃO C166).** **C166: "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto** — corrige a R72 §1.1/§9.2 (um `lea` em 0x18011db76, no wrapper lazy `11daa0` = `NvCVImage_TransferRect`, NULL → -11). Único call site: o adaptador `1153c0` = `NvCVImage::copyFrom`, cujo único chamador é o `160ed0` (execute com tag "NvMaxine_FACE_TRACK", recorte por aspect ratio). Os flags +0x2e8/+0x2ec são Resize+0x170/+0x174: o Transfer põe {1, 0} e o resize dele é letterbox (preserva aspecto); ROIs customizadas são rejeitadas com -2. O único call site do Composite (`11d530`) é 0x18016e364, no compositor de fundo `16c6e0`.
- **P72c — os dois ints de chave no nó da lista do `129510` (RESOLVIDO).** O `121df0` insere nos dois mapas: mapa A (retention+0xa0, via `11ff60`) chaveado pelo param_5 = effect ID; mapa B (retention+0x60, via `120220`) chaveado pelo param_4 = kind. No nó da lista, +0x10 = effect ID e +0x14 = kind. Os três call sites: VSR (id 5 → kind 21), GreenScreen (id 3 → kind 0), vinheta (id 15 → kind 17). Tensão: VSR id 5 → kind 21, mas o `123c50` mapeia id 5 → kind 6 — residual para a 74.
- **P72d — as 4 output layers do timer (RESOLVIDO).** O `135e30` (único call site 0x180126a8d) inicializa os descs GPU dos 4 slots (tipo 0 → formato 2 = NVCV_A, alfa; tipos 1–3 → formato 5 = NVCV_BGR; tupla `11d440` U8/interleaved/GPU/align 1 provada no disassembly; bitset `1<<tipo`; desc* de volta no nó +0x20; erros 1/2). O `134470` é o fill por quadro (bitset decide a aridade `155770`/`155db0`/`155a00`; primeira layer kind 2/7 ativa; fallback `11d9d0`/`1562f0`/`1560e0`; contador +0x1d4). O reconcile pede só os tipos 0, 1 e 2: kind 0 → tipo 0 (alfa); kinds {1,4,6,7,12,19} → tipo 1 (BGR) — os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6); kinds {2,13} → tipo 2; vinheta (kind 17) → só preset {7,1,2,1,17}, sem layer; kind 22 → no-effect (LocalProcessor+0xe0 = 1, timer+0x1d8 = 1); demais kinds → "Effect not yet implemented". O tipo 3 nunca é pedido (slot reservado).
- **P72e — o qword +0 do holder (RESOLVIDO).** `DAT_1802ac400` qword +0 = `0xffffffff00000000`, resto 0; sem escritor no `.text` do Core — valor estático (CRT/init-once). Não trava nada.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C166 (a string "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto — corrige a R72 §1.1/§9.2).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 74:** residuais P72a (LocalProcessor+0x28..+0x4f; mapa #4 em +0x1d0; request struct #3 em sessão+0x310; output dims no caminho `12b5b0`; quem chama `12cd70`); tensão VSR kind 21 vs `123c50` id 5 → kind 6; identidade exata da classe do execute `160ed0`; tipo 3 nunca pedido e o flag +0xe0; os 5 ints do preset {7,1,2,1,kind} e o r12d=2; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 466–480 (§5 do MAPEAMENTO) / 452–466 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (480 = 466 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA73.md`.**

## RODADA 74 (2026-12-05)

- **P73a — os residuais P72a: a faixa +0x28..+0x4f e o mapa #4 (RESOLVIDO).** LP+0x28..+0x4f é a segunda metade do mutex recursivo de 0x50 B (`_Mtx_init_in_situ` `1bace8`: tipo em +0x00, vftable em +0x08 via `1baa5c`, `InitializeSRWLock` em +0x10, owner −1 em +0x48, count 0 em +0x4c; espaçamento 0x50 em 3 ctores). `1bae6c` = `_Cnd_init_in_situ` (condvar 0x10 B); `1bad18` = `_Mtx_lock` (chama `mtx_do_lock`). O mapa #4 (LP+0x1d0) é um `unordered_map<int kind, graph* 0x148 B>`: header 0x40 B {float load +0x00, sentinela +0x08, size +0x10, buckets +0x18, begin +0x20, end +0x28, máscara +0x30 (= 7), bucket count +0x38 (= 8)}, nós 0x20 B {next +0x00, prev +0x08, key int +0x10, value ptr +0x18}; insert-or-find `13d1a0` (FNV-1a sobre os 4 bytes da chave, malloc 0x20, rehash se load > 1.0, retorna {nó, flag inseriu}). O único inserter conhecido é o `13fc00` (builder offline do FaceTrack), que insere o grafo FaceTrack sob a **chave 1** (kind 1), chamado pelo `128fb0` (0x1801291ac) com rcx = LP+0x58 (manager) e rdx = LP+0x1d0. O mesmo helper serve o mapa do manager (header em +0xb8 — buckets +0xd0, máscara +0xe8, os offsets que o `13f850` lê), com inserts em `140670`/`141280` keyados pelo id/kind do grafo; o manager tem ainda um segundo mapa em +0xf8 (helper irmão `13d470`). O `13f850(manager, mapa#4)` é o linker do FaceTrack: lookup FNV kind 1 (`0xad2aca7747985764`) nos dois mapas, procura "NvMaxine_FACE_TRACK" via `13cad0` nos vetores de nós e chama o slot 8 (+0x40) = `160a20` (thunk → `160b40`, cópia de estado) do nó do manager com o nó do grafo novo. O `121bd0` é o destrutor do LocalProcessor (thread id +0x258 != 0 → terminate; vetor +0x218; mapa #4 via `9c380`; mapa retido +0x130 via `22260`; objeto +0xf8 via `152e90` + free 0x170 B; objeto polimórfico +0xf0 destruído virtualmente; mapa A +0xa0 via `9c430`; mapa B +0x60 via `22260`; manager +0x58 via `13f270` + free 0x1068; fila +0x50 via `131c70` + free 0x1e0; `_Mtx_destroy_in_situ` `1bacd4`) — revela LP+0xf0 (objeto polimórfico) e LP+0xf8 (objeto 0x170 B). O `133300` é o "Queue retarget": param_1 é a **FILA** (0x1e0 B: mutex +0x08, condvars +0x58/+0xe8, vetor +0x130/+0x138 de elementos 0x50 B); rejeita dims inválidas com erro 0x14 (20); broadcast nas duas condvars; log "Queue retargeted to \<w\>x\<h\> fps=\<num\>/\<den\>".
- **P73b — a tensão VSR (RESOLVIDO, com CORREÇÕES C167 e C168).** **C167: o case 5 do `123c50` é um `break` vazio** (verbatim, `~/.cache/bc70/decompiled_r70b.txt` linhas 602–603) — a tabela da R71 "5/6→6" está errada: **5→(nada), 6→6**. Tabela corrigida: 0→22, 1→0/2, 2→0/13, 3→0, 4→1, 5→nada, 6→6, 7→5, 8→7 (olhos), 0xf→17, 0x12→19, 0x14→frame-gen (probe). Prova: 12 call sites do `1209d0` no `123c50` em 10 cases (cases 1 e 2 inserem duas vezes; a R73 contou 10 — o nº de cases, não de calls; a 13ª chamada está no `126460`, 0x180126782); cases 5 e 0x14 não inserem. **Não há tensão: o VSR (id 5) é pulado pelo tradutor e o kind 21 vem só do registro direto do `126460` via `121df0`.** **C168: o param_2 do `1285a0` é o EFFECT ID, não o kind** — `129510` passa nó+0x10 (ID), `126460` passa a constante 5; o teste `== 5` é "id 5 = VSR"; o fill escreve (w_out, h_out) ou (3840, 2160) em efeito+0x2a8/+0x2ac (dims de saída do efeito VSR). A leitura da R72 "kind 5 (ARF)" está errada. Loop do `129510` (0x180129970–0x1801299f): FNV-1a sobre os 4 bytes da chave (+0x10..+0x13), máscara retention+0x160, buckets retention+0x148, sentinela retention+0x138; depois `1285a0(dst, chave, efeito, w_out=retention+0x11c, h_out=retention+0x120)` e `120220(retention+0x60, out, &nó+0x14 [kind])`. Call sites do `121df0` no `126460`: VSR (kind 21, id 5, param_6 em rbp+0x60), GreenScreen (kind 0, id 3), vinheta (kind 17, id 15). Corpo: entrada do vetor 0x28 B = {nome, param_3[0..2], kind}; insert mapa A via `11ff60` (chave = ID); valor do mapa B = cópia do struct param_6 (0x2c0) via `120220` (chave = kind). Residual: a identidade exata do struct param_3 (0x18 B, 3 qwords) — rbp+0x370 é reutilizado logo após o site 3 para montar o preset {7,1,2,1,17}, sugerindo reuso de slot de pilha.
- **P73c — o tipo 3 e o flag +0xe0 (RESOLVIDO, com CORREÇÃO C169).** O `136910(timer, formato)` é o init GPU do timer, idempotente (guarda: timer+0x1d0 != 0 E stream +0x1c8 != 0 → retorna 0, sem-op); `11d440` nos 4 descs timer+0x38/+0x78/+0xb8/+0xf8, todos formato 7 (BGRA); fill preto em +0x58 se != 0 (`1052e0`, `0xff000000`, `(w*h)>>2`); sucesso → timer+0x1d0 = 1; erros 2 ("Error allocating GPU output comp..." / "Error allocating CPU output comp..." / "Error allocating GPU post-processing output image" / "Error allocating CPU post-processing output image"). **Três call sites** (grep exato): 0x180126525 e 0x180127385 no `126460`, 0x180138891 dentro do `137c10` (retarget do compositor, contexto a ler). **C169: os dois sites no `126460` têm portões OPOSTOS em +0x108** — site 1 roda quando +0x108 == 0 (antes do `123c50`, formato em rbp+0x320, seguido de `1377c0`), site 2 quando +0x108 != 0 (depois dos lookups das chaves 5/3/0xf, formato em rbp+0x370). A R71/R72 só registrou o site 1. O `135e30` tem exatamente 1 call site (0x180126a8d) — confirmado por grep. Tipo 3 = capacidade reservada/morta (`135e30` aceita 0–3, reconcile pede só 0,1,2, `134470` nunca lê slot[3]). **Flag LP+0xe0: escrito (1) pelo `126460` no ramo kind 22 (0x180126db6, byte) e resetado (0, word) pelo `123c50` na entrada (0x180123c94) — e SEM LEITOR no Core** (grep global: só 4 acessos `0xe0` no DLL; os outros 2 são em funções `52c50`/`563c0`, de outros structs).
- **P73d — quem preenche request+0x14/+0x18, quem chama `12cd70`, request struct #3 (RESOLVIDO, com CORREÇÃO C170).** O `12b5b0` é o "BackgroundSourceSwap" (sessão, ptr do quadro, tamanho, h=param_4, w=param_5, param_6=timestamp?): request #2 +0x04 = param_5 (w), +0x08 = param_4 (h); caminho re-init (+0x27a==0, +0x279!=0: `7d0c0(sessão+0xa8)`, request #2 com +0x00=1, +0xe8=*(+0x68) (−1), struct de efeito 0x2c0, `76000`, `76bc0`, `125c70`/`125f20` no LP#2, `126390()`, +0x278=1, thread `16610` com ctx {sessão, LAB_18012b050} se +0x904==0 ou +0x3a8==0, +0x279=0); caminho principal (se +0x278==0 → −1 cedo; desc CPU `11d600(w,h,7,1)` em sessão+0x880, `122370(LP#2, &quadro, 1)`, contador global `DAT_1802ac3fc`++ por quadro; commit do primeiro quadro com request local +0x00=1, +0x04=w, +0x08=h, +0x0c/+0x10 fps (30/1 ou sessão+0x0c/+0x10), **+0x14/+0x18 = 0**, `122460(LP#2, request)`, `121d30(sessão+0x80, local)`, sucesso → `1286a0(LP#2)`; imagem: cache da still em sessão+0x3b0, +0x900=tamanho, +0x8fc=w, +0x8f8=h, +0x3a8=0, `12ade0(sessão+0x888)`; vídeo: +0x3a8=1, +0x908=+0x288, +0x910=+0x28c). Status em +0x2b0: byte +0x2b0 = estado (2=committed, 3=failed), +0x2b4 = código, +0x2b8 = geração, +0x2c0 = mídia; `_Cnd_broadcast(sessão+0x2c8)`; falhas −7519 (retarget/init), −7521 (fila/alocação), −40 (primeiro quadro inválido). Chamadores do `12b5b0`: exatamente 2, ambos dentro do `12b070` (corpo do push), 0x18012b233 e 0x18012b406; `115300` (thunk do push) tem um caller (0x180079ee8, em `79ea0` = wrapper "PushVideoFrameOffline", que retorna −4 se *(param_1+0x338)==0). **Cadeia do `12cd70` (um caller cada, grep exato): `33830` → `7d800` → `115310` → `12cd70`.** `115310(sessão**, request*)`: copia via `76bc0` e chama `12cd70(*sessão, cópia)`; sempre `22260(request+0x28)` (assume a posse). `7d800` = reconfiguração ao vivo / decisão de ResolutionRetarget: trava +0x238; compara dims/fps/out-dims; se req+0x14/+0x18 != 0 copia para o efeito VSR (+0x2b0 = req+0x14, +0x2b4 = req+0x18, +0x2a8 = req+0x1c, +0x2ac = req+0x20) quando *efeito==5 e byte +0x08 != 0; se param_4 != 0: `77c80` + log "Live video processor reconfiguration deferred while offline resources are active" e retorna 0; senão `1154a0` (metadata refresh) ou `115310` (ResolutionRetarget attempt) ou log "ResolutionRetarget | skipped"; sempre `22260(param_2+0x28)` no fim. **Struct de efeito +0x00 = effect ID** (*efeito==5 → "vsrEnabled", *efeito==2 → "bgReplacement"). `33830(obj do app, char param_2)` monta o request ao vivo: `72470(param_1+0xa78, local_e8)` (1 call site), `20f90(local_218)` (ctor default: +0x1c=21, +0x20=0.5f, mapa +0x28, +0x68=−1; gêmeo do `114d20`), `90f10`/`90dd0(param_1+0x3200)` (cheques de GPU, ponteiros em +0xfc00/+0xfbf0/+0xfbf8), campos +0x2f08/+0x2f04 (w/h), +0x3058/+0x305c (fps), +0x2f34/+0x2f38 (→ +0x14/+0x18), +0x2f50/+0x2f54 (→ +0x1c/+0x20), +0xf2e0 (índice CUDA → +0x68), +0xf576 (byte); `20e70` cópia (gêmeo do `76bc0`); `7d800(param_1+0x2668, request, 3fdf0, uVar8)` com uVar8 = 1 sse (+0xf576 != 0 E param_2 == 0). Chamadores de `33830`: 5 sites (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202). **Conclusão: quem preenche request+0x14/+0x18 é a camada do app (`33830`), não o Core; nos caminhos BG (`12b5b0`/`12ec50`) ficam 0** (o `12ec50` relido preenche só +0x04/+0x08 e +0x0c/+0x10, nunca +0x14/+0x18). **C170: o +0x00 do request NÃO é sempre 0** — o `12b5b0` põe 1 (re-init e commit do primeiro quadro), propagado pelo `121d30` para LP+0x108; a R73 errou porque não tinha descompilado o `12b5b0`; o "first-build sempre" sobrevive só para o caminho principal (LP#1 via `12cd70`). **Request struct #3 da sessão (+0x310) segue sem leitor/escritor no Core** (só inicializado pelo ctor) — residual aberto.
- **P73e — os 5 ints do preset e o r12d=2 (RESOLVIDO).** O `137460(timer, vetor de presets)` é o consumidor dos presets (único call site 0x180126f03): guarda timer+0x38/+0x3c != 0 senão 2; por preset (0x14 = 20 B): [0] tem que ser 2 ou 7 (senão 2); se [0]==7 então [2]==2 e [3]==1 (senão 2); malloc desc 0x40, `11d440(desc, w, h, preset[2], preset[3], 0, 1, 1)`; empurra no vetor de layers (+0x1b0) a entrada 0x18 B {preset[0] (kind da layer), byte preset[1] (flag), desc*, preset[4] (kind do efeito)}. Significado: [0] = kind da layer (2 = kernel de Blur, 7 = kernel de GazeRedirection — seleciona o kernel no `134470`), [1] = flag byte (1 = ativa), [2] = formato (2 = NVCV_A), [3] = compType (1 = U8), [4] = kind do efeito (17 = vinheta). **r12d=2 é a constante 2 reutilizada para dois enums** (tipo 2 da output layer para kinds Blur/Transfer e formato NVCV_A no preset da vinheta), posta uma vez em 0x1801265c4. Bloco de pedidos de layer no `126460` (0x18012694b–0x180126a8d): loop sobre os nós do MAPA B (next +0x00, sentinela rbp−0x58, kind = nó+0x10); kind 22 → no-effect; kind > 19 pula o teste de máscara; `bt` 0x810d2: {1,4,6,7,12,19} → tipo 1, {2,13} → tipo 2 (chave = r12d), kind 0 → tipo 0, kind 17 → só preset; demais → "Effect not yet implemented"; insert comum `1206f0` (header rbp−0x20, nós 0x28 B); depois `135e30(timer, header)` em 0x180126a8d. **Layout da entrada de layer confirmado pelo `134470`:** {int kind +0x00, desc* +0x08, flag byte +0x10, extra int +0x14} — a aritmética do decompile (passo 3 qwords, count = bytes/24, flag em plVar9[2]) fecha com o push do `137460`; o fill trava o mutex +0x230, +0x1d0==0 → 2, +0x1d8!=0 → 0, contador +0x1d4++ por quadro.
- **P73f — a identidade exata da classe do execute `160ed0` (RESOLVIDO).** **`160ed0` é o slot 6 (execute) da vtable de `NvMaxineFaceTrack` (0x180247708):** exatamente UMA referência a `0x180160ed0` no DLL, em `0x180247738` (vtable+0x30); RTTI: COL em `0x180247700` = `0x18026b498`, TypeDescriptor VA `0x1802b1960`, nome `.?AVNvMaxineFaceTrack@@`. Vtable completa (15 slots): 0=`13b680` (dtor), 1=`160c50`, 2=`160d30`, 3=`161990`, 4=`160d00`, 5=`160cb0`, 6=`160ed0`, 7=`160b40`, 8=`160a20` (thunk→`160b40`), 9=`160e30`, 10=`11030`, 11=`fec0`, 12=`fec0`, 13=`ff20`, 14=`161920` (set frame rate, C164); o qword seguinte é ASCII "NvMaxine" (outro dado). Consistente com C75 e com o `13f850` chamando o slot 8. O objeto tem ≥ 0x858 B (usa +0x848 e +0x4c8) — igual ao nó FaceTrack (malloc 0x858 + `13d790` no `13fc00`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C167 (o case 5 do `123c50` é `break` vazio — 5→(nada), 6→6 — corrige a R71; e a contagem do `1209d0` é 12 calls em 10 cases, não 10 — corrige a R73); C168 (o param_2 do `1285a0` é o EFFECT ID, não o kind — corrige a R72 §P71e); C169 (os dois sites do `136910` no `126460` têm portões OPOSTOS em +0x108 — corrige a R71/R72); C170 (o +0x00 do request NÃO é sempre 0 — o `12b5b0` põe 1 no caminho BG — corrige a R73).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 75:** request struct #3 da sessão em +0x310 (sem leitor/escritor no Core); identidade exata do struct param_3 do `121df0`; terceiro call site do `136910` em 0x180138891 (dentro do `137c10`); o getter `72470` e os campos do objeto do app no `33830`; outros inseridores do mapa #4 (só o `13fc00` no código rastreado); o segundo mapa do manager em +0xf8 (helper `13d470`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 481–495 (§5 do MAPEAMENTO) / 467–481 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (495 = 481 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA74.md`.**

## RODADA 75 (2026-12-05)

- **P74a — o request struct #3 da sessão em +0x310 (RESOLVIDO, com CORREÇÃO C171).** **O +0x310 é o stash de rollback do BackgroundSourceSwap.** O `12e750` (prepare) salva (`121d30(sessão+0x310, sessão+0x80)`) e o `12da10` (cancel) restaura (`121d30(sessão+0x80, sessão+0x310)`), junto com os bytes-sombra (+0x390 = +0x3a8, +0x391 = +0x278, +0x392 = +0x279, +0x398 = +0x908, +0x3a0 = +0x910). A R74 não achou porque o +0x310 só aparece nos dois call sites do `121d30` — no save como destino (`lea 0x310(%rdi),%rcx`, 0x18012e8fc) e no restore como fonte (`lea 0x310(%rbx),%rdx`, 0x18012daef). **C171: a sessão tem TRÊS requests (+0x00, +0x80, +0x310)** — prova: o ctor `114da0` inicializa os três com o mesmo layout de 0x80 B (+0x1c = 21, +0x20 = 0.5f, mapa `114d20` em +0x28, +0x68 = −1); o +0x00 é o request ao vivo (escrito pelo `12cd70` no caminho principal e pelo `12e2c0`), o +0x80 é o do caminho BG (`12b5b0`/`12ec50`), o +0x310 é o stash; a R74 não tinha mapeado o +0x00. O `121d30` é a cópia do request (10 dwords + deep-copy do mapa via `75620`/`7cd70`/`4c9f0` + cauda +0x68..+0x7f) e tem 8 callers: +0x00 (`12cd70`, `12e2c0`), +0x80 (`12b5b0`, `12ec50`, `12da10`-restore), +0x310 (`12e750`-save), retention+0x108 (`122460`, `125c70`). O `12e750` = prepare: procura o efeito id 2 (GreenScreen) no vetor de efeitos (stride 0x2c0); rejeita pull-mode offline (−40, "rejected for offline pull-mode processor"), processador sem init (0xffffe2ab, "structural reconcile required | reason=processor-idle") e swap pendente (0xffffe2aa); no save: +0x27b = mídia, dims/fps do efeito → +0x280..+0x28c, `77b30(+0x290)`, +0x27c = 0, +0x279 = 0, +0x27a = 1 (LOCK), geração +0x2a8++, status +0x2b0 = 1, código 0xffffe2aa, broadcast, log "BackgroundSourceSwap | prepared | generation="; alcançado por tail-jump (`jmp 0x18012e750` em 0x18011550e, wrapper `115500`), sem `call` direto. O `12da10` = cancel: geração 0 ou diferente → status {3, −40, gen, 0}; senão restaura o stash e os bytes-sombra (+0x918 = 0, +0x920 = −1), +0x27a = 0 (LOCK), loop `75c90` em +0x188/+0x1d8, se +0x27c != 0 → `12ec50`, reinicia a thread `16610` se era vídeo e +0x278 != 0 e thread id +0x120 == 0, status +0x2b0 = 4, broadcast, log "BackgroundSourceSwap | cancelled and restored previous source | generation=... media=image|video rollbackStatus=..." (ou "...cancellation failed to restore previous source..."); único caller: o thunk `115380` (NULL → {3, 0xffffe2b1, gen, 0}).
- **P74b — a identidade exata do struct param_3 do `121df0` (RESOLVIDO, com residual menor).** **param_3 = {ptr A +0x00, ptr B +0x08, flag byte +0x10, 7 de pad} (0x18 B).** O `121df0` copia os 3 qwords verbatim para a entrada do vetor do spec (0x28 B = {nome, A, B, flag, kind}) e faz o duplo insert (mapa A via `11ff60`, chave = ID; mapa B via `120220`, chave = kind, valor = cópia do efeito 0x2c0). Valores por site (disassembly 0x180127782–0x1801279cb): VSR = {NULL (r14 = 0), timer+0xb8 (desc GPU de pós-processo) ou vetor[0] se flag 0x30(%rsp) != 0, 0}; GreenScreen = {elem do vetor timer+0x138, elem do vetor, 1}; vinheta = {elem do vetor, o próprio timer (`125b70()`), 0}. O spec em rbp+0x420 é {kind 21 +0x00, ptr (timer+0xb8) +0x08, vetor de entradas +0x10}; o par do `121df0` (rbp+0x3e0) é {&spec, retention}. Consumidores: `146e30(holder, spec)` = "o spec novo é igual ao grafo existente?" (retorna 1 se igual — decide reuse vs rebuild; compara o ptr do spec (+0x08) contra o bloco do grafo +0x12c..+0x13d e `grafo+0xa0 == spec+0x08`; por entrada: nome via `13cad0`, A por identidade de ponteiro, B por comparação profunda {uints +0x00/+0x04/+0x0c/+0x10, bytes +0x17/+0x18}, flag por byte, kind contra o vetor +0xc0) e `142390(holder, spec)` = builder do grafo de pós-processo (valida via `14cf60` "Invalid post-processing graph configuration", cria via `13ed00`, log "Created ... post-process" ou "Rebound" via `1484b0`, copia o triple para o vetor grafo+0xa8 (entradas 0x18 B, via `13cff0`), kinds para grafo+0xc0, spec+0x28/+0x30/+0x38/+0x40 → grafo+0xf0/+0xf8/+0x100/+0x108, vetor spec+0x48 → grafo+0x110; falha do `1484b0` → "Could not reconcile post-processing node graph"; chamado só pelo `126460`, 0x180127a63, logo depois do `146e30`, 0x180127a4b). `125b70()` = getter do singleton do timer/compositor (init-once, ctor `133b20(&DAT_1802c4620)`, `atexit`); **16 call sites em 9 funcs**. `134220(vec)` = limpeza do vetor timer+0x138 (`11d780()` por elemento não-nulo, end = begin). `13cff0` = insert de entrada 0x18 B num vetor. Residual menor: o tipo exato dos elementos do vetor timer+0x138 (o que A/B apontam no GreenScreen/vinheta; destrutor `11d780` não identificado) e o dword alto (+0x24) da entrada do spec (`CONCAT44(uStack_2d4, kind)` — provável artefato do decompilador).
- **P74c — o terceiro call site do `136910` no `137c10` (RESOLVIDO).** **`137c10` = "Compositor retarget"** (timer = `125b70()`, state* = cópia de retention+0x188..+0x1b4; w = *(state+0x08), h = *(state+0x0c); 0 → erro 0x14 "Compositor retarget rejected invalid dimensions "). **Site 3 do `136910` (0x180138891) = lazy-init:** se timer+0x1d0 == 0 OU stream +0x1c8 == 0, copia 0x30 B do state e chama `136910(timer, &cópia)`, retornando o status (o decompile mostra `local_78` como primeiro arg — artefato do Ghidra; o disassembly 0x180138876–0x180138891 prova rcx = param_1, rdx = &local). Se já inicializado: trava +0x1e0/+0x230, destrói o stream (`19e4f0`) se +0x1c8 != 0, `11d6f0` + `11d440` nos 4 descs no novo w/h formato 7, fill preto (`1052e0`) se +0x58 != 0, `134220(+0x138)`, `137880`, +0x1a8 = 0, +0x1d4 = 0, log "Compositor retargeted to \<w\>x\<h\>"; erros 2 ("Error reallocating GPU/CPU post-process output image during retarget"). O `122460` = "ResolutionRetarget" (retention, request*): valida dims (0x14) → trava + join da thread (+0x250/+0x258) → se não inicializado → 2 ("Resolution retarget skipped because local processor is not fully initialized") → `215ae0` (HPCtx) → `121d30(retention+0x108, request)`, +0x188 = 0, +0x18c = 3, timestamp `122200()` → +0x230, `1239d0(+0x218)`, `19e4f0(+0x1c0)`, `125b70()` → `1389b0`, `14ced0()` se manager != 0 → lookup do VSR no mapa retido (FNV kind 5, `0x2d401a55eec16520`) → vsrEnabled; timer+0xb8/+0xbc/+0xd8 vs out w/h → postProcessMatches → se nada mudou: "ResolutionRetarget | metadata-only output update | ... vsrEnabled=... postProcessMatches=..."; senão `133300` (Queue retarget) → se request+0x00 == 0: `137c10` (falha → "Resolution retarget failed during compositor retarget with status ") → se +0x140 == 0 ou `126460(retention, 1)` == 0: "ResolutionRetarget | done | old=... new=... effectMapSize=... elapsedMs=..."; senão "Resolution retarget failed during node graph rebind with status ". Sempre `22260(request+0x28)` no fim. **O portão +0x00 == 0 liga o P74c ao C170:** o request +0x00 = 1 é o do caminho BG, que não passa pelo Compositor retarget. Os três sites do `136910` estão todos com contexto: site 1 (first-build, +0x108 == 0), site 2 (rebuild, +0x108 != 0), site 3 (lazy-init no retarget do compositor).
- **P74d — o getter `72470` e os campos do objeto do app (RESOLVIDO).** **Cadeia `72470` → `1e0c70` → `1ee000`.** `72470(app+0xa78, out*)` chama `1e0c70(*(app+0xad0))` e retorna out inalterado (o retorno é ignorado no `33830`); `1e0c70` chama `1ee000(*ptr, out)`; `1ee000(vidsrc_obj, out*)` chama `1ee480()` (refresh das câmeras; falha != 0 e != −0xc9 → "[VIDSRC] Unable to refresh camera devices after resume. Error: "), `EnterCriticalSection(obj+0x2b0)`, `1e2850(out, obj+0x88)`, `LeaveCriticalSection`. Ou seja: app+0xa78 é um holder; +0x58 dentro dele (app+0xad0) aponta para o objeto da fonte de vídeo ("VIDSRC", CRITICAL_SECTION em +0x2b0, settings em +0x88). O struct de saída (local_e8, 0x50 B): +0x00 = w, +0x04 = h, +0x08 = fpsNum, +0x0c = fpsDen — os fallbacks do `33830` (w/h quando app+0x2f08/+0x2f04 == 0; fps quando app+0x305c == 0); os 0x40 B restantes (+0x10..+0x4f) não têm leitor no `33830`; destruído por `23b40` no fim. Mapa completo do objeto do app no `33830`: +0xa78 holder VIDSRC; +0x2668 processador ao vivo; +0x2a38 dado do callback `37a90`; +0x2ba0 = `2bf70`; +0x2f04/+0x2f08 h/w → req+0x08/+0x04; +0x2f34/+0x2f38 → req+0x14/+0x18; +0x2f50/+0x2f54 → req+0x1c/+0x20; +0x3058/+0x305c fps → req+0x0c/+0x10; +0x3200 objeto dos cheques de GPU; +0xf2e0 índice CUDA → req+0x68; +0xf576 byte do deferred (uVar8 = 1 sse +0xf576 != 0 E param_2 == 0); +0xfbf0/+0xfbf8/+0xfc00 ponteiros (`32a20`, `3ce40`/`3d0d0`, `31770`); local_1a8 = `38700`. Residual: o `1e2850` não foi decompilado; a classe exata do objeto do app ainda não foi identificada por RTTI.
- **P74e — outros inseridores do mapa #4 e o segundo mapa do manager (RESOLVIDO).** **Não há outro inserter do mapa #4 (exaustivo):** o `13d1a0` tem exatamente 3 call sites no DLL — `13fc00` → mapa #4 (chave 1), `140670` (0x18014116e) e `141280` (0x180141d6b) → mapa do manager +0xb8. **O segundo mapa do manager (+0xf8) é um `std::map<int,int>` ordinal→kind (RB tree):** nó 0x28 B {left +0x00, parent +0x08, right +0x10, color +0x18, isnil +0x19, key int +0x1c, value int +0x20}; helper `13d470` = insert-or-find (caminha com `<=` para a direita, fixup `4d070`, erro `4d900` se size == `0x666666666666666`); clear `13ff10` (apaga via `569a0`, free, reseta head, size = 0). Chave = param_3, valor = param_4 (montada como `CONCAT44(param_4, param_3)`). `140670`/`141280` = criador/rebinder de output-layer (manager, out grafo*, ordinal, kind/id, erro*, spec): create (id fora do mapa +0xb8) → `142050`, grafo+0x144 = id, `13d1a0(+0xb8)` + `13d470(+0xf8)`, log "Created ... output-layer" via `1472c0`; rebind (id já existe) → `147f70`, falha → "Could not rebind retained node graph...", sucesso → `13d470(+0xf8)` de novo (segundo site: 0x18014118a no `140670`, 0x180141d87 no `141280`). **Dispatcher `143190`** (único caller: `126460`, 0x18012717f; 535 linhas de decompile): limpa o mapa ordenado (`13ff10`) e cria as layers em ordem fixa, com o contador local_a8 (+1 por layer) como ordinal: Denoising 6 (ordinal 0) → **GazeRedirection 7 (os olhos)** → FaceTrack 1 → GreenScreen 0 → 12 → 13 → Blur 2 (NvMaxine_NPP_BLUR) → vinheta 17 (**via `141280`**, único call site 0x180143c81, param_6 = entrada do vetor de layers 0x18 B em vez do nó retido +0x18) → 19; no fim `manager+0x108 = iVar7 + 1` (nº de layers). O `140670` tem 10 call sites e o `141280` tem 1 — todos dentro do `143190`.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C171 (a sessão tem TRÊS requests (+0x00, +0x80, +0x310); o +0x00 ao vivo não estava mapeado na R74 — corrige/completa a R74 §4.5).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 76:** o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec; o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app; o `1484b0` e o `147f70`; o `12e2c0` e o `125c70`; os nomes dos kinds 12/13/19 no dispatcher; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 496–510 (§5 do MAPEAMENTO) / 482–496 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (510 = 496 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA75.md`.**
